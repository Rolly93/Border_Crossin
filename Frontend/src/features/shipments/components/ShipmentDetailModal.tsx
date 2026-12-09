/** @format */

import {
  Alert,
  Badge,
  Divider,
  Group,
  Modal,
  SimpleGrid,
  Stack,
  Text,
  Timeline,
} from "@mantine/core";
import { useTranslation } from "react-i18next";
import { THistoryStatus } from "../types/Shipment";
import { TShipmentResponse } from "../hooks/useShipments";

export const HISTORY_STATUS_LABELS = {
  delivered: "history.status.delivered",
  pending: "history.status.pending",
  canceled: "history.status.canceled",
} as const satisfies Record<THistoryStatus, string>;

const STATUS_COLORS: Record<THistoryStatus, string> = {
  delivered: "green",
  pending: "yellow",
  canceled: "red",
};

const formatDateTime = (value: string | null | undefined): string => {
  if (!value) {
    return "--";
  }
  return new Date(value)
    .toLocaleString("en-GB", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    })
    .replace(",", "");
};

interface ShipmentDetailModalProps {
  opened: boolean;
  onClose: () => void;
  shipment: TShipmentResponse | null;
  status: THistoryStatus;
}

function Field({ label, value }: { label: string; value: string | null | undefined }) {
  return (
    <div>
      <Text size="xs" c="dimmed">
        {label}
      </Text>
      <Text size="sm" fw={500}>
        {value || "--"}
      </Text>
    </div>
  );
}

/** Detalle de solo lectura: datos del embarque y su línea de tiempo de eventos. */
export function ShipmentDetailModal({
  opened,
  onClose,
  shipment,
  status,
}: ShipmentDetailModalProps) {
  const { t } = useTranslation();

  const events = [...(shipment?.events ?? [])].sort(
    (a, b) => new Date(a.dateTime).getTime() - new Date(b.dateTime).getTime(),
  );

  return (
    <Modal
      opened={opened}
      onClose={onClose}
      size="lg"
      title={
        shipment && (
          <Group gap="sm">
            <Text fw={700}>{t("history.detailTitle", { tracking: shipment.tracking_number })}</Text>
            <Badge color={STATUS_COLORS[status]} variant="light">
              {t(HISTORY_STATUS_LABELS[status])}
            </Badge>
          </Group>
        )
      }>
      {shipment && (
        <Stack gap="md">
          <SimpleGrid cols={{ base: 1, sm: 3 }} spacing="sm">
            <Field label={t("shipment.table.customer_tracking")} value={shipment.customer_tracking} />
            <Field label={t("shipment.labels.cliente")} value={shipment.cliente} />
            <Field
              label={t("shipment.labels.operation_type")}
              value={t(`shipments.operations.${shipment.type_operation}`)}
            />
            <Field label={t("shipment.labels.origen")} value={shipment.origen} />
            <Field label={t("shipment.labels.destination")} value={shipment.destination} />
            <Field label={t("shipment.labels.truck")} value={shipment.truck} />
            <Field label={t("shipments.columns.assignation")} value={formatDateTime(shipment.assignation)} />
            <Field label={t("shipments.cartaPorte.uuid")} value={shipment.cfdi_uuid} />
            {shipment.service_type === "consolidated" ? (
              <Field
                label={t("shipments.guides.title")}
                value={(shipment.consolidate_guide ?? [])
                  .map((g) => g.guide_number)
                  .join(", ")}
              />
            ) : (
              <>
                <Field label={t("shipment.labels.trailer")} value={shipment.trailer_number} />
                <Field label={t("units.fields.plates")} value={shipment.plates} />
                <Field label={t("shipments.trailer.seal")} value={shipment.seal} />
              </>
            )}
          </SimpleGrid>

          <Divider label={t("history.events")} labelPosition="left" />

          {events.length === 0 ? (
            <Text size="sm" c="dimmed">
              {t("history.noEvents")}
            </Text>
          ) : (
            <Timeline active={events.length - 1} bulletSize={14} lineWidth={2}>
              {events.map((event) => (
                <Timeline.Item
                  key={`${event.category}-${event.dateTime}`}
                  title={t(`shipment.labels.${event.category}`)}>
                  <Text size="xs" c="dimmed">
                    {formatDateTime(event.dateTime)}
                  </Text>
                  {event.notes && <Text size="sm">{event.notes}</Text>}
                </Timeline.Item>
              ))}
            </Timeline>
          )}

          {status === "canceled" && (
            <Alert color="red" variant="light" title={t("shipments.cancelReason")}>
              <Text size="sm">
                {shipment.cancel_reason || t("history.noReason")}
              </Text>
              {shipment.canceled_at && (
                <Text size="xs" c="dimmed" mt={4}>
                  {t("history.canceledAt", { when: formatDateTime(shipment.canceled_at) })}
                </Text>
              )}
            </Alert>
          )}
        </Stack>
      )}
    </Modal>
  );
}
