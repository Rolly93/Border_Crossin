/** @format */

import type { TFunction } from "i18next";
import { ShipmentModel } from "./shipmentModel";
import { SHIPMENT_COLUMNS, ShipmentColumnKey } from "./shipmentColumns";
import { TShipmentResponse } from "../hooks/useShipments";

/**
 * Filas para el Excel del historial: mismas columnas, orden y encabezados que
 * la tabla (SHIPMENT_COLUMNS), en el idioma elegido. Una celda vacía en vez de
 * "--" para que Excel filtre y ordene bien.
 */
const blank = (value: string | null | undefined) =>
  !value || value === "--" ? "" : value;

const CELL: Record<ShipmentColumnKey, (m: ShipmentModel, t: TFunction) => string> = {
  tracking_number: (m) => m.data.tracking_number,
  customer_tracking: (m) => m.data.customer_tracking,
  trailer: (m) =>
    m.data.service_type === "consolidated"
      ? (m.data.consolidate_guide?.[0]?.guide_number ?? "")
      : (m.data.trailer_number ?? ""),
  cliente: (m) => m.data.cliente ?? "",
  truck: (m) => m.data.truck ?? "",
  assignation: (m) => m.data.assignation ?? "",
  type_operation: (m, t) => t(`shipments.operations.${m.data.type_operation}`),
  origen: (m) => m.data.origen,
  destination: (m) => m.data.destination,
  pick_up: (m) => m.getEventDate("pick_up"),
  departure: (m) => m.getEventDate("departure"),
  clear_mex: (m) => m.getEventDate("clear_mex"),
  mex_inspeccion: (m) => m.getEventDate("mex_inspeccion"),
  mex_notes: (m) => m.getNotes("mex_inspeccion"),
  clear_usa: (m) => m.getEventDate("clear_usa"),
  usa_inspeccion: (m) => m.getEventDate("usa_inspeccion"),
  usa_notes: (m) => m.getNotes("usa_inspeccion"),
  deliver: (m) => m.getEventDate("deliver"),
  deliver_notes: (m) => m.getNotes("deliver"),
};

export interface ExportTable {
  header: string[];
  rows: string[][];
  /** Ancho sugerido por columna (caracteres), según el texto más largo. */
  widths: number[];
}

export function shipmentExportTable(
  shipments: TShipmentResponse[],
  t: TFunction,
): ExportTable {
  const header = SHIPMENT_COLUMNS.map((c) => (c.i18n ? t(c.label) : c.label));
  const rows = shipments.map((shipment) => {
    const model = new ShipmentModel(shipment);
    return SHIPMENT_COLUMNS.map((c) => blank(CELL[c.key](model, t)));
  });
  const widths = header.map((title, i) =>
    Math.min(50, Math.max(title.length, ...rows.map((r) => r[i].length)) + 2),
  );
  return { header, rows, widths };
}

/** historial_entregados_2026-12-14.xlsx (sin acentos ni espacios). */
export function exportFileName(prefix: string, status: string, today = new Date()): string {
  const day = [
    today.getFullYear(),
    String(today.getMonth() + 1).padStart(2, "0"),
    String(today.getDate()).padStart(2, "0"),
  ].join("-");
  const slug = (text: string) =>
    text
      .normalize("NFD")
      .replace(/[̀-ͯ]/g, "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_|_$/g, "");
  return `${slug(prefix)}_${slug(status)}_${day}.xlsx`;
}
