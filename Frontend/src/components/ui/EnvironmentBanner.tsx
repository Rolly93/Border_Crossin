import { useTranslation } from 'react-i18next';
import { Box } from "@mantine/core";
import { useQuery } from "@tanstack/react-query";
import { getBaseUrl } from "@/service/api";

/** El ambiente se pregunta al backend: la misma imagen sirve para pruebas y producción. */
async function fetchEnvironment(): Promise<string | null> {
  const response = await fetch(`${getBaseUrl()}/health`);
  if (!response.ok) {
    return null;
  }
  const body = await response.json();
  return body.environment ?? null;
}

export function EnvironmentBanner() {
  const { t } = useTranslation();
  const { data } = useQuery({
    queryKey: ["environment"],
    queryFn: fetchEnvironment,
    staleTime: Infinity,
  });

  if (data !== "testing") {
    return null;
  }

  return (
    <Box
      role="status"
      pos="fixed"
      bottom={0}
      left={0}
      right={0}
      bg="orange.8"
      c="white"
      ta="center"
      fz="xs"
      fw={700}
      py={2}
      style={{ zIndex: 1000, pointerEvents: "none" }}>
      {t("env.testing")}
    </Box>
  );
}
