import logging

import psycopg
from pgvector.psycopg import register_vector

from app.core.config import get_settings


logger = logging.getLogger(__name__)
settings = get_settings()


def get_connection() -> psycopg.Connection:
    """
    Create and return a PostgreSQL connection.

    pgvector types are registered on the connection so Python can
    read and write PostgreSQL vector values correctly.
    """

    logger.debug(
        "Opening PostgreSQL connection to %s:%s/%s",
        settings.database_host,
        settings.database_port,
        settings.database_name,
    )

    connection = psycopg.connect(
        host=settings.database_host,
        port=settings.database_port,
        dbname=settings.database_name,
        user=settings.database_user,
        password=settings.database_password,
    )

    register_vector(connection)

    return connection