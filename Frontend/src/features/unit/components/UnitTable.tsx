/** @format */

import { Badge, Table, Text } from "@mantine/core";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { AtomButton } from "@/components/atoms/AtomButton";
import { SortableTh } from "@/components/table/SortableTh";
import { TableSearch } from "@/components/table/TableSearch";
import { CellValue } from "@/components/table/tableView";
import { useTableView } from "@/components/table/useTableView";
import { useTranslation } from "react-i18next";
import i18n from "@/i18n";
import { UNIT_STATE_COLOR, UNIT_STATE_LABEL } from "../type/unit.interface";
import { TUnitRespose, TUnitStateOptions } from "../hook/useUnits";

interface UnitTableProps {
  units: TUnitRespose[];
  loading: boolean;
  isAdmin: boolean;
  onEdit: (unit: TUnitRespose) => void;
  onAssign: (unit: TUnitRespose) => void;
  onHistory: (unit: TUnitRespose) => void;
}

type UnitColumnKey = "unitNumber" | "plates" | "status" | "tag" | "driverName";

const UNIT_SORT_VALUES: Record<UnitColumnKey, (u: TUnitRespose) => CellValue> = {
  unitNumber: (u) => u.unitNumber,
  plates: (u) => u.plates,
  status: (u) => u.status,
  tag: (u) => u.tag,
  driverName: (u) => u.driverName,
};

const UNIT_COLUMNS = [
  { key: "unitNumber", label: "units.fields.number" },
  { key: "plates", label: "units.fields.plates" },
  { key: "status", label: "units.fields.status" },
  { key: "tag", label: "units.fields.tag" },
  { key: "driverName", label: "units.fields.driver" },
] as const satisfies readonly { key: UnitColumnKey; label: string }[];

const unitSearchFields = (u: TUnitRespose): CellValue[] => [
  u.unitNumber,
  u.plates,
  u.status,
  u.typeUnit,
  u.tag,
  u.driverName ?? i18n.t("units.unassigned"),
  i18n.t(UNIT_STATE_LABEL[u.status as TUnitStateOptions] ?? "units.states.ACTIVA"),
];

export function UnitTable({
  units,
  loading,
  isAdmin,
  onEdit,
  onAssign,
  onHistory,
}: UnitTableProps) {
  const { t } = useTranslation();
  const view = useTableView(units, {
    sortValues: UNIT_SORT_VALUES,
    searchFields: unitSearchFields,
  });
  return (
    <>
      <TableSearch
        placeholder={t("units.searchPlaceholder")}
        value={view.search}
        onChange={view.setSearch}
        mb="sm"
      />
      <Table.ScrollContainer minWidth={800}>
        <Table
          highlightOnHover
          verticalSpacing="xs"
          horizontalSpacing="md"
          miw={760}>
          <Table.Thead>
            <Table.Tr>
              {UNIT_COLUMNS.map((column) => (
                <SortableTh
                  key={column.key}
                  sortKey={column.key}
                  sort={view.sort}
                  onSort={view.toggleSort}>
                  {t(column.label)}
                </SortableTh>
              ))}
              <Table.Th>{t("common.actions")}</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {loading && units.length === 0 ? (
              <TableSkeletonRows rows={4} columns={6} />
            ) : view.rows.length === 0 ? (
              <Table.Tr>
                <Table.Td colSpan={6}>
                  <Text c="dimmed" size="sm">
                    {view.searching
                      ? t("units.noMatches")
                      : t("units.empty")}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              view.rows.map((unit) => (
                <Table.Tr key={unit.id}>
                  <Table.Td>{unit.unitNumber ?? "—"}</Table.Td>
                  <Table.Td>{unit.plates}</Table.Td>
                  <Table.Td>
                    <Badge
                      color={UNIT_STATE_COLOR[unit.status as TUnitStateOptions] ?? "gray"}
                      variant="light">
                      {UNIT_STATE_LABEL[unit.status as TUnitStateOptions]
                        ? t(UNIT_STATE_LABEL[unit.status as TUnitStateOptions])
                        : unit.status}
                    </Badge>
                  </Table.Td>
                  <Table.Td>{unit.tag ?? "—"}</Table.Td>
                  <Table.Td>
                    {unit.driverName ?? (
                      <Text c="dimmed" span size="sm">
                        {t("units.unassigned")}
                      </Text>
                    )}
                  </Table.Td>
                  <Table.Td>
                    <AtomButton
                      size="xs"
                      variant="light"
                      onClick={() => onHistory(unit)}>
                      {t("units.historyButton")}
                    </AtomButton>
                    {isAdmin && (
                      <>
                        {" "}
                        <AtomButton
                          size="xs"
                          variant="light"
                          color="blue"
                          onClick={() => onEdit(unit)}>
                          {t("common.edit")}
                        </AtomButton>{" "}
                        <AtomButton
                          size="xs"
                          variant="light"
                          color="teal"
                          onClick={() => onAssign(unit)}>
                          {t("units.fields.driver")}
                        </AtomButton>
                      </>
                    )}
                  </Table.Td>
                </Table.Tr>
              ))
            )}
          </Table.Tbody>
        </Table>
      </Table.ScrollContainer>
    </>
  );
}
