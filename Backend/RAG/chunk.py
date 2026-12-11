def create_chunks(documents):
    chunks = []

    for i, doc in enumerate(documents):
        chunks.append({
            "chunk_id": i,
            "text": doc["text"],
            "metadata": doc["metadata"]
        })

    return chunks