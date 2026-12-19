from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class AccountSuspensionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="suspended-learner",
            email="suspended@example.com",
            password="SafeLearnerPass!2026",
        )

    def test_inactive_account_cannot_sign_in_or_open_dashboard(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        self.assertFalse(self.client.login(
            username=self.user.username,
            password="SafeLearnerPass!2026",
        ))
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('dashboard')}",
        )

    def test_reactivating_account_restores_sign_in_without_resetting_password(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        self.user.is_active = True
        self.user.save(update_fields=["is_active"])

        self.assertTrue(self.client.login(
            username=self.user.username,
            password="SafeLearnerPass!2026",
        ))
