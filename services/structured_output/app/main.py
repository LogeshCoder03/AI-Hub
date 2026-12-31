from fastapi import FastAPI
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings


app=FastAPI(
    title="Structured Output",
    description=("Turn messy, unstructured text into clean, schema-validated JSON in seconds. "
    "Powered by AI Structured Outputs, this app guarantees type-safe data extraction, "
    "classification, and formatting ready for "
    "your database, APIs, or frontend UI—no regex or brittle parsing required.")
)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=False,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_headers=settings.ALLOWED_HEADERS,
    allow_methods=settings.ALLOWED_HEADERS,
)



if __name__=="__main__":
    uvicorn.run(
        app="main:app",
        port=8000
    )