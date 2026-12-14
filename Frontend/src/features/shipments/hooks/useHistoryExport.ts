/** @format */

import { useCallback, useState } from "react";
import { useTranslation } from "react-i18next";
import { notify } from "@/components/utils/notifications";
import { shipmentService } from "@/features/shipments/service/shipmentService";
import { exportFileName, shipmentExportTable } from "../domain/shipmentExport";
import { TShipmentHistoryFilters } from "../types/Shipment";
import { TShipmentResponse } from "./useShipments";

/** El backend entrega hasta 100 por página. */
const EXPORT_PAGE_SIZE = 100;
/** Tope para no colgar el navegador ni el servidor con un archivo enorme. */
export const EXPORT_MAX_ROWS = 10_000;

/**
 * Descarga a Excel todo el historial que cumple los filtros y la búsqueda
 * actuales (no solo la página visible), en el orden elegido en la tabla.
 */
export function useHistoryExport(filters: TShipmentHistoryFilters) {
  const { t } = useTranslation();
  const [progress, setProgress] = useState<{ done: number; total: number } | null>(null);

  const exportExcel = useCallback(async () => {
    setProgress({ done: 0, total: 0 });
    try {
      const rows: TShipmentResponse[] = [];
      let total = 0;
      for (let page = 1; ; page++) {
        const response = await shipmentService.getHistory(filters, page, EXPORT_PAGE_SIZE);
        total = response.totalRecords;
        rows.push(...response.data);
        setProgress({ done: Math.min(rows.length, total), total });
        if (
          response.data.length < EXPORT_PAGE_SIZE ||
          rows.length >= Math.min(total, EXPORT_MAX_ROWS)
        ) {
          break;
        }
      }
      if (rows.length === 0) {
        notify.warning(t("history.export.empty"));
        return;
      }
      const shipments = rows.slice(0, EXPORT_MAX_ROWS);
      const { header, rows: data, widths } = shipmentExportTable(shipments, t);
      const status = t(`history.status.${filters.status}`);

      // La librería se carga solo al exportar (no pesa en la carga de la app).
      const { default: writeXlsxFile } = await import("write-excel-file/browser");
      await writeXlsxFile(
        [
          header.map((value) => ({ value, fontWeight: "bold" as const })),
          ...data.map((row) => row.map((value) => ({ value }))),
        ],
        {
          sheet: status.slice(0, 31),
          columns: widths.map((width) => ({ width })),
          stickyRowsCount: 1,
          // Rango explícito: `autoFilter: true` falla con "Column count unknown".
          autoFilter: {
            from: { row: 1, column: 1 },
            to: { row: data.length + 1, column: header.length },
          },
        },
        // Sin Web Worker: fflate crea uno desde un Blob y en algunos entornos
        // (servidor de desarrollo, WebView2) la promesa nunca termina.
        { worker: false },
      ).toFile(exportFileName(t("history.export.fileName"), status));

      if (total > shipments.length) {
        notify.warning(t("history.export.limited", { max: shipments.length, total }));
      } else {
        notify.success(t("history.export.done", { count: shipments.length }));
      }
    } catch (err) {
      notify.error(err instanceof Error && err.message ? err.message : t("history.export.failed"));
    } finally {
      setProgress(null);
    }
  }, [filters, t]);

  return { exportExcel, exporting: progress !== null, progress } as const;
}
