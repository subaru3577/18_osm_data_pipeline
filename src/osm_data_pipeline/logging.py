"""Logging setup for the pipeline."""

import logging
from typing import Literal

from rich.logging import RichHandler

LOG_LEVEL = Literal["debug", "info"]


def set_logger(level: LOG_LEVEL = "info") -> None:
    """Set up logger.

    Arguments:
    ------
    level: logger level.

    """
    if level == "debug":
        log_level = logging.DEBUG
    elif level == "info":
        log_level = logging.INFO
    else:
        raise ValueError("level must be either debug or info.")

    logging.basicConfig(
        level=log_level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True)],
    )
