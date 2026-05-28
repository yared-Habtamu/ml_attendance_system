"""
Centralised logging configuration for the attendance system.
Import `logger` from this module everywhere instead of using the standard
logging module directly. This ensures a consistent log format across all
application components.
"""
import logging
import sys


def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Configures the root logger with a consistent format and returns
    a named logger for the application.

    Args:
        level: Logging level string (DEBUG, INFO, WARNING, ERROR, CRITICAL).

    Returns:
        A configured Logger instance named 'attendance_system'.
    """
    log_level = getattr(logging, level.upper(), logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Avoid adding duplicate handlers if setup_logging is called more than once
    if not root_logger.handlers:
        root_logger.addHandler(handler)

    return logging.getLogger("attendance_system")


# Module-level logger — import this directly from other modules
logger = setup_logging()
