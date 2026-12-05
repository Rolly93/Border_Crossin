/** @format */

import { Group, SegmentedControl, Select, Stack, Text } from "@mantine/core";
import { DateInput } from "@mantine/dates";
import { IconCalendar } from "@tabler/icons-react";
import { AtomButton } from "@/components/atoms/AtomButton";
import { useClientOptions } from "@/features/clients/hooks/useClientOptions";
import { THistoryStatus, TShipmentHistoryFilters } from "../types/Shipment";
import { TTypeOperation } from "../hooks/useShipments";

const STATUS_OPTIONS = [
  { value: "delivered", label: "Entregados" },
  { value: "pending", label: "Pendientes" },
  { value: "canceled", label: "Cancelados" },
] satisfies { value: THistoryStatus; label: string }[];

// Mismas etiquetas que el formulario de asignación.
const OPERATION_OPTIONS = [
  { value: "northbound", label: "Exportación (northbound)" },
  { value: "southbound", label: "Importación (southbound)" },
] satisfies { value: TTypeOperation; label: string }[];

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

  return (
    <Stack gap="sm" mb="md">
      <Group align="flex-end" gap="sm" wrap="wrap">
        <DateInput
          label="Desde"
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
          label="Hasta (opcional)"
          placeholder={filters.dateFrom ? "Hoy" : DATE_FORMAT}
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
          Limpiar filtros
        </AtomButton>
      </Group>

      <Text size="xs" c="dimmed" fw={600} tt="uppercase">
        Afinar búsqueda
      </Text>
      <Group align="flex-end" gap="sm" wrap="wrap">
        <SegmentedControl
          aria-label="Estado del embarque"
          value={filters.status}
          data={STATUS_OPTIONS}
          onChange={(value) => onChange({ status: value as THistoryStatus })}
        />
        <Select
          aria-label="Cliente"
          placeholder={loadingClients ? "Cargando..." : "Todos los clientes"}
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
          aria-label="Tipo de operación"
          placeholder="Exportación e importación"
          data={OPERATION_OPTIONS}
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
