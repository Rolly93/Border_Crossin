/** @format */

import { useEffect, useState } from "react";
import { Alert, Modal, Select, Stack, Text, Group } from "@mantine/core";
import { Trans, useTranslation } from "react-i18next";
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
  const { t } = useTranslation();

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
        t("units.assignError"),
      );
    }
  };

  const handleRelease = () =>
    run(() => onRelease(unit.id), t("units.releaseError"));

  const canAssign = unit.status === "ACTIVA";

  return (
    <Modal
      opened={opened}
      onClose={onClose}
      title={t("units.assignTitle", { unit: unit.unitNumber ?? "" })}
      centered>
      <Stack gap="sm">
        <Text size="sm">
          <Trans
            i18nKey="units.currentDriver"
            values={{ name: unit.driverName ?? t("units.noDriver") }}
            components={{ b: <b /> }}
          />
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
            {t("units.onlyActive")}
          </Alert>
        )}

        <Select
          label={unit.driverName ? t("units.newDriver") : t("units.assignDriver")}
          placeholder={loading ? t("common.loading") : t("units.selectDriver")}
          data={operators.map((o) => ({
            value: String(o.id),
            label: o.firstName,
          }))}
          value={driverId}
          onChange={setDriverId}
          searchable
          disabled={!canAssign}
          nothingFoundMessage={t("units.noDrivers")}
        />

        <Group justify="flex-end" mt="md">
          {unit.driverId !== null && (
            <AtomButton
              color="red"
              variant="light"
              onClick={handleRelease}
              loading={submitting}>
              {t("units.release")}
            </AtomButton>
          )}
          <AtomButton variant="default" onClick={onClose}>
            {t("common.cancel")}
          </AtomButton>
          <AtomButton
            onClick={handleAssign}
            loading={submitting}
            disabled={!driverId || !canAssign}>
            {t("units.assign")}
          </AtomButton>
        </Group>
      </Stack>
    </Modal>
  );
}
