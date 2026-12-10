from pathlib import Path
from langchain_core.documents import Document

BASE_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE = BASE_DIR / "knowledge_base"


def load_documents():
    documents = []

    for file_path in KNOWLEDGE_BASE.glob("*.txt"):
        content = file_path.read_text(
            encoding="utf-8-sig"
        ).strip()

        if not content:
            print("Skipping empty file:", file_path.name)
            continue

        documents.append(
            Document(
                page_content=content,
                metadata={"source": file_path.name}
            )
        )

    return documents