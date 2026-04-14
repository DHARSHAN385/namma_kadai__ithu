from django.db.models.signals import post_save
from django.dispatch import receiver
from allauth.socialaccount.models import SocialAccount
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model

User = get_user_model()

@receiver(post_save, sender=SocialAccount)
def create_token_for_social_account(sender, instance, created, **kwargs):
    """
    Create a token for users who log in via social accounts
    """
    if created:
        # Create token for the user
        Token.objects.get_or_create(user=instance.user)