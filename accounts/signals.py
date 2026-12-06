from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from accounts.models import Profile
from inventory.models import Inventory

UserModel = get_user_model()

@receiver(post_save, sender=UserModel)
def create_profile(sender: UserModel, instance: UserModel, created: bool, **kwargs: dict):
    if created:
        if kwargs.get('raw'):
            return

        Profile.objects.create(user=instance)


@receiver(post_save, sender=UserModel)
def create_inventory(sender: UserModel, instance: UserModel, created: bool, **kwargs: dict):
    if kwargs.get('raw'):
        return

    if created:
        Inventory.objects.create(owner=instance)

@receiver(post_save, sender=UserModel)
def assign_default_group(sender: UserModel, instance: UserModel, created: bool, **kwargs: dict):
    if created:
        if kwargs.get('raw'):
            return

        regular_user_group = Group.objects.get(name='Regular User')
        instance.groups.add(regular_user_group)