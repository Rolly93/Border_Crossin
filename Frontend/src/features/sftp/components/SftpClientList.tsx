/** @format */

import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  Alert,
  Badge,
  Button,
  Loader,
  Stack,
  Table,
  Text,
  Title,
} from "@mantine/core";
import { useTranslation } from "react-i18next";
import i18n from "@/i18n";
import SftModal from "@/components/Modal/SftModalProps";
import { useClientOptions } from "@/features/clients/hooks/useClientOptions";
import { TClientOption } from "@/features/clients/hooks/useClients";
import { SortableTh } from "@/components/table/SortableTh";
import { TableSearch } from "@/components/table/TableSearch";
import { CellValue } from "@/components/table/tableView";
import { useTableView } from "@/components/table/useTableView";

type SftpClientColumnKey = "name" | "has_sftp";

const SORT_VALUES: Record<SftpClientColumnKey, (c: TClientOption) => CellValue> = {
  name: (c) => c.name,
  has_sftp: (c) => c.has_sftp,
};

const searchFields = (c: TClientOption): CellValue[] => [
  c.name,
  c.has_sftp ? i18n.t("sftp.configured") : i18n.t("sftp.notConfigured"),
];

export function SftpClientList() {
  const { options: clients, loading, error, reload } = useClientOptions();
  const { t } = useTranslation();
  const view = useTableView(clients, { sortValues: SORT_VALUES, searchFields });
  const [selectedId, setSelectedId] = useState<number | undefined>(undefined);
  const [opened, setOpened] = useState<boolean>(false);

  const openConfig = (id: number) => {
    setSelectedId(id);
    setOpened(true);
  };

  const [searchParams, setSearchParams] = useSearchParams();
  useEffect(() => {
    const requested = Number(searchParams.get("client"));
    if (requested && clients.some((c) => c.id === requested)) {
      openConfig(requested);
      setSearchParams({}, { replace: true });
    }
  }, [clients, searchParams, setSearchParams]);

  const closeConfig = () => {
    setOpened(false);
    reload();
  };

  return (
    <Stack>
      <Title order={3}>{t("sftp.listTitle")}</Title>

      {error && <Alert color="red">{error}</Alert>}

      <TableSearch
        placeholder={t("sftp.searchPlaceholder")}
        value={view.search}
        onChange={view.setSearch}
      />

      {loading ? (
        <Loader />
      ) : clients.length === 0 ? (
        <Text c="dimmed">{t("sftp.noClients")}</Text>
      ) : (
        <Table striped highlightOnHover>
          <Table.Thead>
            <Table.Tr>
              <SortableTh sortKey="name" sort={view.sort} onSort={view.toggleSort}>
                {t("clients.columns.name")}
              </SortableTh>
              <SortableTh sortKey="has_sftp" sort={view.sort} onSort={view.toggleSort}>
                {t("sftp.status")}
              </SortableTh>
              <Table.Th>{t("common.options")}</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {view.rows.length === 0 && (
              <Table.Tr>
                <Table.Td colSpan={3}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {t("clients.noMatches")}
                  </Text>
                </Table.Td>
              </Table.Tr>
            )}
            {view.rows.map((client) => (
              <Table.Tr key={client.id}>
                <Table.Td>{client.name}</Table.Td>
                <Table.Td>
                  <Badge
                    color={client.has_sftp ? "green" : "gray"}
                    variant="light">
                    {client.has_sftp ? t("sftp.configured") : t("sftp.notConfigured")}
                  </Badge>
                </Table.Td>
                <Table.Td>
                  <Button
                    size="xs"
                    variant="light"
                    onClick={() => openConfig(client.id)}>
                    {client.has_sftp ? t("common.edit") : t("sftp.configure")}
                  </Button>
                </Table.Td>
              </Table.Tr>
            ))}
          </Table.Tbody>
        </Table>
      )}

      <SftModal clientId={selectedId} opened={opened} onClose={closeConfig} />
    </Stack>
  );
}
