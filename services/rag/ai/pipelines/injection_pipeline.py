from rag.ai.processors.chunk_text import chunk_text
from services.rag.ai.processors.extract_pages import extract_pdf_pages
from typing import Any
import pdfplumber


class InjectionPipeline:
    def __init__(self):
        pass

    @staticmethod
    def validate_filepath(self, file_path: str) -> bool:
        return False

    def load_files(self, file_path: str) -> dict[str, Any]:
        if not self.validate_filepath(file_path):
            raise
        source_filename = file_path.split("/")[-1]

        with pdfplumber.open(file_path) as pdf:
            page_records = extract_pdf_pages(pdf, source_filename)
        return page_records

    def chunk_page_records(
        self, page_records: dict[str, Any], target_size=600, overlap_size=100
    ) -> dict[str, Any]:
        chunks = []
        for record in page_records:
            if record["empty"]:
                continue
            page_chunks = chunk_text(record["text"], target_size, overlap_size)

            for i, chunk in enumerate(page_chunks):
                chunk_id = f"page_{record["page"]}_chunk_{i+1}"
                chunks.append(
                    {
                        "chunk_id": chunk_id,
                        "text": chunk,
                        "page": record["page"],
                        "source": record["source"],
                    }
                )
        return chunks

if __name__=="__main__":
    pipe=InjectionPipeline()
    records=pipe.load_files("L:/AI-Hub/services/rag/data/The_Complete_World_of_AI.pdf")
    print("RE",records)