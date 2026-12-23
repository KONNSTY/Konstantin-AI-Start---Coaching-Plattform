import logging
from smtplib import SMTPException

from django.core.mail import send_mail
from django.utils import timezone

logger = logging.getLogger(__name__)


def receipt(notice):
    received = timezone.localtime(notice.created_at).isoformat(timespec="seconds")
    if notice.language == "de":
        kind = "Widerruf" if notice.kind == "withdraw" else "Kündigung"
        labels = (
            "Eingangsbestätigung",
            "Referenz",
            "Eingang",
            "Name",
            "Vertrag",
            "Art",
            "Vertragsende",
            "Grund",
        )
        term = "Außerordentlich" if notice.termination_type == "extraordinary" else "Ordentlich"
        end = str(notice.requested_end or "Zum nächstmöglichen Zeitpunkt")
    else:
        kind = "Withdrawal" if notice.kind == "withdraw" else "Cancellation"
        labels = ("Receipt", "Reference", "Received", "Name", "Contract", "Type", "End date", "Reason")
        term = "Extraordinary" if notice.termination_type == "extraordinary" else "Ordinary"
        end = str(notice.requested_end or "Earliest possible date")
    values = [kind, notice.reference, received, notice.name, notice.contract]
    if notice.kind == "cancel":
        values.extend((term, end, notice.reason))
    return "\n".join(f"{label}: {value}" for label, value in zip(labels, values, strict=False))


def send_confirmation(notice):
    try:
        sent = send_mail(
            "Konstantin AI Start – " + str(notice.reference), receipt(notice), None, [notice.email]
        )
    except (OSError, SMTPException):
        logger.warning("Email confirmation failed for notice %s", notice.reference)
        return False
    if sent:
        notice.confirmation_sent_at = timezone.now()
        notice.save(update_fields=["confirmation_sent_at"])
    return bool(sent)
