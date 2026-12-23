from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from studio.models import ContractNotice
from studio.notices import send_confirmation


class Command(BaseCommand):
    help = "Retry the oldest contract confirmations that have not been sent."

    def handle(self, *args, **options):
        if settings.EMAIL_BACKEND != "django.core.mail.backends.smtp.EmailBackend":
            raise CommandError("Configure the SMTP email backend before retrying.")
        pending = ContractNotice.objects.filter(confirmation_sent_at__isnull=True).order_by("created_at")[:50]
        sent = sum(send_confirmation(notice) for notice in pending)
        self.stdout.write(f"{sent} confirmation(s) sent.")
