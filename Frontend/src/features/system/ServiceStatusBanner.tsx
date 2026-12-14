/** @format */

import { useState } from "react";
import { Alert, Text } from "@mantine/core";
import { useTranslation } from "react-i18next";
import { ContactEmail } from "@/components/Contact/ContactEmail";
import { CONTACT } from "@/config/contact";
import { IconAlertTriangle, IconClockExclamation } from "@tabler/icons-react";
import { useQuery } from "@tanstack/react-query";
import { createApiClient } from "@/service/api";

interface ServiceStatus {
  state: string;
  severity: "ok" | "warning" | "error";
  title?: string;
  message?: string;
}

const api = createApiClient();
const REFRESH_MS = 10 * 60 * 1000;
const DISMISSED_KEY = "service-status-dismissed";

/**
 * Aviso de la licencia de correo/WhatsApp (vencida, suspendida, por vencer...).
 * Rojo: no se puede cerrar mientras dure. Amarillo: se cierra hasta la próxima sesión.
 */
export function ServiceStatusBanner() {
  const { t } = useTranslation();
  const [dismissed, setDismissed] = useState(() => sessionStorage.getItem(DISMISSED_KEY));
  const { data } = useQuery({
    queryKey: ["service-status"],
    queryFn: async () => (await api.get<ServiceStatus>("/system/service-status")).data,
    refetchInterval: REFRESH_MS,
    staleTime: REFRESH_MS,
    retry: false,
  });

  if (!data || data.severity === "ok") {
    return null;
  }
  const isError = data.severity === "error";
  if (!isError && dismissed === data.message) {
    return null;
  }

  return (
    <Alert
      mb="md"
      radius="sm"
      color={isError ? "red" : "yellow"}
      icon={isError ? <IconAlertTriangle size={18} /> : <IconClockExclamation size={18} />}
      title={data.title}
      withCloseButton={!isError}
      onClose={() => {
        sessionStorage.setItem(DISMISSED_KEY, data.message ?? "");
        setDismissed(data.message ?? "");
      }}>
      {data.message}
      <Text size="sm" mt={6}>
        {t("contact.renew", { company: CONTACT.company })}{" "}
        <ContactEmail />
      </Text>
    </Alert>
  );
}
