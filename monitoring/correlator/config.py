
import os
from pathlib import Path


class Config:
    """Application configuration."""

    HOST = os.getenv("CORRELATOR_HOST", "127.0.0.1")
    PORT = int(os.getenv("CORRELATOR_PORT", "5001"))
    DEBUG = os.getenv("CORRELATOR_DEBUG", "false").lower() == "true"
    INCIDENT_LOG_PATH = os.getenv(
        "CORRELATOR_INCIDENT_LOG",
        str(Path(__file__).with_name("incidents.jsonl")),
    )

    JSON_SORT_KEYS = False
