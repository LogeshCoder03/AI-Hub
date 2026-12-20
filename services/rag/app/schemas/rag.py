from pydantic import BaseModel
from typing import Any

class QuestionRequest(BaseModel):
    question:str

class AnswerResponse(BaseModel):
    answer:str
    sources_used:list[Any]
    pages_used:list[Any]
    