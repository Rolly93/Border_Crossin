/** @format */
// @vitest-environment jsdom

import { describe, expect, it } from "vitest";
import { parseCartaPorte, readCartaPorte } from "./cartaPorte";

// CFDI mínimo con Carta Porte 3.1 (datos ficticios).
const stamped = (movement: string, plate: string, uuid: string) => `<?xml version="1.0" encoding="utf-8"?>
<cfdi:Comprobante xmlns:cfdi="http://www.sat.gob.mx/cfd/4" xmlns:cartaporte31="http://www.sat.gob.mx/CartaPorte31" Version="4.0">
  <cfdi:Complemento>
    <cartaporte31:CartaPorte Version="3.1" TranspInternac="Sí" EntradaSalidaMerc="${movement}">
      <cartaporte31:Mercancias>
        <cartaporte31:Autotransporte>
          <cartaporte31:Remolques><cartaporte31:Remolque SubTipoRem="CTR007" Placa="${plate}" /></cartaporte31:Remolques>
        </cartaporte31:Autotransporte>
      </cartaporte31:Mercancias>
    </cartaporte31:CartaPorte>
    <tfd:TimbreFiscalDigital xmlns:tfd="http://www.sat.gob.mx/TimbreFiscalDigital" Version="1.1" UUID="${uuid}" />
  </cfdi:Complemento>
</cfdi:Comprobante>`;

describe("parseCartaPorte", () => {
  it("lee UUID, sentido y placas del remolque", () => {
    const info = parseCartaPorte(
      stamped("Entrada", "36-uk 2v", "fa9c5e63-6f51-420b-9a23-20526c225cf4"),
    );
    expect(info).toEqual({
      uuid: "FA9C5E63-6F51-420B-9A23-20526C225CF4",
      direction: "southbound",
      trailerPlates: ["36UK2V"],
    });
  });

  it("salida = northbound", () => {
    const info = parseCartaPorte(
      stamped("Salida", "ABC123", "11111111-2222-3333-4444-555555555555"),
    );
    expect(info.direction).toBe("northbound");
  });

  it("sin timbre no hay UUID", () => {
    const xml = stamped("Entrada", "X1", "x").replace(/<tfd:TimbreFiscalDigital[^>]*\/>/, "");
    expect(parseCartaPorte(xml).uuid).toBeNull();
  });

  it("UUID con formato inválido se ignora", () => {
    expect(parseCartaPorte(stamped("Entrada", "X1", "no-es-uuid")).uuid).toBeNull();
  });

  it("rechaza un XML mal formado", () => {
    expect(() => parseCartaPorte("<cfdi:Comprobante")).toThrow("no es un XML válido");
  });
});

describe("readCartaPorte", () => {
  it("rechaza archivos que no son .xml", async () => {
    const file = new File(["hola"], "factura.pdf");
    await expect(readCartaPorte(file)).rejects.toThrow(".xml");
  });
});
