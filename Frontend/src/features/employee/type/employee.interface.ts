/** @format */

import {
  IBaseService,
} from "@/components/service/IBaseService";
import {
  TEmployeeCreateUnion,
  TEmployeeCreateUnionResponse,
  TEmployeeType,
  TOperatorOption,
  TPaginatedEmployeeResponse,
} from "../hook/useEmployee";



export interface EmployeeFormProps {
  onSuccess?: () => void;
  onSetRfc?: (rfc: string) => void;
  onClose?: () => void;
  employee?: TEmployeeCreateUnion;
}

export type IOperatorOption = TOperatorOption;

export interface IEmployeeService extends IBaseService<
  TEmployeeCreateUnionResponse,
  TEmployeeCreateUnion,
  TEmployeeCreateUnion
> {
  getPaginated(
    page: number,
    limit: number,
  ): Promise<TPaginatedEmployeeResponse>;
  getOperators(): Promise<TOperatorOption[]>;

  createEmployee(
    data: TEmployeeCreateUnion,
  ): Promise<TEmployeeCreateUnionResponse>;

  getEmployee<T extends TEmployeeType>(
    id: number,
    cargoType: T,
  ): Promise<TEmployeeCreateUnion>;
}
