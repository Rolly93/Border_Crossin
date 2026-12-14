"""Ventanas pequeñas del ícono: dirección para otros equipos y llave de AWS."""

import html
import os

import settings

STYLE = """
<meta name="color-scheme" content="light">
<style>
 /* Siempre claro: con Windows en modo oscuro, WebView2 pinta fondo y controles oscuros. */
 :root{color-scheme:light}
 html,body{background:#fff;color:#1f2937}
 body{font-family:'Segoe UI',sans-serif;margin:24px}
 h2{margin:0 0 8px;font-size:20px;color:#111827} p{margin:6px 0;font-size:14px}
 .url{font-size:18px;font-weight:600;color:#125ea8;word-break:break-all}
 .muted{color:#6b7280;font-size:12px} .qr{margin:12px auto;width:220px}
 .qr svg{width:220px;height:220px;background:#fff}
 input{width:100%;padding:8px 10px;font-size:14px;box-sizing:border-box;background:#fff;color:#111827;
  border:1px solid #9ca3af;border-radius:6px}
 input::placeholder{color:#9ca3af}
 input:focus{outline:2px solid #125ea8;outline-offset:1px;border-color:#125ea8}
 button{margin-top:12px;padding:8px 16px;font-size:14px;cursor:pointer;background:#125ea8;color:#fff;
  border:none;border-radius:6px}
 button:hover{background:#0f4c88} button:disabled{background:#9ca3af;cursor:default}
 .ok{color:#15803d} .err{color:#b91c1c}
</style>
"""


def lan_page(found: dict) -> str:
    from utility.lan_address import qr_svg

    main = found.get("ip") or found.get("name")
    if not main:
        body = "<h2>Sin red</h2><p>Este equipo no está conectado a una red. Conéctalo al Wi-Fi o cable.</p>"
    else:
        alt = found.get("name") if found.get("ip") else None
        body = (
            "<h2>Conectar otro equipo</h2>"
            "<p>En otra computadora o celular <b>conectado a la misma red</b>, abre el navegador y escribe:</p>"
            f"<p class='url'>{html.escape(main)}</p>"
            f"<div class='qr'>{qr_svg(main)}</div>"
            "<p class='muted'>O escanea el código con la cámara del celular.</p>"
        )
        if alt:
            body += f"<p class='muted'>También funciona con el nombre del equipo: {html.escape(alt)}</p>"
        body += (
            "<p class='muted'>Si la dirección cambia (el router asignó otra), vuelve aquí. Para que no cambie, "
            "reserva la IP de este equipo en el router.</p>"
        )
    return f"<html><head><meta charset='utf-8'>{STYLE}</head><body>{body}</body></html>"


def aws_page() -> str:
    configured = bool(settings.read().get("APIKEY_AWS"))
    state = "Ya hay una llave guardada." if configured else "Sin llave: no se envían correos ni alertas."
    return f"""<html><head><meta charset='utf-8'>{STYLE}</head><body>
<h2>Llave de AWS</h2>
<p>La llave llegó por correo al contratar los avisos (correo y WhatsApp). {state}</p>
<input id="key" type="password" placeholder="Pega aquí la llave" autocomplete="off">
<button onclick="save()">Guardar y comprobar</button>
<p id="msg"></p>
<script>
async function save() {{
  const msg = document.getElementById('msg');
  const btn = document.querySelector('button');
  msg.className = ''; msg.textContent = 'Comprobando...'; btn.disabled = true;
  try {{
    const r = await window.pywebview.api.save(document.getElementById('key').value);
    msg.className = r.ok ? 'ok' : 'err'; msg.textContent = r.message;
  }} finally {{ btn.disabled = false; }}
}}
</script></body></html>"""


class AwsApi:
    """La comprueba con la Lambda ({"action":"status"}) antes de guardarla. Nunca la muestra."""

    def save(self, key: str) -> dict:
        import build_info
        import httpx
        from integrations.aws_lambda_client import AssignationLambdaClient, ServiceBlocked

        key = (key or "").strip()
        endpoint = settings.read().get("ENDPOINT_AWS") or build_info.ENDPOINT_AWS
        if not key:
            return {"ok": False, "message": "Pega la llave."}
        if not endpoint:
            return {"ok": False, "message": "Esta versión no tiene la dirección del servicio de AWS."}
        try:
            status = AssignationLambdaClient(endpoint_url=endpoint, api_key=key, timeout=15).get_status()
        except ServiceBlocked as blocked:
            return {"ok": False, "message": f"AWS rechazó la llave ({blocked.code})."}
        except httpx.HTTPError as exc:
            return {"ok": False, "message": f"No se pudo conectar con AWS ({type(exc).__name__}). Revisa internet."}
        settings.update(APIKEY_AWS=key)
        os.environ["ENDPOINT_AWS"], os.environ["APIKEY_AWS"] = endpoint, key
        services = ", ".join(status.get("services") or []) or "ninguno"
        return {"ok": True, "message": f"Guardada. Servicios contratados: {services}."}
