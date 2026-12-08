/** @format */

import { BaseCrudApiService } from "@/components/service/BaseCrudApiService";
import { IClientService } from "../types/IClientService";
import {
  TClientMetricsResponse,
  TClientOption,
  TClientReferenceRule,
  TClientRequest,
  TClientResponse,
  TPaginatedClientResponse,
} from "../hooks/useClients";

export class ApiClientService
  extends BaseCrudApiService<
    TClientResponse,
    TClientRequest,
    TClientRequest
  >
  implements IClientService {
  constructor() {
    super("client");
  }

  override async getAll(): Promise<TClientResponse[]> {
<<<<<<< HEAD
    try {
      const response = await this.api.get<TClientResponse[]>(
        `/${this.resourcePath}/all`,
      );

      return response.data;
    } catch (error: any) {
      console.log(error);
      throw error.message;
    }
  }

  async getByOperation(operation: string): Promise<TClientOption[]> {
    try {
      const response = await this.api.get<TClientOption[]>(
        `/${this.resourcePath}/by-operation`,
        { params: { operation_type: operation } },
      );
      return response.data;
    } catch (error: any) {
      throw error.message;
    }
  }

  async getReferenceRules(clientId: number): Promise<TClientReferenceRule[]> {
    try {
      const response = await this.api.get<TClientReferenceRule[]>(
        `/${this.resourcePath}/${clientId}/reference-rules`,
      );
      return response.data;
    } catch (error: any) {
      throw error.message;
    }
=======
    const response = await this.api.get<TClientResponse[]>(
      `/${this.resourcePath}/all`,
    );

    return response.data;
  }

  async getByOperation(operation: string): Promise<TClientOption[]> {
    const response = await this.api.get<TClientOption[]>(
      `/${this.resourcePath}/by-operation`,
      { params: { operation_type: operation } },
    );
    return response.data;
  }

  async getReferenceRules(clientId: number): Promise<TClientReferenceRule[]> {
    const response = await this.api.get<TClientReferenceRule[]>(
      `/${this.resourcePath}/${clientId}/reference-rules`,
    );
    return response.data;
>>>>>>> feature/migrate-types-to-fastapi
  }

  async getOptions(): Promise<TClientOption[]> {
    const response = await this.api.get<TClientOption[]>(
      `/${this.resourcePath}/all`,
    );
    return response.data;
  }

<<<<<<< HEAD
  async active(id: number): Promise<TClientResponse> {
    try {
      const response = await this.api.put<TClientResponse>(
        `/${this.resourcePath}/reactive/${id}`,
      );

      return response.data;
    } catch (error: any) {
      throw error.message;
    }
  }
  async getMetrics(): Promise<TClientMetricsResponse> {
    try {
      const response = await this.api.get<TClientMetricsResponse>(
        `${this.resourcePath}/metrics`,
      );

      return response.data;
    } catch (error: any) {
      console.log(error);

      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        error.message ||
        "Failed to fetch metrics";

      throw new Error(errorMessage);
    }
=======
  override async delete(id: number): Promise<TClientResponse> {
    const response = await this.api.delete<TClientResponse>(
      `/${this.resourcePath}/delete/${id}`,
    );
    return response.data;
  }

  async active(id: number): Promise<TClientResponse> {
    const response = await this.api.put<TClientResponse>(
      `/${this.resourcePath}/reactive/${id}`,
    );

    return response.data;
  }
  async getMetrics(): Promise<TClientMetricsResponse> {
    const response = await this.api.get<TClientMetricsResponse>(
      `${this.resourcePath}/metrics`,
    );

    return response.data;
>>>>>>> feature/migrate-types-to-fastapi
  }

  async getPaginated(
    page: number = 1,
    limit: number = 10,
  ): Promise<TPaginatedClientResponse> {
<<<<<<< HEAD
    try {
      const response = await this.api.get<TPaginatedClientResponse>(
        `${this.resourcePath}`,
        { params: { page: page, limit: limit } },
      );

      return response.data;
    } catch (error: any) {
      throw error.message;
    }
=======
    const response = await this.api.get<TPaginatedClientResponse>(
      `/${this.resourcePath}/`,
      { params: { page: page, limit: limit } },
    );

    return response.data;
>>>>>>> feature/migrate-types-to-fastapi
  }
}
