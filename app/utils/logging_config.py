# import json
# import sys
import logging
import os
import time

from contextvars import ContextVar
from pathlib import Path
from logging.handlers import RotatingFileHandler


# Stores one request ID for the current request
request_id_context: ContextVar[str] = ContextVar(
    "request_id",
    default="-",
)


class RequestIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_context.get()
        return True


class UTCFormatter(logging.Formatter):
    converter = time.gmtime


def setup_logging() -> logging.Logger:
    log_level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_name, logging.INFO)

    log_directory = Path(os.getenv("LOG_DIR", "logs"))
    log_directory.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("online_shopping")
    logger.setLevel(log_level)

    # Prevent duplicate logs through the root logger
    logger.propagate = False

    # Avoid duplicate handlers when Uvicorn reloads the application
    if logger.handlers:
        return logger

    formatter = UTCFormatter(
        fmt=(
            "%(asctime)sZ | %(levelname)s | %(name)s | "
            "request_id=%(request_id)s | %(message)s"
        ),
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    request_filter = RequestIdFilter()

    # console_handler = logging.StreamHandler(sys.stdout)
    # console_handler.setLevel(log_level)
    # console_handler.setFormatter(formatter)
    # console_handler.addFilter(request_filter)

    application_file_handler = RotatingFileHandler("app.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    application_file_handler.setLevel(log_level)
    application_file_handler.setFormatter(formatter)
    application_file_handler.addFilter(request_filter)

    error_file_handler = RotatingFileHandler("errors.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    error_file_handler.setLevel(logging.ERROR)
    error_file_handler.setFormatter(formatter)
    error_file_handler.addFilter(request_filter)

    logger.addHandler(application_file_handler)
    logger.addHandler(error_file_handler)

    # # Configure Uvicorn log levels
    # logging.getLogger("uvicorn.error").setLevel(log_level)
    # logging.getLogger("uvicorn.access").setLevel(log_level)

    return logger

def get_logger(module_name: str) -> logging.Logger:
    setup_logging()
    return logging.getLogger(f"online_shopping.{module_name}")

logger = setup_logging()