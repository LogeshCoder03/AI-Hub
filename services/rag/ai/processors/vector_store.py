from chromadb import PersistentClient, Collection
from typing import Any

class VectorStore:
    def __init__(self, persistent_dir: str = "./chroma"):
        self.persistent_dir = persistent_dir
        self.client = PersistentClient(persistent_dir)

    def create_collection(self, collection_name: str = "document_qa") -> Collection:
        collection = self.client.get_or_create_collection(
            collection_name, metadata={"hnsw:space": "cosine"}
        )
        return collection

    def store_chunks(
        self, collection: Collection, embedded_chunks: dict[str, Any]
    ) -> None:
        ids = [chunk["chunk_id"] for chunk in embedded_chunks]
        embeddings = [chunk["embedding"] for chunk in embedded_chunks]
        texts = [chunk["text"] for chunk in embedded_chunks]
        metadatas = [
            {"page": chunk["page"], "source": chunk["source"]}
            for chunk in embedded_chunks
        ]
        collection.add(
            ids=ids, embeddings=embeddings, metadatas=metadatas, documents=texts
        )

    def search_collection(
        self, collection: Collection, query_embeddings: list[float], top_k: int = 5
    ) -> list[dict[str, Any]]:
        results = collection.query(query_embeddings=query_embeddings, n_results=top_k)
        retrived = []
        for i in range(len(results["ids"][0])):
            retrived.append(
                {
                    "chunk_id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "page": results["metadatas"][0][i]["page"],
                    "source": results["metadatas"][0][i]["source"],
                    "distance": results["distances"][0][i],
                }
            )
        return retrived