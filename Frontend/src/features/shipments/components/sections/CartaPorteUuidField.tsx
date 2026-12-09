/** @format */

import { useTranslation } from 'react-i18next';
import { useState, type ReactNode } from "react";
import { Alert, FileButton, Group, Stack, Text, TextInput } from "@mantine/core";
import { IconFileCode } from "@tabler/icons-react";
import { AtomButton } from "@/components/atoms/AtomButton";
import {
  CFDI_UUID_PATTERN,
  CartaPorteReadError,
  normalizeCfdiUuid,
  normalizePlate,
  readCartaPorte,
} from "../../domain/cartaPorte";



interface CartaPorteUuidFieldProps {
  value: string;
  onChange: (value: string) => void;
  /** Error del formulario/backend para este campo. */
  error?: ReactNode;
  typeOperation: string | null | undefined;
  serviceType: string | null | undefined;
  plates: string | null | undefined;
  disabled?: boolean;
}

/**
 * UUID de la Carta Porte (para el DODA): se escribe a mano o se lee del XML
 * timbrado. El archivo se lee en el navegador y no se sube.
 */
export function CartaPorteUuidField({
  value,
  onChange,
  error,
  typeOperation,
  serviceType,
  plates,
  disabled,
}: CartaPorteUuidFieldProps) {
  const { t } = useTranslation();
  const operationLabel = (op: string) =>
    op === "northbound" || op === "southbound" ? t(`shipments.operations.${op}`) : op;
  const [readError, setReadError] = useState<string | null>(null);
  const [sourceFile, setSourceFile] = useState<string | null>(null);
  const [warnings, setWarnings] = useState<string[]>([]);

  const handleFile = async (file: File | null) => {
    if (!file) {
      return;
    }
    setReadError(null);
    setWarnings([]);
    setSourceFile(null);
    try {
      const info = await readCartaPorte(file);
      if (!info.uuid) {
        setReadError(t("shipments.cartaPorte.noUuid"));
        return;
      }
      onChange(info.uuid);
      setSourceFile(file.name);

      const found: string[] = [];
      if (info.direction && typeOperation && info.direction !== typeOperation) {
        found.push(
          t("shipments.cartaPorte.directionMismatch", {
            document: operationLabel(info.direction),
            shipment: operationLabel(typeOperation),
          }),
        );
      }
      const formPlate = normalizePlate(plates);
      if (
        serviceType === "trailer_53ft" &&
        formPlate &&
        info.trailerPlates.length > 0 &&
        !info.trailerPlates.includes(formPlate)
      ) {
        found.push(
          t("shipments.cartaPorte.platesMismatch", {
            document: info.trailerPlates.join(", "),
            form: formPlate,
          }),
        );
      }
      setWarnings(found);
    } catch (err) {
      setReadError(
        err instanceof CartaPorteReadError
          ? t(`shipments.cartaPorte.errors.${err.code}`)
          : t("shipments.cartaPorte.readError"),
      );
    }
  };

  const normalized = normalizeCfdiUuid(value ?? "");
  const formatError =
    normalized && !CFDI_UUID_PATTERN.test(normalized)
      ? t("shipments.cartaPorte.format")
      : null;

  return (
    <Stack gap={4}>
      <Group align="flex-end" gap="xs" wrap="nowrap">
        <TextInput
          label={t("shipments.cartaPorte.label")}
          description={t("shipments.cartaPorte.description")}
          placeholder="XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"
          style={{ flex: 1 }}
          maxLength={36}
          disabled={disabled}
          value={value ?? ""}
          onChange={(e) => {
            setSourceFile(null);
            setWarnings([]);
            setReadError(null);
            onChange(e.currentTarget.value.toUpperCase());
          }}
          error={error || readError || formatError}
        />
        <FileButton onChange={handleFile} accept=".xml,text/xml,application/xml">
          {(props) => (
            <AtomButton
              {...props}
              variant="light"
              disabled={disabled}
              leftSection={<IconFileCode size={16} />}>
              {t("shipments.cartaPorte.readXml")}
            </AtomButton>
          )}
        </FileButton>
      </Group>
      {sourceFile && (
        <Text size="xs" c="green">
          {t("shipments.cartaPorte.readFrom", { file: sourceFile })}
        </Text>
      )}
      {warnings.length > 0 && (
        <Alert color="yellow" variant="light" title={t("shipments.cartaPorte.checkTitle")}>
          <Stack gap={2}>
            {warnings.map((w) => (
              <Text key={w} size="sm">
                {w}
              </Text>
            ))}
          </Stack>
        </Alert>
      )}
    </Stack>
  );
}
