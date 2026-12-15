"""Ventanas pequeñas del ícono: dirección para otros equipos, llave de AWS, idioma y accesos directos."""

import html
import json
import os
import threading

import settings
import texts
from texts import t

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
 input[type=password],input[type=text]{width:100%;padding:8px 10px;font-size:14px;box-sizing:border-box;
  background:#fff;color:#111827;border:1px solid #9ca3af;border-radius:6px}
 input::placeholder{color:#9ca3af}
 input:focus{outline:2px solid #125ea8;outline-offset:1px;border-color:#125ea8}
 input[type=checkbox]{width:18px;height:18px;accent-color:#125ea8;margin:0 8px 0 0;flex:none}
 label.check{display:flex;align-items:center;margin:10px 0;font-size:14px;cursor:pointer}
 button{margin-top:12px;padding:8px 16px;font-size:14px;font-family:inherit;cursor:pointer;background:#125ea8;color:#fff;
  border:none;border-radius:6px}
 button:hover{background:#0f4c88} button:disabled{background:#9ca3af;cursor:default}
 button.secondary{background:#fff;color:#125ea8;border:1px solid #125ea8;margin-left:8px}
 button.secondary:hover{background:#eff6ff}
 .langs{display:flex;gap:12px;margin-top:18px}
 .langs button{flex:1;margin:0;padding:16px;font-size:18px}
 .warn{background:#fef3c7;color:#92400e;border-radius:6px;padding:8px 10px;font-size:13px}
 .ok{color:#15803d} .err{color:#b91c1c}
</style>
"""


def _page(body: str) -> str:
    return f"<html lang='{texts.language()}'><head><meta charset='utf-8'>{STYLE}</head><body>{body}</body></html>"


def lan_page(found: dict) -> str:
    from utility.lan_address import qr_svg

    main = found.get("ip") or found.get("name")
    if not main:
        body = f"<h2>{t('lan.no_net_title')}</h2><p>{t('lan.no_net')}</p>"
    else:
        alt = found.get("name") if found.get("ip") else None
        body = (
            f"<h2>{t('lan.title')}</h2>"
            f"<p>{t('lan.open_in')}</p>"
            f"<p class='url'>{html.escape(main)}</p>"
            f"<div class='qr'>{qr_svg(main)}</div>"
            f"<p class='muted'>{t('lan.scan')}</p>"
        )
        if alt:
            body += f"<p class='muted'>{html.escape(t('lan.alt', name=alt))}</p>"
        body += f"<p class='muted'>{t('lan.changes')}</p>"
    return _page(body)


def aws_page() -> str:
    configured = bool(settings.read().get("APIKEY_AWS"))
    state = t("aws.has_key") if configured else t("aws.no_key")
    checking = json.dumps(t("aws.checking"))
    return _page(f"""
<h2>{t('aws.title')}</h2>
<p>{html.escape(t('aws.intro', state=state))}</p>
<input id="key" type="password" placeholder="{html.escape(t('aws.placeholder'))}" autocomplete="off">
<button onclick="save()">{t('aws.save')}</button>
<p id="msg"></p>
<script>
async function save() {{
  const msg = document.getElementById('msg');
  const btn = document.querySelector('button');
  msg.className = ''; msg.textContent = {checking}; btn.disabled = true;
  try {{
    const r = await window.pywebview.api.save(document.getElementById('key').value);
    msg.className = r.ok ? 'ok' : 'err'; msg.textContent = r.message;
  }} finally {{ btn.disabled = false; }}
}}
</script>""")


class AwsApi:
    """La comprueba con la Lambda ({"action":"status"}) antes de guardarla. Nunca la muestra."""

    def save(self, key: str) -> dict:
        import build_info
        import httpx
        from integrations.aws_lambda_client import AssignationLambdaClient, ServiceBlocked

        key = (key or "").strip()
        endpoint = settings.read().get("ENDPOINT_AWS") or build_info.ENDPOINT_AWS
        if not key:
            return {"ok": False, "message": t("aws.empty")}
        if not endpoint:
            return {"ok": False, "message": t("aws.no_endpoint")}
        try:
            status = AssignationLambdaClient(endpoint_url=endpoint, api_key=key, timeout=15).get_status()
        except ServiceBlocked as blocked:
            return {"ok": False, "message": t("aws.blocked", code=blocked.code)}
        except httpx.HTTPError as exc:
            return {"ok": False, "message": t("aws.no_connect", error=type(exc).__name__)}
        settings.update(APIKEY_AWS=key)
        os.environ["ENDPOINT_AWS"], os.environ["APIKEY_AWS"] = endpoint, key
        services = ", ".join(status.get("services") or []) or t("aws.none")
        return {"ok": True, "message": t("aws.saved", services=services)}


# --- Bienvenida: idioma y accesos directos ---------------------------------------------------


def language_page() -> str:
    """Siempre en los dos idiomas: todavía no sabemos cuál lee el usuario."""
    return _page("""
<h2>Idioma / Language</h2>
<p>Elige el idioma de XBorder.<br>Choose the language for XBorder.</p>
<div class="langs">
  <button onclick="pick('es', this)">Español</button>
  <button onclick="pick('en', this)">English</button>
</div>
<script>
function pick(lang, btn) {
  document.querySelectorAll('button').forEach(b => b.disabled = true);
  window.pywebview.api.set_language(lang);
}
</script>""")


def shortcuts_page() -> str:
    import shortcuts

    if not shortcuts.available():
        return _page(f"<h2>{t('setup.title')}</h2><p>{t('setup.dev_only')}</p>"
                     f"<button onclick='window.pywebview.api.close()'>{t('setup.close')}</button>")
    risky = shortcuts.risky_location()
    warning = f"<p class='warn'>{html.escape(t('setup.risky', folder=risky))}</p>" if risky else ""
    working = json.dumps(t("setup.working"))
    close = json.dumps(html.escape(t("setup.close")))
    return _page(f"""
<h2>{t('setup.title')}</h2>
<p>{t('setup.intro')}</p>
<label class="check"><input type="checkbox" id="start_menu" checked>{html.escape(t('setup.start_menu'))}</label>
<label class="check"><input type="checkbox" id="desktop" checked>{t('setup.desktop')}</label>
{warning}
<div id="buttons">
  <button id="create" onclick="create()">{t('setup.create')}</button>
  <button class="secondary" onclick="window.pywebview.api.close()">{t('setup.later')}</button>
</div>
<p id="msg"></p>
<p class="muted">{t('setup.later_hint')}</p>
<script>
async function create() {{
  const msg = document.getElementById('msg');
  const btn = document.getElementById('create');
  msg.className = ''; msg.textContent = {working}; btn.disabled = true;
  const r = await window.pywebview.api.create(
    document.getElementById('start_menu').checked, document.getElementById('desktop').checked);
  msg.className = r.ok ? 'ok' : 'err'; msg.textContent = r.message;
  if (r.ok) {{
    document.getElementById('buttons').innerHTML =
      '<button onclick="window.pywebview.api.close()">' + {close} + '</button>';
  }} else {{ btn.disabled = false; }}
}}
</script>""")


class SetupApi:
    """Ventana de bienvenida. mode: "welcome" (idioma y luego accesos), "language" o "shortcuts".
    on_language(lang) avisa al programa del idioma elegido (recarga la ventana principal)."""

    def __init__(self, mode: str, on_language=None):
        self._mode = mode
        self._on_language = on_language
        self._window = None

    def attach(self, window) -> None:
        self._window = window

    def set_language(self, lang: str) -> None:
        lang = texts.normalize(lang)
        settings.update(LANGUAGE=lang)
        texts.set_language(lang)
        if self._on_language:
            self._on_language(lang)
        if self._mode == "language":
            self.close()
        else:
            self._later(self._show_shortcuts)

    def _show_shortcuts(self) -> None:
        if self._window:
            self._window.set_title(t("setup.window"))
            self._window.load_html(shortcuts_page())

    def create(self, start_menu: bool, desktop: bool) -> dict:
        import shortcuts

        wanted = [p for p, on in (("start_menu", start_menu), ("desktop", desktop)) if on]
        if not wanted:
            return {"ok": False, "message": t("setup.nothing")}
        try:
            done = shortcuts.create(wanted)
        except Exception as exc:  # noqa: BLE001 - se muestra en la ventana
            print(f"[shortcuts] {type(exc).__name__}: {exc}")
            return {"ok": False, "message": t("setup.failed", error=str(exc))}
        if not done:
            return {"ok": False, "message": t("setup.nothing")}
        places = ", ".join(t(f"setup.place.{p}") for p in done)
        return {"ok": True, "message": t("setup.created", places=places)}

    def close(self) -> None:
        if self._window:
            self._later(self._window.destroy)

    @staticmethod
    def _later(action) -> None:
        """Cambiar o cerrar la página DESPUÉS de responder a la llamada de JS; si no, pywebview
        intenta devolver el resultado a una página que ya no existe (error en el log)."""
        timer = threading.Timer(0.2, action)
        timer.daemon = True
        timer.start()
