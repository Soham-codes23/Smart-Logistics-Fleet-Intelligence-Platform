"""
Logging configuration for the trading bot.

Sets up dual-output logging:
- File handler: DEBUG level with rotation (5MB, 3 backups) → logs/trading_bot.log
- Console handler: INFO level with clean formatting
"""

import logging
import os
from logging.handlers import RotatingFileHandler

# Log directory (relative to project root)
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "trading_bot.log")

# Format strings
FILE_FORMAT = "[%(asctime)s] %(levelname)-8s | %(name)-20s | %(message)s"
CONSOLE_FORMAT = "%(levelname)-8s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for the entire application.

    Args:
        verbose: If True, set console output to DEBUG level.
    """
    # Ensure log directory exists
    os.makedirs(LOG_DIR, exist_ok=True)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Clear any existing handlers (prevents duplicates on re-init)
    root_logger.handlers.clear()

    # --- File handler: captures everything at DEBUG level ---
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(FILE_FORMAT, datefmt=DATE_FORMAT))
    root_logger.addHandler(file_handler)

    # --- Console handler: user-facing output ---
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if verbose else logging.INFO)
    console_handler.setFormatter(logging.Formatter(CONSOLE_FORMAT))
    root_logger.addHandler(console_handler)

    # Suppress noisy third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    logging.debug("Logging initialized — file: %s, console level: %s",
                  LOG_FILE, "DEBUG" if verbose else "INFO")
