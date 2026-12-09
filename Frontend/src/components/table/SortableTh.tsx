/** @format */

import { useTranslation } from 'react-i18next';
import { Group, Table, Text, UnstyledButton } from "@mantine/core";
import { IconChevronDown, IconChevronUp, IconSelector } from "@tabler/icons-react";
import { ReactNode } from "react";
import { SortState } from "./tableView";

interface SortableThProps<K extends string> {
  sortKey: K;
  sort: SortState<K> | null;
  onSort: (key: K) => void;
  children: ReactNode;
  w?: number | string;
}

/** Encabezado que ordena al hacer clic (asc → desc → sin orden). */
export function SortableTh<K extends string>({
  sortKey,
  sort,
  onSort,
  children,
  w,
}: SortableThProps<K>) {
  const { t } = useTranslation();
  const direction = sort && sort.key === sortKey ? sort.direction : null;
  const Icon =
    direction === null ? IconSelector : direction === "asc" ? IconChevronUp : IconChevronDown;
  return (
    <Table.Th
      w={w}
      aria-sort={direction === null ? "none" : direction === "asc" ? "ascending" : "descending"}
    >
      <UnstyledButton onClick={() => onSort(sortKey)} title={t("common.sort")} w="100%">
        <Group gap={4} wrap="nowrap" justify="space-between">
          <Text fw={direction ? 700 : 600} size="sm" truncate>
            {children}
          </Text>
          <Icon size={14} stroke={1.5} style={{ flexShrink: 0 }} />
        </Group>
      </UnstyledButton>
    </Table.Th>
  );
}
