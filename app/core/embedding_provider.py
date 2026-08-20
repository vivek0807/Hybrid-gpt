import logging
from collections.abc import Sequence

from sentence_transformers import SentenceTransformer

from app.core.embedded_memory_chunk import EmbeddedMemoryChunk
from app.core.memory_chunk import MemoryChunk


logger = logging.getLogger(__name__)


class EmbeddingProvider:
    def __init__(
        self,
        model_name: str,
            device: str = "cpu",
            batch_size: int = 4,
          embedding_dimension: int = 1024,
    ) -> None:
        if not model_name.strip():
            raise ValueError("model_name cannot be empty")

        if batch_size <= 0:
            raise ValueError("batch_size must be greater than 0")

        self.model_name = model_name
        self.device = device
        self.batch_size = batch_size
        self.embedding_dimension = embedding_dimension
        logger.info(
            "Loading embedding model=%s on device=%s",
            self.model_name,
            self.device,
        )

        self.model = SentenceTransformer(
            self.model_name,
            device=self.device,
        )

        logger.info(
            "Embedding model loaded successfully. Dimension=%d",
            self.model.get_sentence_embedding_dimension(),
        )

    def embed_texts(
        self,
        texts: Sequence[str],
    ) -> list[list[float]]:
        if not texts:
            return []

        logger.info(
            "Generating embeddings for %d text(s)",
            len(texts),
        )

        embeddings = self.model.encode(
            list(texts),
            batch_size=self.batch_size,
            show_progress_bar=False,
            normalize_embeddings=True,
            convert_to_numpy=True,
            truncate_dim=self.embedding_dimension
        )

        result = embeddings.tolist()

        logger.info(
            "Generated %d embedding(s)",
            len(result),
        )

        return result

    def embed_chunks(
        self,
        chunks: Sequence[MemoryChunk],
    ) -> list[EmbeddedMemoryChunk]:
        if not chunks:
            return []

        embeddings = self.embed_texts(
            [chunk.content for chunk in chunks]
        )

        if len(chunks) != len(embeddings):
            raise RuntimeError(
                "Embedding count does not match chunk count"
            )

        return [
            EmbeddedMemoryChunk(
                chunk=chunk,
                embedding=embedding,
            )
            for chunk, embedding in zip(
                chunks,
                embeddings,
                strict=True,
            )
        ]

    def embed_query(
            self,
            query: str,
    ) -> list[float]:
        """
        Embed a retrieval query using the model's query prompt.
        """

        if not query.strip():
            raise ValueError("query cannot be empty")

        logger.info("Generating query embedding")

        embedding = self.model.encode(
            query,
            prompt_name="query",
            normalize_embeddings=True,
            convert_to_numpy=True,
            truncate_dim=self.embedding_dimension,
        )

        return embedding.tolist()