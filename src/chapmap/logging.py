"""Logging helpers."""

from __future__ import annotations

import logging


def get_logger(name: str = "chapmap") -> logging.Logger:
    return logging.getLogger(name)
