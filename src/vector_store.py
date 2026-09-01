"""
Embedding + ChromaDB storage layer.

Requires: sentence-transformers, chromadb (already in your venv from the
extraction phase — no new installs needed).
"""

import chromadb
from sentence_transformers import SentenceTransformer

from src.schema import ProtocolChunk


class SepsisVectorStore:
    def __init__(
        self,
        persist_path: str = "./chroma_sepsis_db",
        collection_name: str = "sepsis_icu_protocols",
        embedding_model: str = "all-MiniLM-L6-v2",
    ):
        print(f"[INFO] Loading embedding model: {embedding_model} ...")
        self.model = SentenceTransformer(embedding_model)

        self.client = chromadb.PersistentClient(path=persist_path)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        print(f"[INFO] Collection '{collection_name}' ready. Existing items: {self.collection.count()}")

    def add_chunks(self, chunks: list[ProtocolChunk]) -> None:
        texts = [c.content for c in chunks]
        ids = [c.chunk_id for c in chunks]
        metadatas = [c.to_metadata_dict() for c in chunks]

        print(f"[INFO] Encoding {len(texts)} chunks...")
        embeddings = self.model.encode(texts, show_progress_bar=True).tolist()

        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )
        print(f"[OK] Upserted {len(texts)} chunks. Collection size now: {self.collection.count()}")

    def semantic_search(self, query: str, n_results: int = 5, where: dict | None = None) -> dict:
        query_embedding = self.model.encode([query]).tolist()
        return self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            where=where,
        )

    def get_all(self) -> dict:
        """
        Return every chunk with its documents and metadata.

        Needed for true hybrid retrieval. Keyword matching must be able to
        search the WHOLE collection independently — not just re-rank whatever
        semantic search happened to return. Otherwise a chunk that scores
        poorly on embeddings can never be reached, no matter how well its
        keywords match the question.

        Fine at this scale (tens to low thousands of chunks). For a much
        larger corpus this should be replaced with a proper inverted index
        (BM25/Whoosh) rather than an in-memory scan.
        """
        return self.collection.get(include=["documents", "metadatas"])
