/** @format */

import { useTranslation } from 'react-i18next';
import { Container, Stack, Text, Title } from "@mantine/core";
import { AtomButton } from "@/components/atoms/AtomButton";

/** Una página no cargó (p. ej. el sistema se actualizó con esta pestaña abierta). */
export function RouteError() {
  const { t } = useTranslation();
  return (
    <Container size={520} py={80}>
      <Stack align="center" gap="md" ta="center">
        <Title order={3}>{t("routeError.title")}</Title>
        <Text c="dimmed" size="sm">
          {t("routeError.detail")}
        </Text>
        <AtomButton onClick={() => window.location.reload()}>{t("routeError.reload")}</AtomButton>
      </Stack>
    </Container>
  );
}
