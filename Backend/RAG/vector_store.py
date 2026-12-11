import chromadb

def create_vector_store(chunks, embeddings):

    client = chromadb.PersistentClient(path="./chroma_db")

    collection = client.get_or_create_collection(
        name="maintenance_records"
    )

    if collection.count() == 0:
        collection.add(
            ids=[str(i) for i in range(len(chunks))],
            embeddings=embeddings.tolist(),
            documents=[chunk["text"] for chunk in chunks],
            metadatas=[chunk["metadata"] for chunk in chunks]
        )

    print("Total records:", collection.count())

    return collection