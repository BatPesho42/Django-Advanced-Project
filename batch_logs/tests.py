from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

UserModel = get_user_model()

# Create your tests here.
class BatchLogTests(TestCase):
    def setUp(self):
        self.user1 = baker.make(UserModel)
        self.user2 = baker.make(UserModel)

    def test_user1_tries_to_access_user2_private_batch(self):
        batch = baker.make('batch_logs.Batch', owner=self.user2, is_public=True)

        self.client.force_login(self.user1)
        response = self.client.get(reverse('batch_logs:batch-details', kwargs={'batch_pk': batch.pk}))
        self.assertEqual(response.status_code, 200)

        batch.is_public = False
        batch.save()

        response = self.client.get(reverse('batch_logs:batch-details', kwargs={'batch_pk': batch.pk}))
        self.assertEqual(response.status_code, 404)