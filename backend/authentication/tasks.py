import time
import logging
from datetime import timedelta
from django.utils import timezone
from django.db.models import Q
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import OutboxMessage

logger = logging.getLogger(__name__)


@shared_task
def process_outbox_messages():
    stuck_threshold = timezone.now() - timedelta(minutes=1)

    pending_messages = OutboxMessage.objects.filter(
        Q(status=OutboxMessage.Status.PENDING)
        | Q(status=OutboxMessage.Status.PROCESSING, updated_at__lt=stuck_threshold)
    )

    if not pending_messages.exists():
        return "No pending messages in Outbox."

    for msg in pending_messages:
        msg.status = OutboxMessage.Status.PROCESSING
        msg.save()

        try:
            payload = msg.payload

            time.sleep(10)

            send_mail(
                subject="Welcome to AuthMail!",
                message=f"Hello {payload["email"]}, your account was created!",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[payload["email"]],
                fail_silently=False,
            )

            msg.status = OutboxMessage.Status.SENT
            msg.save()
            logger.info(f"Successfully processed Outbox Message ID: {msg.id}")

        except Exception as e:
            logger.error(f"Failed to process Outbox Message ID {msg.id}: {e}")
            msg.status = OutboxMessage.Status.FAILED
            msg.save()

    return f"Processed {pending_messages.count()} outbox messages."
