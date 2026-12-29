"""Private document storage for SPSC ICMS.

Files are stored under ``settings.PRIVATE_MEDIA_ROOT`` (inside the git-ignored
``data/private/`` directory). There is deliberately no public URL for these
files: ``url()`` raises ``NotImplementedError`` and downloads are streamed only
through permission-checked views.
"""
import os

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.deconstruct import deconstructible


@deconstructible
class PrivateStorage(FileSystemStorage):
    """FileSystemStorage rooted at PRIVATE_MEDIA_ROOT with no public URL."""

    @property
    def base_location(self):
        return settings.PRIVATE_MEDIA_ROOT

    @property
    def location(self):
        return os.path.abspath(self.base_location)

    def url(self, name):
        raise NotImplementedError(
            "Private documents do not have public URLs. Use the permission-checked download view."
        )


private_storage = PrivateStorage()
