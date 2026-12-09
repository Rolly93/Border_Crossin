/** @format */

import { Table, Title, Text, Group, Modal } from "@mantine/core";
import { useNavigate } from "react-router-dom";
import { IconPlus, IconRefresh } from "@tabler/icons-react";
import ClientModalProps from "./ClientModalProps";
import { useState, useRef, useCallback } from "react";
import { useDisclosure } from "@mantine/hooks";
import { useTranslation } from "react-i18next";
import i18n from "@/i18n";
import { ClientMetrics } from "./ClientMetrics";
import { ClientTableRow } from "./ClientTableRow";
import { TClientResponse, useClients } from "../hooks/useClients";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { TableError } from "@/components/ui/TableError";
import { AtomButton } from "@/components/atoms/AtomButton";
import { useAuth } from "@/features/login/context/AuthContext";
import { SortableTh } from "@/components/table/SortableTh";
import { TableSearch } from "@/components/table/TableSearch";
import { CellValue } from "@/components/table/tableView";
import {
  useLoadRemainingPages,
  useTableView,
} from "@/components/table/useTableView";

type ClientColumnKey =
  | "name"
  | "phonenumber"
  | "still_active"
  | "sftService"
  | "emailService"
  | "emails";

const CLIENT_SORT_VALUES: Record<ClientColumnKey, (c: TClientResponse) => CellValue> = {
  name: (c) => c.name,
  phonenumber: (c) => c.phonenumber,
  still_active: (c) => c.still_active,
  sftService: (c) => c.sftService,
  emailService: (c) => c.emailService,
  emails: (c) => c.email?.length || null,
};

const CLIENT_COLUMNS = [
  { key: "name", label: "clients.columns.name" },
  { key: "phonenumber", label: "clients.columns.phone" },
  { key: "still_active", label: "clients.columns.status" },
  { key: "sftService", label: "clients.columns.sftp" },
  { key: "emailService", label: "clients.columns.email" },
  { key: "emails", label: "clients.columns.emails" },
] as const satisfies readonly { key: ClientColumnKey; label: string }[];

const clientSearchFields = (c: TClientResponse): CellValue[] => [
  c.name,
  c.phonenumber,
  c.still_active ? i18n.t("common.active") : i18n.t("common.inactive"),
  ...(c.email ?? []),
];

export function ClientTable() {
  const [selectedClient, setselectedClient] = useState<TClientResponse | null>(null);
  const [createdClient, setCreatedClient] = useState<{
    id: number;
    name: string;
  } | null>(null);
  const [clientToDelete, setClientToDelete] =
    useState<TClientResponse | null>(null);
  const navigate = useNavigate();
  const { t } = useTranslation();
  const [modalOpened, { open: openModal, close: closeModal }] = useDisclosure();
  const { isAdmin } = useAuth();
  const {
    clients,
    loading,
    hasMore,
    error,
    fetchNextPage,
    fetchPage,
    fetchClientsMetrics,
    addClient,
    updateClient,
    setError,
    deleteCliente,
    reActiveCliente,
    metrics,
  } = useClients();
  const view = useTableView(clients, {
    sortValues: CLIENT_SORT_VALUES,
    searchFields: clientSearchFields,
  });
  // Al buscar u ordenar se traen las páginas que faltan (resultado completo).
  const completing = useLoadRemainingPages(view.active, {
    hasMore,
    loading,
    error,
    fetchNextPage,
  });

  const observer = useRef<IntersectionObserver | null>(null);
  const lastElementRef = useCallback(
    (node: HTMLTableRowElement | null) => {
      if (loading || view.active) {
        return;
      }
      if (observer.current) {
        observer.current.disconnect();
      }
      observer.current = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting && hasMore) {
          fetchNextPage();
        }
      });
      if (node) {
        return observer.current.observe(node);
      }
    },
    [loading, hasMore, fetchNextPage, view.active],
  );

  function handleRefresh() {
    fetchPage(1);
    fetchClientsMetrics();
  }

  function handleSelectClient(onSelectClient: TClientResponse) {
    setselectedClient(onSelectClient);
    openModal();
  }
  function handleCreateClient() {
    setselectedClient(null);
    openModal();
  }

  async function handleSaveClient(formData: any) {
    const clienData: TClientResponse = {
      id: formData.id || null,
      name: formData.companyName,
      phonenumber: formData.phoneNumber,
      email: formData.email,
      still_active: true,
      sftService: formData.sftService,
      emailService: formData.emailService,
    };

    if (selectedClient) {
      return await updateClient(selectedClient.id, clienData);
    }
    const created = await addClient(clienData);
    setCreatedClient({ id: created.id, name: created.name });
    return created;
  }

  function handelDeleteClient(id: number) {
    setClientToDelete(clients.find((client) => client.id === id) ?? null);
  }
  function confirmDelete() {
    if (clientToDelete) {
      deleteCliente(clientToDelete.id);
    }
    setClientToDelete(null);
  }
  function handelReactive(id: number) {
    if (!id) {
      return;
    }
    reActiveCliente(id);
  }

  return (
    <>
      <Group justify="space-between" mb="lg">
        <div>
          <Title order={2}>{t("clients.boardTitle")}</Title>
          <Text size="sm" c="dimmed">
            {t("clients.boardSubtitle")}
          </Text>
        </div>
        <Group>
          {isAdmin && (
            <AtomButton
              leftSection={<IconPlus size={16} />}
              color="blue"
              onClick={handleCreateClient}>
              {t("clients.add")}
            </AtomButton>
          )}
          <AtomButton
            variant="default"
            leftSection={<IconRefresh size={16} />}
            onClick={handleRefresh}>
            {t("common.refresh")}
          </AtomButton>
        </Group>
      </Group>
      <ClientMetrics onMetrics={metrics} />
      <TableSearch
        placeholder={t("clients.searchPlaceholder")}
        value={view.search}
        onChange={view.setSearch}
        mt="md"
      />
      <TableError
        error={error}
        onClose={() => setError(null)}
        onRetry={handleRefresh}
      />
      <Table.ScrollContainer minWidth={760} h={500}>
        <Table
          highlightOnHover
          horizontalSpacing="md"
          verticalSpacing="xs"
          miw={700}
          layout="fixed"
          stickyHeader
          mt={25}>
          <Table.Thead>
            <Table.Tr>
              {CLIENT_COLUMNS.map((column) => (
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
            {completing || (loading && clients.length === 0) ? (
              <TableSkeletonRows rows={4} columns={7} />
            ) : view.rows.length === 0 && !loading ? (
              <Table.Tr>
                <Table.Td colSpan={7}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {view.searching
                      ? t("clients.noMatches")
                      : t("clients.empty")}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              view.rows.map((cliente, index) => {
                const isLastElement = view.rows.length === index + 1;
                return (
                  <ClientTableRow
                    ref={isLastElement ? lastElementRef : null}
                    key={cliente.id}
                    cliente={cliente}
                    onClick={handleSelectClient}
                    onDelete={handelDeleteClient}
                    onActivate={handelReactive}
                    canManage={isAdmin}
                  />
                );
              })
            )}
            {loading && !completing && clients.length > 0 && (
              <TableSkeletonRows rows={4} columns={7} />
            )}
          </Table.Tbody>
        </Table>
      </Table.ScrollContainer>

      <Modal
        opened={createdClient !== null}
        onClose={() => setCreatedClient(null)}
        title={t("clients.createdTitle")}
        centered>
        <Text size="sm" mb="md">
          {t("clients.createdDetail", { name: createdClient?.name })}
        </Text>
        <Group justify="flex-end">
          <AtomButton variant="default" onClick={() => setCreatedClient(null)}>
            {t("updates.later")}
          </AtomButton>
          <AtomButton
            color="teal"
            onClick={() => {
              const id = createdClient?.id;
              setCreatedClient(null);
              navigate(`/sftp_connection?client=${id}`);
            }}>
            {t("clients.configureSftp")}
          </AtomButton>
        </Group>
      </Modal>
      <Modal
        opened={clientToDelete !== null}
        onClose={() => setClientToDelete(null)}
        title={t("clients.deactivateTitle")}
        centered>
        <Text size="sm" mb="md">
          {t("clients.deactivateDetail", { name: clientToDelete?.name })}
        </Text>
        <Group justify="flex-end">
          <AtomButton variant="default" onClick={() => setClientToDelete(null)}>
            {t("common.cancel")}
          </AtomButton>
          <AtomButton color="red" onClick={confirmDelete}>
            {t("clients.deactivate")}
          </AtomButton>
        </Group>
      </Modal>
      <ClientModalProps
        onSelectClient={selectedClient}
        opened={modalOpened}
        onClose={closeModal}
        onSave={handleSaveClient}
      />
    </>
  );
}
