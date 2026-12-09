/** @format */

import { useTranslation } from 'react-i18next';
import Headers from "@/components/Header/Header";
import { Container, Stack, Title, Text } from "@mantine/core";

import { useShipments } from "@/features/shipments/hooks/useShipments";
import { useCallback, useRef, useState } from "react";
import {
  useLoadRemainingPages,
  useTableView,
} from "@/components/table/useTableView";
import ShipmentTable from "@/features/shipments/components/ShipmentTable";
import { TShipmentCreateFormValues } from "@/features/shipments/types/Shipment";
import { ShipmentModel } from "@/features/shipments/domain/shipmentModel";
import {
  SHIPMENT_SORT_VALUES,
  shipmentSearchFields,
} from "@/features/shipments/domain/shipmentColumns";

function DashBoard() {
  const {
    shipments,
    loading,
    error,
    addShipment,
    updateShipment,
    cancelShipment,
    hasMore,
    fetchNextPage,
  } = useShipments();
  const { t } = useTranslation();
  const [isCreating, setIsCreating] = useState(false);
  const observer = useRef<IntersectionObserver | null>(null);
  // Búsqueda y orden en el navegador: el dashboard solo tiene embarques activos.
  const view = useTableView(shipments, {
    sortValues: SHIPMENT_SORT_VALUES,
    searchFields: shipmentSearchFields,
  });
  // Al buscar u ordenar se traen las páginas que faltan (resultado completo).
  const completing = useLoadRemainingPages(view.active, {
    hasMore,
    loading,
    error,
    fetchNextPage,
  });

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
        observer.current.observe(node);
      }
    },
    [loading, hasMore, fetchNextPage, view.active],
  );

  // Se espera la respuesta: si el backend rechaza, el error sube hasta el
  // formulario (que lo muestra) y el modal no se cierra.
  const handleCreateSubmit = async (newValues: TShipmentCreateFormValues) => {
    setIsCreating(true);
    try {
      await addShipment(ShipmentModel.toCreatePayloads(newValues));
    } finally {
      setIsCreating(false);
    }
  };

  return (
    <Container size="xl">
      <Stack gap="md" mb="lg">
        <Title order={3} fw={800} c="navy">
          {t('dashboard.title')}
        </Title>
        <Text size="sm" c="slate">
          {t('dashboard.subtitle')}
        </Text>
      </Stack>

      <Headers
        onAddShipment={handleCreateSubmit}
        isCreating={isCreating}
        searchValue={view.search}
        onSearchChange={view.setSearch}
      />

      <ShipmentTable
        shipments={view.rows}
        sort={view.sort}
        onSort={view.toggleSort}
        searching={view.searching}
        completing={completing}
        loading={loading}
        error={error}
        onUpdateShipment={updateShipment}
        onCancelShipment={cancelShipment}
        onLastElement={lastElementRef}
      />
    </Container>
  );
}

export default DashBoard;
