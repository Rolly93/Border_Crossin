/** @format */

import { Container, Stack, Text, Title } from "@mantine/core";
import { AtomButton } from "@/components/atoms/AtomButton";

/** Una página no cargó (p. ej. el sistema se actualizó con esta pestaña abierta). */
export function RouteError() {
  return (
    <Container size={520} py={80}>
      <Stack align="center" gap="md" ta="center">
        <Title order={3}>No se pudo cargar la página</Title>
        <Text c="dimmed" size="sm">
          Puede que el sistema se haya actualizado o que la conexión fallara.
        </Text>
        <AtomButton onClick={() => window.location.reload()}>Recargar</AtomButton>
      </Stack>
    </Container>
  );
}
