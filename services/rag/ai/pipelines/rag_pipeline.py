from chromadb import Collection
from rag.ai.generators.answer_generator import generate_answer
from rag.ai.pipelines.retriver_pipeline import Retriver

def answer_question(question:str,
                    collection:Collection,
                    retriver:Retriver,
                    model:str="qwen3:1.7b",
                    candidate_pool_size:float=10, 
                    distance_threshold:float=0.6,
                    ):
    relevent_results=retriver.refine_search(
        collection,
        question,
        candidate_pool_size,
        distance_threshold,
        overlap_threshold=0.8
    )
    if not relevent_results["found_relevent"]:
        return {
            "answer": "I don't have relevant information in this document to answer that question.",
            "pages_used": [],
            "sources_used": []
        }
    return generate_answer(question,relevent_results,model)