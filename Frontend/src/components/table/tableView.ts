/** @format */

/**
 * Orden y búsqueda en el navegador para tablas cuyos datos ya están cargados
 * (catálogos: clientes, empleados, unidades, SFTP, dashboard). El historial de
 * embarques no usa esto: ordena y busca en el backend.
 */

export type SortDirection = "asc" | "desc";

export interface SortState<K extends string> {
  key: K;
  direction: SortDirection;
}

export type CellValue = string | number | boolean | null | undefined;

/** Clic en un encabezado: ascendente → descendente → sin orden. */
export function nextSort<K extends string>(
  current: SortState<K> | null,
  key: K,
): SortState<K> | null {
  if (current?.key !== key) {
    return { key, direction: "asc" };
  }
  return current.direction === "asc" ? { key, direction: "desc" } : null;
}

const collator = new Intl.Collator("es", { numeric: true, sensitivity: "base" });

const isEmpty = (value: CellValue) => value === null || value === undefined || value === "";

function compareValues(a: CellValue, b: CellValue): number {
  if (typeof a === "number" && typeof b === "number") {
    return a - b;
  }
  if (typeof a === "boolean" && typeof b === "boolean") {
    return Number(a) - Number(b);
  }
  return collator.compare(String(a), String(b));
}

/** Ordena sin mutar; los vacíos siempre al final (en ambas direcciones). */
export function sortRows<T, K extends string>(
  rows: T[],
  sort: SortState<K> | null,
  getValue: (row: T, key: K) => CellValue,
): T[] {
  if (!sort) {
    return rows;
  }
  const factor = sort.direction === "asc" ? 1 : -1;
  return [...rows].sort((ra, rb) => {
    const a = getValue(ra, sort.key);
    const b = getValue(rb, sort.key);
    if (isEmpty(a) || isEmpty(b)) {
      return isEmpty(a) === isEmpty(b) ? 0 : isEmpty(a) ? 1 : -1;
    }
    return compareValues(a, b) * factor;
  });
}

/** Minúsculas y sin acentos, para comparar texto escrito por el usuario. */
export const normalizeText = (value: string) =>
  value
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase();

/** Cada palabra buscada debe aparecer en alguno de los campos (cualquier orden). */
export function searchRows<T>(rows: T[], query: string, fields: (row: T) => CellValue[]): T[] {
  const terms = normalizeText(query).trim().split(/\s+/).filter(Boolean);
  if (terms.length === 0) {
    return rows;
  }
  return rows.filter((row) => {
    const haystack = normalizeText(
      fields(row)
        .filter((v) => !isEmpty(v) && typeof v !== "boolean")
        .join(" "),
    );
    return terms.every((term) => haystack.includes(term));
  });
}
