import time
from django.core.mail import send_mail
from django.conf import settings
from .models import User


def register_user(email, password):
    user = User.objects.create_user(email=email, password=password)

    time.sleep(2)

    send_mail(
        subject="Welcome to AuthMail!",
        message=f"Hello {user.email}, your account has been created!",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )

    return user
