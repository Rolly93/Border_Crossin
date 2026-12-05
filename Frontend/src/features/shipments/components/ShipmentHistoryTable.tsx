/** @format */

import { useState } from "react";
import { Table, Text } from "@mantine/core";
import { useDisclosure } from "@mantine/hooks";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { ShipmentRow } from "./ShipmentRow";
import { SHIPMENT_COLUMN_COUNT, ShipmentTableHead } from "./ShipmentTableHead";
import { ShipmentDetailModal } from "./ShipmentDetailModal";
import { THistoryStatus } from "../types/Shipment";
import { TShipmentResponse } from "../hooks/useShipments";

const EMPTY_MESSAGES: Record<THistoryStatus, string> = {
  delivered: "No hay embarques entregados con estos filtros.",
  pending: "No hay embarques pendientes de entrega con estos filtros.",
  canceled: "No hay embarques cancelados con estos filtros.",
};

interface ShipmentHistoryTableProps {
  shipments: TShipmentResponse[];
  loading: boolean;
  status: THistoryStatus;
}

/** Tabla de solo lectura: doble clic abre el detalle con la línea de tiempo. */
export function ShipmentHistoryTable({
  shipments,
  loading,
  status,
}: ShipmentHistoryTableProps) {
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
          <ShipmentTableHead />
          <Table.Tbody>
            {loading ? (
              <TableSkeletonRows rows={5} columns={SHIPMENT_COLUMN_COUNT} />
            ) : shipments.length === 0 ? (
              <Table.Tr>
                <Table.Td colSpan={SHIPMENT_COLUMN_COUNT}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {EMPTY_MESSAGES[status]}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              shipments.map((shipment) => (
                <ShipmentRow
                  key={shipment.id}
                  shipment={shipment}
                  onRowDoubleClick={handleOpen}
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
