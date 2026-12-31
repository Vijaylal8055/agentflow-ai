import re
from typing import Protocol

from backend.core.models import Document, WorkflowError


class Retriever(Protocol):
    def search(self, query: str, documents: list[Document]) -> list[Document]: ...


class DemoRetriever:
    """Simple deterministic ranking for the offline demonstration."""

    def search(self, query: str, documents: list[Document]) -> list[Document]:
        words = set(re.findall(r"\w+", query.lower()))
        return sorted(documents, key=lambda doc: -len(
            words & set(re.findall(r"\w+", (doc.title + " " + doc.text).lower()))
        ))[:3]


class VectorRetriever:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model = None

    def search(self, query: str, documents: list[Document]) -> list[Document]:
        if not documents:
            return []
        try:
            import faiss
            import numpy as np
            from sentence_transformers import SentenceTransformer

            if self.model is None:
                self.model = SentenceTransformer(self.model_name)
            vectors = np.asarray(self.model.encode(
                [doc.title + " " + doc.text for doc in documents],
                normalize_embeddings=True), dtype="float32")
            query_vector = np.asarray(self.model.encode(
                [query], normalize_embeddings=True), dtype="float32")
            index = faiss.IndexFlatIP(vectors.shape[1])
            index.add(vectors)
            _, positions = index.search(query_vector, min(3, len(documents)))
            return [documents[int(position)] for position in positions[0] if position >= 0]
        except Exception as exc:
            raise WorkflowError("Vector retrieval is unavailable. Check the embedding model setup.") from exc
