/** @format */

import { useState } from "react";
import { Button, CopyButton, Group, Modal, Stack, Text } from "@mantine/core";
import { IconDevices } from "@tabler/icons-react";
import { useQuery } from "@tanstack/react-query";
import { AtomButton } from "@/components/atoms/AtomButton";
import { createApiClient } from "@/service/api";

/**
 * XBorder Desktop: dirección para abrir el sistema desde otra computadora o celular de la misma
 * red. En Docker/Render el backend responde 404 y el botón no aparece.
 */
interface LanAddress {
  ip: string | null;
  name: string | null;
  qr: string | null;
}

const api = createApiClient();

export function LanAddressButton() {
  const [opened, setOpened] = useState(false);
  const { data } = useQuery({
    queryKey: ["lan-address"],
    queryFn: async () => (await api.get<LanAddress>("/system/lan-address")).data,
    retry: false,
    staleTime: 60_000,
    refetchOnWindowFocus: false,
  });

  if (!data) {
    return null;
  }
  const main = data.ip ?? data.name;

  return (
    <>
      <Button size="xs" variant="light" leftSection={<IconDevices size={16} />} onClick={() => setOpened(true)}>
        Conectar otro equipo
      </Button>
      <Modal opened={opened} onClose={() => setOpened(false)} title="Conectar otro equipo" centered>
        {main ? (
          <Stack gap="sm" align="center">
            <Text size="sm">
              En otra computadora o celular <b>conectado a la misma red</b>, abre el navegador y escribe:
            </Text>
            <Text fw={700} fz="lg" c="blue">
              {main}
            </Text>
            {data.qr && (
              // SVG generado por el propio servidor (qrcode), sin datos del usuario.
              <div style={{ width: 200, height: 200 }} dangerouslySetInnerHTML={{ __html: data.qr }} />
            )}
            <Text size="xs" c="dimmed">
              O escanea el código con la cámara del celular.
            </Text>
            {data.ip && data.name && (
              <Text size="xs" c="dimmed">
                También funciona con el nombre del equipo: {data.name}
              </Text>
            )}
            <Group>
              <CopyButton value={main}>
                {({ copied, copy }) => (
                  <AtomButton size="xs" onClick={copy} color={copied ? "teal" : undefined}>
                    {copied ? "Copiado" : "Copiar dirección"}
                  </AtomButton>
                )}
              </CopyButton>
            </Group>
          </Stack>
        ) : (
          <Text size="sm">El equipo con XBorder no está conectado a una red.</Text>
        )}
      </Modal>
    </>
  );
}
