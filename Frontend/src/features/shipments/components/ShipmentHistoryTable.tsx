/** @format */

import { useState } from "react";
import { Table, Text } from "@mantine/core";
import { useDisclosure } from "@mantine/hooks";
import { useTranslation } from "react-i18next";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { ShipmentRow } from "./ShipmentRow";
import { SHIPMENT_COLUMN_COUNT, ShipmentTableHead } from "./ShipmentTableHead";
import { ShipmentDetailModal } from "./ShipmentDetailModal";
import { THistoryStatus } from "../types/Shipment";
import { TShipmentResponse } from "../hooks/useShipments";
import { ShipmentColumnKey, ShipmentSort } from "../domain/shipmentColumns";

const EMPTY_MESSAGES = {
  delivered: "history.empty.delivered",
  pending: "history.empty.pending",
  canceled: "history.empty.canceled",
} as const satisfies Record<THistoryStatus, string>;

interface ShipmentHistoryTableProps {
  shipments: TShipmentResponse[];
  loading: boolean;
  status: THistoryStatus;
  sort: ShipmentSort | null;
  onSort: (key: ShipmentColumnKey) => void;
  /** Hay texto en el buscador: cambia el mensaje cuando no hay coincidencias. */
  searching?: boolean;
}

/** Tabla de solo lectura: un clic (o Enter) abre el detalle con la línea de tiempo. */
export function ShipmentHistoryTable({
  shipments,
  loading,
  status,
  sort,
  onSort,
  searching = false,
}: ShipmentHistoryTableProps) {
  const { t } = useTranslation();
  const [opened, { open, close }] = useDisclosure(false);
  const [selected, setSelected] = useState<TShipmentResponse | null>(null);

  const handleOpen = (shipment: TShipmentResponse) => {
    setSelected(shipment);
    open();
  };

  return (
    <>
      <Table.ScrollContainer minWidth={1400} maxHeight={560}>
        <Table
          highlightOnHover
          horizontalSpacing="md"
          verticalSpacing="sm"
          layout="fixed">
          <ShipmentTableHead sort={sort} onSort={onSort} />
          <Table.Tbody>
            {loading ? (
              <TableSkeletonRows rows={5} columns={SHIPMENT_COLUMN_COUNT} />
            ) : shipments.length === 0 ? (
              <Table.Tr>
                <Table.Td colSpan={SHIPMENT_COLUMN_COUNT}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {searching
                      ? t("history.empty.search")
                      : t(EMPTY_MESSAGES[status])}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              shipments.map((shipment) => (
                <ShipmentRow
                  key={shipment.id}
                  shipment={shipment}
                  onRowClick={handleOpen}
                />
              ))
            )}
          </Table.Tbody>
        </Table>
      </Table.ScrollContainer>

      <ShipmentDetailModal
        opened={opened}
        onClose={close}
        shipment={selected}
        status={status}
      />
    </>
  );
}
