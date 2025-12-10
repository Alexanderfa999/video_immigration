from .config import STATIC_URL_PREFIX


def build_file_url(filename: str) -> str:
    """Construct a download URL for a processed video file."""

    cleaned = filename.lstrip("/")
    return f"{STATIC_URL_PREFIX}/{cleaned}"

