from sentence_transformers import CrossEncoder

def load_reranker(model_name:str):
        reranker=CrossEncoder(model_name_or_path=model_name)
        return reranker
    
def rerank_canditates(reranker:CrossEncoder,question:str,relevent_results,top_k=5):
    if not relevent_results:
        return []
    pairs=[[question,result["text"]] for result in relevent_results]
    scores=reranker.predict(pairs)

    for result,score in zip(relevent_results,scores):
        result["rerank_score"]=score

    reranked=sorted(relevent_results,key=lambda x:x["rerank_score"],reverse=True)
    return reranked
