import time
import logging
from datetime import timedelta
from django.utils import timezone
from django.db import transaction
from django.db.models import Q
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import OutboxMessage

logger = logging.getLogger(__name__)


@shared_task
def process_outbox_messages():
    stuck_threshold = timezone.now() - timedelta(minutes=1)

    message_ids = list(
        OutboxMessage.objects.filter(
            Q(status=OutboxMessage.Status.PENDING)
            | Q(status=OutboxMessage.Status.PROCESSING, updated_at__lt=stuck_threshold)
        ).values_list("id", flat=True)
    )

    if not message_ids:
        return "No pending messages in Outbox."

    for msg_id in message_ids:
        process_single_outbox_message(msg_id)

    return f"Processed {len(message_ids)} outbox messages."


@shared_task
def process_single_outbox_message(msg_id):
    stuck_threshold = timezone.now() - timedelta(minutes=1)

    with transaction.atomic():
        try:
            msg = OutboxMessage.objects.select_for_update(skip_locked=True).get(
                id=msg_id
            )
        except OutboxMessage.DoesNotExist:
            return

        if msg.status == OutboxMessage.Status.SENT:
            logger.info(f"Outbox message {msg_id} is already completed. Skipping.")
            return

        if (
            msg.status == OutboxMessage.Status.PROCESSING
            and msg.updated_at >= stuck_threshold
        ):
            return

        msg.status = OutboxMessage.Status.PROCESSING
        msg.save(update_fields=["status", "updated_at"])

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

            with transaction.atomic():
                msg_completed = OutboxMessage.objects.select_for_update().get(id=msg_id)
                msg_completed.status = OutboxMessage.Status.SENT
                msg_completed.save(update_fields=["status", "updated_at"])
                logger.info(
                    f"Successfully processed Outbox Message ID: {msg_completed.id}"
                )

        except Exception as e:
            logger.error(f"Failed to process Outbox Message ID {msg.id}: {e}")
            with transaction.atomic():
                msg_failed = OutboxMessage.objects.select_for_update().get(id=msg_id)
                msg_failed.status = OutboxMessage.Status.FAILED
                msg_failed.save(update_fields=["status", "updated_at"])
