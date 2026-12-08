/** @format */

import { describe, expect, it } from "vitest";
import { searchShipments, sortShipments } from "./shipmentColumns";
import { TShipmentResponse } from "../hooks/useShipments";

const shipment = (
  id: number,
  cliente: string,
  deliver: string | null,
  extra: Partial<TShipmentResponse> = {},
): TShipmentResponse =>
  ({
    id,
    tracking_number: `MOCK-${id}`,
    customer_tracking: `92B000000${id}`,
    type_operation: "northbound",
    service_type: "trailer_53ft",
    cliente,
    origen: "Nuevo Laredo",
    destination: "Laredo TX",
    truck: `MK-00${id}`,
    assignation: `2026-11-0${id}`,
    trailer_number: `TRL${id}`,
    plates: "AB12",
    state: "TX",
    seal: "S1",
    events: deliver
      ? [{ category: "deliver", dateTime: deliver, notes: "Almacén" }]
      : [],
    ...extra,
  }) as TShipmentResponse;

const rows = [
  shipment(1, "Électrica", "2026-11-03T10:00:00"),
  shipment(2, "aduanas", null),
  shipment(3, "Carga", "2026-11-01T08:00:00", { cfdi_uuid: "FA9C5E63-6F51-420B-9A23-20526C225CF4" }),
];

describe("sortShipments", () => {
  it("ordena texto sin importar mayúsculas ni acentos", () => {
    const ids = sortShipments(rows, { key: "cliente", direction: "asc" }).map((s) => s.id);
    expect(ids).toEqual([2, 3, 1]);
  });

  it("ordena fechas por el valor real y deja vacíos al final en ambos sentidos", () => {
    expect(sortShipments(rows, { key: "deliver", direction: "asc" }).map((s) => s.id)).toEqual([3, 1, 2]);
    expect(sortShipments(rows, { key: "deliver", direction: "desc" }).map((s) => s.id)).toEqual([1, 3, 2]);
  });

  it("sin orden devuelve la lista tal cual", () => {
    expect(sortShipments(rows, null)).toBe(rows);
  });
});

describe("searchShipments", () => {
  it("busca sin acentos y con varias palabras", () => {
    expect(searchShipments(rows, "electrica mk-001").map((s) => s.id)).toEqual([1]);
  });

  it("encuentra por UUID de Carta Porte y por notas de eventos", () => {
    expect(searchShipments(rows, "fa9c5e63").map((s) => s.id)).toEqual([3]);
    expect(searchShipments(rows, "almacen").map((s) => s.id)).toEqual([1, 3]);
  });

  it("vacío no filtra", () => {
    expect(searchShipments(rows, "   ")).toBe(rows);
  });
});
