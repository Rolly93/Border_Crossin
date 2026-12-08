/** @format */

import { BaseApiService } from "@/components/service/BaseApiService";
import { TAssignResponse, TUnitRequest, TUnitRespose } from "../hook/useUnits";

export class ApiUnitService extends BaseApiService {
  constructor() {
    super("/unit");
  }

  async list(): Promise<TUnitRespose[]> {
<<<<<<< HEAD
    try {
      const { data } = await this.api.get<TUnitRespose[]>(
        `${this.resourcePath}/`,
      );

      return data;
    } catch (e: any) {
      console.log(e);
      throw e.message
    }
  }

  async create(input: TUnitRequest): Promise<TUnitRespose> {
    try {
      const { data } = await this.api.post<TUnitRespose>(
        `${this.resourcePath}/create`,
        input,
      );

      return data;
    } catch (e: any) {
      console.log(e.message);
      throw e.message
    }
=======
    const { data } = await this.api.get<TUnitRespose[]>(
      `${this.resourcePath}/`,
    );

    return data;
  }

  async create(input: TUnitRequest): Promise<TUnitRespose> {
    const { data } = await this.api.post<TUnitRespose>(
      `${this.resourcePath}/create`,
      input,
    );

    return data;
>>>>>>> feature/migrate-types-to-fastapi
  }

  async update(id: number, input: TUnitRequest): Promise<TUnitRespose> {


<<<<<<< HEAD
    try {
      const { data } = await this.api.put<TUnitRespose>(
        `${this.resourcePath}/update/${id}`,
        input,
      );
      return data;
    } catch (error: any) {
      console.log(error);
      throw error.message

    }
  }

  async assign(unitId: number, driverId: number): Promise<TAssignResponse> {
    try {
      const { data } = await this.api.post<TAssignResponse>(
        `${this.resourcePath}/${unitId}/assign`,
        { driverId },
      );
      return data;
    } catch (error: any) {
      console.log(error);
      throw error.message

    }
  }

  async release(unitId: number): Promise<void> {
    try {
      await this.api.post(`${this.resourcePath}/${unitId}/release`);

    } catch (error: any) {
      console.log(error);
      throw error.message
    }
  }

  async history(unitId: number): Promise<TAssignResponse[]> {
    try {
      const { data } = await this.api.get<TAssignResponse[]>(
        `${this.resourcePath}/${unitId}/history`,
      );
      return data;
    } catch (error: any) {
      console.log(error);
      throw error.message
    }
=======
    const { data } = await this.api.put<TUnitRespose>(
      `${this.resourcePath}/update/${id}`,
      input,
    );
    return data;
  }

  async assign(unitId: number, driverId: number): Promise<TAssignResponse> {
    const { data } = await this.api.post<TAssignResponse>(
      `${this.resourcePath}/${unitId}/assign`,
      { driverId },
    );
    return data;
  }

  async release(unitId: number): Promise<void> {
    await this.api.post(`${this.resourcePath}/${unitId}/release`);
  }

  async history(unitId: number): Promise<TAssignResponse[]> {
    const { data } = await this.api.get<TAssignResponse[]>(
      `${this.resourcePath}/${unitId}/history`,
    );
    return data;
>>>>>>> feature/migrate-types-to-fastapi
  }
}

export const unitService = new ApiUnitService();
