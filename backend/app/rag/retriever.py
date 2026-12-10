from app.rag.vector_store import get_collection
from app.rag.embeddings import get_embedding


def retrieve_documents(question: str, top_k=3):

    collection = get_collection()

    if collection.count() == 0:
        return []

    query_embedding = get_embedding(
        question,
        is_query=True
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved = []

    for text, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        retrieved.append({
            "text": text,
            "source": metadata["source"],
            "distance": distance
        })

    return retrieved


if __name__ == "__main__":

    question = "When should I check out?"

    results = retrieve_documents(question)

    for result in results:
        print("\nSource:", result["source"])
        print("Distance:", result["distance"])
        print("Content:", result["text"])