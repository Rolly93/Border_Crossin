/** @format */

import { useEffect, useState } from "react";
import { Group, SegmentedControl, Select } from "@mantine/core";
import { DatePickerInput } from "@mantine/dates";
import { AtomButton } from "@/components/atoms/AtomButton";
import { useClientOptions } from "@/features/clients/hooks/useClientOptions";
import { THistoryStatus, TShipmentHistoryFilters } from "../types/Shipment";
import { TTypeOperation } from "../hooks/useShipments";

const STATUS_OPTIONS = [
  { value: "delivered", label: "Entregados" },
  { value: "pending", label: "Pendientes" },
  { value: "canceled", label: "Cancelados" },
] satisfies { value: THistoryStatus; label: string }[];

const OPERATION_OPTIONS = [
  { value: "northbound", label: "Northbound" },
  { value: "southbound", label: "Southbound" },
] satisfies { value: TTypeOperation; label: string }[];

interface ShipmentHistoryFiltersProps {
  filters: TShipmentHistoryFilters;
  onChange: (changes: Partial<TShipmentHistoryFilters>) => void;
  onReset: () => void;
}

export function ShipmentHistoryFilters({
  filters,
  onChange,
  onReset,
}: ShipmentHistoryFiltersProps) {
  const { options: clients, loading: loadingClients } = useClientOptions();
  // El rango a medio elegir (solo "desde") vive aquí; se filtra al completarlo.
  const [range, setRange] = useState<[string | null, string | null]>([
    filters.dateFrom,
    filters.dateTo,
  ]);
  useEffect(() => {
    setRange([filters.dateFrom, filters.dateTo]);
  }, [filters.dateFrom, filters.dateTo]);

  return (
    <Group align="flex-end" gap="sm" wrap="wrap" mb="md">
      <SegmentedControl
        aria-label="Estado del embarque"
        value={filters.status}
        data={STATUS_OPTIONS}
        onChange={(value) => onChange({ status: value as THistoryStatus })}
      />
      <DatePickerInput
        type="range"
        label="Fecha de asignación"
        placeholder="Desde – hasta"
        valueFormat="DD/MM/YYYY"
        clearable
        allowSingleDateInRange
        w={240}
        value={range}
        onChange={([from, to]) => {
          setRange([from, to]);
          if ((from && to) || (!from && !to)) {
            onChange({ dateFrom: from, dateTo: to });
          }
        }}
      />
      <Select
        label="Cliente"
        placeholder={loadingClients ? "Cargando..." : "Todos"}
        data={clients.map((c) => ({ value: String(c.id), label: c.name }))}
        value={filters.clientId !== null ? String(filters.clientId) : null}
        onChange={(value) => onChange({ clientId: value ? Number(value) : null })}
        searchable
        clearable
        w={220}
      />
      <Select
        label="Tipo de operación"
        placeholder="Todos"
        data={OPERATION_OPTIONS}
        value={filters.typeOperation}
        onChange={(value) =>
          onChange({ typeOperation: (value as TTypeOperation | null) ?? null })
        }
        clearable
        w={180}
      />
      <AtomButton variant="subtle" onClick={onReset}>
        Limpiar filtros
      </AtomButton>
    </Group>
  );
}
