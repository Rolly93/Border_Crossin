/** @format */

import { Group, SegmentedControl, Select, Stack, Text } from "@mantine/core";
import { DateInput } from "@mantine/dates";
import { IconCalendar } from "@tabler/icons-react";
import { useTranslation } from "react-i18next";
import { AtomButton } from "@/components/atoms/AtomButton";
import { useClientOptions } from "@/features/clients/hooks/useClientOptions";
import { THistoryStatus, TShipmentHistoryFilters } from "../types/Shipment";
import { TTypeOperation } from "../hooks/useShipments";

const STATUS_OPTIONS = [
  { value: "delivered", label: "history.filters.delivered" },
  { value: "pending", label: "history.filters.pending" },
  { value: "canceled", label: "history.filters.canceled" },
] as const satisfies readonly { value: THistoryStatus; label: string }[];

// Mismas etiquetas que el formulario de asignación.
const OPERATION_OPTIONS = [
  { value: "northbound", label: "shipments.operations.northbound" },
  { value: "southbound", label: "shipments.operations.southbound" },
] as const satisfies readonly { value: TTypeOperation; label: string }[];

const DATE_FORMAT = "DD/MM/YYYY";

// Hoy en "YYYY-MM-DD" (hora local), el formato de fechas de @mantine/dates.
const todayIso = () => {
  const now = new Date();
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
};

interface ShipmentHistoryFiltersProps {
  filters: TShipmentHistoryFilters;
  onChange: (changes: Partial<TShipmentHistoryFilters>) => void;
  onReset: () => void;
}

/**
 * Periodo por fecha de asignación: "Desde" y, opcional, "Hasta" (sin "Hasta"
 * = hasta hoy). Los demás filtros afinan la búsqueda.
 */
export function ShipmentHistoryFilters({
  filters,
  onChange,
  onReset,
}: ShipmentHistoryFiltersProps) {
  const { options: clients, loading: loadingClients } = useClientOptions();
  const today = todayIso();
  const { t } = useTranslation();

  return (
    <Stack gap="sm" mb="md">
      <Group align="flex-end" gap="sm" wrap="wrap">
        <DateInput
          label={t("units.history.from")}
          placeholder={DATE_FORMAT}
          valueFormat={DATE_FORMAT}
          leftSection={<IconCalendar size={16} />}
          clearable
          maxDate={today}
          w={190}
          value={filters.dateFrom}
          onChange={(value) =>
            onChange({
              dateFrom: value,
              // Un "Hasta" anterior al nuevo "Desde" ya no tiene sentido.
              dateTo:
                value && filters.dateTo && filters.dateTo < value
                  ? null
                  : filters.dateTo,
            })
          }
        />
        <DateInput
          label={t("history.filters.toOptional")}
          placeholder={filters.dateFrom ? t("history.filters.today") : DATE_FORMAT}
          valueFormat={DATE_FORMAT}
          leftSection={<IconCalendar size={16} />}
          clearable
          minDate={filters.dateFrom ?? undefined}
          maxDate={today}
          w={190}
          value={filters.dateTo}
          onChange={(value) => onChange({ dateTo: value })}
        />
        <AtomButton variant="subtle" onClick={onReset}>
          {t("history.filters.clear")}
        </AtomButton>
      </Group>

      <Text size="xs" c="dimmed" fw={600} tt="uppercase">
        {t("history.filters.refine")}
      </Text>
      <Group align="flex-end" gap="sm" wrap="wrap">
        <SegmentedControl
          aria-label={t("history.filters.status")}
          value={filters.status}
          data={STATUS_OPTIONS.map((o) => ({ value: o.value, label: t(o.label) }))}
          onChange={(value) => onChange({ status: value as THistoryStatus })}
        />
        <Select
          aria-label={t("shipment.labels.cliente")}
          placeholder={loadingClients ? t("common.loading") : t("history.filters.allClients")}
          data={clients.map((c) => ({ value: String(c.id), label: c.name }))}
          value={filters.clientId !== null ? String(filters.clientId) : null}
          onChange={(value) =>
            onChange({ clientId: value ? Number(value) : null })
          }
          searchable
          clearable
          w={240}
        />
        <Select
          aria-label={t("shipment.labels.operation_type")}
          placeholder={t("history.filters.allOperations")}
          data={OPERATION_OPTIONS.map((o) => ({ value: o.value, label: t(o.label) }))}
          value={filters.typeOperation}
          onChange={(value) =>
            onChange({ typeOperation: (value as TTypeOperation | null) ?? null })
          }
          clearable
          w={240}
        />
      </Group>
    </Stack>
  );
}
