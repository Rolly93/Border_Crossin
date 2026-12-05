/** @format */

import { Table } from "@mantine/core";
import { useTranslation } from "react-i18next";

/** Columnas de ShipmentRow; compartido por el dashboard y el historial. */
export const SHIPMENT_COLUMN_COUNT = 19;

export function ShipmentTableHead() {
  const { t } = useTranslation();
  return (
    <Table.Thead>
      <Table.Tr>
        <Table.Th w={100}>{t("shipment.table.trackingNumber")}</Table.Th>
        <Table.Th w={130}>{t("shipment.table.customer_tracking")}</Table.Th>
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
  );
}
