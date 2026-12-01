/** @format */

import { useEffect, useState } from "react";
import { Alert, Modal, Select, Stack, Text, Group } from "@mantine/core";
import { AtomButton } from "@/components/atoms/AtomButton";
import { getErrorMessage } from "@/components/utils/errorMessage";
import { useOperators } from "@/features/employee/hook/useOperators";
import { TUnitRespose } from "../hook/useUnits";

interface IUnitAssignModalProps {
  opened: boolean;
  unit: TUnitRespose | null;
  onClose: () => void;
  onAssign: (unitId: number, driverId: number) => Promise<void>;
  onRelease: (unitId: number) => Promise<void>;
}

export function UnitAssignModal({
  opened,
  unit,
  onClose,
  onAssign,
  onRelease,
}: IUnitAssignModalProps) {
  const { operators, loading, error } = useOperators(opened);
  const [driverId, setDriverId] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  useEffect(() => {
    if (opened) {
      setDriverId(null);
      setSubmitError(null);
    }
  }, [opened, unit?.id]);

  if (!unit) {
    return null;
  }

  const run = async (action: () => Promise<void>, fallback: string) => {
    setSubmitting(true);
    setSubmitError(null);
    try {
      await action();
      onClose();
    } catch (err) {
      setSubmitError(getErrorMessage(err, fallback));
    } finally {
      setSubmitting(false);
    }
  };

  const handleAssign = () => {
    if (driverId) {
      run(
        () => onAssign(unit.id, Number(driverId)),
        "No se pudo asignar el operador",
      );
    }
  };

  const handleRelease = () =>
    run(() => onRelease(unit.id), "No se pudo liberar la unidad");

  const canAssign = unit.status === "ACTIVA";

  return (
    <Modal
      opened={opened}
      onClose={onClose}
      title={`Operador de la unidad ${unit.unitNumber ?? ""}`}
      centered>
      <Stack gap="sm">
        <Text size="sm">
          Operador actual: <b>{unit.driverName ?? "Sin operador"}</b>
        </Text>

        {error && <Alert color="red">{error}</Alert>}

        {submitError && (
          <Alert
            color="red"
            withCloseButton
            onClose={() => setSubmitError(null)}>
            {submitError}
          </Alert>
        )}

        {!canAssign && (
          <Alert color="yellow">
            Solo se asignan operadores a unidades activas. Cambia el estado a
            Activa para asignar.
          </Alert>
        )}

        <Select
          label={`${unit.driverName ? "Nuevo operador" : "Asignar Operador"}`}
          placeholder={loading ? "Cargando..." : "Selecciona un operador"}
          data={operators.map((o) => ({
            value: String(o.id),
            label: o.firstName,
          }))}
          value={driverId}
          onChange={setDriverId}
          searchable
          disabled={!canAssign}
          nothingFoundMessage="Sin operadores registrados"
        />

        <Group justify="flex-end" mt="md">
          {unit.driverId !== null && (
            <AtomButton
              color="red"
              variant="light"
              onClick={handleRelease}
              loading={submitting}>
              Liberar unidad
            </AtomButton>
          )}
          <AtomButton variant="default" onClick={onClose}>
            Cancelar
          </AtomButton>
          <AtomButton
            onClick={handleAssign}
            loading={submitting}
            disabled={!driverId || !canAssign}>
            Asignar
          </AtomButton>
        </Group>
      </Stack>
    </Modal>
  );
}
