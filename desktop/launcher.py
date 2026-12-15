"""XBorder Desktop: el sistema completo en un solo .exe.

    - Servidor (FastAPI) en 0.0.0.0:<puerto>: entrega la aplicación y la API a este equipo y a
      los demás de la misma red (http://<ip>:<puerto>).
    - Ventana propia (pywebview). Cerrarla la esconde: el ícono junto al reloj sigue sirviendo
      a los demás; "Salir" lo detiene todo.
    - Respaldo diario, avisos de versión nueva y actualización con regreso automático.

Desarrollo (sin compilar):  desktop\\.venv\\Scripts\\python desktop\\launcher.py
"""

import argparse
import ctypes
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

import paths
import texts
from texts import t

DETACHED_PROCESS = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_NO_WINDOW = 0x08000000
MB_OK, MB_YESNO, MB_ICONWARNING, MB_ICONERROR, MB_ICONINFO, MB_TOPMOST = 0x0, 0x4, 0x30, 0x10, 0x40, 0x40000
MB_SETFOREGROUND = 0x10000
IDYES = 6
TITLE = "XBorder Desktop"


def message_box(text: str, style: int = MB_OK | MB_ICONINFO) -> int:
    if os.name != "nt":
        print(text)
        return IDYES
    return ctypes.windll.user32.MessageBoxW(None, text, TITLE, style | MB_TOPMOST)


def setup_output() -> None:
    """Sin consola (.exe), lo que el sistema imprime va a logs\\xborder.log (máx. ~10 MB + 1 anterior)."""
    paths.LOGS.mkdir(parents=True, exist_ok=True)
    log_file = paths.LOGS / "xborder.log"
    if log_file.exists() and log_file.stat().st_size > 10 * 1024 * 1024:
        os.replace(log_file, log_file.with_suffix(".log.1"))
    stream = open(log_file, "a", encoding="utf-8", buffering=1)
    sys.stdout = stream
    sys.stderr = stream


def configure_environment(values: dict[str, str], port: int) -> None:
    """Todo lo que el backend lee del entorno, fijado antes de importarlo (gana sobre cualquier .env)."""
    import build_info

    endpoint = values.get("ENDPOINT_AWS") or build_info.ENDPOINT_AWS
    api_key = values.get("APIKEY_AWS", "")
    os.environ.update(
        {
            "ENVIRONMENT": "production",
            "XB_DESKTOP": "1",
            "XB_PORT": str(port),
            "DATABASE_URL": f"sqlite:///{paths.DB_FILE.as_posix()}",
            "JWT_SECRET_KEY": values["JWT_SECRET_KEY"],
            "FERNET_KEY": values["FERNET_KEY"],
            "XML_ROOT": str(paths.XML),
            "UPDATES_DIR": str(paths.UPDATES),
            "FRONTEND_DIST": str(paths.FRONTEND_DIST),
            "APP_VERSION": build_info.VERSION,
            "CORS_ORIGINS": "",
            "JSON_LOGS": "false",
            # Los dos o ninguno (producción lo exige).
            "ENDPOINT_AWS": endpoint if api_key and endpoint else "",
            "APIKEY_AWS": api_key if api_key and endpoint else "",
            "INSTALLATION_NAME": values.get("INSTALLATION_NAME", os.getenv("COMPUTERNAME", "desktop")),
        }
    )
    sys.path.insert(0, str(paths.BACKEND))


def choose_port(values: dict[str, str]) -> int:
    import settings
    import winutil

    preferred = int(values.get("PORT", "8765"))
    for port in range(preferred, preferred + 20):
        if winutil.port_free(port):
            if port != preferred:
                settings.update(PORT=str(port))
            return port
    raise SystemExit(t("start.ports", first=preferred, last=preferred + 19))


def texts_saved() -> bool:
    """El usuario ya eligió idioma (LANGUAGE en settings.env)."""
    import settings

    return bool(settings.read().get("LANGUAGE"))


def health(port: int, timeout: float = 3) -> dict | None:
    import json

    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:
        return None


def release_database() -> None:
    """Cierra las conexiones de este proceso a SQLite (los archivos -wal/-shm quedan libres)."""
    try:
        from database import engine

        engine.dispose()
    except Exception as exc:  # noqa: BLE001
        print(f"[db] dispose: {exc}")


def page_ok(port: int) -> bool:
    """La aplicación (index.html) también carga, no solo la API."""
    request = urllib.request.Request(f"http://127.0.0.1:{port}/", headers={"Accept": "text/html"})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status == 200 and b'id="root"' in response.read()
    except Exception:
        return False


def launch_independent(args: list[str]) -> subprocess.Popen:
    """Abre otra copia del .exe como programa aparte. Sin PYINSTALLER_RESET_ENVIRONMENT la copia
    nueva usaría la carpeta temporal de esta, que se borra al cerrar esta."""
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    return subprocess.Popen(args, env=env, creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP, close_fds=True)


class Server:
    """uvicorn en un hilo: un solo proceso (los avisos en vivo viven en memoria)."""

    def __init__(self, port: int):
        import uvicorn

        import main as backend_main  # crea/actualiza las tablas y cifra lo pendiente

        self.port = port
        config = uvicorn.Config(
            backend_main.app, host="0.0.0.0", port=port, log_config=None, access_log=False, lifespan="on",
            # Cada página abierta mantiene /events/stream (SSE) sin fin: sin este límite, uvicorn
            # espera para siempre a que se cierren y "Salir" (o una actualización) se queda colgado.
            timeout_graceful_shutdown=3,
        )
        self.server = uvicorn.Server(config)
        self.thread: threading.Thread | None = None

    def start(self) -> None:
        self.thread = threading.Thread(target=self.server.run, name="uvicorn", daemon=True)
        self.thread.start()
        for _ in range(300):
            if self.server.started:
                return
            if not self.thread.is_alive():
                break
            time.sleep(0.1)
        raise SystemExit(t("start.server", port=self.port, logs=paths.LOGS))

    def stop(self) -> None:
        self.server.should_exit = True
        if self.thread:
            self.thread.join(timeout=8)
            if self.thread.is_alive():
                print("[desktop] el servidor no se detuvo a tiempo: cierre forzado")
                self.server.force_exit = True
                self.thread.join(timeout=2)


class App:
    def __init__(self, port: int, server: Server):
        self.port = port
        self.server = server
        self.window = None
        self.icon = None
        self.quitting = False
        self.asking = False
        self.hidden_notice_shown = False
        self.setup_window = None
        # El aviso del firewall espera a que se cierre la bienvenida (no se enciman dos ventanas).
        self.setup_done = threading.Event()

    # --- ventana -------------------------------------------------------------------------
    @property
    def local_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def on_closing(self):
        if self.quitting:
            return True
        self.window.hide()
        if not self.hidden_notice_shown and self.icon:
            self.hidden_notice_shown = True
            self.icon.notify(t("notice.hidden"), TITLE)
        return False

    def show(self, *_):
        if self.window:
            self.window.show()
            self.window.restore()

    # --- ícono junto al reloj --------------------------------------------------------------
    def build_tray(self):
        import pystray

        from icon import make_image

        def text(key):  # se lee cada vez que se abre el menú: sigue el idioma elegido
            return lambda _item: t(key)

        menu = pystray.Menu(
            pystray.MenuItem(text("tray.open"), self.show, default=True),
            pystray.MenuItem(text("tray.lan"), self.show_lan),
            pystray.MenuItem(text("tray.copy"), self.copy_lan),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(text("tray.aws"), self.show_aws),
            pystray.MenuItem(text("tray.folder"), lambda *_: __import__("winutil").open_folder(paths.ROOT)),
            pystray.MenuItem(text("tray.shortcuts"), lambda *_: self.open_setup("shortcuts")),
            pystray.MenuItem(text("tray.language"), lambda *_: self.open_setup("language")),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(text("tray.quit"), self.ask_quit),
        )
        self.icon = pystray.Icon("xborder", make_image(64), TITLE, menu)
        self.icon.run_detached()

    def lan_urls(self) -> dict:
        from utility.lan_address import urls

        return urls()

    def copy_lan(self, *_):
        import winutil

        found = self.lan_urls()
        text = found["ip"] or found["name"] or self.local_url
        winutil.copy_to_clipboard(text)
        if self.icon:
            self.icon.notify(t("notice.copied", text=text), TITLE)

    def show_lan(self, *_):
        import webview

        from pages import lan_page

        found = self.lan_urls()
        webview.create_window(
            t("lan.window"), html=lan_page(found), width=460, height=600, resizable=False,
            background_color="#FFFFFF",
        )

    def show_aws(self, *_):
        import webview

        from pages import AwsApi, aws_page

        webview.create_window(
            t("aws.window"), html=aws_page(), js_api=AwsApi(), width=520, height=420, resizable=False,
            background_color="#FFFFFF",
        )

    def open_setup(self, mode: str):
        """Bienvenida ("welcome": idioma y accesos), o desde el ícono: "language" / "shortcuts"."""
        import webview

        from pages import SetupApi, language_page, shortcuts_page

        if self.setup_window is not None:
            try:
                self.setup_window.show()
                self.setup_window.restore()
                return
            except Exception:  # noqa: BLE001 - ya estaba cerrada
                self.setup_window = None
        ask_language = mode == "language" or (mode == "welcome" and not texts_saved())
        api = SetupApi(mode, on_language=self.language_changed)
        window = webview.create_window(
            "Idioma / Language" if ask_language else t("setup.window"),
            html=language_page() if ask_language else shortcuts_page(),
            js_api=api, width=500, height=440, resizable=False, background_color="#FFFFFF",
            on_top=mode == "welcome",
        )
        api.attach(window)
        self.setup_window = window
        window.events.closed += lambda: self.setup_closed(mode)

    def setup_closed(self, mode: str):
        import settings

        self.setup_window = None
        if mode == "welcome":
            settings.update(SHORTCUTS_ASKED="1")
            self.show()
            self.setup_done.set()

    def language_changed(self, lang: str):
        """La aplicación web toma el idioma de ?lng= (y lo recuerda); el menú del ícono, al abrirse."""
        print(f"[desktop] idioma: {lang}")
        if self.window:
            self.window.load_url(f"{self.local_url}/?lng={lang}")
        if self.icon:
            try:
                self.icon.update_menu()
            except Exception:  # noqa: BLE001
                pass

    def ask_quit(self, *_):
        """Menú "Salir": el ícono (pystray) no debe quedar bloqueado esperando la respuesta."""
        if self.asking or self.quitting:
            return
        self.asking = True
        threading.Thread(target=self._confirm_and_quit, name="quit-ask", daemon=True).start()

    def _confirm_and_quit(self):
        try:
            print("[desktop] salir: pregunta")
            answer = message_box(
                t("quit.question"),
                MB_YESNO | MB_ICONWARNING | MB_SETFOREGROUND,
            )
            print(f"[desktop] salir: respuesta {'si' if answer == IDYES else 'no'}")
            if answer == IDYES:
                self.quit()
        finally:
            self.asking = False

    def quit(self):
        """Cierra todo sin bloquear a quien lo llama (el menú del ícono no se congela)."""
        if self.quitting:
            return
        self.quitting = True
        # Red de seguridad: pase lo que pase, el proceso termina y libera la instancia única.
        watchdog = threading.Timer(10, os._exit, (0,))
        watchdog.daemon = True
        watchdog.start()
        threading.Thread(target=self._shutdown, name="quit", daemon=True).start()

    def _shutdown(self):
        import webview

        print("[desktop] salir: ocultando ventanas")
        for window in list(webview.windows):
            try:
                window.hide()
            except Exception as exc:  # noqa: BLE001
                print(f"[desktop] salir: hide {exc}")
        print("[desktop] salir: deteniendo servidor")
        self.server.stop()
        print("[desktop] salir: quitando icono")
        if self.icon:
            try:
                self.icon.stop()
            except Exception as exc:  # noqa: BLE001
                print(f"[desktop] salir: icono {exc}")
        print("[desktop] salir: liberando base de datos")
        release_database()
        print("[desktop] salir: cerrando ventanas")
        sys.stdout.flush()
        sys.stderr.flush()
        for window in list(webview.windows):
            try:
                window.destroy()
            except Exception as exc:  # noqa: BLE001
                print(f"[desktop] salir: destroy {exc}")
        # No depende de que webview.start() regrese: servidor, base e icono ya estan cerrados.
        time.sleep(0.5)
        print("[desktop] salir: listo")
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(0)

    # --- trabajo de fondo ----------------------------------------------------------------
    def background(self):
        import backup
        import updater

        try:
            import settings
            import shortcuts

            shortcuts.refresh_if_moved(settings.read())
        except Exception as exc:  # noqa: BLE001
            print(f"[shortcuts] {type(exc).__name__}: {exc}")
        last_slow = 0.0
        while not self.quitting:
            time.sleep(1)
            if paths.SHOW_FLAG.exists():  # alguien abrió el .exe otra vez
                paths.SHOW_FLAG.unlink(missing_ok=True)
                self.show()
            if time.monotonic() - last_slow < 60:
                continue
            last_slow = time.monotonic()
            try:
                if not backup.made_today():
                    backup.create("diario")
            except Exception as exc:
                print(f"[backup] {exc}")
            if updater.enabled():
                try:
                    updater.check()
                    if available := updater.due_request():
                        self.apply_update(available)
                except Exception as exc:
                    print(f"[update] {type(exc).__name__}: {exc}")

    def apply_update(self, available: dict):
        """Respalda, cambia el .exe y vigila que la versión nueva arranque; si no, regresa todo."""
        import backup
        import updater
        import winutil

        version = available["version"]
        started = updater.stamp()
        updater.set_status("running", version, started)
        try:
            new_exe = updater.download(available)
            saved = backup.create("actualizacion")
        except Exception as exc:
            updater.set_status("failed", version, started, f"No se pudo preparar: {exc}. Sigue la version actual.")
            updater.log(f"Fallo antes de instalar {version}: {exc}")
            return

        exe = paths.EXE
        old = exe.with_name(f"{exe.stem}.old{exe.suffix}")
        self.show()
        self.window.load_html(
            "<body style='font-family:sans-serif;text-align:center;padding-top:20vh'>"
            f"<h2>{t('update.title', version=version)}</h2><p>{t('update.body')}</p></body>"
        )
        self.server.stop()
        release_database()  # que la versión nueva (o el regreso) tenga la base libre
        winutil.release_single_instance()
        try:
            old.unlink(missing_ok=True)
            os.replace(exe, old)  # Windows permite renombrar un .exe en uso
            shutil.copy2(new_exe, exe)
        except OSError as exc:
            if not exe.exists() and old.exists():
                os.replace(old, exe)
            updater.set_status("failed", version, started, f"No se pudo reemplazar el programa: {exc}")
            self.restart(exe)
            return

        child = launch_independent([str(exe), "--after-update"])
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            info = health(self.port)
            if info and info.get("version") == version and info.get("status") == "ok" and page_ok(self.port):
                updater.set_status("ok", version, started, f"XBorder actualizado a la version {version}. Datos conservados.")
                updater.remove("available.json")
                new_exe.unlink(missing_ok=True)
                updater.log(f"Resultado: ok, version instalada {version}")
                self.quit()
                return
            if child.poll() is not None and not health(self.port):
                break
            time.sleep(2)

        # La versión nueva no arrancó: se regresa el programa y la base de antes. Pase lo que pase,
        # se informa el resultado y se vuelve a abrir la versión anterior.
        import build_info

        problems = []
        try:
            subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"], capture_output=True,
                           creationflags=CREATE_NO_WINDOW, check=False)
            for _ in range(30):
                try:
                    os.replace(old, exe)
                    break
                except OSError:
                    time.sleep(1)
            else:
                problems.append("no se pudo regresar el programa")
            release_database()
            backup.restore(saved)
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{type(exc).__name__}: {exc}")
        detail = f" Atencion: {'; '.join(problems)}." if problems else ""
        updater.set_status(
            "failed", version, started,
            f"La version {version} no arranco; se regreso a la {build_info.VERSION} con los datos de antes de actualizar.{detail}",
        )
        updater.log(f"Resultado: fallo, se regreso a {build_info.VERSION}{detail}")
        self.restart(exe)

    def restart(self, exe: Path):
        launch_independent([str(exe)])
        self.quit()

    # --- arranque ------------------------------------------------------------------------
    def first_run_firewall(self, values: dict[str, str]):
        import settings
        import winutil

        if os.name != "nt" or values.get("FIREWALL_ASKED") == str(self.port):
            return
        self.setup_done.wait()
        if self.quitting:
            return
        if not winutil.firewall_rule_exists(self.port):
            answer = message_box(t("firewall.question", port=self.port), MB_YESNO | MB_ICONINFO | MB_SETFOREGROUND)
            if answer == IDYES and not winutil.request_firewall_rule(self.port):
                message_box(t("firewall.failed"), MB_OK | MB_ICONWARNING)
                return
        settings.update(FIREWALL_ASKED=str(self.port))

    def run(self, values: dict[str, str]):
        import webview

        # Descargas desde la app (p. ej. Excel del historial): pywebview las bloquea por defecto.
        webview.settings["ALLOW_DOWNLOADS"] = True

        # Primera vez (también la primera tras actualizar desde una versión sin esto): idioma y
        # accesos directos antes de mostrar la aplicación.
        welcome = os.name == "nt" and not values.get("SHORTCUTS_ASKED")
        start_url = self.local_url + (f"/?lng={texts.language()}" if values.get("LANGUAGE") and welcome else "")
        self.window = webview.create_window(
            "XBorder", start_url, width=1366, height=860, min_size=(1000, 650), text_select=True,
            hidden=welcome,
        )
        self.window.events.closing += self.on_closing
        self.build_tray()
        if welcome:
            self.open_setup("welcome")
        else:
            self.setup_done.set()
        threading.Thread(target=self.first_run_firewall, args=(values,), daemon=True).start()
        threading.Thread(target=self.background, name="background", daemon=True).start()
        webview.start(private_mode=False, storage_path=str(paths.ROOT / "webview"))


def main() -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--after-update", action="store_true")
    args, _ = parser.parse_known_args()
    sys.argv = sys.argv[:1]  # el backend no debe ver nuestros argumentos

    paths.ensure()
    if paths.FROZEN:
        setup_output()

    import winutil

    if not winutil.acquire_single_instance():
        paths.SHOW_FLAG.touch()  # la copia abierta muestra su ventana
        return 0

    try:
        import settings
        import updater

        values = settings.load_or_create()
        texts.set_language(values.get("LANGUAGE"))
        port = choose_port(values)
        configure_environment(values, port)
        updater.settle_interrupted()
        server = Server(port)
        from scripts.init_db import init_database

        init_database()
        server.start()
    except SystemExit as exc:
        message_box(t("start.failed", detail=exc), MB_OK | MB_ICONERROR)
        return 1
    except Exception as exc:  # noqa: BLE001 - se muestra y queda en el log
        import traceback

        traceback.print_exc()
        message_box(t("start.failed_log", detail=f"{type(exc).__name__}: {exc}", logs=paths.LOGS), MB_OK | MB_ICONERROR)
        return 1

    print(f"[desktop] XBorder {os.environ['APP_VERSION']} en http://0.0.0.0:{port} (after_update={args.after_update})")
    App(port, server).run(values)
    # La ventana ya cerró: se termina aquí aunque quede algún hilo vivo (ícono, webview,
    # trabajadores del servidor), para no dejar un proceso fantasma con la instancia tomada.
    print("[desktop] salir: listo")
    release_database()
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)


if __name__ == "__main__":
    sys.exit(main())
