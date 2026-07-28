import time
import logging
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import User

logger = logging.getLogger(__name__)


@shared_task
def send_email_task(user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        logger.error(f"Cannot send email: User with id {user_id} does not exist.")
        return

    time.sleep(10)

    send_mail(
        subject="Welcome to AuthMail!",
        message=f"Hello {user.email}, your account was created!",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
    logger.info(f"Email successfully sent to {user.email}")
