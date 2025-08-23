"""Logging utilities for Discord Game Bots."""

import logging
import sys
from pathlib import Path

import colorlog

from src.config import settings


def setup_logger(
    name: str = "discord_bots",
    level: str | None = None,
    log_file: str | None = None,
) -> logging.Logger:
    """Set up a logger with colored console output and optional file output.

    Args:
    ----
        name: Logger name
        level: Logging level (defaults to settings.log_level)
        log_file: Path to log file (defaults to settings.log_file)

    Returns:
    -------
        Configured logger instance

    """
    level = level or settings.log_level
    log_file = log_file or settings.log_file

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # Remove existing handlers
    logger.handlers.clear()

    # Console handler with color
    console_handler = colorlog.StreamHandler(sys.stdout)
    console_formatter = colorlog.ColoredFormatter(
        "%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "red,bg_white",
        },
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler if specified
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_path)
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger


# Create default logger
logger = setup_logger()
