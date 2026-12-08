/** @format */

import { useCallback } from "react";

import { employeeService } from "../service/EmployeeService";
import { usePaginatedList } from "@/components/hook/usePaginaterList";

import { components } from "@/types/api";
export type TEmployeeCreateUnion =
  | components["schemas"]["EmployeeUserRequest"]
  | components["schemas"]["EmployeeDriverRequest"];

export type TEmployeeCreateUnionResponse =
  | components["schemas"]["EmployeeUserResponse"]
  | components["schemas"]["EmployeeDriverResponse"];

// Empleado existente que abre el formulario (respuesta de GET /employees/{id}):
// trae los campos de usuario o los de operador según employeeType.
export type TEmployeeAllRequest = Partial<
  Omit<components["schemas"]["EmployeeUserResponse"], "employeeType">
> &
  Partial<Omit<components["schemas"]["EmployeeDriverResponse"], "employeeType">> & {
    employeeType?: components["schemas"]["CargoTypeEnum"];
  };
export type TEmployeeUserRequest = components["schemas"]["EmployeeUserRequest"];
export type TEmployeeUserResponse =
  components["schemas"]["EmployeeUserResponse"];
export type TEmployeeDriverResponse =
  components["schemas"]["EmployeeDriverResponse"];
export type TEmployeeDriverRequest =
  components["schemas"]["EmployeeDriverRequest"];
export type TEmployeeType = components["schemas"]["CargoTypeEnum"];
export type TEmployeeBaseRequest =
  components["schemas"]["EmployeeBaseResponse"];
export type TEmployeeBaseResponse =
  components["schemas"]["EmployeeBaseResponse"];

export type TPaginatedEmployeeResponse =
  components["schemas"]["PaginatedEmployeeResponse"];
export type TOperatorOption = components["schemas"]["OperatorOptionResponse"];

export function useEmployee() {
  const fetchFn = useCallback(
    (page: number, size: number) => employeeService.getPaginated(page, size),
    [],
  );

  const {
    data: employeeData,
    setData: setEmployeeData,
    loading,
    error,
    hasMore,
    setError,
<<<<<<< HEAD
    fetchNextPage,
    setLoading,
=======
    fetchPage,
    fetchNextPage,
>>>>>>> feature/migrate-types-to-fastapi
  } = usePaginatedList<TEmployeeBaseResponse>(fetchFn);

  const updateEmployee = async (
    id: number,
    updatedData: TEmployeeCreateUnionResponse,
  ): Promise<TEmployeeCreateUnionResponse> => {
    const updated = await employeeService.update(id, updatedData);
<<<<<<< HEAD
    setEmployeeData((prev) => prev.map((c) => (c.id === id ? updated : c)));
=======
    setEmployeeData((prev) => prev.map((c) => (c.id === id ? { ...c, ...updated } : c)));
>>>>>>> feature/migrate-types-to-fastapi
    return updated;
  };

  const getEmployeeData = async (
    id: number,
    cargoType: TEmployeeType,
  ): Promise<TEmployeeCreateUnionResponse> => {
    const employeeData = await employeeService.getEmployee(id, cargoType);
    return employeeData as TEmployeeCreateUnionResponse;
  };

  const deleteEmployee = async (
    id: number,
  ): Promise<TEmployeeCreateUnionResponse> => {
    const data = await employeeService.delete(id);
    setEmployeeData((prev) => prev.filter((c) => c.id !== data.id));
    return data;
  };

  const createEmployeeAccount = async (
    payload: TEmployeeCreateUnion,
  ): Promise<TEmployeeCreateUnionResponse> => {
<<<<<<< HEAD
    setLoading(true);
    setError(null);
    try {
      const created = await employeeService.createEmployee(payload);
      setEmployeeData((prev) => [created, ...prev]);
      return created;
    } catch (e: any) {
      setError(e.message);
      throw e;
    } finally {
      setLoading(false);
    }
=======
    // El error sube al formulario; `error` es solo de la lista.
    const created = await employeeService.createEmployee(payload);
    setEmployeeData((prev) => [created, ...prev]);
    return created;
>>>>>>> feature/migrate-types-to-fastapi
  };

  return {
    employeeData,
    loading,
    error,
    hasMore,
    createEmployeeAccount,
<<<<<<< HEAD
=======
    fetchPage,
>>>>>>> feature/migrate-types-to-fastapi
    fetchNextPage,
    setError,
    updateEmployee,
    deleteEmployee,
    getEmployeeData,
  } as const;
}
