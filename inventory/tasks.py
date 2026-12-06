from collections import defaultdict
from datetime import timedelta
from email.utils import formataddr

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from inventory.models import InventoryItem


@shared_task
def send_expiration_warning_email():
    target_date = timezone.localdate() + timedelta(days=7)
    items = InventoryItem.objects.filter(expiration_date=target_date, expiration_reminder_sent=False).select_related('inventory__owner', 'ingredient')

    items_by_owner = defaultdict(list)
    for item in items:
        items_by_owner[item.inventory.owner].append(item)

    for owner, items in items_by_owner.items():
        subject = f'HomeBrew: Ingredients expiring soon!'

        item_details = '\n'.join([f'{item.ingredient.name}: ({item.quantity}{item.unit}) expires on: {item.expiration_date}' for item in items])

        message = (
            f'Hello {owner.username},\n\n'
            f'The following ingredients will expire within 7 days:\n\n'
            f'{item_details}\n\n'
            f'Please take note of their expiration dates and plan accordingly.\n\n'
            f'Happy brewing!\n'
            'HomeBrew'
        )

        send_mail(subject, message, formataddr((settings.EMAIL_SENDER_NAME, settings.DEFAULT_FROM_EMAIL)), [owner.email], fail_silently=False)

        InventoryItem.objects.filter(id__in=[item.pk for item in items]).update(expiration_reminder_sent=True)