from .retriever import retrieve_chunks
from .prompt import build_prompt
from .llm import generate_answer

def rag_chat(query,history):
    # 1. Retrieve relevant chunks
    chunks = retrieve_chunks(query)

    # 2. Build prompt
    prompt = build_prompt(chunks, query,history)

    # 3. Generate answer
    answer = generate_answer(prompt)



    return {
        "type": "vector",
        "content": answer
    }