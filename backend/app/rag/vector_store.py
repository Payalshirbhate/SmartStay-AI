from pathlib import Path
import chromadb

from app.rag.chunking import create_chunks
from app.rag.embeddings import get_embedding


BASE_DIR = Path(__file__).resolve().parents[2]

client = chromadb.PersistentClient(
    path=str(BASE_DIR / "chroma_db")
)


def get_collection():

    return client.get_or_create_collection(
        name="hotel_knowledge",
        configuration={
            "hnsw": {"space": "cosine"}
        }
    )


def build_vector_store():

    chunks = create_chunks()

    if not chunks:
        raise ValueError("Knowledge base is empty.")

    if "hotel_knowledge" in [
        c.name if hasattr(c, "name") else c
        for c in client.list_collections()
    ]:
        client.delete_collection("hotel_knowledge")

    collection = get_collection()

    for i, chunk in enumerate(chunks):

        embedding = get_embedding(chunk.page_content)

        collection.add(
            ids=[f"chunk_{i}"],
            documents=[chunk.page_content],
            embeddings=[embedding],
            metadatas=[chunk.metadata]
        )

        print(f"Stored chunk {i + 1}/{len(chunks)}")

    print("Total stored chunks:", collection.count())


if __name__ == "__main__":
    build_vector_store()