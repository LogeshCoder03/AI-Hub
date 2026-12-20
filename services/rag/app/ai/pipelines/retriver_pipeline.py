from ai.processors.embeddings import EmbeddingManager
from ai.processors.vector_store import VectorStore
from chromadb import Collection
from ai.utils.retriver import deduplicate_chunks
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from ai.generators.bm25_search import bm25_search
from ai.generators.reranker import rerank_canditates

class Retriver:
    def __init__(self, vector_store: VectorStore, embedding_manager: EmbeddingManager):
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager

    def refine_search(
        self,
        collection: Collection,
        query: str,
        candidate_pool_size=6,
        distance_threshold=0.6,
        overlap_threshold=0.8,
    ):
        embedded_query = self.embedding_manager.embed_query(query)
        retrived_results = self.vector_store.search_collection(
            collection, embedded_query, top_k=candidate_pool_size
        )
        filtered = [
            result
            for result in retrived_results
            if result["distance"] <= distance_threshold
        ]

        if not filtered:
            return {"chunks": [], "found_relevent": False}
        final_chunks = deduplicate_chunks(filtered, overlap_threshold)
        return {"chunks": final_chunks, "found_relevent": True}

    def hybrid_search(
        self,
        bm25: BM25Okapi,
        bm25_chunk_list,
        collection: Collection,
        query: str,
        candidate_pool_size=6,
        distance_threshold=0.6,
        overlap_threshold=0.8,
    ):
        vector_results = self.refine_search(
            collection,
            query,
            candidate_pool_size,
            distance_threshold,
            overlap_threshold,
        )
        vector_candidates = vector_results["chunks"]
        for c in vector_candidates:
            c["vector_score"] = 1 - c["distance"]
        if vector_candidates:
            vector_candidates = self.normalize_scores(vector_candidates, "vector_score")
        bm_25_results = bm25_search(query, bm25, vector_candidates, candidate_pool_size)
        bm_25_results = self.normalize_scores(bm_25_results, "bm25_score")

        merged = {}

        for c in vector_candidates:
            merged[c["chunk_id"]] = {
                **c,
                "vector_score_norm": c.get("vector_score_norm", 0.0),
                "bm25_score_norm": 0.0,
            }

        for b in bm_25_results:
            if b["chunk_id"] in merged:
                merged[b["chunk_id"]]["bm25_score_norm"] = b.get("bm25_score_norm", 0.0)
            else:
                merged[b["chunk_id"]] = {
                    **b,
                    "vector_score_norm": 0.0,
                    "bm25_score_norm": c.get("bm25_score_norm", 0.0),
                }
        combined = list(merged.values())
        for c in combined:
            c["combined_score"] = (
                0.5 * c["vector_score_norm"] + 0.5 * c["bm25_score_norm"]
            )
        combined.sort(key=lambda x: x["combined_score"], reverse=True)
        return combined

    def full_retrieval_pipeline(
        self,
        question,
        collection,
        bm25,
        bm25_chunk_list,
        reranker: CrossEncoder,
        candidate_pool_size=10,
        distance_threshold=0.6,
        final_top_n=5,
    ):
        merged_candidates = self.hybrid_search(
            bm25,
            bm25_chunk_list,
            collection,
            question,
            candidate_pool_size,
            distance_threshold,
            overlap_threshold=0.8
        )
        if not merged_candidates:
            return {"chunks": [], "found_relevant": False}
        final_chunks = rerank_canditates(
            reranker, question, merged_candidates, final_top_n
        )
        return {"chunks": final_chunks, "found_relevant": True}

    @staticmethod
    def normalize_scores(results, score_key):
        scores = [result[score_key] for result in results]
        min_s, max_s = min(scores), max(scores)

        if min_s == max_s:
            for result in results:
                result[f"{score_key}_norm"] = 1.0 if max_s > 0 else 0
            return results

        for result in results:
            result[f"{score_key}_norm"] = (result[score_key] - min_s) / (max_s - min_s)
        return results
