from rag.ai.processors.embeddings import EmbeddingManager
from rag.ai.processors.vector_store import VectorStore
from chromadb import Collection
from rag.ai.utils.retriver import deduplicate_chunks

class Retriver:
    def __init__(self, vector_store: VectorStore, embedding_manager: EmbeddingManager):
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager

    def refine_search(
        self,
        collection:Collection,
        query: str,
        candidate_pool_size=6,
        distance_threshold=0.6,
        overlap_threshold=0.8,
    ):
        embedded_query = self.embedding_manager.embed_query(query)
        retrived_results=self.vector_store.search_collection(
            collection,embedded_query,top_k=candidate_pool_size
        )
        filtered=[result for result in retrived_results if result["distance"]<=distance_threshold]

        if not filtered:
            return {
                "chunks":[],
                "found_relevent":False
            }
        final_chunks=deduplicate_chunks(filtered,overlap_threshold)
        return {
            "chunks":final_chunks,
            "found_relevent":True
        }
