from unittest.mock import patch

from django.test import TestCase

from archive.models import AudioFile, Challenge, Session


class SessionAPITests(TestCase):
    def test_track_duration_placeholder_does_not_open_media(self):
        challenge = Challenge.objects.create(name="Test challenge")
        session = Session.objects.create(challenge=challenge)
        # The API should be able to list a track using its database record alone.
        AudioFile.objects.bulk_create([
            AudioFile(
                name="Test track",
                slug="test-track",
                session=session,
                session_subsection="",
                data="test-track.mp3",
            ),
        ])

        storage = AudioFile._meta.get_field("data").storage
        with patch.object(storage, "open") as open_media:
            response = self.client.get(f"/archiv/api/sessions/{session.slug}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["tracks"][0]["duration"], "00:00")
        open_media.assert_not_called()
