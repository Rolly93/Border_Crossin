/** @format */

import { Anchor, Modal, Stack, Text } from "@mantine/core";
import { useTranslation } from "react-i18next";
import { CONTACT } from "@/config/contact";
import { ContactEmail } from "./ContactEmail";

interface ContactModalProps {
  opened: boolean;
  onClose: () => void;
}

/** Ventana "Contacto" del menú: quién ofrece XBorder y cómo contratar o pedir soporte. */
export function ContactModal({ opened, onClose }: ContactModalProps) {
  const { t } = useTranslation();
  return (
    <Modal opened={opened} onClose={onClose} title={t("contact.title")} centered size="sm">
      <Stack gap="sm">
        <Text size="sm">{t("contact.product", { company: CONTACT.company })}</Text>
        <Text size="sm">{t("contact.purpose")}</Text>
        <ContactEmail />
        <Anchor href="/THIRD_PARTY_NOTICES.txt" target="_blank" size="xs" c="dimmed">
          {t("contact.thirdParty")}
        </Anchor>
      </Stack>
    </Modal>
  );
}
