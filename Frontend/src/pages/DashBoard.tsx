/** @format */

import Headers from "@/components/Header/Header";
import { Container, Stack, Title, Text } from "@mantine/core";

import { useShipments } from "@/features/shipments/hooks/useShipments";
<<<<<<< HEAD
import { useCallback, useMemo, useRef, useState } from "react";
import ShipmentTable from "@/features/shipments/components/ShipmentTable";
import { TShipmentCreateFormValues } from "@/features/shipments/types/Shipment";
import { ShipmentModel } from "@/features/shipments/domain/shipmentModel";
=======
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
>>>>>>> feature/migrate-types-to-fastapi

function DashBoard() {
  const {
    shipments,
    loading,
    error,
    addShipment,
    updateShipment,
<<<<<<< HEAD
=======
    cancelShipment,
>>>>>>> feature/migrate-types-to-fastapi
    hasMore,
    fetchNextPage,
  } = useShipments();
  const [isCreating, setIsCreating] = useState(false);
<<<<<<< HEAD
  const [search, setSearch] = useState("");
  const observer = useRef<IntersectionObserver | null>(null);

  const filterShipments = useMemo(() => {
    const query = search.toLocaleLowerCase().trim();
    if (!query) {
      return shipments;
    }

    return shipments.filter((shipment) => {
      return (
        shipment.cliente?.toString().toLocaleLowerCase().includes(query) ||
        shipment.tracking_number?.toString().toLocaleLowerCase().includes(query) ||
        shipment.truck?.toString().toLocaleLowerCase().includes(query)
      );
    });
  }, [search, shipments]);

  const lastElementRef = useCallback(
    (node: HTMLTableRowElement | null) => {
      if (loading || search.trim().length > 0) {
        return;
      }

      if (observer.current) {
        observer.current.disconnect();
      }

=======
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

>>>>>>> feature/migrate-types-to-fastapi
      observer.current = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting && hasMore) {
          fetchNextPage();
        }
      });

      if (node) {
        observer.current.observe(node);
      }
    },
<<<<<<< HEAD
    [loading, hasMore, fetchNextPage, search],
=======
    [loading, hasMore, fetchNextPage, view.active],
>>>>>>> feature/migrate-types-to-fastapi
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
          Dashboard
        </Title>
        <Text size="sm" c="slate">
          Seguimiento de envíos en tiempo real
        </Text>
      </Stack>

      <Headers
        onAddShipment={handleCreateSubmit}
        isCreating={isCreating}
<<<<<<< HEAD
        searchValue={search}
        onSearchChange={setSearch}
      />

      <ShipmentTable
        shipments={filterShipments}
        loading={loading}
        error={error}
        onUpdateShipment={updateShipment}
=======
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
>>>>>>> feature/migrate-types-to-fastapi
        onLastElement={lastElementRef}
      />
    </Container>
  );
}

export default DashBoard;
