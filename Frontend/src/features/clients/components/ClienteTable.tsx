/** @format */

import { Table, Title, Text, Group, Modal } from "@mantine/core";
import { useNavigate } from "react-router-dom";
import { IconPlus, IconRefresh } from "@tabler/icons-react";
import ClientModalProps from "./ClientModalProps";
import { useState, useRef, useCallback } from "react";
import { useDisclosure } from "@mantine/hooks";
import { ClientMetrics } from "./ClientMetrics";
import { ClientTableRow } from "./ClientTableRow";
import { TClientResponse, useClients } from "../hooks/useClients";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
<<<<<<< HEAD
import { AtomButton } from "@/components/atoms/AtomButton";
import { useAuth } from "@/features/login/context/AuthContext";
=======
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

const CLIENT_COLUMNS: { key: ClientColumnKey; label: string }[] = [
  { key: "name", label: "Cliente" },
  { key: "phonenumber", label: "Telefono" },
  { key: "still_active", label: "estatus" },
  { key: "sftService", label: "SFTP Service" },
  { key: "emailService", label: "Email Service" },
  { key: "emails", label: "Email Registrate" },
];

const clientSearchFields = (c: TClientResponse): CellValue[] => [
  c.name,
  c.phonenumber,
  c.still_active ? "activo" : "inactivo",
  ...(c.email ?? []),
];
>>>>>>> feature/migrate-types-to-fastapi

export function ClientTable() {
  const [selectedClient, setselectedClient] = useState<TClientResponse | null>(null);
  const [createdClient, setCreatedClient] = useState<{
    id: number;
    name: string;
  } | null>(null);
<<<<<<< HEAD
=======
  const [clientToDelete, setClientToDelete] =
    useState<TClientResponse | null>(null);
>>>>>>> feature/migrate-types-to-fastapi
  const navigate = useNavigate();
  const [modalOpened, { open: openModal, close: closeModal }] = useDisclosure();
  const { isAdmin } = useAuth();
  const {
    clients,
    loading,
    hasMore,
    error,
    fetchNextPage,
    fetchPage,
<<<<<<< HEAD
=======
    fetchClientsMetrics,
>>>>>>> feature/migrate-types-to-fastapi
    addClient,
    updateClient,
    setError,
    deleteCliente,
    reActiveCliente,
    metrics,
  } = useClients();
<<<<<<< HEAD
=======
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
>>>>>>> feature/migrate-types-to-fastapi

  const observer = useRef<IntersectionObserver | null>(null);
  const lastElementRef = useCallback(
    (node: HTMLTableRowElement | null) => {
<<<<<<< HEAD
      if (loading) {
=======
      if (loading || view.active) {
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
    [loading, hasMore, fetchNextPage],
  );

=======
    [loading, hasMore, fetchNextPage, view.active],
  );

  function handleRefresh() {
    fetchPage(1);
    fetchClientsMetrics();
  }

>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
    if (!id) {
      return;
    }
    deleteCliente(id);
=======
    setClientToDelete(clients.find((client) => client.id === id) ?? null);
  }
  function confirmDelete() {
    if (clientToDelete) {
      deleteCliente(clientToDelete.id);
    }
    setClientToDelete(null);
>>>>>>> feature/migrate-types-to-fastapi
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
          <Title order={2}>Cartelera de Clientes</Title>
          <Text size="sm" c="dimmed">
            Directorio y gestión de clientes activos
          </Text>
        </div>
        <Group>
          {isAdmin && (
            <AtomButton
              leftSection={<IconPlus size={16} />}
              color="blue"
              onClick={handleCreateClient}>
              Agregar Cliente
            </AtomButton>
          )}
          <AtomButton
            variant="default"
            leftSection={<IconRefresh size={16} />}
<<<<<<< HEAD
            onClick={() => fetchPage(1)}>
=======
            onClick={handleRefresh}>
>>>>>>> feature/migrate-types-to-fastapi
            {" "}
            Actualizar
          </AtomButton>
        </Group>
      </Group>
      <ClientMetrics onMetrics={metrics} />
<<<<<<< HEAD
=======
      <TableSearch
        placeholder="Buscar cliente, teléfono o correo..."
        value={view.search}
        onChange={view.setSearch}
        mt="md"
      />
      <TableError
        error={error}
        onClose={() => setError(null)}
        onRetry={handleRefresh}
      />
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
              <Table.Th>Cliente</Table.Th>
              <Table.Th>Telefono</Table.Th>
              <Table.Th>estatus</Table.Th>
              <Table.Th>SFTP Service</Table.Th>
              <Table.Th>Email Service</Table.Th>
              <Table.Th>Email Registrate</Table.Th>
=======
              {CLIENT_COLUMNS.map((column) => (
                <SortableTh
                  key={column.key}
                  sortKey={column.key}
                  sort={view.sort}
                  onSort={view.toggleSort}>
                  {column.label}
                </SortableTh>
              ))}
>>>>>>> feature/migrate-types-to-fastapi
              <Table.Th>Actions</Table.Th>
            </Table.Tr>
          </Table.Thead>

          <Table.Tbody>
<<<<<<< HEAD
            {loading && clients.length === 0 ? (
              <TableSkeletonRows rows={4} columns={6} />
            ) : (
              clients.map((cliente, index) => {
                const isLastElement = clients.length === index + 1;
=======
            {completing || (loading && clients.length === 0) ? (
              <TableSkeletonRows rows={4} columns={7} />
            ) : view.rows.length === 0 && !loading ? (
              <Table.Tr>
                <Table.Td colSpan={7}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {view.searching
                      ? "Ningún cliente coincide con la búsqueda."
                      : "No hay clientes registrados."}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              view.rows.map((cliente, index) => {
                const isLastElement = view.rows.length === index + 1;
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
            {loading && <TableSkeletonRows rows={4} columns={6} />}
=======
            {loading && !completing && clients.length > 0 && (
              <TableSkeletonRows rows={4} columns={7} />
            )}
>>>>>>> feature/migrate-types-to-fastapi
          </Table.Tbody>
        </Table>
      </Table.ScrollContainer>

      <Modal
        opened={createdClient !== null}
        onClose={() => setCreatedClient(null)}
        title="Cliente creado"
        centered>
        <Text size="sm" mb="md">
          {createdClient?.name} se registró correctamente. ¿Quieres configurar
          su conexión SFTP ahora?
        </Text>
        <Group justify="flex-end">
          <AtomButton variant="default" onClick={() => setCreatedClient(null)}>
            Más tarde
          </AtomButton>
          <AtomButton
            color="teal"
            onClick={() => {
              const id = createdClient?.id;
              setCreatedClient(null);
              navigate(`/sftp_connection?client=${id}`);
            }}>
            Configurar SFTP
          </AtomButton>
        </Group>
      </Modal>
<<<<<<< HEAD
=======
      <Modal
        opened={clientToDelete !== null}
        onClose={() => setClientToDelete(null)}
        title="Dar de baja cliente"
        centered>
        <Text size="sm" mb="md">
          {clientToDelete?.name} ya no aparecerá para nuevos embarques y se
          apagarán sus correos. Lo puedes reactivar después.
        </Text>
        <Group justify="flex-end">
          <AtomButton variant="default" onClick={() => setClientToDelete(null)}>
            Cancelar
          </AtomButton>
          <AtomButton color="red" onClick={confirmDelete}>
            Dar de baja
          </AtomButton>
        </Group>
      </Modal>
>>>>>>> feature/migrate-types-to-fastapi
      <ClientModalProps
        onSelectClient={selectedClient}
        opened={modalOpened}
        onClose={closeModal}
        onSave={handleSaveClient}
<<<<<<< HEAD
        onError={error}
        onSetError={setError}
=======
>>>>>>> feature/migrate-types-to-fastapi
      />
    </>
  );
}
