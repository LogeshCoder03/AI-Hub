from fastapi import APIRouter, HTTPException, Depends
from fastapi.requests import Request

from schemas.rag import AnswerResponse, QuestionRequest
from services.rag_service import RagService
from ai.pipelines.retriver_pipeline import Retriver
from core.security import get_current_user
from typing import Literal

service = RagService()

router = APIRouter(prefix="", tags=["RAG"], dependencies=[Depends(get_current_user)])


@router.post("/ask", response_model=AnswerResponse)
def ask_question(
    request: Request,
    data: QuestionRequest,
    user: dict[Literal["user_id"], int] = Depends(get_current_user),
):
    try:
        collection = request.app.state.vector_store.get_or_create_collection(
            collection_name=f"user_{user["user_id"]}"
        )
        retriver = Retriver(
            vector_store=request.app.state.vector_store,
            embedding_manager=request.app.state.embedding_manager,
        )
        result = service.ask_question(
            question=data.question,
            collection=collection,
            retriver=retriver,
            reranker=request.app.state.reranker,
        )
        return result
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail="Failed to generate answer"
        ) from exc
