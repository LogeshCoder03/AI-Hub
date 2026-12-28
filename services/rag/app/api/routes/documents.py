from fastapi import APIRouter,File,UploadFile
from fastapi.requests import Request
from services.document_service import DocumentService

router=APIRouter(
    prefix="/documents"
)

service=DocumentService()

@router.post("/upload")
def upload_file(request:Request,file:UploadFile=File(...)):
    service.upload_files(
        file,
        embedding_manager=request.app.state.embedding_manager,
        vector_store=request.app.state.vector_store
    )
    return {
        "message":"File Uploaded"
    }