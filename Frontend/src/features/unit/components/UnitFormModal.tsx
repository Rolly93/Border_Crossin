import { useEffect, useState } from "react";
<<<<<<< HEAD
import { Modal, Select, Stack, TextInput, Group } from "@mantine/core";
import { useForm } from "@mantine/form";
import { AtomButton } from "@/components/atoms/AtomButton";
=======
import { Alert, Modal, Select, Stack, TextInput, Group } from "@mantine/core";
import { useForm } from "@mantine/form";
import { AtomButton } from "@/components/atoms/AtomButton";
import { ApiError, getErrorMessage } from "@/components/utils/errorMessage";
>>>>>>> feature/migrate-types-to-fastapi
import { UNIT_STATE_OPTIONS, UNIT_TYPE } from "../type/unit.interface";
import { TUnitRequest, TUnitRespose, TUnitStateOptions, TUnitType } from "../hook/useUnits";

interface UnitFormModalProps {
  opened: boolean;
  unit: TUnitRespose | null; // null = alta
  onClose: () => void;
<<<<<<< HEAD
  onSubmit: (input: TUnitRequest) => Promise<boolean>;
=======
  /** Debe rechazar (throw) si el backend falla, para que el formulario muestre el error. */
  onSubmit: (input: TUnitRequest) => Promise<void>;
>>>>>>> feature/migrate-types-to-fastapi
}

interface UnitFormValues {
  plates: string;
  unitNumber: string;
  state: TUnitStateOptions;
  typeUnit: TUnitType
  tag: string;
}

export function UnitFormModal({ opened, unit, onClose, onSubmit }: UnitFormModalProps) {
  const [submitting, setSubmitting] = useState(false);
<<<<<<< HEAD
=======
  const [submitError, setSubmitError] = useState<string | null>(null);
>>>>>>> feature/migrate-types-to-fastapi
  const form = useForm<UnitFormValues>({
    initialValues: { plates: "", unitNumber: "", state: "ACTIVA", tag: "", typeUnit: 'trailer_53ft' },
    validate: {
      plates: (v) => (v.trim() ? null : "Requerido"),
      unitNumber: (v) => (v.trim() ? null : "Requerido"),
      tag: (v) => (v.trim().length > 24 ? "Máximo 24 caracteres" : null),

    },
  });

  // Al abrir en modo edición, carga la unidad seleccionada.
  useEffect(() => {
    if (!opened) {
      return;
    }
    form.setValues({
      plates: unit?.plates ?? "",
      unitNumber: unit?.unitNumber ?? "",
      state: unit?.status ?? "ACTIVA",
<<<<<<< HEAD
      typeUnit: unit?.typeUnit,
      tag: unit?.tag ?? "",
    });
    form.resetDirty();
=======
      typeUnit: unit?.typeUnit ?? UNIT_TYPE[0].value,
      tag: unit?.tag ?? "",
    });
    form.resetDirty();
    form.clearErrors();
    setSubmitError(null);
>>>>>>> feature/migrate-types-to-fastapi
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [opened, unit]);

  const handleSubmit = async (values: UnitFormValues) => {
    setSubmitting(true);
<<<<<<< HEAD
    const ok = await onSubmit({
      plates: values.plates.trim(),
      unitNumber: values.unitNumber.trim(),
      state: values.state,
      typeUnit: values.typeUnit,
      tag: values.tag.trim() || "",
    });
    setSubmitting(false);
    if (ok) {
      onClose();
=======
    setSubmitError(null);
    try {
      await onSubmit({
        plates: values.plates.trim(),
        unitNumber: values.unitNumber.trim(),
        state: values.state,
        typeUnit: values.typeUnit,
        tag: values.tag.trim() || null,
      });
      onClose();
    } catch (err) {
      const fieldErrors = err instanceof ApiError ? err.fieldErrors : {};
      const fields = Object.keys(fieldErrors);
      form.setErrors(fieldErrors);
      if (fields.length === 0 || fields.some((field) => !(field in values))) {
        setSubmitError(getErrorMessage(err, "No se pudo guardar la unidad"));
      }
    } finally {
      setSubmitting(false);
>>>>>>> feature/migrate-types-to-fastapi
    }
  };

  return (
    <Modal opened={opened} onClose={onClose} title={unit ? "Editar unidad" : "Nueva unidad"} centered>
      <form onSubmit={form.onSubmit(handleSubmit)}>
        <Stack gap="sm">
<<<<<<< HEAD
=======
          {submitError && (
            <Alert color="red" withCloseButton onClose={() => setSubmitError(null)}>
              {submitError}
            </Alert>
          )}
>>>>>>> feature/migrate-types-to-fastapi
          <Group grow>

            <TextInput label="Número de unidad" required {...form.getInputProps("unitNumber")} />
            <TextInput label="Placas" required {...form.getInputProps("plates")} />
          </Group>
          <Select label="Tipo de Unidad"
            placeholder="Seleccione tipo de unidad" data={UNIT_TYPE} allowDeselect={false}
            {...form.getInputProps('typeUnit')} />
          <Group grow>
            <Select label="Estado" data={UNIT_STATE_OPTIONS} allowDeselect={false}
              {...form.getInputProps("state")} />
            <TextInput label="Tag" {...form.getInputProps("tag")} />
          </Group>
          <Group justify="flex-end" mt="md">
            <AtomButton variant="default" onClick={() => { onClose(); }}>Cancelar</AtomButton>
            <AtomButton type="submit" loading={submitting}>Guardar</AtomButton>
          </Group>
        </Stack>
      </form>
    </Modal>
  );
}