/** @format */

import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  Alert,
  Badge,
  Button,
<<<<<<< HEAD
  Group,
=======
>>>>>>> feature/migrate-types-to-fastapi
  Loader,
  Stack,
  Table,
  Text,
  Title,
} from "@mantine/core";
import SftModal from "@/components/Modal/SftModalProps";
import { useClientOptions } from "@/features/clients/hooks/useClientOptions";
<<<<<<< HEAD

export function SftpClientList() {
  const { options: clients, loading, error, reload } = useClientOptions();
=======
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
  c.has_sftp ? "configurado" : "sin configurar",
];

export function SftpClientList() {
  const { options: clients, loading, error, reload } = useClientOptions();
  const view = useTableView(clients, { sortValues: SORT_VALUES, searchFields });
>>>>>>> feature/migrate-types-to-fastapi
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
      <Title order={3}>Conexiones SFTP por cliente</Title>

      {error && <Alert color="red">{error}</Alert>}

<<<<<<< HEAD
=======
      <TableSearch
        placeholder="Buscar cliente o estado..."
        value={view.search}
        onChange={view.setSearch}
      />

>>>>>>> feature/migrate-types-to-fastapi
      {loading ? (
        <Loader />
      ) : clients.length === 0 ? (
        <Text c="dimmed">No hay clientes activos.</Text>
      ) : (
        <Table striped highlightOnHover>
          <Table.Thead>
            <Table.Tr>
<<<<<<< HEAD
              <Table.Th>Cliente</Table.Th>
              <Table.Th>Estado SFTP</Table.Th>
=======
              <SortableTh sortKey="name" sort={view.sort} onSort={view.toggleSort}>
                Cliente
              </SortableTh>
              <SortableTh sortKey="has_sftp" sort={view.sort} onSort={view.toggleSort}>
                Estado SFTP
              </SortableTh>
>>>>>>> feature/migrate-types-to-fastapi
              <Table.Th>Opciones</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
<<<<<<< HEAD
            {clients.map((client) => (
=======
            {view.rows.length === 0 && (
              <Table.Tr>
                <Table.Td colSpan={3}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    Ningún cliente coincide con la búsqueda.
                  </Text>
                </Table.Td>
              </Table.Tr>
            )}
            {view.rows.map((client) => (
>>>>>>> feature/migrate-types-to-fastapi
              <Table.Tr key={client.id}>
                <Table.Td>{client.name}</Table.Td>
                <Table.Td>
                  <Badge
                    color={client.has_sftp ? "green" : "gray"}
                    variant="light">
                    {client.has_sftp ? "Configurado" : "Sin configurar"}
                  </Badge>
                </Table.Td>
                <Table.Td>
                  <Button
                    size="xs"
                    variant="light"
                    onClick={() => openConfig(client.id)}>
                    {client.has_sftp ? "Editar" : "Configurar"}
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
