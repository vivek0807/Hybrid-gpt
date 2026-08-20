import logging
from collections.abc import Sequence
from dataclasses import dataclass

from pgvector import Vector

from app.core.connection import get_connection
from app.core.embedded_memory_chunk import EmbeddedMemoryChunk


logger = logging.getLogger(__name__)

#This file takes the EmbeddingMemory Chunk data class
#for the same chunk the data class in upserted
#Every question is converted to 1024 dimension memory chunk
#then the search is performed PgVecotor
@dataclass(frozen=True)
class VectorSearchResult:
    chunk_id: str
    content: str
    source_path: str
    file_name: str
    chunk_index: int
    character_count: int
    distance: float

    @property
    def similarity(self) -> float:
        return 1.0 - self.distance


class PostgresVectorStore:
    def upsert_chunk(
        self,
        embedded_chunk: EmbeddedMemoryChunk,
    ) -> None:
        self.upsert_chunks([embedded_chunk])

    def upsert_chunks(
        self,
        embedded_chunks: Sequence[EmbeddedMemoryChunk],
    ) -> None:
        if not embedded_chunks:
            return

        sql = """
            INSERT INTO custom_agent.memory_chunks (
                chunk_id,
                content,
                source_path,
                file_name,
                chunk_index,
                character_count,
                embedding
            )
            VALUES (
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s
            )
            ON CONFLICT (chunk_id)
            DO UPDATE SET
                content = EXCLUDED.content,
                source_path = EXCLUDED.source_path,
                file_name = EXCLUDED.file_name,
                chunk_index = EXCLUDED.chunk_index,
                character_count = EXCLUDED.character_count,
                embedding = EXCLUDED.embedding,
                updated_at = NOW()
        """

        parameters = []

        for embedded_chunk in embedded_chunks:
            chunk = embedded_chunk.chunk

            parameters.append(
                (
                    chunk.chunk_id,
                    chunk.content,
                    str(chunk.source),
                    chunk.file_name,
                    chunk.chunk_index,
                    chunk.character_count,
                    Vector(embedded_chunk.embedding),
                )
            )

        logger.info(
            "Upserting %d memory chunk(s) into PostgreSQL",
            len(parameters),
        )

        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.executemany(
                    sql,
                    parameters,
                )

        logger.info(
            "Successfully upserted %d memory chunk(s)",
            len(parameters),
        )

    def search(
        self,
        query_embedding: list[float],
        limit: int = 5,
    ) -> list[VectorSearchResult]:
        if not query_embedding:
            raise ValueError("query_embedding cannot be empty")

        if limit <= 0:
            raise ValueError("limit must be greater than 0")
        ## Search Query
        sql = """
            SELECT
                chunk_id,
                content,
                source_path,
                file_name,
                chunk_index,
                character_count,
                embedding <=> %s AS distance
            FROM custom_agent.memory_chunks
            ORDER BY embedding <=> %s
            LIMIT %s
        """

        query_vector = Vector(query_embedding)

        logger.info(
            "Searching memory chunks with limit=%d",
            limit,
        )

        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    sql,
                    (
                        query_vector,
                        query_vector,
                        limit,
                    ),
                )

                rows = cursor.fetchall()

        return [
            VectorSearchResult(
                chunk_id=row[0],
                content=row[1],
                source_path=row[2],
                file_name=row[3],
                chunk_index=row[4],
                character_count=row[5],
                distance=float(row[6]),
            )
            for row in rows
        ]

    def count(self) -> int:
        sql = """
            SELECT COUNT(*)
            FROM custom_agent.memory_chunks
        """

        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql)
                result = cursor.fetchone()

        if result is None:
            return 0

        return result[0]