/** @format */

import { useCallback, useDeferredValue, useEffect, useMemo, useState } from "react";
import { CellValue, nextSort, searchRows, sortRows, SortState } from "./tableView";

interface TableViewOptions<T, K extends string> {
  /** Valor con el que se ordena cada columna (dato crudo: fechas ISO, números). */
  sortValues: Record<K, (row: T) => CellValue>;
  /** Campos donde se busca el texto. */
  searchFields: (row: T) => CellValue[];
}

/**
 * Búsqueda + orden en el navegador sobre filas ya cargadas.
 * `active` indica que hay búsqueda u orden (útil para cargar el resto de páginas).
 */
export function useTableView<T, K extends string>(
  rows: T[],
  { sortValues, searchFields }: TableViewOptions<T, K>,
) {
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState<SortState<K> | null>(null);
  // Escribir no espera a filtrar listas largas.
  const deferredSearch = useDeferredValue(search);

  const toggleSort = useCallback((key: K) => setSort((current) => nextSort(current, key)), []);

  const visibleRows = useMemo(
    () =>
      sortRows(searchRows(rows, deferredSearch, searchFields), sort, (row, key) =>
        sortValues[key](row),
      ),
    // Cada tabla pasa sortValues/searchFields como constantes de módulo.
    [rows, deferredSearch, sort, sortValues, searchFields],
  );

  return {
    search,
    setSearch,
    sort,
    toggleSort,
    rows: visibleRows,
    searching: search.trim().length > 0,
    active: search.trim().length > 0 || sort !== null,
  } as const;
}

interface PagedSource {
  hasMore: boolean;
  loading: boolean;
  error: string | null;
  fetchNextPage: () => void;
}

/**
 * Tablas con scroll infinito: mientras se busca u ordena, trae las páginas que
 * faltan para que el resultado abarque todo y no solo lo ya cargado.
 *
 * Devuelve `true` mientras faltan páginas: la tabla muestra skeleton en lugar
 * de filas que se reacomodan con cada página que llega. Si una página falla
 * deja de esperar y se ven las filas ya cargadas (con el error arriba).
 */
export function useLoadRemainingPages(
  active: boolean,
  { hasMore, loading, error, fetchNextPage }: PagedSource,
): boolean {
  useEffect(() => {
    if (active && hasMore && !loading && !error) {
      fetchNextPage();
    }
  }, [active, hasMore, loading, error, fetchNextPage]);

  return active && hasMore && !error;
}
