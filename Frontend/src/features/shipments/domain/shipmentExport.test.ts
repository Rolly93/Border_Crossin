/** @format */

import { describe, expect, it } from "vitest";
import i18n from "@/i18n";
import { exportFileName, shipmentExportTable } from "./shipmentExport";
import { SHIPMENT_COLUMNS } from "./shipmentColumns";
import { TShipmentResponse } from "../hooks/useShipments";

const base = {
  id: 1,
  tracking_number: "MOCK-1",
  customer_tracking: "92B0000001",
  type_operation: "northbound",
  service_type: "trailer_53ft",
  cliente: "Expeditors",
  origen: "Nuevo Laredo",
  destination: "Laredo TX",
  truck: "MK-001",
  assignation: "2026-11-01",
  trailer_number: "TRL1",
  events: [
    { category: "pick_up", dateTime: "2026-11-01T08:00:00", notes: null },
    { category: "deliver", dateTime: "2026-11-02T10:30:00", notes: "Almacén" },
  ],
} as unknown as TShipmentResponse;

describe("shipmentExportTable", () => {
  it("uses the table columns, in order, translated", async () => {
    await i18n.changeLanguage("en");
    const { header, rows } = shipmentExportTable([base], i18n.t);
    expect(header).toHaveLength(SHIPMENT_COLUMNS.length);
    expect(header[0]).toBe(i18n.t("shipment.table.trackingNumber"));
    expect(rows[0][0]).toBe("MOCK-1");
    expect(rows[0][6]).toBe("Export");

    await i18n.changeLanguage("es");
    const es = shipmentExportTable([base], i18n.t);
    expect(es.rows[0][6]).toBe("Exportación");
    expect(es.header[0]).not.toBe(header[0]);
  });

  it("fills events and leaves missing ones empty", () => {
    const { rows } = shipmentExportTable([base], i18n.t);
    const col = (key: string) => SHIPMENT_COLUMNS.findIndex((c) => c.key === key);
    expect(rows[0][col("pick_up")]).toMatch(/^01\/11\/26 08:00$/);
    expect(rows[0][col("deliver_notes")]).toBe("Almacén");
    expect(rows[0][col("clear_usa")]).toBe("");
    expect(rows[0][col("mex_notes")]).toBe("");
  });

  it("uses the first guide for consolidated shipments", () => {
    const consolidated = {
      ...base,
      service_type: "consolidated",
      trailer_number: null,
      consolidate_guide: [{ guide_number: "GUIA-9" }],
    } as unknown as TShipmentResponse;
    const { rows } = shipmentExportTable([consolidated], i18n.t);
    expect(rows[0][SHIPMENT_COLUMNS.findIndex((c) => c.key === "trailer")]).toBe("GUIA-9");
  });
});

describe("exportFileName", () => {
  it("builds a safe, dated name", () => {
    expect(exportFileName("historial", "Pendiente de entrega", new Date(2026, 11, 14))).toBe(
      "historial_pendiente_de_entrega_2026-12-14.xlsx",
    );
    expect(exportFileName("history", "Canceled", new Date(2026, 0, 5))).toBe(
      "history_canceled_2026-01-05.xlsx",
    );
  });
});
