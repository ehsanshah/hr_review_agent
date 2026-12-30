"""Read a job description from a user-selected local document."""
from agent.document_reader import read_document


def read_job_description(file_path: str) -> str:
    return read_document(file_path, (".pdf", ".md", ".txt"))
