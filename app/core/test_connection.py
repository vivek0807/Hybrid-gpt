from app.core.connection import get_connection


def main() -> None:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    current_database(),
                    current_user,
                    extversion
                FROM pg_extension
                WHERE extname = 'vector'
                """
            )

            result = cursor.fetchone()

            if result is None:
                raise RuntimeError(
                    "pgvector extension is not available in the database"
                )

            database_name, database_user, vector_version = result

            print(f"Database      : {database_name}")
            print(f"User          : {database_user}")
            print(f"pgvector      : {vector_version}")
            print("Connection    : SUCCESS")


if __name__ == "__main__":
    main()