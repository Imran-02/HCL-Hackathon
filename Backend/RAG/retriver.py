
def retrieve_documents(collection, query, model, top_k=5):


    query_embedding = model.encode([query]).tolist()


    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )

    retrieved_docs = []

    for i in range(len(results["documents"][0])):
        retrieved_docs.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return retrieved_docs
