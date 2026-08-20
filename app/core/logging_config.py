import logging
import sys
from logging.config import dictConfig


def setup_logging(log_level: str = "INFO") -> None:
    """
    Configure application-wide logging.

    The configured log level comes from the application's settings,
    which currently load LOG_LEVEL from the .env file.
    """

    normalized_log_level = log_level.upper()

    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": (
                    "%(asctime)s | "
                    "%(levelname)-8s | "
                    "%(name)s | "
                    "%(message)s"
                ),
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
            "access": {
                "()": "uvicorn.logging.AccessFormatter",
                "fmt": (
                    "%(asctime)s | "
                    "%(levelname)-8s | "
                    "%(name)s | "
                    "%(client_addr)s - "
                    '"%(request_line)s" '
                    "%(status_code)s"
                ),
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": {
            "default": {
                "class": "logging.StreamHandler",
                "formatter": "default",
                "stream": sys.stdout,
            },
            "access": {
                "class": "logging.StreamHandler",
                "formatter": "access",
                "stream": sys.stdout,
            },
        },
        "root": {
            "handlers": ["default"],
            "level": normalized_log_level,
        },
        "loggers": {
            "uvicorn": {
                "handlers": ["default"],
                "level": normalized_log_level,
                "propagate": False,
            },
            "uvicorn.error": {
                "handlers": ["default"],
                "level": normalized_log_level,
                "propagate": False,
            },
            "uvicorn.access": {
                "handlers": ["access"],
                "level": normalized_log_level,
                "propagate": False,
            },
        },
    }

    dictConfig(logging_config)

    logger = logging.getLogger(__name__)
    logger.info(
        "Logging configured successfully with level=%s",
        normalized_log_level,
    )