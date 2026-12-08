/** @format */

import { Table } from "@mantine/core";
import { useTranslation } from "react-i18next";
import { SortableTh } from "@/components/table/SortableTh";
import {
  SHIPMENT_COLUMNS,
  ShipmentColumnKey,
  ShipmentSort,
} from "../domain/shipmentColumns";

/** Columnas de ShipmentRow; compartido por el dashboard y el historial. */
export const SHIPMENT_COLUMN_COUNT = SHIPMENT_COLUMNS.length;

interface ShipmentTableHeadProps {
  /** Sin onSort los encabezados son solo texto. */
  sort?: ShipmentSort | null;
  onSort?: (key: ShipmentColumnKey) => void;
}

export function ShipmentTableHead({ sort = null, onSort }: ShipmentTableHeadProps) {
  const { t } = useTranslation();
  return (
    <Table.Thead>
      <Table.Tr>
        {SHIPMENT_COLUMNS.map((column) => {
          const label = column.i18n ? t(column.label) : column.label;
          return onSort ? (
            <SortableTh
              key={column.key}
              sortKey={column.key}
              sort={sort}
              onSort={onSort}
              w={column.width}>
              {label}
            </SortableTh>
          ) : (
            <Table.Th key={column.key} w={column.width}>
              {label}
            </Table.Th>
          );
        })}
      </Table.Tr>
    </Table.Thead>
  );
}
