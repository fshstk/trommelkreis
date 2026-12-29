from datetime import date

from django.test import TestCase, override_settings
from django.urls import reverse

from archive.models import AudioFile, Challenge, Session


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class RelatedSessionsTests(TestCase):
    def setUp(self):
        self.challenge = Challenge.objects.create(name="One instrument")
        self.current = self.session_with_tracks(self.challenge, 2)
        self.url = reverse("archive:single_session", args=[self.current.slug])

    def session_with_tracks(self, challenge, day, count=1):
        session = Session.objects.create(challenge=challenge, date=date(2024, 1, day))
        # Skip AudioFile.save(), which rewrites the MP3 tags on disk.
        AudioFile.objects.bulk_create([
            AudioFile(session=session, name=f"Track {i}", slug=f"{day}-{i}",
                      session_subsection="", data=f"{day}-{i}.mp3")
            for i in range(count)
        ])
        return session

    def test_links_to_other_archived_sessions_once_newest_first(self):
        earlier = self.session_with_tracks(self.challenge, 1, count=2)
        later = self.session_with_tracks(self.challenge, 3)
        empty = Session.objects.create(challenge=self.challenge, date=date(2024, 1, 4))
        other = self.session_with_tracks(Challenge.objects.create(name="Cover"), 5)

        response = self.client.get(self.url)

        for session in (earlier, later):
            url = reverse("archive:single_session", args=[session.slug])
            self.assertContains(response, f'href="{url}"', count=1)
        for session in (self.current, empty, other):
            url = reverse("archive:single_session", args=[session.slug])
            self.assertNotContains(response, f'href="{url}"')
        html = response.content.decode()
        self.assertLess(html.index("03.01.2024"), html.index("01.01.2024"))
        self.assertContains(response, "2 Einträge")

    def test_no_section_for_a_challenge_with_only_one_archived_session(self):
        Session.objects.create(challenge=self.challenge, date=date(2024, 1, 3))
        self.assertNotContains(self.client.get(self.url), "Weitere Sessions")
