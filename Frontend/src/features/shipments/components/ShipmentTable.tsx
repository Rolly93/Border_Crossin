/** @format */

import { useState } from "react";
import { Alert, Table, Text } from "@mantine/core";
import { notifications } from "@mantine/notifications";
import { useDisclosure } from "@mantine/hooks";
import { ShipmentRow } from "./ShipmentRow";
import { SHIPMENT_COLUMN_COUNT, ShipmentTableHead } from "./ShipmentTableHead";
import { EmbarqueModal } from "./EmbarqueModalProps";
import { CancelShipmentModal } from "./CancelShipmentModal";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { TShipmentResponse, TShipmentUpdate } from "../hooks/useShipments";
import { ShipmentColumnKey, ShipmentSort } from "../domain/shipmentColumns";

interface ShipmentTableProps {
  shipments: TShipmentResponse[];
  loading: boolean;
  error: string | null;
  onUpdateShipment: (id: number, data: TShipmentUpdate) => Promise<unknown>;
  onCancelShipment: (id: number, reason: string) => Promise<void>;
  onLastElement?: (node: HTMLTableRowElement | null) => void;
  sort?: ShipmentSort | null;
  onSort?: (key: ShipmentColumnKey) => void;
  /** Hay texto en el buscador: cambia el mensaje cuando no hay coincidencias. */
  searching?: boolean;
  /** Se están trayendo las páginas que faltan para ordenar/buscar: solo skeleton. */
  completing?: boolean;
}

export default function ShipmentTable({
  shipments,
  loading,
  error,
  onUpdateShipment,
  onCancelShipment,
  onLastElement,
  sort = null,
  onSort,
  searching = false,
  completing = false,
}: ShipmentTableProps) {
  const [opened, { open, close }] = useDisclosure(false);
  const [cancelOpened, { open: openCancel, close: closeCancel }] =
    useDisclosure(false);
  const [selectedElement, setSelectedElement] =
    useState<TShipmentResponse | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  const handleRowDoubleClick = (element: TShipmentResponse): void => {
    setSelectedElement(element);

    open();
  };

  const handleUpdateSubmit = async (updatedValues: TShipmentUpdate) => {
    try {
      setIsSaving(true);

      await onUpdateShipment(updatedValues.id, updatedValues);
      close();
    } catch (err) {
      notifications.show({
        title: "No se pudo actualizar el embarque",
        message: err instanceof Error ? err.message : "Ocurrió un error",
        color: "red",
      });
    } finally {
      setIsSaving(false);
    }
  };

  // Si el backend rechaza, el error sube al modal del motivo (no se cierra).
  const handleCancelConfirm = async (reason: string) => {
    if (!selectedElement) {
      return;
    }
    await onCancelShipment(selectedElement.id, reason);
    closeCancel();
    close();
    notifications.show({
      title: "Embarque cancelado",
      message: `${selectedElement.tracking_number} quedó en Historial › Cancelados.`,
      color: "green",
    });
  };

  const isEmpty = !loading && !completing && !error && shipments.length === 0;

  return (
    <>
      {error && (
        <Alert color="red" title="No se pudieron cargar los embarques" mb="sm">
          {error}
        </Alert>
      )}
      <Table.ScrollContainer minWidth={1400} maxHeight={500} h={500}>
        <Table
          highlightOnHover
          horizontalSpacing="md"
          verticalSpacing="sm"
          layout="fixed">
          <ShipmentTableHead sort={sort} onSort={onSort} />
          <Table.Tbody>
            {completing || (loading && shipments.length === 0) ? (
              <TableSkeletonRows rows={5} columns={15} />
            ) : (
              shipments.map((shipment, index) => {
                const isLastElement = shipments.length === index + 1;
                return (
                  <ShipmentRow
                    ref={isLastElement ? onLastElement : null}
                    key={shipment.id}
                    shipment={shipment}
                    onRowDoubleClick={handleRowDoubleClick}
                  />
                );
              })
            )}
            {loading && !completing && shipments.length > 0 && (
              <TableSkeletonRows rows={3} columns={15} />
            )}
            {isEmpty && (
              <Table.Tr>
                <Table.Td colSpan={SHIPMENT_COLUMN_COUNT}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {searching
                      ? "Ningún embarque coincide con la búsqueda."
                      : "No hay embarques activos."}
                  </Text>
                </Table.Td>
              </Table.Tr>
            )}
          </Table.Tbody>
        </Table>
      </Table.ScrollContainer>

      <EmbarqueModal
        opened={opened}
        onClose={close}
        selectedElement={selectedElement}
        onSubmit={handleUpdateSubmit}
        onRequestCancel={openCancel}
        loading={isSaving}
      />

      <CancelShipmentModal
        opened={cancelOpened}
        onClose={closeCancel}
        trackingNumber={selectedElement?.tracking_number}
        onConfirm={handleCancelConfirm}
      />
    </>
  );
}
