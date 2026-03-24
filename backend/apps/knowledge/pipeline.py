from .file_loader import load_document
from .chunker import chunk_documents
from .embedder import generate_embeddings
from .vector_store import store_embeddings

def process_document(file_path):
    # 1. Load
    documents = load_document(file_path)

    # 2. Chunk
    chunks = chunk_documents(documents)
    print("chunks:", chunks)
    # 3. Extract text
    texts = [chunk.page_content for chunk in chunks]
    print("texts:", texts)
    # 4. Embeddings
    embeddings = generate_embeddings(texts)
    print("embeddings:", embeddings)

    # 5. Store in Pinecone
    store_embeddings(chunks, embeddings)

    return True