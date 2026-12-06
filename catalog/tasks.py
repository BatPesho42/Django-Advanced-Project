from email.utils import formataddr

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings


@shared_task
def send_ingredient_review_email(user_email, username, ingredient_name, status, reviewer_notes):
    subject = f'Your ingredient submission: {status}'

    message = (
        f'Hello, {username}\n\n'
        f'Your ingredient submission "{ingredient_name}" '
        f'has been {status.lower()}.\n\n'
        f'Reviewer notes: {reviewer_notes or "No additional notes."}\n\n'
        f'Thank you for contributing to HomeBrew!'
    )

    send_mail(
        subject,
        message,
        formataddr((settings.EMAIL_SENDER_NAME, settings.DEFAULT_FROM_EMAIL)),
        [user_email],
        fail_silently=False
    )