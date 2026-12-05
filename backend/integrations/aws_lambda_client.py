import httpx
import logging

logger = logging.getLogger(__name__)


class UserLimitReached(Exception):
    """La Lambda rechazó el número de usuarios activos: pasa del límite contratado."""

    def __init__(self, max_users: int | None):
        super().__init__(f"Límite de usuarios alcanzado ({max_users})")
        self.max_users = max_users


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
        self._post({"to": to, "subject": subject, "html": html}).raise_for_status()

    def send_whatsapp(self, params: list[str]) -> None:
        """Alerta a soporte. El destinatario y el token de Meta viven en la Lambda."""
        self._post({"channel": "whatsapp", "params": params}).raise_for_status()

    def report_users(self, active_users: int) -> None:
        """Informa los usuarios activos. Lanza UserLimitReached si pasan del contratado."""
        response = self._post({"action": "users", "active_users": active_users})
        if response.status_code == 409:
            try:
                max_users = response.json().get("max_users")
            except ValueError:
                max_users = None
            raise UserLimitReached(max_users)
        response.raise_for_status()

    def _post(self, payload: dict[str, object]) -> httpx.Response:
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=self.timeout) as client:
            return client.post(self.endpoint_url, json=payload, headers=headers)
