/** @format */

import { Badge, Table, Text } from "@mantine/core";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { AtomButton } from "@/components/atoms/AtomButton";
<<<<<<< HEAD
=======
import { SortableTh } from "@/components/table/SortableTh";
import { TableSearch } from "@/components/table/TableSearch";
import { CellValue } from "@/components/table/tableView";
import { useTableView } from "@/components/table/useTableView";
>>>>>>> feature/migrate-types-to-fastapi
import { UNIT_STATE_COLOR } from "../type/unit.interface";
import { TUnitRespose, TUnitStateOptions } from "../hook/useUnits";

interface UnitTableProps {
  units: TUnitRespose[];
  loading: boolean;
  isAdmin: boolean;
  onEdit: (unit: TUnitRespose) => void;
  onAssign: (unit: TUnitRespose) => void;
  onHistory: (unit: TUnitRespose) => void;
}

<<<<<<< HEAD
=======
type UnitColumnKey = "unitNumber" | "plates" | "status" | "tag" | "driverName";

const UNIT_SORT_VALUES: Record<UnitColumnKey, (u: TUnitRespose) => CellValue> = {
  unitNumber: (u) => u.unitNumber,
  plates: (u) => u.plates,
  status: (u) => u.status,
  tag: (u) => u.tag,
  driverName: (u) => u.driverName,
};

const UNIT_COLUMNS: { key: UnitColumnKey; label: string }[] = [
  { key: "unitNumber", label: "Número" },
  { key: "plates", label: "Placas" },
  { key: "status", label: "Estado" },
  { key: "tag", label: "Tag" },
  { key: "driverName", label: "Operador" },
];

const unitSearchFields = (u: TUnitRespose): CellValue[] => [
  u.unitNumber,
  u.plates,
  u.status,
  u.typeUnit,
  u.tag,
  u.driverName ?? "sin asignar",
];

>>>>>>> feature/migrate-types-to-fastapi
export function UnitTable({
  units,
  loading,
  isAdmin,
  onEdit,
  onAssign,
  onHistory,
}: UnitTableProps) {
<<<<<<< HEAD
  return (
    <Table.ScrollContainer minWidth={800}>
      <Table
        highlightOnHover
        verticalSpacing="xs"
        horizontalSpacing="md"
        miw={760}>
        <Table.Thead>
          <Table.Tr>
            <Table.Th>Número</Table.Th>
            <Table.Th>Placas</Table.Th>
            <Table.Th>Estado</Table.Th>
            <Table.Th>Tag</Table.Th>
            <Table.Th>Operador</Table.Th>
            <Table.Th>Acciones</Table.Th>
          </Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          {loading && units.length === 0 ? (
            <TableSkeletonRows rows={4} columns={6} />
          ) : units.length === 0 ? (
            <Table.Tr>
              <Table.Td colSpan={6}>
                <Text c="dimmed" size="sm">
                  No hay unidades registradas
                </Text>
              </Table.Td>
            </Table.Tr>
          ) : (
            units.map((unit) => (
              <Table.Tr key={unit.id}>
                <Table.Td>{unit.unitNumber ?? "—"}</Table.Td>
                <Table.Td>{unit.plates}</Table.Td>
                <Table.Td>
                  <Badge
                    color={UNIT_STATE_COLOR[unit.status as TUnitStateOptions] ?? "gray"}
                    variant="light">
                    {unit.status}
                  </Badge>
                </Table.Td>
                <Table.Td>{unit.tag ?? "—"}</Table.Td>
                <Table.Td>
                  {unit.driverName ?? (
                    <Text c="dimmed" span size="sm">
                      Sin asignar
                    </Text>
                  )}
                </Table.Td>
                <Table.Td>
                  <AtomButton
                    size="xs"
                    variant="light"
                    onClick={() => onHistory(unit)}>
                    Historial
                  </AtomButton>
                  {isAdmin && (
                    <>
                      {" "}
                      <AtomButton
                        size="xs"
                        variant="light"
                        color="blue"
                        onClick={() => onEdit(unit)}>
                        Editar
                      </AtomButton>{" "}
                      <AtomButton
                        size="xs"
                        variant="light"
                        color="teal"
                        onClick={() => onAssign(unit)}>
                        Operador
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
=======
  const view = useTableView(units, {
    sortValues: UNIT_SORT_VALUES,
    searchFields: unitSearchFields,
  });
  return (
    <>
      <TableSearch
        placeholder="Buscar número, placas, estado, tag u operador..."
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
                  {column.label}
                </SortableTh>
              ))}
              <Table.Th>Acciones</Table.Th>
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
                      ? "Ninguna unidad coincide con la búsqueda"
                      : "No hay unidades registradas"}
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
                      {unit.status}
                    </Badge>
                  </Table.Td>
                  <Table.Td>{unit.tag ?? "—"}</Table.Td>
                  <Table.Td>
                    {unit.driverName ?? (
                      <Text c="dimmed" span size="sm">
                        Sin asignar
                      </Text>
                    )}
                  </Table.Td>
                  <Table.Td>
                    <AtomButton
                      size="xs"
                      variant="light"
                      onClick={() => onHistory(unit)}>
                      Historial
                    </AtomButton>
                    {isAdmin && (
                      <>
                        {" "}
                        <AtomButton
                          size="xs"
                          variant="light"
                          color="blue"
                          onClick={() => onEdit(unit)}>
                          Editar
                        </AtomButton>{" "}
                        <AtomButton
                          size="xs"
                          variant="light"
                          color="teal"
                          onClick={() => onAssign(unit)}>
                          Operador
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
>>>>>>> feature/migrate-types-to-fastapi
  );
}
