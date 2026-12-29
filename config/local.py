from django.core.management.utils import get_random_secret_key

from .settings import *  # noqa: F403

DEBUG = True
# Keep local sessions across reloads without committing a shared key.
key_path = BASE_DIR / ".local-key"  # noqa: F405
if not key_path.exists():
    key_path.touch(mode=0o600, exist_ok=False)
    key_path.write_text(get_random_secret_key())
SECRET_KEY = key_path.read_text().strip()
