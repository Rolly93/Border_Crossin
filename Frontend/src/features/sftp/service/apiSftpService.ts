/** @format */

import { BaseCrudApiService } from "@/components/service/BaseCrudApiService";
import {
  ISftpConfiguration,
  ISftpSend,
  SftpSendFilters,
} from "@/features/clients/types/Cliente";
import { ISftpTestResult } from "../types/ISftpSend";
import { getErrorMessage } from "@/components/utils/errorMessage";

export class ApiSftpService extends BaseCrudApiService<
  ISftpConfiguration,
  Partial<ISftpConfiguration>
> {
  constructor() {
    super("sftp");
  }

  async getConnection(clientId: number): Promise<ISftpConfiguration | null> {
<<<<<<< HEAD
    try {
      const response = await this.api.get<ISftpConfiguration | null>(
        `/${this.resourcePath}/connection`,
        { params: { client_id: clientId } },
      );
      return response.data;
    } catch (error: any) {
      throw error.message;
    }
=======
    const response = await this.api.get<ISftpConfiguration | null>(
      `/${this.resourcePath}/connection`,
      { params: { client_id: clientId } },
    );
    return response.data;
>>>>>>> feature/migrate-types-to-fastapi
  }

  async update(
    id: number,
    data: Partial<ISftpConfiguration>,
  ): Promise<ISftpConfiguration> {
<<<<<<< HEAD
    try {
      const response = await this.api.put<ISftpConfiguration>(
        `/${this.resourcePath}/update/${id}`,
        data,
      );
      return response.data;
    } catch (error: any) {
      throw error.message;
    }
  }

  async listSends(filters?: SftpSendFilters): Promise<ISftpSend[]> {
    try {
      const params: Record<string, string | number> = {};
      if (filters?.client_id) {
        params.client_id = filters.client_id;
      }
      if (filters?.reference) {
        params.reference = filters.reference;
      }
      if (filters?.status) {
        params.status = filters.status;
      }

      const response = await this.api.get<ISftpSend[]>(
        `/${this.resourcePath}/sends`,
        { params },
      );
      return response.data;
    } catch (error: any) {
      throw error.message;
    }
=======
    const response = await this.api.put<ISftpConfiguration>(
      `/${this.resourcePath}/update/${id}`,
      data,
    );
    return response.data;
  }

  async listSends(filters?: SftpSendFilters): Promise<ISftpSend[]> {
    const params: Record<string, string | number> = {};
    if (filters?.client_id) {
      params.client_id = filters.client_id;
    }
    if (filters?.reference) {
      params.reference = filters.reference;
    }
    if (filters?.status) {
      params.status = filters.status;
    }

    const response = await this.api.get<ISftpSend[]>(
      `/${this.resourcePath}/sends`,
      { params },
    );
    return response.data;
>>>>>>> feature/migrate-types-to-fastapi
  }

  // Backend: POST /sftp/test/{id}. La primera prueba exitosa guarda la llave del servidor.
  async testConnection(id: number): Promise<ISftpTestResult> {
    try {
      const response = await this.api.post<ISftpTestResult>(
        `/${this.resourcePath}/test/${id}`,
      );
      return response.data;
    } catch (error) {
      throw new Error(getErrorMessage(error, "No se pudo probar la conexión"));
    }
  }

  async resend(sendIds: number[]): Promise<ISftpSend[]> {
<<<<<<< HEAD
    try {
      const response = await this.api.post<ISftpSend[]>(
        `/${this.resourcePath}/resend`,
        { send_ids: sendIds },
      );
      return response.data;
    } catch (error: any) {
      throw error.message;
    }
=======
    const response = await this.api.post<ISftpSend[]>(
      `/${this.resourcePath}/resend`,
      { send_ids: sendIds },
    );
    return response.data;
>>>>>>> feature/migrate-types-to-fastapi
  }
}
