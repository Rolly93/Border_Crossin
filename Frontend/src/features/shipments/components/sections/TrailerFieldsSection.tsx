/** @format */

import EditableTextInput from "@/components/Input/EditableTextInput";
import { Group, Stack } from "@mantine/core";
import { UseFormReturnType } from "@mantine/form";
import { useTranslation } from "react-i18next";

interface TrailerFieldsSectionProps {
  form: UseFormReturnType<any>;
  editable?: boolean;
  disabled?: boolean;
}

export function TrailerFieldsSection({
  form,
  editable = false,
  disabled = false,
}: TrailerFieldsSectionProps) {
  const { t } = useTranslation();

  return (
    <Stack gap="xs">
      <Group grow align="flex-start">
        {editable ? (
          <>
            <EditableTextInput
              label={t("shipment.labels.trailer")}
              required
              placeholder={t("shipment.placeholders.trailer")}
              disabled={disabled}
              {...form.getInputProps("trailer_number")}
            />
            <EditableTextInput
              label={t("shipments.trailer.seal")}
              required
              placeholder={t("shipments.trailer.seal")}
              disabled={disabled}
              {...form.getInputProps("seal")}
            />
            <EditableTextInput
              label={t("units.fields.plates")}
              required
              placeholder={t("shipments.trailer.platesPlaceholder")}
              disabled={disabled}
              {...form.getInputProps("plates")}
            />
            <EditableTextInput
              label={t("shipments.trailer.state")}
              required
              placeholder={t("shipments.trailer.statePlaceholder")}
              disabled={disabled}
              {...form.getInputProps("state")}
            />
          </>
        ) : (
          <>
            <EditableTextInput
              label={t("shipment.labels.trailer")}
              {...form.getInputProps("trailer_number")}
            />
            {/*<EditableTextInput label="Sello" formProps={form.getInputProps("seal")}/>*/}
            {/*<EditableTextInput label="Placas" formProps={form.getInputProps("plates")}/>*/}
            {/*<EditableTextInput label="Estado" formProps={form.getInputProps("state")}/>*/}
          </>
        )}
      </Group>
    </Stack>
  );
}