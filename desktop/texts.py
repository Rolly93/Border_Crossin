"""Textos de XBorder Desktop (lo que se ve en Windows: ícono, avisos, ventanas pequeñas).

El idioma lo elige el usuario la primera vez (LANGUAGE en settings.env) y se cambia desde el
ícono ("Idioma / Language"). Los dos idiomas deben tener las mismas llaves y las mismas variables
{x}: lo revisa test_texts.py. Los mensajes del servidor (actualizaciones, respaldos) siguen en
español, como en la aplicación web.
"""

LANGUAGES = ("es", "en")

TEXTS: dict[str, dict[str, str]] = {
    "es": {
        # Ícono junto al reloj
        "tray.open": "Abrir XBorder",
        "tray.lan": "Conectar otro equipo...",
        "tray.copy": "Copiar dirección para otros equipos",
        "tray.aws": "Llave de AWS...",
        "tray.folder": "Abrir carpeta de datos",
        "tray.shortcuts": "Accesos directos...",
        "tray.language": "Idioma / Language...",
        "tray.quit": "Salir",
        "notice.hidden": (
            "XBorder sigue abierto en el ícono junto al reloj para los demás equipos. "
            "Para cerrarlo por completo: clic derecho en el ícono > Salir."
        ),
        "notice.copied": "Copiado: {text}",
        # Preguntas
        "quit.question": "Si sales, los demás equipos de la red dejan de tener acceso a XBorder.\n\n¿Salir?",
        "firewall.question": (
            "Para que otros equipos de la misma red (Wi-Fi) puedan abrir XBorder, Windows debe "
            "permitir el puerto {port} en redes privadas.\n\nA continuación Windows pedirá "
            "permiso de administrador. ¿Continuar?"
        ),
        "firewall.failed": (
            "No se agregó el permiso. Este equipo puede usar XBorder, pero los demás no podrán "
            "conectarse hasta permitirlo (vuelve a abrir XBorder para intentarlo)."
        ),
        # Arranque
        "start.failed": "XBorder no pudo iniciar:\n\n{detail}",
        "start.failed_log": "XBorder no pudo iniciar:\n\n{detail}\n\nDetalle en {logs}",
        "start.ports": "Los puertos {first}-{last} están ocupados.",
        "start.server": "El servidor no arrancó en el puerto {port}. Revisa {logs}.",
        # Actualización
        "update.title": "Actualizando XBorder a la versión {version}",
        "update.body": "Esto tarda menos de un minuto.",
        # Ventana "Conectar otro equipo"
        "lan.window": "Conectar otro equipo",
        "lan.no_net_title": "Sin red",
        "lan.no_net": "Este equipo no está conectado a una red. Conéctalo al Wi-Fi o cable.",
        "lan.title": "Conectar otro equipo",
        "lan.open_in": (
            "En otra computadora o celular <b>conectado a la misma red</b>, abre el navegador y escribe:"
        ),
        "lan.scan": "O escanea el código con la cámara del celular.",
        "lan.alt": "También funciona con el nombre del equipo: {name}",
        "lan.changes": (
            "Si la dirección cambia (el router asignó otra), vuelve aquí. Para que no cambie, "
            "reserva la IP de este equipo en el router."
        ),
        # Ventana "Llave de AWS"
        "aws.window": "Llave de AWS",
        "aws.title": "Llave de AWS",
        "aws.has_key": "Ya hay una llave guardada.",
        "aws.no_key": "Sin llave: no se envían correos ni alertas.",
        "aws.intro": "La llave llegó por correo al contratar los avisos (correo y WhatsApp). {state}",
        "aws.placeholder": "Pega aquí la llave",
        "aws.save": "Guardar y comprobar",
        "aws.checking": "Comprobando...",
        "aws.empty": "Pega la llave.",
        "aws.no_endpoint": "Esta versión no tiene la dirección del servicio de AWS.",
        "aws.blocked": "AWS rechazó la llave ({code}).",
        "aws.no_connect": "No se pudo conectar con AWS ({error}). Revisa internet.",
        "aws.saved": "Guardada. Servicios contratados: {services}.",
        "aws.none": "ninguno",
        # Ventana de bienvenida: accesos directos
        "setup.window": "XBorder Desktop",
        "setup.title": "Accesos directos",
        "setup.intro": "¿Dónde quieres un acceso a XBorder para abrirlo fácilmente?",
        "setup.start_menu": "Menú Inicio (aparece al buscar \"XBorder\" en Windows)",
        "setup.desktop": "Escritorio",
        "setup.risky": (
            "Atención: XBorder está en {folder}. Si lo borras o lo mueves de ahí, el acceso deja "
            "de funcionar. Mejor muévelo antes a una carpeta fija (por ejemplo C:\\XBorder) y ábrelo "
            "desde allí."
        ),
        "setup.create": "Crear accesos",
        "setup.later": "Ahora no",
        "setup.working": "Creando...",
        "setup.created": "Listo: {places}.",
        "setup.nothing": "No se creó ningún acceso.",
        "setup.failed": "No se pudieron crear los accesos: {error}",
        "setup.close": "Cerrar",
        "setup.later_hint": "Puedes crearlos después desde el ícono junto al reloj > Accesos directos.",
        "setup.place.start_menu": "Menú Inicio",
        "setup.place.desktop": "Escritorio",
        "setup.dev_only": "Los accesos directos solo se crean desde el programa (.exe).",
    },
    "en": {
        "tray.open": "Open XBorder",
        "tray.lan": "Connect another computer...",
        "tray.copy": "Copy address for other computers",
        "tray.aws": "AWS key...",
        "tray.folder": "Open data folder",
        "tray.shortcuts": "Shortcuts...",
        "tray.language": "Idioma / Language...",
        "tray.quit": "Exit",
        "notice.hidden": (
            "XBorder is still running in the icon next to the clock for the other computers. "
            "To close it completely: right-click the icon > Exit."
        ),
        "notice.copied": "Copied: {text}",
        "quit.question": "If you exit, the other computers on the network lose access to XBorder.\n\nExit?",
        "firewall.question": (
            "For other computers on the same network (Wi-Fi) to open XBorder, Windows must "
            "allow port {port} on private networks.\n\nWindows will now ask for administrator "
            "permission. Continue?"
        ),
        "firewall.failed": (
            "The permission was not added. This computer can use XBorder, but the others won't be "
            "able to connect until it is allowed (open XBorder again to retry)."
        ),
        "start.failed": "XBorder could not start:\n\n{detail}",
        "start.failed_log": "XBorder could not start:\n\n{detail}\n\nDetails in {logs}",
        "start.ports": "Ports {first}-{last} are in use.",
        "start.server": "The server did not start on port {port}. Check {logs}.",
        "update.title": "Updating XBorder to version {version}",
        "update.body": "This takes less than a minute.",
        "lan.window": "Connect another computer",
        "lan.no_net_title": "No network",
        "lan.no_net": "This computer is not connected to a network. Connect it to Wi-Fi or a cable.",
        "lan.title": "Connect another computer",
        "lan.open_in": "On another computer or phone <b>on the same network</b>, open the browser and type:",
        "lan.scan": "Or scan the code with the phone's camera.",
        "lan.alt": "The computer name also works: {name}",
        "lan.changes": (
            "If the address changes (the router assigned another one), come back here. To keep it "
            "from changing, reserve this computer's IP in the router."
        ),
        "aws.window": "AWS key",
        "aws.title": "AWS key",
        "aws.has_key": "A key is already saved.",
        "aws.no_key": "No key: no emails or alerts are sent.",
        "aws.intro": "The key was emailed to you when you hired the notifications (email and WhatsApp). {state}",
        "aws.placeholder": "Paste the key here",
        "aws.save": "Save and check",
        "aws.checking": "Checking...",
        "aws.empty": "Paste the key.",
        "aws.no_endpoint": "This version doesn't have the AWS service address.",
        "aws.blocked": "AWS rejected the key ({code}).",
        "aws.no_connect": "Could not connect to AWS ({error}). Check the internet connection.",
        "aws.saved": "Saved. Hired services: {services}.",
        "aws.none": "none",
        "setup.window": "XBorder Desktop",
        "setup.title": "Shortcuts",
        "setup.intro": "Where do you want a shortcut to open XBorder easily?",
        "setup.start_menu": "Start menu (shows up when you search \"XBorder\" in Windows)",
        "setup.desktop": "Desktop",
        "setup.risky": (
            "Note: XBorder is in {folder}. If you delete or move it from there, the shortcut stops "
            "working. Better move it first to a fixed folder (for example C:\\XBorder) and open it "
            "from there."
        ),
        "setup.create": "Create shortcuts",
        "setup.later": "Not now",
        "setup.working": "Creating...",
        "setup.created": "Done: {places}.",
        "setup.nothing": "No shortcut was created.",
        "setup.failed": "The shortcuts could not be created: {error}",
        "setup.close": "Close",
        "setup.later_hint": "You can create them later from the icon next to the clock > Shortcuts.",
        "setup.place.start_menu": "Start menu",
        "setup.place.desktop": "Desktop",
        "setup.dev_only": "Shortcuts are only created from the program (.exe).",
    },
}

_language = "es"


def normalize(lang: str | None) -> str:
    return "en" if (lang or "").lower().startswith("en") else "es"


def set_language(lang: str | None) -> None:
    global _language
    _language = normalize(lang)


def language() -> str:
    return _language


def t(key: str, **values) -> str:
    text = TEXTS[_language].get(key) or TEXTS["es"][key]
    return text.format(**values) if values else text
