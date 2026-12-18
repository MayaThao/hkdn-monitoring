
import os


class Config:
    """Application configuration."""

    HOST = os.getenv("CORRELATOR_HOST", "127.0.0.1")
    PORT = int(os.getenv("CORRELATOR_PORT", "5001"))
    DEBUG = os.getenv("CORRELATOR_DEBUG", "false").lower() == "true"

    JSON_SORT_KEYS = False
