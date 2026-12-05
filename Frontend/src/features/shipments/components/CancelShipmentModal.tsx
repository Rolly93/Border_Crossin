/** @format */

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
      setError(`Escribe el motivo (mínimo ${MIN_REASON} caracteres).`);
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await onConfirm(trimmed);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo cancelar el embarque");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal
      opened={opened}
      onClose={saving ? () => {} : onClose}
      title={`Cancelar embarque ${trackingNumber ?? ""}`}
      centered>
      <Stack gap="sm">
        <Text size="sm" c="dimmed">
          El embarque sale del dashboard y queda en Historial › Cancelados con
          este motivo. No se puede deshacer.
        </Text>
        <Textarea
          label="Motivo de la cancelación"
          placeholder="Ej. El cliente canceló el servicio"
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
            Volver
          </AtomButton>
          <AtomButton color="red" onClick={handleConfirm} loading={saving}>
            Cancelar embarque
          </AtomButton>
        </Group>
      </Stack>
    </Modal>
  );
}
