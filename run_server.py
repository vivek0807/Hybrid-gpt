import logging

import uvicorn

from app.core.config import get_settings
from app.core.logging_config import setup_logging


def main() -> None:
    settings = get_settings()

    setup_logging(settings.log_level)

    logger = logging.getLogger(__name__)

    logger.info(
        "Starting %s in %s environment",
        settings.app_name,
        settings.app_env,
    )

    logger.info(
        "Server address: http://%s:%s",
        settings.app_host,
        settings.app_port,
    )

    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        log_config=None,
    )


if __name__ == "__main__":
    main()