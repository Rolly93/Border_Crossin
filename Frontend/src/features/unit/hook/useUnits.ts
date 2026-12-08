/** @format */

import { useCallback, useEffect, useState } from "react";
<<<<<<< HEAD
import { getErrorMessage } from "@/components/utils/errorMessage";
=======
import { getErrorMessage, toApiError } from "@/components/utils/errorMessage";
>>>>>>> feature/migrate-types-to-fastapi
import { unitService } from "../service/ApiUnitService";
import { AxiosError } from "axios";
import { components } from "@/types/api";

/**
 * Estado de la lista de unidades y sus acciones.
<<<<<<< HEAD
 * Cada acción recarga la lista al terminar y devuelve true/false para que la UI cierre o no el modal.
=======
 * Cada acción recarga la lista al terminar; si falla lanza, para que el modal muestre el
 * error. `error` es solo de la lista.
>>>>>>> feature/migrate-types-to-fastapi
 */

export type TUnitRespose = components["schemas"]["UnitOut"];
export type TUnitRequest = components["schemas"]["UnitIn"];
export type TAssignRequest = components["schemas"]["AssignIn"];
export type TAssignResponse = components["schemas"]["AssignmentOut"];
export type TUnitType = components['schemas']['TypeUnit']
export type TUnitStateOptions = components['schemas']['UnitState']

export function useUnits() {
  const [units, setUnits] = useState<TUnitRespose[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      setUnits(await unitService.list());
      setError(null);
    } catch (err: unknown) {
      const axiosError = err as AxiosError;
      const status = axiosError.response?.status;
      if (status === 404 || status === 204) {
        setUnits([]);
        setError(null);
      } else {
        setError(getErrorMessage(err, "No se pudieron cargar las unidades"));
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const run = useCallback(
    async (action: () => Promise<unknown>, fallback: string) => {
<<<<<<< HEAD
      setError(null);
      try {
        await action();
        await refresh();
        return true;
      } catch (err) {
        setError(getErrorMessage(err, fallback));
        return false;
      }
=======
      try {
        await action();
      } catch (err) {
        throw toApiError(err, fallback);
      }
      await refresh();
>>>>>>> feature/migrate-types-to-fastapi
    },
    [refresh],
  );

  const createUnit = (input: TUnitRequest) =>
    run(() => unitService.create(input), "No se pudo crear la unidad");

  const updateUnit = (id: number, input: TUnitRequest) =>
    run(() => unitService.update(id, input), "No se pudo actualizar la unidad");

  const assignDriver = (unitId: number, driverId: number) =>
    run(
      () => unitService.assign(unitId, driverId),
      "No se pudo asignar el operador",
    );

  const releaseDriver = (unitId: number) =>
    run(() => unitService.release(unitId), "No se pudo liberar la unidad");

  return {
    units,
    loading,
    error,
    setError,
    refresh,
    createUnit,
    updateUnit,
    assignDriver,
    releaseDriver,
  } as const;
}
