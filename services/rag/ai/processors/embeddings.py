from sentence_transformers import SentenceTransformer
from typing import Any
import numpy as np

class EmbeddingManager:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def embed_chunks(self, chunks: dict[str, Any])->dict[str,Any]:
        texts = [chunk["texts"] for chunk in chunks]
        embeddings=self.model.encode(
            texts, batch_size=32, normalize_embeddings=True, show_progress_bar=False
        )
        for chunk,embedding in zip(chunks,embeddings):
            chunk["embedding"]=embedding.tolist()

        return chunks

    def embed_query(self,query:str)->list[float]:
        sentence_embeded=self.model.encode(
            [query],
            normalize_embeddings=True
        )
        return sentence_embeded[0].tolist()