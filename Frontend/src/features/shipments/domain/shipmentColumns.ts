/** @format */

import { components } from "@/types/api";
import { searchRows, sortRows, SortState } from "@/components/table/tableView";
import { TEventCategory, TShipmentResponse } from "../hooks/useShipments";

/**
 * Columnas de la tabla de embarques (mismo orden que ShipmentRow).
 *
 * El historial ordena y busca en el backend (GET /shipment/history); el
 * dashboard (embarques activos, ya cargados) usa sortShipments/searchShipments
 * en el navegador, igual que los mocks (VITE_USE_MOCK). `sortValue` usa el
 * dato crudo (fechas ISO).
 */
// Las mismas llaves que acepta el backend en sort_by: si cambian allá y se
// regenera api.d.ts, esto deja de compilar.
export type ShipmentColumnKey = components["schemas"]["HistorySortField"];

export interface ShipmentColumn {
  key: ShipmentColumnKey;
  /** Texto fijo o llave de traducción (i18n). */
  label: string;
  i18n?: boolean;
  width: number;
  sortValue: (s: TShipmentResponse) => string;
}

const event = (s: TShipmentResponse, category: TEventCategory) =>
  s.events?.find((e) => e.category === category);
const eventDate = (category: TEventCategory) => (s: TShipmentResponse) =>
  event(s, category)?.dateTime ?? "";
const eventNotes = (category: TEventCategory) => (s: TShipmentResponse) =>
  event(s, category)?.notes ?? "";

export const trailerOrGuide = (s: TShipmentResponse): string =>
  s.service_type === "consolidated"
    ? (s.consolidate_guide?.[0]?.guide_number ?? "")
    : (s.trailer_number ?? "");

export const SHIPMENT_COLUMNS: ShipmentColumn[] = [
  { key: "tracking_number", label: "shipment.table.trackingNumber", i18n: true, width: 100, sortValue: (s) => s.tracking_number },
  { key: "customer_tracking", label: "shipment.table.customer_tracking", i18n: true, width: 130, sortValue: (s) => s.customer_tracking },
  { key: "trailer", label: "shipment.table.trailer", i18n: true, width: 120, sortValue: trailerOrGuide },
  { key: "cliente", label: "shipment.table.cliente", i18n: true, width: 120, sortValue: (s) => s.cliente ?? "" },
  { key: "truck", label: "shipment.table.truck", i18n: true, width: 100, sortValue: (s) => s.truck ?? "" },
  { key: "assignation", label: "shipments.columns.assignation", i18n: true, width: 180, sortValue: (s) => s.assignation ?? "" },
  { key: "type_operation", label: "shipment.table.operation_type", i18n: true, width: 140, sortValue: (s) => s.type_operation },
  { key: "origen", label: "shipment.table.origen", i18n: true, width: 160, sortValue: (s) => s.origen },
  { key: "destination", label: "shipment.table.destination", i18n: true, width: 160, sortValue: (s) => s.destination },
  { key: "pick_up", label: "shipment.table.pick_up", i18n: true, width: 140, sortValue: eventDate("pick_up") },
  { key: "departure", label: "shipments.columns.departure", i18n: true, width: 140, sortValue: eventDate("departure") },
  { key: "clear_mex", label: "shipment.table.clear_mex", i18n: true, width: 140, sortValue: eventDate("clear_mex") },
  { key: "mex_inspeccion", label: "shipments.columns.mexRed", i18n: true, width: 140, sortValue: eventDate("mex_inspeccion") },
  { key: "mex_notes", label: "shipments.columns.mexNotes", i18n: true, width: 140, sortValue: eventNotes("mex_inspeccion") },
  { key: "clear_usa", label: "shipment.table.clear_usa", i18n: true, width: 140, sortValue: eventDate("clear_usa") },
  { key: "usa_inspeccion", label: "shipments.columns.usaRed", i18n: true, width: 140, sortValue: eventDate("usa_inspeccion") },
  { key: "usa_notes", label: "shipments.columns.usaNotes", i18n: true, width: 140, sortValue: eventNotes("usa_inspeccion") },
  { key: "deliver", label: "shipment.table.deliver", i18n: true, width: 140, sortValue: eventDate("deliver") },
  { key: "deliver_notes", label: "shipment.table.recive", i18n: true, width: 140, sortValue: eventNotes("deliver") },
];

export type SortDirection = components["schemas"]["SortDirection"];
export type ShipmentSort = SortState<ShipmentColumnKey>;

/** Valor de orden por columna (para useTableView y sortShipments). */
export const SHIPMENT_SORT_VALUES = Object.fromEntries(
  SHIPMENT_COLUMNS.map((c) => [c.key, c.sortValue]),
) as Record<ShipmentColumnKey, (s: TShipmentResponse) => string>;

const sortValueOf = (s: TShipmentResponse, key: ShipmentColumnKey) =>
  SHIPMENT_SORT_VALUES[key](s);

/** Ordena en el navegador; los vacíos siempre al final. */
export function sortShipments(
  shipments: TShipmentResponse[],
  sort: ShipmentSort | null,
): TShipmentResponse[] {
  return sortRows(shipments, sort, sortValueOf);
}

/** Datos visibles del embarque donde se busca. */
export const shipmentSearchFields = (s: TShipmentResponse) => [
  s.tracking_number,
  s.customer_tracking,
  trailerOrGuide(s),
  ...(s.service_type === "consolidated"
    ? (s.consolidate_guide ?? []).map((g) => g.guide_number)
    : [s.plates, s.seal]),
  s.cliente,
  s.truck,
  s.origen,
  s.destination,
  s.type_operation,
  s.cfdi_uuid,
  s.cancel_reason,
  ...(s.events ?? []).map((e) => e.notes),
];

/** Todas las palabras deben aparecer (cualquier orden, sin distinguir acentos). */
export function searchShipments(
  shipments: TShipmentResponse[],
  query: string,
): TShipmentResponse[] {
  return searchRows(shipments, query, shipmentSearchFields);
}
