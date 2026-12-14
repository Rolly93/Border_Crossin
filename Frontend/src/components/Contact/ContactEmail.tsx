/** @format */

import {
  ActionIcon,
  Anchor,
  CopyButton,
  Group,
  type MantineSize,
  Tooltip,
} from "@mantine/core";
import { IconCheck, IconCopy } from "@tabler/icons-react";
import { useTranslation } from "react-i18next";
import { CONTACT } from "@/config/contact";

interface ContactEmailProps {
  size?: MantineSize;
}

/**
 * Correo de contacto: enlace mailto con asunto + botón para copiarlo
 * (en la app de escritorio puede no haber programa de correo).
 */
export function ContactEmail({ size = "sm" }: ContactEmailProps) {
  const { t } = useTranslation();
  const href = `mailto:${CONTACT.email}?subject=${encodeURIComponent(t("contact.subject"))}`;

  return (
    // <span>, no <div>: se usa dentro de textos (<p>), donde un <div> no es válido.
    <Group
      component="span"
      gap={4}
      wrap="nowrap"
      display="inline-flex"
      style={{ verticalAlign: "middle" }}>
      <Anchor href={href} size={size} fw={600}>
        {CONTACT.email}
      </Anchor>
      <CopyButton value={CONTACT.email} timeout={1500}>
        {({ copied, copy }) => (
          <Tooltip
            label={copied ? t("contact.copied") : t("contact.copy")}
            withArrow>
            <ActionIcon
              variant="subtle"
              color={copied ? "teal" : "gray"}
              size="sm"
              onClick={copy}
              aria-label={t("contact.copy")}>
              {copied ? <IconCheck size={14} /> : <IconCopy size={14} />}
            </ActionIcon>
          </Tooltip>
        )}
      </CopyButton>
    </Group>
  );
}
