from django.contrib.auth import get_user_model
from django.test import TestCase
from model_bakery import baker

UserModel = get_user_model()

# Create your tests here.
class AccountsTests(TestCase):
    def test_user_creation_creates_profile_and_inventory(self):
        user = UserModel.objects.create_user(username='testuser', email='test@test.bg', password='TestPassword1234!')

        self.assertTrue(hasattr(user, 'profile'))
        self.assertTrue(hasattr(user, 'inventory'))