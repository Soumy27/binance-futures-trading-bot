"""
Logging Configuration Module

Sets up structured logging for the trading bot.
- Console handler: INFO level, concise format
- File handler: DEBUG level, detailed format with timestamps
- Logs are written to 'logs/trading_bot.log'
"""

import logging
import os
from datetime import datetime


LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "trading_bot.log")


def setup_logging(level: str = "DEBUG") -> logging.Logger:
    """
    Configure and return the root logger for the trading bot.

    Args:
        level: The logging level for the file handler (default: DEBUG).

    Returns:
        logging.Logger: Configured logger instance.
    """
    # Create logs directory if it doesn't exist
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(getattr(logging, level.upper(), logging.DEBUG))

    # Prevent adding duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    # --- File Handler (detailed, DEBUG level) ---
    file_formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler = logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # --- Console Handler (concise, INFO level) ---
    console_formatter = logging.Formatter(
        fmt="%(levelname)-8s | %(message)s",
    )
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    logger.debug("Logging initialized — log file: %s", LOG_FILE)

    return logger
