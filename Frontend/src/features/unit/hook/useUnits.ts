/** @format */

import i18n from "@/i18n";
import { useCallback, useEffect, useState } from "react";
import { getErrorMessage, toApiError } from "@/components/utils/errorMessage";
import { unitService } from "../service/ApiUnitService";
import { AxiosError } from "axios";
import { components } from "@/types/api";

/**
 * Estado de la lista de unidades y sus acciones.
 * Cada acción recarga la lista al terminar; si falla lanza, para que el modal muestre el
 * error. `error` es solo de la lista.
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
        setError(getErrorMessage(err, i18n.t("errors.loadUnits")));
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
      try {
        await action();
      } catch (err) {
        throw toApiError(err, fallback);
      }
      await refresh();
    },
    [refresh],
  );

  const createUnit = (input: TUnitRequest) =>
    run(() => unitService.create(input), i18n.t("units.createError"));

  const updateUnit = (id: number, input: TUnitRequest) =>
    run(() => unitService.update(id, input), i18n.t("units.updateError"));

  const assignDriver = (unitId: number, driverId: number) =>
    run(
      () => unitService.assign(unitId, driverId),
      i18n.t("units.assignError"),
    );

  const releaseDriver = (unitId: number) =>
    run(() => unitService.release(unitId), i18n.t("units.releaseError"));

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
