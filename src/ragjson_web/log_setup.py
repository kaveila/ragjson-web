"""Loguru logging configuration."""

import sys

from loguru import logger

from ragjson_web.config import AppConfig


def setup_logging(config: AppConfig) -> None:
    """Configure loguru with console + rotating file output."""
    logger.remove()

    # Console: colored, concise
    logger.add(
        sys.stderr,
        level=config.log_level,
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level:<8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> — "
            "<level>{message}</level>"
        ),
    )

    # File: rotated, detailed, thread-safe
    logger.add(
        config.log_file,
        level="DEBUG",
        rotation=config.log_rotation,
        retention=config.log_retention,
        format=(
            "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
            "{level:<8} | "
            "{name}:{function}:{line} | "
            "{message}"
        ),
        enqueue=True,
    )
