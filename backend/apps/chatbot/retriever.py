from ..knowledge.vector_store import index
from ..knowledge.embedder import generate_embeddings

def retrieve_chunks(query, top_k=5):
    query_embedding = generate_embeddings(query)

    results = index.query(
        vector=query_embedding.tolist(),
        top_k=top_k,
        include_metadata=True
    )

    chunks = [match['metadata']['text'] for match in results['matches']]
    print("Retrieved chunks:", chunks)
    return chunks