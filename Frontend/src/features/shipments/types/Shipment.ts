/** @format */

import { IBaseService } from "@/components/service/IBaseService";
<<<<<<< HEAD
=======
import { components } from "@/types/api";
import { ShipmentSort } from "../domain/shipmentColumns";
>>>>>>> feature/migrate-types-to-fastapi
import {
  TShipmentResponse,
  TShipmentUpdate,
  TShipmentRequest,
  TEventCategory,
  TConsolidateGuideItemResponse,
  TShipmentPaginate,
  TShipmentUpdateResponse,
  TTypeOperation,
  TServiceType,
} from "../hooks/useShipments";

export interface EventFieldConfig {
  key: TEventCategory;
  showNotes?: boolean;
  maxNotesLength?: number;
  notesLable?: string;
}

export interface TShipmentCreateFormValues {
  tracking_number: string;
  customer_tracking: string;
  type_operation: TTypeOperation;
  service_type: TServiceType;
  cliente: string;
  truck: string;
  trailer_number: string;
  seal: string;
  plates: string;
  state: string;
  consolidate_guide: TConsolidateGuideItemResponse[];
  origen: string;
  destination: string;
<<<<<<< HEAD
=======
  /** UUID de la Carta Porte (opcional); "" = sin UUID. */
  cfdi_uuid: string;
}

/** Historial: entregados (por defecto), pendientes de entrega o cancelados. */
export type THistoryStatus = components["schemas"]["HistoryStatus"];

/** Filtros del historial. Las fechas viajan como "YYYY-MM-DD" (día de asignación). */
export interface TShipmentHistoryFilters {
  status: THistoryStatus;
  dateFrom: string | null;
  dateTo: string | null;
  clientId: number | null;
  typeOperation: TTypeOperation | null;
  /** Texto a buscar en todo el historial ("" = sin búsqueda). */
  search: string;
  /** Orden por columna (null = más recientes primero). */
  sort: ShipmentSort | null;
>>>>>>> feature/migrate-types-to-fastapi
}

export interface IShipmentService extends IBaseService<
  TShipmentResponse,
  TShipmentUpdate,
  TShipmentRequest,
  TShipmentUpdateResponse
> {
  insert(data: TShipmentRequest): Promise<TShipmentResponse>;
  getPaginated(page: number, limit: number): Promise<TShipmentPaginate>;
<<<<<<< HEAD
  update(id: number, data: TShipmentUpdate): Promise<TShipmentUpdateResponse>;
  delete(id: number): Promise<TShipmentResponse>;
=======
  getHistory(
    filters: TShipmentHistoryFilters,
    page: number,
    limit: number,
  ): Promise<TShipmentPaginate>;
  update(id: number, data: TShipmentUpdate): Promise<TShipmentUpdateResponse>;
  delete(id: number): Promise<TShipmentResponse>;
  cancel(id: number, reason: string): Promise<void>;
>>>>>>> feature/migrate-types-to-fastapi
}
