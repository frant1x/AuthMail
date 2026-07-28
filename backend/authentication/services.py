import logging
from django.db import transaction
from .models import User, OutboxMessage
from .tasks import process_outbox_messages

logger = logging.getLogger(__name__)


def register_user(email, password):
    with transaction.atomic():
        user = User.objects.create_user(email=email, password=password)

        OutboxMessage.objects.create(
            event_type=OutboxMessage.EventType.SEND_WELCOME_EMAIL,
            payload={"user_id": user.id, "email": user.email},
            status=OutboxMessage.Status.PENDING,
        )

        def trigger_outbox():
            try:
                process_outbox_messages.apply_async(retry=False)
            except Exception as e:
                logger.warning(
                    f"Could not trigger outbox immediately, task left for Beat: {e}"
                )

        transaction.on_commit(trigger_outbox)

    return user
