"""Shared local document reader for resume and job description."""
import shlex
from pathlib import Path

import pymupdf4llm


def read_document(file_path: str, allowed_suffixes: tuple[str, ...]) -> str:
    """Read a user-selected file; convert PDF to Markdown."""
    path = Path(file_path).expanduser()

    # Support paths pasted or dragged into a macOS terminal.
    if not path.is_file():
        try:
            parts = shlex.split(file_path)
            if len(parts) == 1:
                path = Path(parts[0]).expanduser()
        except ValueError:
            pass

    if path.suffix.lower() not in allowed_suffixes:
        raise ValueError(f"Supported formats: {', '.join(allowed_suffixes)}")
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() == ".pdf":
        content = pymupdf4llm.to_markdown(str(path))
    else:
        content = path.read_text(encoding="utf-8-sig")

    if not content.strip():
        raise ValueError("No readable text found. A scanned PDF may need OCR.")
    return content
