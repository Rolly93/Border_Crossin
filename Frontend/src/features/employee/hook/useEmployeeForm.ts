import { useState } from "react";
<<<<<<< HEAD
import { useForm } from "@mantine/form";
import { getErrorMessage } from "@/components/utils/errorMessage";
=======
import dayjs from "dayjs";
import { useForm } from "@mantine/form";
import { getErrorMessage, getFieldErrors } from "@/components/utils/errorMessage";
>>>>>>> feature/migrate-types-to-fastapi
import { TEmployeeAllRequest, TEmployeeCreateUnionResponse, TEmployeeType } from "./useEmployee";

export interface EmployeeFormValues {
  employeeType: TEmployeeType;
  firstName: string;
  lastName: string;
<<<<<<< HEAD
  dateOfBirth: Date | null;
=======
  dateOfBirth: string | null; // AAAA-MM-DD
>>>>>>> feature/migrate-types-to-fastapi
  rfc: string;
  username: string;
  email: string;
  password: string;
  confirmPassword: string;
  isAdmin: boolean;
  licenseNumber: string;
<<<<<<< HEAD
  licenseExpiration: Date | null;
  gafetId: string;
}

const RFC_PATTERN = /^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$/;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function toIsoDate(value: Date): string {
  const dataObj = typeof value === "string" ? new Date(value) : value;
  const y = dataObj.getFullYear();
  const m = String(dataObj.getMonth() + 1).padStart(2, "0");
  const d = String(dataObj.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
=======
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
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
    dateOfBirth: initialEmployee.dateOfBirth ? new Date(initialEmployee.dateOfBirth) : null,
=======
    dateOfBirth: initialEmployee.dateOfBirth ?? null,
>>>>>>> feature/migrate-types-to-fastapi
    rfc: initialEmployee.rfc || "",
    username: initialEmployee.username || "",
    email: initialEmployee.email || "",
    password: "",
    confirmPassword: "",
    isAdmin: initialEmployee.isAdmin || false,
    licenseNumber: initialEmployee.licenseNumber || "",
<<<<<<< HEAD
    licenseExpiration: initialEmployee.licenseExpiration ? new Date(initialEmployee.licenseExpiration) : null,
=======
    licenseExpiration: initialEmployee.licenseExpiration ?? null,
>>>>>>> feature/migrate-types-to-fastapi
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

  const form = useForm<EmployeeFormValues>({
    initialValues: getInitialValues(initialEmployee),
    validate: (values) => {
      const errors: Partial<Record<keyof EmployeeFormValues, string>> = {};

      if (!values.firstName.trim()) {
        errors.firstName = "Requerido";
      }
      if (!values.lastName.trim()) {
        errors.lastName = "Requerido";
      }
      if (!values.dateOfBirth) {
        errors.dateOfBirth = "Requerido";
      }

      const rfc = values.rfc.trim().toUpperCase();
      if (!rfc) {
        errors.rfc = "Requerido";
      } else if (!RFC_PATTERN.test(rfc)) {
        errors.rfc = "RFC con formato inválido";
      }

      if (values.employeeType === "csr") {
        if (values.username.trim().length < 3) {
          errors.username = "Mínimo 3 caracteres";
        }
        if (!EMAIL_PATTERN.test(values.email.trim())) {
          errors.email = "Correo inválido";
        }

        if (!isEditing || values.password.length > 0) {
          if (values.password.length < 8) {
            errors.password = "Mínimo 8 caracteres";
          }
          if (values.confirmPassword !== values.password) {
            errors.confirmPassword = "Las contraseñas no coinciden";
          }
        }
      } else {
<<<<<<< HEAD
=======
        const gafet = values.gafetId.trim();
        if (!gafet) {
          errors.gafetId = "Requerido";
        } else if (gafet.length > 24) {
          errors.gafetId = "Máximo 24 caracteres";
        }
>>>>>>> feature/migrate-types-to-fastapi
        if (!values.licenseNumber.trim()) {
          errors.licenseNumber = "Requerido";
        }
        if (!values.licenseExpiration) {
          errors.licenseExpiration = "Requerido";
<<<<<<< HEAD
        } else if (values.licenseExpiration <= new Date() && !isEditing) {
=======
        } else if (values.licenseExpiration <= todayIso() && !isEditing) {
>>>>>>> feature/migrate-types-to-fastapi
          errors.licenseExpiration = "La licencia está vencida";
        }
      }

      return errors;
    },
  });

  const buildPayload = (values: EmployeeFormValues) => {


    const base = {
      firstName: values.firstName.trim(),
      lastName: values.lastName.trim(),
<<<<<<< HEAD
      dateOfBirth: values.dateOfBirth ? toIsoDate(values.dateOfBirth) : undefined,
=======
      dateOfBirth: values.dateOfBirth ?? undefined,
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
      licenseExpiration: values.licenseExpiration ? toIsoDate(values.licenseExpiration) : undefined,
      gafetId: values.gafetId.trim() || undefined,
=======
      licenseExpiration: values.licenseExpiration ?? undefined,
      gafetId: values.gafetId.trim(),
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
      console.log(err);

      setSubmitError(getErrorMessage(err, "No se pudo guardar la información del empleado"));
=======
      // 422: se marca cada campo. Si algún campo no está en el formulario, o el
      // error no trae campo (400, 403, 500...), se muestra el mensaje completo.
      const fieldErrors = getFieldErrors(err, EMPLOYEE_TYPE_TAGS);
      const fields = Object.keys(fieldErrors);
      form.setErrors(fieldErrors);
      if (fields.length === 0 || fields.some((field) => !(field in form.values))) {
        setSubmitError(getErrorMessage(err, "No se pudo guardar la información del empleado"));
      }
>>>>>>> feature/migrate-types-to-fastapi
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