/** @format */

import {
  TAssignResponse,
  TUnitRequest,
  TUnitRespose,
  TUnitStateOptions,
  TUnitType,
} from "../hook/useUnits";


/** `label` es una llave de traducción: se muestra con `t(label)`. */
export const UNIT_STATE_OPTIONS = [
  { value: "ACTIVA", label: "units.states.ACTIVA" },
  { value: "MANTENIMIENTO", label: "units.states.MANTENIMIENTO" },
  { value: "BAJA", label: "units.states.BAJA" },
] as const satisfies readonly { value: TUnitStateOptions; label: string }[];

export const UNIT_STATE_LABEL = Object.fromEntries(
  UNIT_STATE_OPTIONS.map((o) => [o.value, o.label]),
) as Record<TUnitStateOptions, (typeof UNIT_STATE_OPTIONS)[number]["label"]>;

export const UNIT_TYPE = [
  { value: "trailer_53ft", label: "units.types.trailer_53ft" },
  { value: "consolidated", label: "units.types.consolidated" },
] as const satisfies readonly { value: TUnitType; label: string }[];

export const UNIT_STATE_COLOR: Record<TUnitStateOptions, string> = {
  ACTIVA: "green",
  MANTENIMIENTO: "yellow",
  BAJA: "gray",
};

/** Renglón de GET /unit/ (incluye el operador vigente, si lo hay). */
export type IUnitResponse = TUnitRespose;
export type IUnit = TUnitRespose;

/** Payload para crear o actualizar una unidad. */
export type IUnitInput = TUnitRequest;

/** Registro del historial de asignaciones de una unidad. */
export type IUnitAssignment = TAssignResponse;