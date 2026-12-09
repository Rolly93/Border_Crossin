/** @format */

import i18n from "@/i18n";
import { useCallback, useEffect, useRef, useState } from "react";
import { useDebouncedValue } from "@mantine/hooks";
import { shipmentService } from "@/features/shipments/service/shipmentService";
import { TShipmentHistoryFilters } from "../types/Shipment";
import { ShipmentColumnKey } from "../domain/shipmentColumns";
import { TShipmentResponse } from "./useShipments";

export const HISTORY_PAGE_SIZE = 20;
/** Espera tras la última tecla antes de buscar (una petición, no una por letra). */
const SEARCH_DELAY_MS = 350;

export const DEFAULT_HISTORY_FILTERS: TShipmentHistoryFilters = {
  status: "delivered",
  dateFrom: null,
  dateTo: null,
  clientId: null,
  typeOperation: null,
  search: "",
  sort: null,
};

interface Query {
  filters: TShipmentHistoryFilters;
  page: number;
}

const sameValue = (a: unknown, b: unknown) =>
  a === b || JSON.stringify(a) === JSON.stringify(b);

/**
 * Historial paginado. Filtros, búsqueda y orden los resuelve el backend sobre
 * todo el historial; aquí solo se guarda qué pedir.
 */
export function useShipmentHistory() {
  // Filtros y página juntos: cambiar un filtro vuelve a la página 1 en un
  // solo render (una sola petición).
  const [query, setQuery] = useState<Query>({
    filters: DEFAULT_HISTORY_FILTERS,
    page: 1,
  });
  const { filters, page } = query;
  const [searchText, setSearchText] = useState("");
  const [debouncedSearch] = useDebouncedValue(searchText.trim(), SEARCH_DELAY_MS);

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
            : i18n.t("errors.loadHistory"),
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

  // Solo si algo cambió de verdad: vuelve a la página 1.
  const setFilters = useCallback((changes: Partial<TShipmentHistoryFilters>) => {
    setQuery((prev) => {
      const next = { ...prev.filters, ...changes };
      const changed = (Object.keys(changes) as (keyof TShipmentHistoryFilters)[])
        .some((key) => !sameValue(prev.filters[key], next[key]));
      return changed ? { filters: next, page: 1 } : prev;
    });
  }, []);

  useEffect(() => {
    setFilters({ search: debouncedSearch });
  }, [debouncedSearch, setFilters]);

  const setPage = useCallback((value: number) => {
    setQuery((prev) => (prev.page === value ? prev : { ...prev, page: value }));
  }, []);

  // Clic en encabezado: ascendente → descendente → sin orden.
  const toggleSort = useCallback(
    (key: ShipmentColumnKey) => {
      const current = filters.sort;
      setFilters({
        sort:
          current?.key !== key
            ? { key, direction: "asc" }
            : current.direction === "asc"
              ? { key, direction: "desc" }
              : null,
      });
    },
    [filters.sort, setFilters],
  );

  const resetFilters = useCallback(() => {
    setSearchText("");
    setQuery((prev) => ({
      filters: { ...DEFAULT_HISTORY_FILTERS, status: prev.filters.status },
      page: 1,
    }));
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
    searchText,
    setSearchText,
    toggleSort,
    loading,
    error,
    clearError: () => setError(null),
    reload,
  } as const;
}
