import i18n from "@/i18n";
import { useCallback, useEffect, useMemo, useState } from 'react';
import { notifications } from '@mantine/notifications';
import { useDebouncedValue } from '@/components/hook/useDebouncedValue';
import { sftpService } from '../service/sftpService';
import { ISftpSend, SftpSendStatus, SftpSendFilters } from '../types/ISftpSend';
import { getErrorMessage } from '@/components/utils/errorMessage';

// Intentos automáticos del backend (1 + 3 reintentos con espera). `retries` = intentos fallidos.
export const MAX_AUTO_ATTEMPTS = 4;
// Un "pending" sin intentos en este tiempo está atorado y se puede reenviar (igual que el backend).
const STUCK_AFTER_MS = 10 * 60 * 1000;

const isResendable = (send: ISftpSend): boolean => {
  if (send.status === 'failed') {
    return true;
  }
  if (send.status !== 'pending') {
    return false;
  }
  const last = send.last_attempt_at ? new Date(send.last_attempt_at).getTime() : 0;
  return Date.now() - last > STUCK_AFTER_MS;
};

export function useSftpSends() {
  const [clientId, setClientId] = useState<string | null>(null);
  const [reference, setReference] = useState<string>('');
  const [status, setStatus] = useState<SftpSendStatus | null>(null);
  const debouncedReference = useDebouncedValue(reference.trim());

  const [sends, setSends] = useState<ISftpSend[]>([]);
  const [selected, setSelected] = useState<Set<number>>(new Set());
  const [loading, setLoading] = useState<boolean>(false);
  const [resending, setResending] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const filters: SftpSendFilters = {
        client_id: clientId ? Number(clientId) : undefined,
        reference: debouncedReference || undefined,
        status: status || undefined,
      };
      const data = await sftpService.listSends(filters);
      setSends(data);
      setSelected(new Set());
    } catch (err: unknown) {
      setError(getErrorMessage(err, i18n.t("errors.loadSends")));
    } finally {
      setLoading(false);
    }
  }, [clientId, debouncedReference, status]);

  useEffect(() => {
    load();
  }, [load]);

  const failedIds = useMemo(
    () => sends.filter(isResendable).map((s) => s.id),
    [sends]
  );
  const selectedFailed = useMemo(
    () => [...selected].filter((id) => failedIds.includes(id)),
    [selected, failedIds]
  );
  const skippedCount = selected.size - selectedFailed.length;
  const allSelected = sends.length > 0 && selected.size === sends.length;
  const someSelected = selected.size > 0 && selected.size < sends.length;

  const toggleOne = useCallback((id: number) => {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  }, []);

  const toggleAll = useCallback(() => {
    setSelected((prev) =>
      prev.size === sends.length ? new Set() : new Set(sends.map((s) => s.id))
    );
  }, [sends]);

  const resend = useCallback(async (ids: number[]) => {
    if (ids.length === 0) {
      return;
    }
    setResending(true);
    try {
      const result = await sftpService.resend(ids);
      const sent = result.filter((r) => r.status === 'sent').length;
      notifications.show({
        title: i18n.t('sends.resendDone'),
        message: i18n.t('sends.resendResult', { sent, total: result.length }),
        color: sent === result.length ? 'green' : 'orange',
      });
    } catch (err: unknown) {
      notifications.show({
        title: i18n.t('sends.resendError'),
        message: getErrorMessage(err, i18n.t("errors.resend")),
        color: 'red',
      });
    } finally {
      setResending(false);
      await load();
    }
  }, [load]);

  return {
    sends,
    loading,
    error,
    resending,
    filters: { clientId, setClientId, reference, setReference, status, setStatus },
    selection: { selected, selectedFailed, skippedCount, allSelected, someSelected, toggleOne, toggleAll },
    retrySelected: () => resend(selectedFailed),
    retryFailed: () => resend(failedIds),
    failedCount: failedIds.length,
  } as const;
}
