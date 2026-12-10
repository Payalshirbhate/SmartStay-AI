from openai import OpenAI
from app.config import settings

client = OpenAI(
    base_url=settings.LLM_BASE_URL,
    api_key=settings.LLM_API_KEY,
    timeout=90.0,
    max_retries=0
)


def get_embedding(text: str, is_query=False):

    prefix = (
        "search_query: "
        if is_query
        else "search_document: "
    )

    response = client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=prefix + text
    )

    return response.data[0].embedding


if __name__ == "__main__":

    vector = get_embedding(
        "What is the checkout time?",
        is_query=True
    )

    print("Vector dimensions:", len(vector))
    print("First 10 values:", vector[:10])