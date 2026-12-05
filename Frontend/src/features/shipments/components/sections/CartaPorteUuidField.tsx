/** @format */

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

const OPERATION_LABEL: Record<string, string> = {
  northbound: "Northbound",
  southbound: "Southbound",
};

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
        setReadError(
          "No se encontró el UUID (folio fiscal) en el archivo. Verifica que sea el XML timbrado o captúralo a mano.",
        );
        return;
      }
      onChange(info.uuid);
      setSourceFile(file.name);

      const found: string[] = [];
      if (info.direction && typeOperation && info.direction !== typeOperation) {
        found.push(
          `La Carta Porte es ${OPERATION_LABEL[info.direction]} y el embarque está como ${OPERATION_LABEL[typeOperation] ?? typeOperation}.`,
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
          `Las placas del remolque en la Carta Porte (${info.trailerPlates.join(", ")}) no coinciden con las capturadas (${formPlate}).`,
        );
      }
      setWarnings(found);
    } catch (err) {
      setReadError(
        err instanceof CartaPorteReadError
          ? err.message
          : "No se pudo leer el archivo.",
      );
    }
  };

  const normalized = normalizeCfdiUuid(value ?? "");
  const formatError =
    normalized && !CFDI_UUID_PATTERN.test(normalized)
      ? "Formato: XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"
      : null;

  return (
    <Stack gap={4}>
      <Group align="flex-end" gap="xs" wrap="nowrap">
        <TextInput
          label="UUID Carta Porte (opcional)"
          description="Folio fiscal del CFDI timbrado; se envía al cliente para el DODA."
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
              Leer XML
            </AtomButton>
          )}
        </FileButton>
      </Group>
      {sourceFile && (
        <Text size="xs" c="green">
          UUID leído de {sourceFile}
        </Text>
      )}
      {warnings.length > 0 && (
        <Alert color="yellow" variant="light" title="Revisa la Carta Porte">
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
