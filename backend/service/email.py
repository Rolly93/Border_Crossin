import logging
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from pydantic import EmailStr, TypeAdapter, ValidationError

<<<<<<< HEAD
=======
from integrations.aws_lambda_client import ServiceBlocked
>>>>>>> feature/migrate-types-to-fastapi
from integrations.deps.aws_dep import LambdaClientDep
from schema.email_schema import (
    NotificationType,
    PayloadAssginationNotificationEvent,
    PayloadStatusConsolidate,
    PayloadStatusTrailer,
    UnifyNotification,
)
from schema.shipment_shcema import EventCategory, TypeOperation

logger = logging.getLogger(__name__)
_EMAIL_ADAPTER = TypeAdapter(EmailStr)


def _report_email_failure(err: Exception, what: str) -> None:
<<<<<<< HEAD
    """El correo a clientes falló (Lambda/SES): es un error del servidor, se alerta."""
    from service import alerting
=======
    """El correo a clientes falló (Lambda/SES): es un error del servidor, se alerta.

    Si lo rechazó la licencia (vencida, suspendida, sin cupo...) no es error del servidor:
    se avisa a los usuarios en la aplicación.
    """
    from service import alerting, service_status

    if isinstance(err, ServiceBlocked):
        logger.warning("Correo de %s no enviado: licencia %s", what, err.code)
        service_status.record_blocked(err.code)
        return
>>>>>>> feature/migrate-types-to-fastapi

    title, detail, _ = alerting.describe_exception(err)
    alerting.report("email_failed", f"Correo de {what} no enviado: {title}", detail, location="email:lambda")


class EmailNotificationDispatcher:
    def __init__(self, lambda_client: LambdaClientDep | None = None) -> None:
        self._lambda_client = lambda_client

        template_path = Path(__file__).resolve().parent.parent / "templates"
        self._jinja_env = Environment(
            loader=FileSystemLoader(template_path), autoescape=True
        )

    @property
    def enabled(self) -> bool:
        return self._lambda_client is not None

    @staticmethod
    def _validate_emails(emails: list[str]) -> list[str]:
        """Un correo inválido se omite; no impide avisar a los demás."""
        valid: list[str] = []
        for email in emails:
            try:
                valid.append(str(_EMAIL_ADAPTER.validate_python(str(email or "").strip().lower())))
            except ValidationError:
                logger.warning("Correo de cliente inválido, se omite")
        return valid

    def _type_status(self, typeService: TypeOperation) -> str:

        if typeService == TypeOperation.NORTHBOUND:
            return "template_export.html.jinja"
        else:
            return "template_Import.html.jinja"

    def _preparate_template(self, data_email: UnifyNotification) -> str:
        type_template = ""

        match data_email.notification_type:
            case NotificationType.STATUS:
                type_template = self._type_status(
                    TypeOperation(data_email.type_operation)
                )

            case NotificationType.NOTIFACTION:
                type_template = "template_assignation.html.jinja"

        context = data_email.model_dump(mode="json")

        if isinstance(data_email, (PayloadStatusConsolidate, PayloadStatusTrailer)):
            events_dates: dict[str, dict[str, str | None] | None] = {
                EventCategory.PICK_UP.value: None,
                EventCategory.DEPARTURE.value: None,
                EventCategory.DELAY.value: None,
                EventCategory.MEX_INSPECCION.value: None,
                EventCategory.CLEAR_MEX.value: None,
                EventCategory.USA_INSPECCION.value: None,
                EventCategory.CLEAR_USA.value: None,
                EventCategory.SAFETY_YARD.value: None,
                EventCategory.DELIVERY.value: None,
            }
            for e in data_email.events or []:
                events_dates[e.category.value] = {
                    "date": e.dateTime.strftime("%m/%d/%Y %H:%M"),
                    "notes": e.notes,
                }

            context["events_dates"] = events_dates

        template = self._jinja_env.get_template(type_template)

        return template.render(**context)

    def send_assignation(self, payload: PayloadAssginationNotificationEvent) -> None:
        validated_emails = self._validate_emails(payload.target_email)
        if not validated_emails or self._lambda_client is None:
            return

        subject = (
            f"{payload.type_operation}: Assignation Notice: {payload.tracking_number}"
        )

        try:
            html_body = self._preparate_template(payload)
            logger.info(
                "Preparando notificación de asignacion '%s' para referencia=%s a %d destinatarios",
                payload.type_operation,
                payload.customer_tracking,
                len(validated_emails),
            )
            self._lambda_client.send_notice(
                to=validated_emails, subject=subject, html=html_body
            )

        except Exception as e:
            logger.exception(
                "Error al enviar notificación de asignación vía Lambda para tag=%s",
                payload.tag,
            )
            _report_email_failure(e, f"asignación {payload.tracking_number}")

    def send_status(
        self, payload: PayloadStatusTrailer | PayloadStatusConsolidate
    ) -> None:
        validated_emails = self._validate_emails(payload.target_email)
        if not validated_emails or self._lambda_client is None:
            return

        subject = f"{payload.type_operation}: Shipment Notice Reference {payload.tracking_number}"

        try:
            html_body = self._preparate_template(payload)
            logger.info(
                "Preparando notificación de estatus '%s' para referencia=%s a %d destinatarios",
                payload.type_operation,
                payload.customer_tracking,
                len(validated_emails),
            )

            self._lambda_client.send_notice(
                to=validated_emails, subject=subject, html=html_body
            )

        except Exception as e:
            logger.exception(
                "Error sending status notification for tracking=%s",
                payload.tracking_number,
            )
            _report_email_failure(e, f"estatus {payload.tracking_number}")
