/** @format */

import nacl from "tweetnacl";

/**
 * Cifrado de RFC, licencia, gafete y tag entre el navegador y el backend
 * (backend/utility/field_crypto.py). Lo usan los interceptores de api.ts: las páginas
 * trabajan con los valores normales.
 *
 * El par de llaves vive solo en memoria y cambia en cada carga de la página. Se usa
 * tweetnacl porque crypto.subtle no existe en http://<ip> (sin HTTPS).
 */
const PREFIX = "enc:v1:";
const FIELDS = new Set(["rfc", "licenseNumber", "gafetId", "tag"]);
const KEY_BYTES = nacl.box.publicKeyLength;
const NONCE_BYTES = nacl.box.nonceLength;

const mocked = import.meta.env.VITE_USE_MOCK === "true";
const keys = nacl.box.keyPair();

const toBase64 = (bytes: Uint8Array) => btoa(String.fromCharCode(...bytes));
const fromBase64 = (value: string) => Uint8Array.from(atob(value), (c) => c.charCodeAt(0));

export const CLIENT_KEY = toBase64(keys.publicKey);

/** Los datos simulados (mocks) no van cifrados. */
export const encryptsFields = !mocked;

function hasSensitiveField(value: unknown): value is Record<string, unknown> {
  return (
    typeof value === "object" &&
    value !== null &&
    !Array.isArray(value) &&
    Object.entries(value).some(([k, v]) => FIELDS.has(k) && typeof v === "string" && v !== "")
  );
}

function seal(value: string, serverKey: Uint8Array): string {
  const ephemeral = nacl.box.keyPair();
  const nonce = nacl.randomBytes(NONCE_BYTES);
  const box = nacl.box(new TextEncoder().encode(value), nonce, serverKey, ephemeral.secretKey);
  const out = new Uint8Array(KEY_BYTES + NONCE_BYTES + box.length);
  out.set(ephemeral.publicKey);
  out.set(nonce, KEY_BYTES);
  out.set(box, KEY_BYTES + NONCE_BYTES);
  return PREFIX + toBase64(out);
}

function open(token: string): string {
  try {
    const raw = fromBase64(token.slice(PREFIX.length));
    const plain = nacl.box.open(
      raw.slice(KEY_BYTES + NONCE_BYTES),
      raw.slice(KEY_BYTES, KEY_BYTES + NONCE_BYTES),
      raw.slice(0, KEY_BYTES),
      keys.secretKey,
    );
    return plain ? new TextDecoder().decode(plain) : "****";
  } catch {
    return "****";
  }
}

let serverKey: Promise<Uint8Array> | null = null;

/** Cifra los campos sensibles de un cuerpo (copia; no modifica el original). */
export async function encryptBody(
  body: unknown,
  fetchServerKey: () => Promise<string>,
): Promise<unknown> {
  if (!encryptsFields || !hasSensitiveField(body)) {
    return body;
  }
  serverKey ??= fetchServerKey()
    .then(fromBase64)
    .catch((err) => {
      serverKey = null; // se vuelve a pedir en el siguiente intento
      throw err;
    });
  // Sin llave no se manda nada: nunca se cae a texto plano.
  const key = await serverKey;
  return Object.fromEntries(
    Object.entries(body).map(([k, v]) => [
      k,
      FIELDS.has(k) && typeof v === "string" && v !== "" ? seal(v, key) : v,
    ]),
  );
}

/** Descifra, en cualquier nivel, los valores que el backend cifró para esta pestaña. */
export function decryptDeep<T>(value: T): T {
  if (typeof value === "string") {
    return (value.startsWith(PREFIX) ? open(value) : value) as T;
  }
  if (Array.isArray(value)) {
    return value.map(decryptDeep) as T;
  }
  if (value !== null && typeof value === "object" && Object.getPrototypeOf(value) === Object.prototype) {
    return Object.fromEntries(
      Object.entries(value).map(([k, v]) => [k, decryptDeep(v)]),
    ) as T;
  }
  return value;
}
