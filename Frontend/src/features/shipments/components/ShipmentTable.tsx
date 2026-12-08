/** @format */

import { useState } from "react";
import { Alert, Table, Text } from "@mantine/core";
import { notifications } from "@mantine/notifications";
import { useDisclosure } from "@mantine/hooks";
import { ShipmentRow } from "./ShipmentRow";
<<<<<<< HEAD
import { useTranslation } from "react-i18next";
import { EmbarqueModal } from "./EmbarqueModalProps";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { TShipmentResponse, TShipmentUpdate } from "../hooks/useShipments";
=======
import { SHIPMENT_COLUMN_COUNT, ShipmentTableHead } from "./ShipmentTableHead";
import { EmbarqueModal } from "./EmbarqueModalProps";
import { CancelShipmentModal } from "./CancelShipmentModal";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { TShipmentResponse, TShipmentUpdate } from "../hooks/useShipments";
import { ShipmentColumnKey, ShipmentSort } from "../domain/shipmentColumns";
>>>>>>> feature/migrate-types-to-fastapi

interface ShipmentTableProps {
  shipments: TShipmentResponse[];
  loading: boolean;
  error: string | null;
  onUpdateShipment: (id: number, data: TShipmentUpdate) => Promise<unknown>;
<<<<<<< HEAD
  onLastElement?: (node: HTMLTableRowElement | null) => void;
=======
  onCancelShipment: (id: number, reason: string) => Promise<void>;
  onLastElement?: (node: HTMLTableRowElement | null) => void;
  sort?: ShipmentSort | null;
  onSort?: (key: ShipmentColumnKey) => void;
  /** Hay texto en el buscador: cambia el mensaje cuando no hay coincidencias. */
  searching?: boolean;
  /** Se están trayendo las páginas que faltan para ordenar/buscar: solo skeleton. */
  completing?: boolean;
>>>>>>> feature/migrate-types-to-fastapi
}

export default function ShipmentTable({
  shipments,
  loading,
  error,
  onUpdateShipment,
<<<<<<< HEAD
  onLastElement,
}: ShipmentTableProps) {
  const { t } = useTranslation();
  const [opened, { open, close }] = useDisclosure(false);
=======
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
>>>>>>> feature/migrate-types-to-fastapi
  const [selectedElement, setSelectedElement] =
    useState<TShipmentResponse | null>(null);
  const [isSaving, setIsSaving] = useState(false);

<<<<<<< HEAD
  const handleRowDoubleClick = (element: TShipmentResponse): void => {
=======
  const handleRowClick = (element: TShipmentResponse): void => {
>>>>>>> feature/migrate-types-to-fastapi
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

<<<<<<< HEAD
  const COLUMN_COUNT = 19;
  const isEmpty = !loading && !error && shipments.length === 0;
=======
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
>>>>>>> feature/migrate-types-to-fastapi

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
<<<<<<< HEAD
          <Table.Thead>
            <Table.Tr>
              <Table.Th w={100}>{t("shipment.table.trackingNumber")}</Table.Th>
              <Table.Th w={130}>
                {t("shipment.table.customer_tracking")}
              </Table.Th>
              <Table.Th w={120}>{t("shipment.table.trailer")}</Table.Th>
              <Table.Th w={120}>Cliente</Table.Th>
              <Table.Th w={100}>Tractor</Table.Th>
              <Table.Th w={180}>asignacion</Table.Th>

              <Table.Th w={140}>Tipo Operacion</Table.Th>
              <Table.Th w={160}>Origen</Table.Th>
              <Table.Th w={160}>Destino</Table.Th>

              <Table.Th w={140}>Recoleccion</Table.Th>
              <Table.Th w={140}>Salida de Patio</Table.Th>
              <Table.Th w={140}>Verde Mexicano</Table.Th>

              <Table.Th w={140}>Rojo Mexicano</Table.Th>
              <Table.Th w={140}>Notas</Table.Th>

              <Table.Th w={140}>Verde Americano</Table.Th>

              <Table.Th w={140}>Rojo Americano</Table.Th>
              <Table.Th w={140}>Notas Americano</Table.Th>
              <Table.Th w={140}>Entrega</Table.Th>
              <Table.Th w={140}>Recibe</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {loading && shipments.length === 0 ? (
=======
          <ShipmentTableHead sort={sort} onSort={onSort} />
          <Table.Tbody>
            {completing || (loading && shipments.length === 0) ? (
>>>>>>> feature/migrate-types-to-fastapi
              <TableSkeletonRows rows={5} columns={15} />
            ) : (
              shipments.map((shipment, index) => {
                const isLastElement = shipments.length === index + 1;
                return (
                  <ShipmentRow
                    ref={isLastElement ? onLastElement : null}
                    key={shipment.id}
                    shipment={shipment}
<<<<<<< HEAD
                    onRowDoubleClick={handleRowDoubleClick}
=======
                    onRowClick={handleRowClick}
>>>>>>> feature/migrate-types-to-fastapi
                  />
                );
              })
            )}
<<<<<<< HEAD
            {loading && shipments.length > 0 && (
=======
            {loading && !completing && shipments.length > 0 && (
>>>>>>> feature/migrate-types-to-fastapi
              <TableSkeletonRows rows={3} columns={15} />
            )}
            {isEmpty && (
              <Table.Tr>
<<<<<<< HEAD
                <Table.Td colSpan={COLUMN_COUNT}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    No hay embarques activos.
=======
                <Table.Td colSpan={SHIPMENT_COLUMN_COUNT}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {searching
                      ? "Ningún embarque coincide con la búsqueda."
                      : "No hay embarques activos."}
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
        loading={isSaving}
      />
=======
        onRequestCancel={openCancel}
        loading={isSaving}
      />

      <CancelShipmentModal
        opened={cancelOpened}
        onClose={closeCancel}
        trackingNumber={selectedElement?.tracking_number}
        onConfirm={handleCancelConfirm}
      />
>>>>>>> feature/migrate-types-to-fastapi
    </>
  );
}
