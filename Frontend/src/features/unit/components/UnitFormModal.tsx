import i18n from "@/i18n";
import { useEffect, useState } from "react";
import { Alert, Modal, Select, Stack, TextInput, Group } from "@mantine/core";
import { useForm } from "@mantine/form";
import { useTranslation } from "react-i18next";
import { AtomButton } from "@/components/atoms/AtomButton";
import { ApiError, getErrorMessage } from "@/components/utils/errorMessage";
import { UNIT_STATE_OPTIONS, UNIT_TYPE } from "../type/unit.interface";
import { TUnitRequest, TUnitRespose, TUnitStateOptions, TUnitType } from "../hook/useUnits";

interface UnitFormModalProps {
  opened: boolean;
  unit: TUnitRespose | null; // null = alta
  onClose: () => void;
  /** Debe rechazar (throw) si el backend falla, para que el formulario muestre el error. */
  onSubmit: (input: TUnitRequest) => Promise<void>;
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
  const [submitError, setSubmitError] = useState<string | null>(null);
  const { t } = useTranslation();
  const form = useForm<UnitFormValues>({
    initialValues: { plates: "", unitNumber: "", state: "ACTIVA", tag: "", typeUnit: 'trailer_53ft' },
    validate: {
      plates: (v) => (v.trim() ? null : t("validation.required")),
      unitNumber: (v) => (v.trim() ? null : t("validation.required")),
      tag: (v) => (v.trim().length > 24 ? t("validation.maxChars", { count: 24 }) : null),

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
      typeUnit: unit?.typeUnit ?? UNIT_TYPE[0].value,
      tag: unit?.tag ?? "",
    });
    form.resetDirty();
    form.clearErrors();
    setSubmitError(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [opened, unit]);

  const handleSubmit = async (values: UnitFormValues) => {
    setSubmitting(true);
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
        setSubmitError(getErrorMessage(err, i18n.t("errors.saveUnit")));
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Modal opened={opened} onClose={onClose} title={unit ? t("units.edit") : t("units.new")} centered>
      <form onSubmit={form.onSubmit(handleSubmit)}>
        <Stack gap="sm">
          {submitError && (
            <Alert color="red" withCloseButton onClose={() => setSubmitError(null)}>
              {submitError}
            </Alert>
          )}
          <Group grow>

            <TextInput label={t("units.fields.unitNumber")} required {...form.getInputProps("unitNumber")} />
            <TextInput label={t("units.fields.plates")} required {...form.getInputProps("plates")} />
          </Group>
          <Select label={t("units.fields.type")}
            placeholder={t("units.selectType")}
            data={UNIT_TYPE.map((o) => ({ value: o.value, label: t(o.label) }))} allowDeselect={false}
            {...form.getInputProps('typeUnit')} />
          <Group grow>
            <Select label={t("units.fields.status")}
              data={UNIT_STATE_OPTIONS.map((o) => ({ value: o.value, label: t(o.label) }))} allowDeselect={false}
              {...form.getInputProps("state")} />
            <TextInput label={t("units.fields.tag")} {...form.getInputProps("tag")} />
          </Group>
          <Group justify="flex-end" mt="md">
            <AtomButton variant="default" onClick={() => { onClose(); }}>{t("common.cancel")}</AtomButton>
            <AtomButton type="submit" loading={submitting}>{t("common.save")}</AtomButton>
          </Group>
        </Stack>
      </form>
    </Modal>
  );
}