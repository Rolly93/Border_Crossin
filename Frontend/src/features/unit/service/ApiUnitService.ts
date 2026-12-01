/** @format */

import { BaseApiService } from "@/components/service/BaseApiService";
import { TAssignResponse, TUnitRequest, TUnitRespose } from "../hook/useUnits";

export class ApiUnitService extends BaseApiService {
  constructor() {
    super("/unit");
  }

  async list(): Promise<TUnitRespose[]> {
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
  }

  async update(id: number, input: TUnitRequest): Promise<TUnitRespose> {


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
  }
}

export const unitService = new ApiUnitService();
