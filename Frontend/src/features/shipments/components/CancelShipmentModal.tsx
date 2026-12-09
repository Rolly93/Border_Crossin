/** @format */

import { useTranslation } from 'react-i18next';
import { useEffect, useState } from "react";
import { Alert, Group, Modal, Stack, Text, Textarea } from "@mantine/core";
import { AtomButton } from "@/components/atoms/AtomButton";

const MIN_REASON = 5;
const MAX_REASON = 255;

interface CancelShipmentModalProps {
  opened: boolean;
  onClose: () => void;
  trackingNumber: string | undefined;
  onConfirm: (reason: string) => Promise<void>;
}

/** Pide el motivo antes de cancelar; el error del backend se muestra aquí mismo. */
export function CancelShipmentModal({
  opened,
  onClose,
  trackingNumber,
  onConfirm,
}: CancelShipmentModalProps) {
  const { t } = useTranslation();
  const [reason, setReason] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (opened) {
      setReason("");
      setError(null);
    }
  }, [opened]);

  const trimmed = reason.trim();
  const tooShort = trimmed.length < MIN_REASON;

  const handleConfirm = async () => {
    if (tooShort) {
      setError(t("shipments.cancelReasonShort", { count: MIN_REASON }));
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await onConfirm(trimmed);
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errors.cancelShipment"));
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal
      opened={opened}
      onClose={saving ? () => {} : onClose}
      title={t("shipments.cancelTitle", { tracking: trackingNumber ?? "" })}
      centered>
      <Stack gap="sm">
        <Text size="sm" c="dimmed">
          {t("shipments.cancelDetail")}
        </Text>
        <Textarea
          label={t("shipments.cancelReason")}
          placeholder={t("shipments.cancelReasonPlaceholder")}
          required
          autosize
          minRows={3}
          maxLength={MAX_REASON}
          value={reason}
          onChange={(e) => setReason(e.currentTarget.value)}
          description={`${reason.length}/${MAX_REASON}`}
          data-autofocus
        />
        {error && (
          <Alert color="red" variant="light">
            {error}
          </Alert>
        )}
        <Group justify="flex-end">
          <AtomButton variant="default" onClick={onClose} disabled={saving}>
            {t("common.back")}
          </AtomButton>
          <AtomButton color="red" onClick={handleConfirm} loading={saving}>
            {t("shipments.cancel")}
          </AtomButton>
        </Group>
      </Stack>
    </Modal>
  );
}
