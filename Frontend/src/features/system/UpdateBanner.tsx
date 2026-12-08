/** @format */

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

function untilText(at: string): string {
  const minutes = Math.max(0, dayjs(at).diff(dayjs(), "minute"));
  if (minutes < 1) {
    return "en menos de un minuto";
  }
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return `en ${h ? `${h} h ` : ""}${m} min`;
}

export function UpdateBanner() {
  const { isAdmin } = useAuth();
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
      setError(getErrorMessage(err, "No se pudo programar la actualización"));
    } finally {
      setBusy(false);
    }
  };

  const cancel = async () => {
    try {
      const reply = await api.delete<UpdatesView>("/system/updates/schedule");
      queryClient.setQueryData(["updates"], reply.data);
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo cancelar"));
    }
  };

  const openSchedule = () => {
    setError(null);
    setWhen(dayjs().hour(22).minute(0).second(0).isAfter(dayjs()) ? dayjs().hour(22).minute(0).format("YYYY-MM-DD HH:mm:ss") : dayjs().add(1, "day").hour(7).minute(0).format("YYYY-MM-DD HH:mm:ss"));
    setModal("schedule");
  };

  const presets: [string, dayjs.Dayjs][] = [
    ["Hoy 22:00", dayjs().hour(22).minute(0).second(0)],
    ["Mañana 07:00", dayjs().add(1, "day").hour(7).minute(0).second(0)],
    ["Sábado 08:00", dayjs().day(6).hour(8).minute(0).second(0).add(dayjs().day() === 6 ? 7 : 0, "day")],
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
        title={ok ? `Sistema actualizado a la versión ${result.version}` : `No se completó la actualización a ${result.version}`}>
        {ok
          ? "Recarga la página si algo se ve distinto."
          : `El sistema sigue en la versión ${result.from} con todos sus datos. El detalle está en el registro de actualizaciones del servidor (carpeta updates).`}
      </Alert>
    );
  };

  let banner = null;
  if (data.running) {
    banner = (
      <Alert withCloseButton={false} variant="filled" color="sky.8" icon={<IconRefresh size={18} />} title={`Actualizando a la versión ${data.running.version}`}>
        El sistema puede no responder unos minutos. Los datos se respaldaron antes de empezar.
      </Alert>
    );
  } else if (data.scheduled) {
    banner = (
      <Alert withCloseButton={false} color="yellow" icon={<IconCalendarClock size={18} />} title={`Actualización programada a la versión ${data.scheduled.version}`}>
        <Group justify="space-between" gap="sm">
          <Text size="sm">
            {dayjs(data.scheduled.at).format("DD/MM/YYYY HH:mm")} ({untilText(data.scheduled.at)}). El sistema no estará
            disponible unos minutos; guarda tu trabajo antes.
          </Text>
          {isAdmin && (
            <Group gap="xs">
              <AtomButton size="xs" variant="default" onClick={openSchedule}>Cambiar fecha</AtomButton>
              <AtomButton size="xs" variant="light" color="red" onClick={cancel}>Cancelar</AtomButton>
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
      <Alert withCloseButton={false} variant="filled" color="sky.8" icon={<IconDownload size={18} />} title={`Hay una versión nueva: ${data.available.version}`}>
        <Group justify="space-between" gap="sm">
          <Text size="sm">
            Instalada: {data.current}. Se respalda la base de datos antes y, si algo falla, regresa sola a la
            versión actual.
          </Text>
          <Group gap="xs">
            <AtomButton size="xs" variant="white" color="sky.9" onClick={() => { setError(null); setModal("now"); }}>
              Actualizar ahora
            </AtomButton>
            <AtomButton size="xs" variant="outline" color="white" onClick={openSchedule}>Programar</AtomButton>
            <AtomButton
              size="xs"
              variant="subtle"
              color="white"
              onClick={() => {
                const key = `${data.available?.version}:${dayjs().format("YYYY-MM-DD")}`;
                writeStorage(LATER_KEY, key);
                setLaterFor(key);
              }}>
              Más tarde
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
      <Modal opened={modal === "now"} onClose={() => setModal(null)} title="Actualizar ahora" centered>
        <Stack gap="sm">
          <Text size="sm">
            Se instalará la versión {data.available?.version}. El sistema dejará de responder unos minutos para todos
            los usuarios; empieza en menos de 5 minutos.
          </Text>
          {error && <Alert color="red" withCloseButton={false}>{error}</Alert>}
          <Group justify="flex-end">
            <AtomButton variant="default" onClick={() => setModal(null)}>Cancelar</AtomButton>
            <AtomButton loading={busy} onClick={() => send(null)}>Sí, actualizar</AtomButton>
          </Group>
        </Stack>
      </Modal>
      <Modal opened={modal === "schedule"} onClose={() => setModal(null)} title="Programar actualización" centered>
        <Stack gap="sm">
          <Group gap="xs">
            {presets.map(([label, d]) => (
              <AtomButton key={label} size="xs" variant="light" onClick={() => setWhen(d.format("YYYY-MM-DD HH:mm:ss"))}>
                {label}
              </AtomButton>
            ))}
          </Group>
          <DateTimePicker
            label="Fecha y hora"
            value={when}
            onChange={(v) => setWhen(v)}
            minDate={dayjs().format("YYYY-MM-DD")}
            maxDate={dayjs().add(30, "day").format("YYYY-MM-DD")}
            valueFormat="DD/MM/YYYY HH:mm"
            timePickerProps={{ format: "24h" }}
          />
          <Text size="xs" c="dimmed">Elige una hora con poco uso: el sistema se detiene unos minutos.</Text>
          {error && <Alert color="red" withCloseButton={false}>{error}</Alert>}
          <Group justify="flex-end">
            <AtomButton variant="default" onClick={() => setModal(null)}>Cancelar</AtomButton>
            <AtomButton loading={busy} disabled={!when} onClick={() => when && send(dayjs(when).format())}>
              Programar
            </AtomButton>
          </Group>
        </Stack>
      </Modal>
    </>
  );
}
