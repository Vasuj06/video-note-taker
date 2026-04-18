from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from loguru import logger
from backend.config import settings


# Initialize embedding model
embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)

# Initialize Pinecone
pc = Pinecone(api_key=settings.PINECONE_API_KEY)


def get_index():
    """
    Connects to existing Pinecone index.
    Returns index object.
    """
    index = pc.Index(settings.PINECONE_INDEX_NAME)
    logger.info(f"Connected to Pinecone index: {settings.PINECONE_INDEX_NAME}")
    return index


def embed_chunks(chunks: list[dict]) -> list[dict]:
    """
    Generates embeddings for each chunk.
    Returns chunks with embeddings added.
    """
    logger.info(f"Generating embeddings for {len(chunks)} chunks...")

    texts = [chunk["text"] for chunk in chunks]
    embeddings = embedding_model.encode(texts, show_progress_bar=True)

    for i, chunk in enumerate(chunks):
        chunk["embedding"] = embeddings[i].tolist()

    logger.success(f"Embeddings generated: {len(chunks)}")
    return chunks


def upsert_chunks(chunks: list[dict], video_id: str) -> None:
    """
    Upserts embedded chunks into Pinecone.
    """
    index = get_index()

    vectors = []
    for chunk in chunks:
        vector_id = f"{video_id}_chunk_{chunk['chunk_index']}"
        metadata = {
            "text": chunk["text"],
            "start_timestamp": chunk["start_timestamp"],
            "end_timestamp": chunk["end_timestamp"],
            "start_time": chunk["start_time"],
            "end_time": chunk["end_time"],
            "source": chunk["source"],
            "language": chunk["language"],
            "chunk_index": chunk["chunk_index"]
        }
        vectors.append({
            "id": vector_id,
            "values": chunk["embedding"],
            "metadata": metadata
        })

    index.upsert(vectors=vectors)
    logger.success(f"Upserted {len(vectors)} vectors to Pinecone")


def query_pinecone(query: str, video_id: str, top_k: int = 3) -> list[dict]:
    """
    Queries Pinecone with a question.
    Returns top_k most relevant chunks.
    """
    index = get_index()

    logger.info(f"Querying Pinecone: {query}")
    query_embedding = embedding_model.encode(query).tolist()

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        filter={"source": {"$eq": f"data/raw/{video_id}.mp3"}}
    )

    chunks = []
    for match in results["matches"]:
        chunks.append({
            "score": match["score"],
            "text": match["metadata"]["text"],
            "start_timestamp": match["metadata"]["start_timestamp"],
            "end_timestamp": match["metadata"]["end_timestamp"],
        })

    logger.success(f"Retrieved {len(chunks)} relevant chunks")
    return chunks