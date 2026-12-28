from ai.processors.embeddings import EmbeddingManager
from ai.processors.vector_store import VectorStore
from ai.pipelines.injection_pipeline import InjectionPipeline
from fastapi import UploadFile
from core.config import settings
import shutil
from utils.file_utils import get_safe_upload_path

class DocumentService:
    def __init__(self):
        pass

    def upload_files(
        self,
        file:UploadFile,
        embedding_manager: EmbeddingManager,
        vector_store: VectorStore,
    ):
        file_path=get_safe_upload_path(file.filename)
        file_path.parent.mkdir(parents=True,exist_ok=True)
        with open(file_path,"wb") as buffer:
            shutil.copyfileobj(file.file,buffer)
        collection_name=file.filename.split(".")[0]
        injestion_pieline = InjectionPipeline()
        page_records = injestion_pieline.load_files(
            file_path=file_path
        )
        chunks = injestion_pieline.chunk_page_records(page_records)
        embedded_chunks = embedding_manager.embed_chunks(chunks)
        collection = vector_store.get_or_create_collection(collection_name)
        vector_store.store_chunks(collection, embedded_chunks)
