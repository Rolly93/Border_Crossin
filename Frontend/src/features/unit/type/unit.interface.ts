/** @format */

import {
  TAssignResponse,
  TUnitRequest,
  TUnitRespose,
  TUnitStateOptions,
  TUnitType,
} from "../hook/useUnits";


export const UNIT_STATE_OPTIONS: { value: TUnitStateOptions; label: string }[] = [
  { value: "ACTIVA", label: "Activa" },
  { value: "MANTENIMIENTO", label: "Mantenimiento" },
  { value: "BAJA", label: "Baja" },
];
export const UNIT_TYPE: { value: TUnitType; label: string }[] = [
  {
    value: "trailer_53ft", label: "tractor"
  }, {
    value: "consolidated", label: "Camion"
  }
]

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