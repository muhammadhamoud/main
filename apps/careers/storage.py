"""Résumés are personal data: they are stored under PRIVATE_MEDIA_ROOT (outside MEDIA_ROOT, so never served at
/media/) and reach a browser only through the staff-only download view in the admin."""
import os

from django.conf import settings
from django.core.files.storage import FileSystemStorage


class PrivateStorage(FileSystemStorage):
    @property
    def base_location(self):
        return str(settings.PRIVATE_MEDIA_ROOT)

    @property
    def location(self):
        return os.path.abspath(self.base_location)

    def url(self, name):
        raise ValueError('Private file: download it from the admin.')


_PRIVATE = PrivateStorage()


def private_storage():
    return _PRIVATE
