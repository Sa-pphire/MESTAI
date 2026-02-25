"""
Logging utility for Chidinma AI Assistant.
Provides structured JSON logging to file and console.
"""

import json
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional


def setup_logger(name: str = "ChidinmaAI") -> logging.Logger:
    """Configure and return a logger with JSON file output and console output."""
    os.makedirs("logs", exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    # JSON file handler
    file_handler = logging.FileHandler("logs/chidinma_ai.jsonl", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(
        logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    )
    logger.addHandler(console_handler)

    return logger


class AppLogger:
    """Structured JSON logger for the Chidinma AI Assistant."""

    def __init__(self, session_id: Optional[str] = None):
        self.logger = setup_logger()
        self.session_id = session_id or str(uuid.uuid4())

    def _build_entry(
        self,
        level: str,
        event_type: str,
        extra: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "type": event_type,
            "metadata": {"session_id": self.session_id},
        }
        if extra:
            entry.update(extra)
        return entry

    def info(self, event_type: str, **kwargs):
        entry = self._build_entry("INFO", event_type, kwargs or None)
        self.logger.info(json.dumps(entry))

    def error(self, event_type: str, error_message: str, **kwargs):
        entry = self._build_entry(
            "ERROR", event_type, {"error_message": error_message, **kwargs}
        )
        self.logger.error(json.dumps(entry))

    def warning(self, event_type: str, **kwargs):
        entry = self._build_entry("WARNING", event_type, kwargs or None)
        self.logger.warning(json.dumps(entry))
