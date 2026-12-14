/** @format */

import { useTranslation } from 'react-i18next';
import { Button, Container, Group, Pagination, Stack, Text, Title } from "@mantine/core";
import { IconFileSpreadsheet } from "@tabler/icons-react";
import { TableSearch } from "@/components/table/TableSearch";
import { TableError } from "@/components/ui/TableError";
import { useShipmentHistory } from "@/features/shipments/hooks/useShipmentHistory";
import { ShipmentHistoryFilters } from "@/features/shipments/components/ShipmentHistoryFilters";
import { ShipmentHistoryTable } from "@/features/shipments/components/ShipmentHistoryTable";
import { useHistoryExport } from "@/features/shipments/hooks/useHistoryExport";

function ShipmentHistory() {
  const { t } = useTranslation();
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
  const { exportExcel, exporting, progress } = useHistoryExport(filters);

  // La búsqueda aplicada (filters.search) llega tras la pausa al escribir.
  const searching = filters.search.length > 0;

  return (
    <Container size="xl">
      <Stack gap="md" mb="lg">
        <Title order={3} fw={800} c="navy">
          {t('history.title')}
        </Title>
        <Text size="sm" c="slate">
          {t('history.subtitle')}
        </Text>
      </Stack>

      <ShipmentHistoryFilters
        filters={filters}
        onChange={setFilters}
        onReset={resetFilters}
      />

      <TableError error={error} onClose={clearError} onRetry={reload} />

      <Group justify="space-between" align="flex-start" mb="sm" gap="sm">
        <TableSearch
          placeholder={t('history.searchPlaceholder')}
          value={searchText}
          onChange={setSearchText}
          maw={560}
          style={{ flex: 1 }}
        />
        <Button
          variant="light"
          color="green"
          leftSection={<IconFileSpreadsheet size={18} />}
          onClick={exportExcel}
          loading={exporting && !progress?.total}
          disabled={loading || totalRecords === 0 || exporting}>
          {exporting && progress?.total
            ? t('history.export.preparing', { done: progress.done, total: progress.total })
            : t('history.export.button')}
        </Button>
      </Group>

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
          {searching
            ? t('history.countMatching', { count: totalRecords, search: filters.search })
            : t('history.count', { count: totalRecords })}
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
