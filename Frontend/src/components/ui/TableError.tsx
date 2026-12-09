/** @format */

import { useTranslation } from 'react-i18next';
import { Alert, Group, Text } from "@mantine/core";
import { AtomButton } from "@/components/atoms/AtomButton";

interface TableErrorProps {
  error: string | null;
  onClose: () => void;
  onRetry?: () => void;
}

/** Error de la tabla (cargar, borrar, abrir). Los de un formulario van dentro del formulario. */
export function TableError({ error, onClose, onRetry }: TableErrorProps) {
  const { t } = useTranslation();
  if (!error) {
    return null;
  }
  return (
    <Alert color="red" mt="md" withCloseButton onClose={onClose}>
      <Group justify="space-between">
        <Text size="sm">{error}</Text>
        {onRetry && (
          <AtomButton variant="light" color="red" size="xs" onClick={onRetry}>
            {t("common.retry")}
          </AtomButton>
        )}
      </Group>
    </Alert>
  );
}
