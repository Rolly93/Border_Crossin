/** @format */

import { TTypeOperation } from "../hooks/useShipments";

/**
 * Lectura de la Carta Porte (CFDI timbrado) en el navegador: el archivo no se
 * sube; solo el UUID viaja al backend.
 */
export const CFDI_UUID_PATTERN =
  /^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$/;

const TFD_NAMESPACE = "http://www.sat.gob.mx/TimbreFiscalDigital";
const MAX_FILE_BYTES = 5 * 1024 * 1024;

export interface CartaPorteInfo {
  /** Folio fiscal del timbre (TimbreFiscalDigital@UUID), en mayúsculas. */
  uuid: string | null;
  /** Entrada a México = southbound; salida = northbound. */
  direction: TTypeOperation | null;
  /** Placas de los remolques (Remolque@Placa), normalizadas. */
  trailerPlates: string[];
}

/** `code` permite mostrar el mensaje en el idioma de la interfaz (`shipments.cartaPorte.errors.<code>`). */
export class CartaPorteReadError extends Error {
  constructor(
    message: string,
    public readonly code: "invalidXml" | "notXml" | "tooLarge",
  ) {
    super(message);
  }
}

export const normalizePlate = (value: string | null | undefined): string =>
  (value ?? "").toUpperCase().replace(/[\s-]/g, "");

export const normalizeCfdiUuid = (value: string): string =>
  value.trim().toUpperCase();

// Por localName: Carta Porte 2.0 / 3.0 / 3.1 usan namespaces distintos.
const byLocalName = (doc: Document, name: string): Element[] =>
  Array.from(doc.getElementsByTagName("*")).filter((el) => el.localName === name);

export function parseCartaPorte(xml: string): CartaPorteInfo {
  const doc = new DOMParser().parseFromString(xml, "application/xml");
  if (doc.getElementsByTagName("parsererror").length > 0) {
    throw new CartaPorteReadError("El archivo no es un XML válido.", "invalidXml");
  }

  const stamp =
    doc.getElementsByTagNameNS(TFD_NAMESPACE, "TimbreFiscalDigital")[0] ??
    byLocalName(doc, "TimbreFiscalDigital")[0];
  const rawUuid = normalizeCfdiUuid(stamp?.getAttribute("UUID") ?? "");
  const uuid = CFDI_UUID_PATTERN.test(rawUuid) ? rawUuid : null;

  const movement = byLocalName(doc, "CartaPorte")[0]
    ?.getAttribute("EntradaSalidaMerc")
    ?.trim()
    .toLowerCase();
  const direction: TTypeOperation | null =
    movement === "entrada"
      ? "southbound"
      : movement === "salida"
        ? "northbound"
        : null;

  const trailerPlates = byLocalName(doc, "Remolque")
    .map((el) => normalizePlate(el.getAttribute("Placa")))
    .filter(Boolean);

  return { uuid, direction, trailerPlates };
}

export async function readCartaPorte(file: File): Promise<CartaPorteInfo> {
  if (!file.name.toLowerCase().endsWith(".xml")) {
    throw new CartaPorteReadError("Selecciona el archivo .xml de la Carta Porte.", "notXml");
  }
  if (file.size > MAX_FILE_BYTES) {
    throw new CartaPorteReadError("El archivo es demasiado grande (máximo 5 MB).", "tooLarge");
  }
  return parseCartaPorte(await file.text());
}
