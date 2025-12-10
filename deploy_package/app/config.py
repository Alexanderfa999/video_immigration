import os
from pathlib import Path


BASE_DIR = Path(os.getenv("BASE_DIR", "/app"))


UPLOAD_DIR = os.getenv("UPLOAD_DIR", str(BASE_DIR / "temp_uploads"))


REDIS_BROKER_URL = os.getenv("REDIS_BROKER_URL", "redis://redis:6379/0")
REDIS_BACKEND_URL = os.getenv("REDIS_BACKEND_URL", "redis://redis:6379/1")


STATIC_URL_PREFIX = os.getenv("STATIC_URL_PREFIX", "/static")

