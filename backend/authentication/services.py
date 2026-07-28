import logging
from .models import User
from .tasks import send_email_task

logger = logging.getLogger(__name__)


def register_user(email, password):
    user = User.objects.create_user(email=email, password=password)

    try:
        send_email_task.delay(user.id)
    except Exception as e:
        logger.error(f"Failed to push task to Redis for user {user.id}: {e}")

    return user
