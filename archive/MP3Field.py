"""
These classes were directly adapted from Django's built-in ImageField classes.
"""

from django import forms
from django.core import checks
from django.db.models.fields.files import FileField


class MP3FormField(forms.fields.FileField):
    # TODO: See forms.fields.ImageField for inspiration.
    # Right now this does nothing, but we should add checks for file suffix,
    # using mutagen to check MP3 validity, etc.
    pass


class MP3Field(FileField):
    description = "MP3 File"

    def check(self, **kwargs):
        return [
            *super().check(**kwargs),
            *self._check_mp3_library_installed(),
        ]

    def _check_mp3_library_installed(self):
        try:
            from mutagen.mp3 import EasyMP3
        except ImportError:
            return [
                checks.Error(
                    "Cannot use MP3Field because mutagen is not installed.",
                    hint=(
                        "Get mutagen at https://pypi.org/project/mutagen/ "
                        'or run command "python -m pip install mutagen".'
                    ),
                    obj=self,
                )
            ]
        else:
            return []

    def formfield(self, **kwargs):
        return super().formfield(
            **{
                "form_class": MP3FormField,
                **kwargs,
            }
        )
