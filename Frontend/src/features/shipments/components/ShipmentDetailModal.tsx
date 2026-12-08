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

export const HISTORY_STATUS_LABELS: Record<THistoryStatus, string> = {
  delivered: "Entregado",
  pending: "Pendiente de entrega",
  canceled: "Cancelado",
};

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
            <Text fw={700}>Embarque {shipment.tracking_number}</Text>
            <Badge color={STATUS_COLORS[status]} variant="light">
              {HISTORY_STATUS_LABELS[status]}
            </Badge>
          </Group>
        )
      }>
      {shipment && (
        <Stack gap="md">
          <SimpleGrid cols={{ base: 1, sm: 3 }} spacing="sm">
            <Field label="Referencia cliente" value={shipment.customer_tracking} />
            <Field label="Cliente" value={shipment.cliente} />
            <Field label="Tipo de operación" value={shipment.type_operation} />
            <Field label="Origen" value={shipment.origen} />
            <Field label="Destino" value={shipment.destination} />
            <Field label="Tractor" value={shipment.truck} />
            <Field label="Asignación" value={formatDateTime(shipment.assignation)} />
            <Field label="UUID Carta Porte" value={shipment.cfdi_uuid} />
            {shipment.service_type === "consolidated" ? (
              <Field
                label="Guías"
                value={(shipment.consolidate_guide ?? [])
                  .map((g) => g.guide_number)
                  .join(", ")}
              />
            ) : (
              <>
                <Field label="Trailer" value={shipment.trailer_number} />
                <Field label="Placas" value={shipment.plates} />
                <Field label="Sello" value={shipment.seal} />
              </>
            )}
          </SimpleGrid>

          <Divider label="Eventos" labelPosition="left" />

          {events.length === 0 ? (
            <Text size="sm" c="dimmed">
              Sin eventos capturados.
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
            <Alert color="red" variant="light" title="Motivo de la cancelación">
              <Text size="sm">
                {shipment.cancel_reason || "No se registró motivo (cancelado antes de pedirlo)."}
              </Text>
              {shipment.canceled_at && (
                <Text size="xs" c="dimmed" mt={4}>
                  Cancelado el {formatDateTime(shipment.canceled_at)}
                </Text>
              )}
            </Alert>
          )}
        </Stack>
      )}
    </Modal>
  );
}
