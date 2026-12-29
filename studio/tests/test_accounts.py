from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountTests(TestCase):
    def test_registration_login_and_logout(self):
        password = "long-sample.test!394"
        response = self.client.post(
            reverse("register"),
            {"username": "listener", "password1": password, "password2": password},
        )
        self.assertRedirects(response, "/")
        self.assertTrue(get_user_model().objects.get().password.startswith("argon2$"))
        self.client.post(reverse("logout"))
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertRedirects(
            self.client.post(
                reverse("login") + "?next=https://example.com/",
                {"username": "listener", "password": password},
            ),
            "/",
        )

    def test_weak_password_rejected(self):
        self.client.post(
            reverse("register"),
            {"username": "listener", "password1": "123", "password2": "123"},
        )
        self.assertFalse(get_user_model().objects.exists())

    def test_repeated_failures_are_throttled(self):
        for _ in range(5):
            response = self.client.post(
                reverse("login"), {"username": "missing", "password": "test-only"}
            )
        self.assertEqual(response.status_code, 429)
