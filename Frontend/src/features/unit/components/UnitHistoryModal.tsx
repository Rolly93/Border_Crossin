/** @format */

import { Modal, Table, Text, Badge } from "@mantine/core";
import { useTranslation } from "react-i18next";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { useUnitHistory } from "../hook/useUnitHistory";

interface UnitHistoryModalProps {
  unitId: number | null;
  unitLabel: string;
  onClose: () => void;
}

const formatDate = (value: string | null) =>
  value ? new Date(value).toLocaleString() : "—";

export function UnitHistoryModal({
  unitId,
  unitLabel,
  onClose,
}: UnitHistoryModalProps) {
  const { history, loading, error } = useUnitHistory(unitId);
  const { t } = useTranslation();

  return (
    <Modal
      opened={unitId !== null}
      onClose={onClose}
      title={t("units.historyTitle", { unit: unitLabel })}
      centered
      size="lg">
      {error && (
        <Text c="red" size="sm">
          {error}
        </Text>
      )}
      <Table.ScrollContainer minWidth={500}>
        <Table verticalSpacing="xs" horizontalSpacing="sm">
          <Table.Thead>
            <Table.Tr>
              <Table.Th>{t("units.fields.driver")}</Table.Th>
              <Table.Th>{t("units.history.from")}</Table.Th>
              <Table.Th>{t("units.history.to")}</Table.Th>
              <Table.Th>{t("units.fields.status")}</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {loading ? (
              <TableSkeletonRows rows={3} columns={4} />
            ) : history.length === 0 ? (
              <Table.Tr>
                <Table.Td colSpan={4}>
                  <Text c="dimmed" size="sm">
                    {t("units.history.empty")}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              history.map((h) => (
                <Table.Tr key={h.id}>
                  <Table.Td>{h.driverName}</Table.Td>
                  <Table.Td>{formatDate(h.assignedAt)}</Table.Td>
                  <Table.Td>{formatDate(h.releasedAt)}</Table.Td>
                  <Table.Td>
                    <Badge
                      color={h.releasedAt ? "gray" : "green"}
                      variant="light">
                      {h.releasedAt ? t("units.history.closed") : t("units.history.current")}
                    </Badge>
                  </Table.Td>
                </Table.Tr>
              ))
            )}
          </Table.Tbody>
        </Table>
      </Table.ScrollContainer>
    </Modal>
  );
}
