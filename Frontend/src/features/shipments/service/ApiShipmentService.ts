/** @format */

import { BaseCrudApiService } from "@/components/service/BaseCrudApiService";
import { getErrorMessage, toApiError } from "@/components/utils/errorMessage";
import {
  TShipmentPaginate,
  TServiceType,
  TShipmentRequest,
  TShipmentResponse,
  TShipmentUpdate,
  TShipmentUpdateResponse,
} from "../hooks/useShipments";
<<<<<<< HEAD
=======
import { TShipmentHistoryFilters } from "../types/Shipment";
>>>>>>> feature/migrate-types-to-fastapi

// api.d.ts solo aporta tipos (no existen en runtime). El Record obliga a listar
// exactamente los service_type generados: si el backend agrega uno y se corre
// `generate:api`, esto deja de compilar hasta agregarlo.
const SERVICE_TYPE_TAGS_MAP: Record<TServiceType, true> = {
  trailer_53ft: true,
  consolidated: true,
};
// Tags de la unión discriminada por service_type que FastAPI mete en `loc`.
const SERVICE_TYPE_TAGS = Object.keys(SERVICE_TYPE_TAGS_MAP) as TServiceType[];

export class ApiShipmentService extends BaseCrudApiService<
  TShipmentResponse,
  TShipmentUpdate,
  TShipmentRequest,
  TShipmentUpdateResponse
> {
  constructor() {
    super("shipment");
  }

  override async insert(data: TShipmentRequest): Promise<TShipmentResponse> {
    try {
      const response = await this.api.post<TShipmentResponse>(
        `/${this.resourcePath}/create`,
        data,
      );
      return response.data;
    } catch (err) {
      throw toApiError(err, "No se pudo registrar el embarque", SERVICE_TYPE_TAGS);
    }
  }

  async getPaginated(
    page: number = 1,
    limit: number = 10,
  ): Promise<TShipmentPaginate> {
    try {
      const response = await this.api.get<TShipmentPaginate>(
        `/${this.resourcePath}/`,
        { params: { page, limit } },
      );
      return response.data;
    } catch (err) {
      throw new Error(
        getErrorMessage(err, "No se pudieron cargar los embarques"),
      );
    }
  }

<<<<<<< HEAD
=======
  // Backend: GET /shipment/history (los filtros vacíos no se envían).
  async getHistory(
    filters: TShipmentHistoryFilters,
    page: number = 1,
    limit: number = 20,
  ): Promise<TShipmentPaginate> {
    try {
      const response = await this.api.get<TShipmentPaginate>(
        `/${this.resourcePath}/history`,
        {
          params: {
            status: filters.status,
            date_from: filters.dateFrom ?? undefined,
            date_to: filters.dateTo ?? undefined,
            client_id: filters.clientId ?? undefined,
            type_operation: filters.typeOperation ?? undefined,
            q: filters.search.trim() || undefined,
            sort_by: filters.sort?.key,
            sort_dir: filters.sort?.direction,
            page,
            limit,
          },
        },
      );
      return response.data;
    } catch (err) {
      throw new Error(
        getErrorMessage(err, "No se pudo cargar el historial de embarques"),
      );
    }
  }

>>>>>>> feature/migrate-types-to-fastapi
  // Backend: PUT /shipment/{id}/update
  override async update(
    id: number,
    data: TShipmentUpdate,
  ): Promise<TShipmentUpdateResponse> {
    try {
      // El formulario rellena las 9 categorías; las vacías no son eventos y el
      // backend las rechaza (dateTime es obligatorio).
      const payload = {
        ...data,
        events: (data.events ?? []).filter((e) => Boolean(e.dateTime)),
      };
      const response = await this.api.put<TShipmentUpdateResponse>(
        `/${this.resourcePath}/${id}/update`,
        payload,
      );
      return response.data;
    } catch (err) {
      throw toApiError(err, "No se pudo actualizar el embarque", SERVICE_TYPE_TAGS);
    }
  }

<<<<<<< HEAD
  // Backend: PATCH /shipment/{id}/delete
  async delete(id: number): Promise<TShipmentResponse> {
    try {
      const response = await this.api.patch<TShipmentResponse>(
        `/${this.resourcePath}/${id}/delete`,
      );
      return response.data;
    } catch (err) {
      throw new Error(getErrorMessage(err, "No se pudo eliminar el embarque"));
    }
  }
=======
  // Backend: PATCH /shipment/{id}/delete. Cancela (no borra) y exige el motivo.
  async cancel(id: number, reason: string): Promise<void> {
    try {
      await this.api.patch(`/${this.resourcePath}/${id}/delete`, { reason });
    } catch (err) {
      throw toApiError(err, "No se pudo cancelar el embarque");
    }
  }

  // Un embarque no se borra: se cancela con motivo (ver cancel).
  override async delete(): Promise<TShipmentResponse> {
    throw new Error("Usa cancel(id, motivo) para cancelar un embarque");
  }
>>>>>>> feature/migrate-types-to-fastapi
}
