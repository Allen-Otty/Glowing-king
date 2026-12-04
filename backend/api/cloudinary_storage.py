"""Signed, server-only Cloudinary uploads for public marketing images."""
from pathlib import PurePosixPath
from uuid import uuid4
from django.core.files.storage import Storage
from django.core.exceptions import SuspiciousFileOperation
from django.core.files.base import ContentFile
from urllib.request import urlopen
from cloudinary import uploader, api
from cloudinary.exceptions import NotFound
from cloudinary.utils import cloudinary_url

class ElfarmCloudinaryStorage(Storage):
    prefix = "elfarm"
    def _public_id(self, name):
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() not in {".webp", ".jpg", ".jpeg", ".png"}:
            raise SuspiciousFileOperation("Invalid marketing image path")
        return self.prefix + "/" + str(path.with_suffix(""))

    def get_available_name(self, name, max_length=None):
        path = PurePosixPath(name)
        candidate = str(path.parent / (uuid4().hex + ".webp"))
        if max_length and len(candidate) > max_length:
            raise SuspiciousFileOperation("Image path too long")
        return candidate

    def _save(self, name, content):
        content.seek(0)
        result = uploader.upload(content, public_id=self._public_id(name),
            resource_type="image", type="upload", format="webp", overwrite=False, timeout=30)
        if result.get("public_id") != self._public_id(name) or result.get("existing"):
            raise IOError("Cloudinary did not create the expected image")
        return name

    def url(self, name):
        return cloudinary_url(self._public_id(name), resource_type="image",
            type="upload", format=PurePosixPath(name).suffix.lstrip("."), secure=True)[0]

    def exists(self, name):
        try:
            api.resource(self._public_id(name), resource_type="image", type="upload", timeout=10)
            return True
        except NotFound:
            return False

    def size(self, name):
        return api.resource(self._public_id(name), resource_type="image", type="upload", timeout=10)["bytes"]

    def _open(self, name, mode="rb"):
        if mode != "rb":
            raise ValueError("Read-only media access")
        with urlopen(self.url(name), timeout=15) as response:
            data = response.read(12 * 1024 * 1024 + 1)
        if len(data) > 12 * 1024 * 1024:
            raise IOError("Media exceeds size limit")
        return ContentFile(data, name=name)

    def delete(self, name):
        uploader.destroy(self._public_id(name), resource_type="image", type="upload", invalidate=True, timeout=20)
