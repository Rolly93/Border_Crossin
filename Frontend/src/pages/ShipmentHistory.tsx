/** @format */

import { Container, Group, Pagination, Stack, Text, Title } from "@mantine/core";
import { TableSearch } from "@/components/table/TableSearch";
import { TableError } from "@/components/ui/TableError";
import { useShipmentHistory } from "@/features/shipments/hooks/useShipmentHistory";
import { ShipmentHistoryFilters } from "@/features/shipments/components/ShipmentHistoryFilters";
import { ShipmentHistoryTable } from "@/features/shipments/components/ShipmentHistoryTable";

function ShipmentHistory() {
  const {
    shipments,
    totalRecords,
    totalPages,
    page,
    setPage,
    filters,
    setFilters,
    resetFilters,
    searchText,
    setSearchText,
    toggleSort,
    loading,
    error,
    clearError,
    reload,
  } = useShipmentHistory();

  // La búsqueda aplicada (filters.search) llega tras la pausa al escribir.
  const searching = filters.search.length > 0;

  return (
    <Container size="xl">
      <Stack gap="md" mb="lg">
        <Title order={3} fw={800} c="navy">
          Historial de embarques
        </Title>
        <Text size="sm" c="slate">
          Embarques entregados, pendientes de entrega o cancelados de todos los
          clientes. Doble clic en una fila para ver sus eventos.
        </Text>
      </Stack>

      <ShipmentHistoryFilters
        filters={filters}
        onChange={setFilters}
        onReset={resetFilters}
      />

      <TableError error={error} onClose={clearError} onRetry={reload} />

      <TableSearch
        placeholder="Buscar en todo el historial: embarque, referencia, cliente, tractor, tráiler, guía, UUID..."
        value={searchText}
        onChange={setSearchText}
        mb="sm"
        maw={560}
      />

      <ShipmentHistoryTable
        shipments={shipments}
        loading={loading}
        status={filters.status}
        sort={filters.sort}
        onSort={toggleSort}
        searching={searching}
      />

      <Group justify="space-between" mt="md">
        <Text size="sm" c="dimmed">
          {totalRecords} embarque{totalRecords === 1 ? "" : "s"}
          {searching ? ` coinciden con "${filters.search}"` : ""}
        </Text>
        <Pagination
          total={totalPages}
          value={page}
          onChange={setPage}
          disabled={loading}
        />
      </Group>
    </Container>
  );
}

export default ShipmentHistory;
