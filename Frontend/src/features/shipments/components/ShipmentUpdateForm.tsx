/** @format */

import { useForm } from "@mantine/form";
import { SimpleGrid, Group, Stack, Text, Divider, Box } from "@mantine/core";
import "@mantine/notifications/styles.css";
import "@mantine/core/styles.css";
import "@mantine/dates/styles.css";
import { setupShipmentWatchers } from "../validation/ShipmentFormRules";
import EditableTextInput from "../../../components/Input/EditableTextInput";

import { ShipmentValidator } from "../validation/ShipmentValidator";
import {
  EXPECTED_CATEGORIES,
  ShipmentModel,
  getEventFields,
} from "../domain/shipmentModel";
import { useFormNotifications } from "@/features/notfications/hooks/useNotifications";

import { useTranslation } from "react-i18next";

import { notify } from "../../../components/utils/notifications";
import { AtomButton } from "@/components/atoms/AtomButton";
import { TShipmentResponse } from "../hooks/useShipments";
<<<<<<< HEAD
import { useMemo } from "react";
import { TrailerFieldsSection } from "./sections/TrailerFieldsSection";
import { ConsolidatedGuidesSection } from "./sections/ConsolidatedGuidesSection";
=======
import { useMemo, useState } from "react";
import { TrailerFieldsSection } from "./sections/TrailerFieldsSection";
import { ConsolidatedGuidesSection } from "./sections/ConsolidatedGuidesSection";
import { CartaPorteUuidField } from "./sections/CartaPorteUuidField";
>>>>>>> feature/migrate-types-to-fastapi
import EditableDateTimePicker from "@/components/Input/EditableDateTimePicker";

export default function ShipmentUpdateForm({
  onSubmit,
  initialShipment,
}: {
  onSubmit: (values: TShipmentResponse) => void;
  initialShipment: TShipmentResponse;
}) {
  const { t } = useTranslation();
  const shipmentModel = useMemo(
    () => new ShipmentModel(initialShipment, EXPECTED_CATEGORIES),
    [initialShipment],
  );
  const form = useForm<TShipmentResponse>({
    mode: "uncontrolled",
    validateInputOnChange: true,
    initialValues: shipmentModel.data,
    validate: (values) => {
      const validator = new ShipmentValidator(values);
      const eventErrors = validator.validateEventChronology() ?? {};
      return {
        customer_tracking: validator.validateCustomerTracking(),
        tracking_number: validator.validateTrackingNumber(),
        truck: validator.validateTruck(),
        origen: validator.validateOrigin(),
        destination: validator.validateDestination(),
        type_operation: validator.validateTypeOperation(),
        ...eventErrors,
      };
    },
  });

  const values = form.getValues();
<<<<<<< HEAD
=======
  // El formulario es no controlado: el campo del UUID lleva su propio estado.
  const [cfdiUuid, setCfdiUuid] = useState<string>(
    shipmentModel.data.cfdi_uuid ?? "",
  );
>>>>>>> feature/migrate-types-to-fastapi
  const isConsolidated = values.service_type === "consolidated";
  // Southbound (USA → MEX) muestra primero la aduana americana.
  const eventFields = getEventFields(values.type_operation);
  const guides = (values as any).consolidate_guide ?? [];
  setupShipmentWatchers(form);

  useFormNotifications({
    errors: form.errors,
    prefix: "events.",
    title: "Error de Validacion en Evento",
  });

  const handeSubmit = (values: TShipmentResponse) => {
    if (!form.isDirty()) {
      notify.warning(
        "No has realizado ninguna modificación en los datos o fechas.",
        "Sin Cambios",
      );
      return;
    }
<<<<<<< HEAD
    if (!form.isDirty("events")) {
=======
    // Se guarda si cambió algún evento o el UUID de la Carta Porte.
    if (!form.isDirty("events") && !form.isDirty("cfdi_uuid")) {
>>>>>>> feature/migrate-types-to-fastapi
      notify.warning(
        "No has realizado ninguna modificación en los las fechas",
        "Sin Cambios",
      );
      return;
    }
    onSubmit(values);
  };

  return (
    <Box p="xs">
      <form onSubmit={form.onSubmit((values) => handeSubmit(values))}>
        <Stack>
          <SimpleGrid cols={{ base: 1, sm: 2, md: 2 }} spacing="xl">
            <EditableTextInput
              label={t("shipment.labels.trackingNumber")}
              {...form.getInputProps("tracking_number")}
            />
            <EditableTextInput
              label={t("shipment.labels.customer_tracking")}
              {...form.getInputProps("customer_tracking")}
            />
            <EditableTextInput
              label={t("shipment.labels.cliente")}
              {...form.getInputProps("cliente")}
            />
            <EditableTextInput
              label={t("shipment.labels.truck")}
              {...form.getInputProps("truck")}
            />
            <EditableTextInput
              label={t("shipment.labels.service_type")}
              {...form.getInputProps("service_type")}
            />
            <EditableTextInput
              label={t("shipment.labels.origen")}
              {...form.getInputProps("origen")}
            />
            <EditableTextInput
              label={t("shipment.labels.destination")}
              {...form.getInputProps("destination")}
            />

            {/*Selector de tipo de servicio */}

            {!isConsolidated ? (
              <TrailerFieldsSection form={form} disabled />
            ) : null}

<<<<<<< HEAD
=======
            <CartaPorteUuidField
              value={cfdiUuid}
              onChange={(value) => {
                setCfdiUuid(value);
                form.setFieldValue("cfdi_uuid", value);
              }}
              error={form.errors.cfdi_uuid}
              typeOperation={values.type_operation}
              serviceType={values.service_type}
              plates={(values as { plates?: string }).plates}
            />

>>>>>>> feature/migrate-types-to-fastapi
            {isConsolidated && guides.length > 0 && (
              <ConsolidatedGuidesSection form={form} disabled={false} />
            )}
          </SimpleGrid>

          <Divider my="sm" />

          <Text fw={700} size="lg">
            Eventos de Logística / Transfer
          </Text>

          <SimpleGrid cols={{ base: 2, sm: 2, md: 3 }} spacing="lg" maw={900}>
            {eventFields.map((field) => {
              const events = form.values.events ?? [];
              const eventIndex = events.findIndex(
                (e) => e.category === field.key,
              );
              if (eventIndex === -1) {
                return null;
              }
              const hasDateTime = Boolean(events[eventIndex]?.dateTime);

              return (
                <Stack key={field.key}>
                  <EditableDateTimePicker
                    label={t(`shipment.labels.${field.key}`)}
                    timePickerProps={{
                      withDropdown: true,
                      popoverProps: { withinPortal: false },
                      format: "24h",
                    }}
                    placeholder={t("shipment.labels.dateTime")}
                    clearable
                    lockWhenFilled={!hasDateTime}
                    {...form.getInputProps(`events.${eventIndex}.dateTime`)}
                  />
                  {field.showNotes && (
                    <EditableTextInput
                      placeholder={t("shipment.labels.inspectionNote")}
                      size="xs"
                      maxLength={field.maxNotesLength || 50}
                      lockWhenFilled={!hasDateTime}
                      {...form.getInputProps(`events.${eventIndex}.notes`)}
                    />
                  )}
                </Stack>
              );
            })}
          </SimpleGrid>
          <Group justify="flex-end" mt="xl">
            <AtomButton type="submit" color="dark">
              GUARDAR
            </AtomButton>
          </Group>
        </Stack>
      </form>
    </Box>
  );
}
