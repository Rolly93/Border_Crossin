import { SimpleGrid } from "@mantine/core";
import { IconBuilding, IconMail, IconFileText } from "@tabler/icons-react";
import ActionCard from "../../../components/ui/ActionCard";
import { useTranslation } from "react-i18next";
import { TClientMetricsResponse } from "../hooks/useClients";

interface ClientMetricsProps {
  onMetrics: TClientMetricsResponse;
}


export function ClientMetrics({ onMetrics }: ClientMetricsProps) {
  const { t } = useTranslation();
  const ontotal = {
    totalClient: onMetrics.totalClients ?? 0,
    totalEmail: onMetrics.emailService ?? 0,
    sftpTotal: onMetrics.sftpService ?? 0
  }
  return (
    <SimpleGrid cols={{ base: 1, sm: 2, lg: 4 }} spacing="md">
      <ActionCard
        title={t("clients.metrics.active")}
        icon={<IconBuilding size={20} />}
        color="blue"
        statusText={t("clients.title")}
        metric={ontotal.totalClient}
        metricLabel={t("clients.metrics.total")}
      />


      <ActionCard
        title={t("clients.metrics.email")}
        icon={<IconMail size={20} />}
        color="yellow"
        statusText={t("clients.metrics.withEmail")}
        metric={ontotal.totalEmail}
        metricLabel={t("clients.metrics.activePlural")}
      />

      <ActionCard
        title={t("clients.metrics.sftp")}
        icon={<IconFileText size={20} />}
        color="grape"
        statusText={t("clients.metrics.withSftp")}
        metric={ontotal.sftpTotal}
        metricLabel={t("clients.metrics.activePlural")}
      />
    </SimpleGrid>
  );
}