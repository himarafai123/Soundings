import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from studio.catalog import SCENES, SOUNDS
from studio.models import Mix


class MixTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user("owner")
        cls.visitor = get_user_model().objects.create_user("visitor")
        cls.levels = dict.fromkeys(SOUNDS, 35)
        cls.mix = cls.owner.mixes.create(
            name="Quiet study", scene="ella", levels=cls.levels
        )

    def setUp(self):
        self.client.force_login(self.owner)
        self.payload = {
            "name": "New mix",
            "scene": "mirissa",
            "levels": json.dumps(self.levels),
        }

    def url(self, action):
        return reverse(action, args=[self.mix.pk])

    def test_presets_match_catalog(self):
        for key, (_, _, values) in SCENES.items():
            Mix(
                owner=self.owner,
                name="Sample",
                scene=key,
                levels=dict(zip(SOUNDS, values, strict=True)),
            ).full_clean()

    def test_public_studio(self):
        self.client.logout()
        self.assertContains(self.client.get("/"), "Highland Mist")

    def test_guest_cannot_save_or_browse(self):
        self.client.logout()
        for response in [
            self.client.get(reverse("library")),
            self.client.post(reverse("save"), self.payload),
        ]:
            self.assertEqual(response.status_code, 302)
            self.assertTrue(response.url.startswith("/login/"))
        self.assertEqual(Mix.objects.count(), 1)

    def test_save_ignores_owner_input(self):
        response = self.client.post(
            reverse("save"), {**self.payload, "owner": self.visitor.pk}
        )
        saved = Mix.objects.get(name="New mix")
        self.assertRedirects(response, reverse("detail", args=[saved.pk]))
        self.assertEqual(saved.owner, self.owner)
        self.assertEqual(saved.levels, self.levels)

    def test_update_and_delete(self):
        self.client.post(self.url("update"), self.payload)
        self.mix.refresh_from_db()
        self.assertEqual(self.mix.name, "New mix")
        self.assertEqual(self.mix.scene, "mirissa")
        self.client.post(self.url("remove"))
        self.assertFalse(Mix.objects.exists())

    def test_ownership_is_checked_for_every_operation(self):
        self.client.force_login(self.visitor)
        self.assertNotContains(self.client.get(reverse("library")), self.mix.name)
        self.assertEqual(self.client.get(self.url("detail")).status_code, 404)
        for action in ["update", "remove"]:
            self.assertEqual(
                self.client.post(self.url(action), self.payload).status_code, 404
            )
        self.mix.refresh_from_db()
        self.assertEqual(self.mix.name, "Quiet study")

    def test_reject_invalid_inputs(self):
        for bad in [
            [],
            {},
            None,
            {"rain": 1},
            dict.fromkeys(SOUNDS, 0),
            dict(self.levels, extra=4),
        ] + [dict(self.levels, rain=x) for x in [True, 1.5, -1, 101, "4"]]:
            with self.subTest(levels=bad):
                response = self.client.post(
                    reverse("save"), {**self.payload, "levels": json.dumps(bad)}
                )
                self.assertTrue(response.context["form"].errors)
        for invalid in [
            {"name": "  "},
            {"name": "a" * 61},
            {"scene": "unknown"},
            {"levels": "{"},
        ]:
            self.client.post(reverse("save"), {**self.payload, **invalid})
        self.assertEqual(Mix.objects.count(), 1)

    def test_csrf_required(self):
        browser = Client(enforce_csrf_checks=True)
        browser.force_login(self.owner)
        self.assertEqual(browser.post(self.url("remove")).status_code, 403)

    def test_no_get_mutations(self):
        for path in [
            reverse("save"),
            self.url("remove"),
            self.url("update"),
            reverse("logout"),
        ]:
            self.assertEqual(self.client.get(path).status_code, 405)

    def test_escaped_name_and_private_cache(self):
        self.mix.name = "<em>song</em>"
        self.mix.save()
        response = self.client.get(reverse("library"))
        self.assertContains(response, "&lt;em&gt;")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertIn("frame-ancestors 'none'", response["Content-Security-Policy"])
