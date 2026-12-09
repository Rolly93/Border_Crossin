import { useState } from "react";
import dayjs from "dayjs";
import { useForm } from "@mantine/form";
import { useTranslation } from "react-i18next";
import { getErrorMessage, getFieldErrors } from "@/components/utils/errorMessage";
import { TEmployeeAllRequest, TEmployeeCreateUnionResponse, TEmployeeType } from "./useEmployee";

export interface EmployeeFormValues {
  employeeType: TEmployeeType;
  firstName: string;
  lastName: string;
  dateOfBirth: string | null; // AAAA-MM-DD
  rfc: string;
  username: string;
  email: string;
  password: string;
  confirmPassword: string;
  isAdmin: boolean;
  licenseNumber: string;
  licenseExpiration: string | null; // AAAA-MM-DD
  gafetId: string;
}

// Etiquetas de la unión del backend que no son campos.
const EMPLOYEE_TYPE_TAGS = ["csr", "operador"];
const RFC_PATTERN = /^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$/;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/** Día local de hoy como AAAA-MM-DD. Las fechas viajan como texto: con Date se corría un día. */
export function todayIso(): string {
  return dayjs().format("YYYY-MM-DD");
}



interface UseEmployeeFormOptions {
  initialEmployee?: any | null;
  onSubmitAction: (payload: any, employeeId?: number) => Promise<TEmployeeCreateUnionResponse | undefined>;
  onSuccess?: (employee: TEmployeeCreateUnionResponse) => void;
}

const getInitialValues = (initialEmployee: TEmployeeAllRequest | null): EmployeeFormValues => {
  if (!initialEmployee) {
    return {
      employeeType: "csr",
      firstName: "",
      lastName: "",
      dateOfBirth: null,
      rfc: "",
      username: "",
      email: "",
      password: "",
      confirmPassword: "",
      isAdmin: false,
      licenseNumber: "",
      licenseExpiration: null,
      gafetId: "",
    };
  }

  return {
    employeeType: initialEmployee.employeeType || "csr",
    firstName: initialEmployee.firstName || "",
    lastName: initialEmployee.lastName || "",
    dateOfBirth: initialEmployee.dateOfBirth ?? null,
    rfc: initialEmployee.rfc || "",
    username: initialEmployee.username || "",
    email: initialEmployee.email || "",
    password: "",
    confirmPassword: "",
    isAdmin: initialEmployee.isAdmin || false,
    licenseNumber: initialEmployee.licenseNumber || "",
    licenseExpiration: initialEmployee.licenseExpiration ?? null,
    gafetId: initialEmployee.gafetId || "",
  };
};

export function useEmployeeForm({
  initialEmployee,
  onSubmitAction,
  onSuccess,
}: UseEmployeeFormOptions) {
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const isEditing = !!initialEmployee;
  const { t } = useTranslation();

  const form = useForm<EmployeeFormValues>({
    initialValues: getInitialValues(initialEmployee),
    validate: (values) => {
      const errors: Partial<Record<keyof EmployeeFormValues, string>> = {};

      if (!values.firstName.trim()) {
        errors.firstName = t("validation.required");
      }
      if (!values.lastName.trim()) {
        errors.lastName = t("validation.required");
      }
      if (!values.dateOfBirth) {
        errors.dateOfBirth = t("validation.required");
      }

      const rfc = values.rfc.trim().toUpperCase();
      if (!rfc) {
        errors.rfc = t("validation.required");
      } else if (!RFC_PATTERN.test(rfc)) {
        errors.rfc = t("validation.rfcFormat");
      }

      if (values.employeeType === "csr") {
        if (values.username.trim().length < 3) {
          errors.username = t("validation.minChars", { count: 3 });
        }
        if (!EMAIL_PATTERN.test(values.email.trim())) {
          errors.email = t("validation.email");
        }

        if (!isEditing || values.password.length > 0) {
          if (values.password.length < 8) {
            errors.password = t("validation.minChars", { count: 8 });
          }
          if (values.confirmPassword !== values.password) {
            errors.confirmPassword = t("validation.passwordMismatch");
          }
        }
      } else {
        const gafet = values.gafetId.trim();
        if (!gafet) {
          errors.gafetId = t("validation.required");
        } else if (gafet.length > 24) {
          errors.gafetId = t("validation.maxChars", { count: 24 });
        }
        if (!values.licenseNumber.trim()) {
          errors.licenseNumber = t("validation.required");
        }
        if (!values.licenseExpiration) {
          errors.licenseExpiration = t("validation.required");
        } else if (values.licenseExpiration <= todayIso() && !isEditing) {
          errors.licenseExpiration = t("validation.licenseExpired");
        }
      }

      return errors;
    },
  });

  const buildPayload = (values: EmployeeFormValues) => {


    const base = {
      firstName: values.firstName.trim(),
      lastName: values.lastName.trim(),
      dateOfBirth: values.dateOfBirth ?? undefined,
      rfc: values.rfc.trim().toUpperCase(),
      role: values.employeeType === "operador" ? "operador" : "csr",
      employeeType: values.employeeType,
    };
    if (values.employeeType === "csr") {
      const payload: any = {
        ...base,
        username: values.username.trim(),
        email: values.email.trim(),
        isAdmin: values.isAdmin,
      };
      if (!isEditing || values.password) {
        payload.password = values.password;
      }
      return payload;
    }
    return {
      ...base,
      licenseNumber: values.licenseNumber.trim(),
      licenseExpiration: values.licenseExpiration ?? undefined,
      gafetId: values.gafetId.trim(),
    };
  };

  const submit = async (): Promise<TEmployeeCreateUnionResponse | undefined> => {
    if (form.validate().hasErrors) {
      return undefined;
    }
    setSubmitError(null);
    setSubmitting(true);
    try {

      const payload = buildPayload(form.values);
      const result = await onSubmitAction(payload, initialEmployee?.id);
      if (result) {
        onSuccess?.(result);
      }
      return result;
    } catch (err: any) {
      // 422: se marca cada campo. Si algún campo no está en el formulario, o el
      // error no trae campo (400, 403, 500...), se muestra el mensaje completo.
      const fieldErrors = getFieldErrors(err, EMPLOYEE_TYPE_TAGS);
      const fields = Object.keys(fieldErrors);
      form.setErrors(fieldErrors);
      if (fields.length === 0 || fields.some((field) => !(field in form.values))) {
        setSubmitError(getErrorMessage(err, t("employees.saveError")));
      }
      return undefined;
    } finally {
      setSubmitting(false);
    }
  };

  return {
    form,
    submit,
    submitError,
    submitting,
    isEditing,
    clearSubmitError: () => setSubmitError(null),
    isOperator: form.values.employeeType === "operador",
  } as const;
}