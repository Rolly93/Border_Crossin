/** @format */

import { useCallback, useEffect, useRef, useState } from "react";
import { shipmentService } from "@/features/shipments/service/shipmentService";
import { TShipmentHistoryFilters } from "../types/Shipment";
import { TShipmentResponse } from "./useShipments";

export const HISTORY_PAGE_SIZE = 20;

export const DEFAULT_HISTORY_FILTERS: TShipmentHistoryFilters = {
  status: "delivered",
  dateFrom: null,
  dateTo: null,
  clientId: null,
  typeOperation: null,
};

/** Historial de embarques paginado (página por página, no scroll infinito). */
export function useShipmentHistory() {
  const [filters, setFiltersState] = useState<TShipmentHistoryFilters>(
    DEFAULT_HISTORY_FILTERS,
  );
  const [page, setPage] = useState<number>(1);
  const [shipments, setShipments] = useState<TShipmentResponse[]>([]);
  const [totalRecords, setTotalRecords] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  // Solo la última petición actualiza la tabla (filtros cambiados rápido).
  const requestId = useRef(0);

  const load = useCallback(
    async (currentFilters: TShipmentHistoryFilters, currentPage: number) => {
      const id = ++requestId.current;
      try {
        setLoading(true);
        setError(null);
        const response = await shipmentService.getHistory(
          currentFilters,
          currentPage,
          HISTORY_PAGE_SIZE,
        );
        if (id !== requestId.current) {
          return;
        }
        setShipments(response.data);
        setTotalRecords(response.totalRecords);
      } catch (err) {
        if (id !== requestId.current) {
          return;
        }
        setShipments([]);
        setTotalRecords(0);
        setError(
          err instanceof Error
            ? err.message
            : "No se pudo cargar el historial de embarques",
        );
      } finally {
        if (id === requestId.current) {
          setLoading(false);
        }
      }
    },
    [],
  );

  useEffect(() => {
    load(filters, page);
  }, [load, filters, page]);

  // Cambiar un filtro vuelve a la primera página.
  const setFilters = useCallback((changes: Partial<TShipmentHistoryFilters>) => {
    setFiltersState((prev) => ({ ...prev, ...changes }));
    setPage(1);
  }, []);

  const resetFilters = useCallback(() => {
    setFiltersState((prev) => ({ ...DEFAULT_HISTORY_FILTERS, status: prev.status }));
    setPage(1);
  }, []);

  const reload = useCallback(() => load(filters, page), [load, filters, page]);

  return {
    shipments,
    totalRecords,
    totalPages: Math.max(1, Math.ceil(totalRecords / HISTORY_PAGE_SIZE)),
    page,
    setPage,
    filters,
    setFilters,
    resetFilters,
    loading,
    error,
    clearError: () => setError(null),
    reload,
  } as const;
}
