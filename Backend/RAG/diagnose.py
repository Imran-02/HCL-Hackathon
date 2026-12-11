from document_loader import load_documents
from chunk import create_chunks
from embeddings import generate_embeddings
from vector_store import create_vector_store
from retriver import retrieve_documents
from sentence_transformers import SentenceTransformer


docs = load_documents()

chunks=create_chunks(docs)

embeddings=generate_embeddings(chunks)


collections=create_vector_store(chunks,embeddings)


model = SentenceTransformer("all-MiniLM-L6-v2")

query = "Why is machine M-027 experiencing abnormal vibration?"

results = retrieve_documents(collections, query, model)



print("\n--- Retrieved Maintenance Records ---")

for doc in results:
    print("\n", doc["text"])
    print("Metadata:", doc["metadata"])
    print("Distance:", doc["distance"])