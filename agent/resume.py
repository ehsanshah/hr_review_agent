"""Read the candidate's PDF resume."""
from agent.document_reader import read_document


def read_resume(file_path: str) -> str:
    return read_document(file_path, (".pdf",))
