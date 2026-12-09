/** @format */

import type { TFunction } from "i18next";
import { useTranslation } from "react-i18next";
import { useEffect, useState } from "react";
import { Alert, Group, Modal, Stack, Text } from "@mantine/core";
import { DateTimePicker } from "@mantine/dates";
import { IconCalendarClock, IconDownload, IconRefresh } from "@tabler/icons-react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import dayjs from "dayjs";
import { AtomButton } from "@/components/atoms/AtomButton";
import { getErrorMessage } from "@/components/utils/errorMessage";
import { useAuth } from "@/features/login/context/AuthContext";
import { createApiClient } from "@/service/api";

/**
 * Versión nueva del sistema: un administrador elige actualizar ahora, programar una fecha o
 * dejarlo para después. Al confirmar, el agente del servidor (deploy/update-agent.ps1) la instala
 * solo. Todos los usuarios ven cuándo está programada y el resultado.
 */
interface UpdatesView {
  enabled: boolean;
  current?: string;
  available?: { version: string };
  scheduled?: { version: string; at: string };
  running?: { version: string };
  result?: { state: "ok" | "failed"; version: string; from: string; finishedAt: string };
}

const api = createApiClient();
const LATER_KEY = "update-later";
const SEEN_KEY = "update-result-seen";

function readStorage(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}
function writeStorage(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    // sin almacenamiento: el aviso vuelve a aparecer, no pasa nada
  }
}

function untilText(at: string, t: TFunction): string {
  const minutes = Math.max(0, dayjs(at).diff(dayjs(), "minute"));
  if (minutes < 1) {
    return t("updates.inUnderMinute");
  }
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return h ? t("updates.inHoursMinutes", { h, m }) : t("updates.inMinutes", { m });
}

export function UpdateBanner() {
  const { isAdmin } = useAuth();
  const { t } = useTranslation();
  const queryClient = useQueryClient();
  const [, setTick] = useState(0);
  const [modal, setModal] = useState<"now" | "schedule" | null>(null);
  const [when, setWhen] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [laterFor, setLaterFor] = useState(() => readStorage(LATER_KEY));
  const [seen, setSeen] = useState(() => readStorage(SEEN_KEY));

  const { data } = useQuery({
    queryKey: ["updates"],
    queryFn: async () => (await api.get<UpdatesView>("/system/updates")).data,
    refetchInterval: 60_000,
    retry: false,
  });

  // La cuenta regresiva se actualiza cada minuto.
  useEffect(() => {
    const id = window.setInterval(() => setTick((t) => t + 1), 60_000);
    return () => window.clearInterval(id);
  }, []);

  if (!data?.enabled) {
    return null;
  }

  const send = async (at: string | null) => {
    setBusy(true);
    setError(null);
    try {
      const reply = await api.post<UpdatesView>("/system/updates/schedule", { at });
      queryClient.setQueryData(["updates"], reply.data);
      setModal(null);
    } catch (err) {
      setError(getErrorMessage(err, t("updates.scheduleError")));
    } finally {
      setBusy(false);
    }
  };

  const cancel = async () => {
    try {
      const reply = await api.delete<UpdatesView>("/system/updates/schedule");
      queryClient.setQueryData(["updates"], reply.data);
    } catch (err) {
      setError(getErrorMessage(err, t("updates.cancelError")));
    }
  };

  const openSchedule = () => {
    setError(null);
    setWhen(dayjs().hour(22).minute(0).second(0).isAfter(dayjs()) ? dayjs().hour(22).minute(0).format("YYYY-MM-DD HH:mm:ss") : dayjs().add(1, "day").hour(7).minute(0).format("YYYY-MM-DD HH:mm:ss"));
    setModal("schedule");
  };

  const presets: [string, dayjs.Dayjs][] = [
    [t("updates.presetTonight"), dayjs().hour(22).minute(0).second(0)],
    [t("updates.presetTomorrow"), dayjs().add(1, "day").hour(7).minute(0).second(0)],
    [t("updates.presetSaturday"), dayjs().day(6).hour(8).minute(0).second(0).add(dayjs().day() === 6 ? 7 : 0, "day")],
  ];

  const unseenResult = data.result && seen !== data.result.finishedAt ? data.result : null;
  const resultBanner = (result: NonNullable<UpdatesView["result"]>) => {
    const ok = result.state === "ok";
    return (
      <Alert
        color={ok ? "green" : "red"}
        withCloseButton
        onClose={() => {
          writeStorage(SEEN_KEY, result.finishedAt);
          setSeen(result.finishedAt);
        }}
        title={ok ? t("updates.okTitle", { version: result.version }) : t("updates.failedTitle", { version: result.version })}>
        {ok ? t("updates.okDetail") : t("updates.failedDetail", { version: result.from })}
      </Alert>
    );
  };

  let banner = null;
  if (data.running) {
    banner = (
      <Alert withCloseButton={false} variant="filled" color="sky.8" icon={<IconRefresh size={18} />} title={t("updates.runningTitle", { version: data.running.version })}>
        {t("updates.runningDetail")}
      </Alert>
    );
  } else if (data.scheduled) {
    banner = (
      <Alert withCloseButton={false} color="yellow" icon={<IconCalendarClock size={18} />} title={t("updates.scheduledTitle", { version: data.scheduled.version })}>
        <Group justify="space-between" gap="sm">
          <Text size="sm">
            {t("updates.scheduledDetail", {
              when: dayjs(data.scheduled.at).format("DD/MM/YYYY HH:mm"),
              until: untilText(data.scheduled.at, t),
            })}
          </Text>
          {isAdmin && (
            <Group gap="xs">
              <AtomButton size="xs" variant="default" onClick={openSchedule}>{t("updates.changeDate")}</AtomButton>
              <AtomButton size="xs" variant="light" color="red" onClick={cancel}>{t("common.cancel")}</AtomButton>
            </Group>
          )}
        </Group>
      </Alert>
    );
  } else if (unseenResult && unseenResult.state === "failed") {
    // Un fallo se muestra antes que el aviso de versión nueva (que sigue disponible).
    banner = resultBanner(unseenResult);
  } else if (data.available && isAdmin && laterFor !== `${data.available.version}:${dayjs().format("YYYY-MM-DD")}`) {
    banner = (
      // Fondo sólido con texto blanco: se lee igual en modo claro y oscuro.
      <Alert withCloseButton={false} variant="filled" color="sky.8" icon={<IconDownload size={18} />} title={t("updates.availableTitle", { version: data.available.version })}>
        <Group justify="space-between" gap="sm">
          <Text size="sm">
            {t("updates.availableDetail", { version: data.current })}
          </Text>
          <Group gap="xs">
            <AtomButton size="xs" variant="white" color="sky.9" onClick={() => { setError(null); setModal("now"); }}>
              {t("updates.updateNow")}
            </AtomButton>
            <AtomButton size="xs" variant="outline" color="white" onClick={openSchedule}>{t("updates.schedule")}</AtomButton>
            <AtomButton
              size="xs"
              variant="subtle"
              color="white"
              onClick={() => {
                const key = `${data.available?.version}:${dayjs().format("YYYY-MM-DD")}`;
                writeStorage(LATER_KEY, key);
                setLaterFor(key);
              }}>
              {t("updates.later")}
            </AtomButton>
          </Group>
        </Group>
      </Alert>
    );
  } else if (unseenResult) {
    banner = resultBanner(unseenResult);
  }

  return (
    <>
      {banner && <div style={{ marginBottom: 16 }}>{banner}</div>}
      <Modal opened={modal === "now"} onClose={() => setModal(null)} title={t("updates.updateNow")} centered>
        <Stack gap="sm">
          <Text size="sm">{t("updates.nowDetail", { version: data.available?.version })}</Text>
          {error && <Alert color="red" withCloseButton={false}>{error}</Alert>}
          <Group justify="flex-end">
            <AtomButton variant="default" onClick={() => setModal(null)}>{t("common.cancel")}</AtomButton>
            <AtomButton loading={busy} onClick={() => send(null)}>{t("updates.confirmNow")}</AtomButton>
          </Group>
        </Stack>
      </Modal>
      <Modal opened={modal === "schedule"} onClose={() => setModal(null)} title={t("updates.scheduleTitle")} centered>
        <Stack gap="sm">
          <Group gap="xs">
            {presets.map(([label, d]) => (
              <AtomButton key={label} size="xs" variant="light" onClick={() => setWhen(d.format("YYYY-MM-DD HH:mm:ss"))}>
                {label}
              </AtomButton>
            ))}
          </Group>
          <DateTimePicker
            label={t("shipment.labels.dateTime")}
            value={when}
            onChange={(v) => setWhen(v)}
            minDate={dayjs().format("YYYY-MM-DD")}
            maxDate={dayjs().add(30, "day").format("YYYY-MM-DD")}
            valueFormat="DD/MM/YYYY HH:mm"
            timePickerProps={{ format: "24h" }}
          />
          <Text size="xs" c="dimmed">{t("updates.scheduleHint")}</Text>
          {error && <Alert color="red" withCloseButton={false}>{error}</Alert>}
          <Group justify="flex-end">
            <AtomButton variant="default" onClick={() => setModal(null)}>{t("common.cancel")}</AtomButton>
            <AtomButton loading={busy} disabled={!when} onClick={() => when && send(dayjs(when).format())}>
              {t("updates.schedule")}
            </AtomButton>
          </Group>
        </Stack>
      </Modal>
    </>
  );
}
