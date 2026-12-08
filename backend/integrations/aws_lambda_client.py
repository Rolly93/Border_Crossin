import httpx
import logging

logger = logging.getLogger(__name__)


<<<<<<< HEAD
=======
class UserLimitReached(Exception):
    """La Lambda rechazó el número de usuarios activos: pasa del límite contratado."""

    def __init__(self, max_users: int | None):
        super().__init__(f"Límite de usuarios alcanzado ({max_users})")
        self.max_users = max_users


class ServiceBlocked(Exception):
    """La Lambda rechazó la petición por la licencia (vencida, suspendida, sin cupo...).

    No es un error del servidor: se avisa a los usuarios (service/service_status.py).
    """

    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code


_BLOCK_CODES = {"invalid_key", "suspended", "expired", "not_contracted", "email_quota"}


def _blocked(response: httpx.Response) -> ServiceBlocked | None:
    if response.status_code not in (403, 429):
        return None
    try:
        body = response.json()
    except ValueError:
        body = {}
    body = body if isinstance(body, dict) else {}
    code = body.get("code")
    if code not in _BLOCK_CODES:
        # Lambdas anteriores no mandan "code": se deduce del mensaje.
        text = str(body.get("error", "")).lower()
        if response.status_code == 429:
            code = "email_quota"
        elif "vencid" in text:
            code = "expired"
        elif "suspend" in text:
            code = "suspended"
        elif "no contratado" in text:
            code = "not_contracted"
        else:
            code = "invalid_key"
    return ServiceBlocked(code, str(body.get("error", "")))


>>>>>>> feature/migrate-types-to-fastapi
class AssignationLambdaClient:
    def __init__(self, endpoint_url: str, api_key: str, timeout: float = 10.0):
        self.endpoint_url = endpoint_url
        self.api_key = api_key
        self.timeout = timeout

    def send_notice(self, to: list[str], subject: str, html: str) -> None:
        logger.info(
            "Sending email notification to %d recipients",
            len(to),
        )
<<<<<<< HEAD
        self._post({"to": to, "subject": subject, "html": html})

    def send_whatsapp(self, params: list[str]) -> None:
        """Alerta a soporte. El destinatario y el token de Meta viven en la Lambda."""
        self._post({"channel": "whatsapp", "params": params})

    def _post(self, payload: dict) -> None:
=======
        self._checked(self._post({"to": to, "subject": subject, "html": html}))

    def send_support_email(self, subject: str, html: str) -> None:
        """Alerta a soporte. El destino lo pone la Lambda (SUPPORT_EMAIL_TO)."""
        self._checked(self._post({"channel": "support_email", "subject": subject, "html": html}))

    def send_whatsapp(self, params: list[str]) -> None:
        """Alerta a soporte. El destinatario y el token de Meta viven en la Lambda."""
        self._checked(self._post({"channel": "whatsapp", "params": params}))

    def get_status(self) -> dict:
        """Servicios, vigencia y límites de la licencia. No envía nada."""
        return self._checked(self._post({"action": "status"})).json()

    def report_users(self, active_users: int) -> None:
        """Informa los usuarios activos. Lanza UserLimitReached si pasan del contratado."""
        response = self._post({"action": "users", "active_users": active_users})
        if response.status_code == 409:
            try:
                max_users = response.json().get("max_users")
            except ValueError:
                max_users = None
            raise UserLimitReached(max_users)
        self._checked(response)

    @staticmethod
    def _checked(response: httpx.Response) -> httpx.Response:
        if blocked := _blocked(response):
            raise blocked
        response.raise_for_status()
        return response

    def _post(self, payload: dict[str, object]) -> httpx.Response:
>>>>>>> feature/migrate-types-to-fastapi
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=self.timeout) as client:
<<<<<<< HEAD
            response = client.post(self.endpoint_url, json=payload, headers=headers)
            response.raise_for_status()
=======
            return client.post(self.endpoint_url, json=payload, headers=headers)
>>>>>>> feature/migrate-types-to-fastapi
