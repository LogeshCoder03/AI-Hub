from fastapi import APIRouter, File, UploadFile, Depends, Request, status
from fastapi.responses import JSONResponse
from services.document_service import DocumentService
from core.security import get_current_user
from typing import Literal

router = APIRouter(prefix="/documents", dependencies=[Depends(get_current_user)])

service = DocumentService()


@router.post("/upload")
def upload_file(
    request: Request,
    file: UploadFile = File(...),
    user: dict[Literal["user_id"], int] = Depends(get_current_user),
):
    
    service.upload_files(
        user_id=user["user_id"],
        file=file,
        injection_pipeline=request.app.state.injection_pipeline,
        embedding_manager=request.app.state.embedding_manager,
        vector_store=request.app.state.vector_store,
    )
    return JSONResponse(
        content="Your file has been successfully uploaded.",
        status_code=status.HTTP_200_OK,
    )
