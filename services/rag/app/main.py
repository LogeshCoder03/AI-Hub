from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
import uvicorn
from api.router import api_router
from contextlib import asynccontextmanager
from ai.processors.embeddings import EmbeddingManager
from ai.processors.vector_store import VectorStore
from ai.generators.reranker import load_reranker
from core.config import settings
from ai.pipelines.injection_pipeline import InjectionPipeline

@asynccontextmanager
async def lifespan(app:FastAPI):
    app.state.embedding_manager=EmbeddingManager(model_name=settings.EMBEDDING_MODEL)
    app.state.vector_store=VectorStore(persistent_dir=settings.PERSISTENT_DIRECTORY)
    app.state.reranker=load_reranker(model_name=settings.RERANKER_MODEL)
    app.state.injection_pipeline=InjectionPipeline()
    yield


app = FastAPI(
    title="Rag Application",
    lifespan=lifespan,
    docs_url="/doc",
)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=False,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_headers=settings.ALLOWED_HEADERS,
    allow_methods=settings.ALLOWED_HEADERS,
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "rag-service"}


if __name__ == "__main__":
    uvicorn.run("main:app", port=3000, reload=True, host="0.0.0.0")
