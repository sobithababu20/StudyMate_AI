
import faiss
import numpy as np

from embeddings import model


def create_vector_database(chunks, embeddings):

    # Get the number of dimensions
    dimension = embeddings.shape[1]

    # Create FAISS index
    index = faiss.IndexFlatIP(dimension)

    # Convert embeddings into float32
    embeddings = np.array(
        embeddings,
        dtype=np.float32
    )

    # Store embeddings in FAISS
    index.add(embeddings)

    return index


def search_documents(query, index, chunks, top_k=3):

    # Convert the question into an embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.array(
        query_embedding,
        dtype=np.float32
    )

    # Search for similar document chunks
    scores, indices = index.search(query_embedding, top_k)

    results = []

    for i in indices[0]:

        if i != -1:
            results.append(chunks[i])

    return results
