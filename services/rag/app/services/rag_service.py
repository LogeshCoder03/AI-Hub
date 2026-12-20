from chromadb import Collection
from sentence_transformers import CrossEncoder
from ai.generators.answer_generator import generate_answer
from ai.pipelines.retriver_pipeline import Retriver
from ai.generators.bm25_search import build_bm25_index
from ai.pipelines.injection_pipeline import InjectionPipeline
from ai.processors.embeddings import EmbeddingManager
from ai.processors.vector_store import VectorStore
from core.config import settings

class RagService:
    def __init__(self):
        pass

    def ask_question(self, question:str, collection:Collection, retriver:Retriver,reranker:CrossEncoder):
        bm25,bm25_chunk_list=build_bm25_index(collection.get())
        relevent_results = retriver.full_retrieval_pipeline(
            question=question,
            collection=collection,
            bm25=bm25,
            bm25_chunk_list=bm25_chunk_list,
            reranker=reranker,
            candidate_pool_size=6,
            distance_threshold=0.8,
            final_top_n=5,
        )
        if not relevent_results["found_relevant"]:
            return {
                "answer": "I don't have relevant information in this document to answer that question.",
                "pages_used": [],
                "sources_used": [],
            }
        return generate_answer(
            question,
            relevent_results,
            model=settings.LLM_MODEL,
        )

    def upload_files(self,embedding_manager:EmbeddingManager,vector_store:VectorStore):
        pass