from datetime import date

from django.test import TestCase
from django.urls import reverse

from archive.models import Challenge, Session


class SessionApiTests(TestCase):
    def test_missing_session_returns_404(self):
        response = self.client.get("/archiv/api/sessions/missing/")

        self.assertContains(response, "Session 'missing' not found", status_code=404)

    def test_session_without_tracks(self):
        challenge = Challenge.objects.create(name="Field recording", blurb="Record outdoors")
        session = Session.objects.create(challenge=challenge, date=date(2025, 6, 7))

        response = self.client.get(f"/archiv/api/sessions/{session.slug}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "date": "2025-06-07",
            "url": "http://testserver" + reverse("archive:single_session", args=[session.slug]),
            "challenge": {"name": challenge.name, "blurb": challenge.blurb},
            "tracks": [],
        })

    def test_post_is_not_allowed(self):
        response = self.client.post("/archiv/api/sessions/missing/")

        self.assertEqual(response.status_code, 405)
