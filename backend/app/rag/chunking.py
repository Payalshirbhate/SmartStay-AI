from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.rag.document_loader import load_documents


def create_chunks():

    documents = load_documents()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    return chunks


if __name__ == "__main__":

    chunks = create_chunks()

    print("Total chunks:", len(chunks))

    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i + 1}")
        print("Source:", chunk.metadata["source"])
        print(chunk.page_content)