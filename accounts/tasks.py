from email.utils import formataddr

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings


@shared_task
def send_welcome_email(user_email, username):
    subject = 'Welcome to HomeBrew!'
    message = (
        f'Hello {username},\n\n'
        'Welcome to HomeBrew! '
        'We are glad to have you on board.\n\n'
        'Happy brewing!'
    )

    send_mail(subject, message, formataddr((settings.EMAIL_SENDER_NAME, settings.DEFAULT_FROM_EMAIL)), [user_email], fail_silently=False)