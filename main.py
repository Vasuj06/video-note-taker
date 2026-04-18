from loguru import logger
from backend.config import settings
from backend.chunking.text_chunker import load_transcript, chunk_transcript
from backend.vectorstore.pinecone_handler import embed_chunks, upsert_chunks, query_pinecone
from backend.llm.groq_engine import generate_notes, answer_question
from backend.notes.note_generator import save_full_output

logger.add(
    "logs/app.log",
    level=settings.LOG_LEVEL,
    rotation="10 MB",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {module} | {message}"
)


def main():
    logger.info("Video Note Taker — Backend initialized successfully")

    # Phase 4 — load chunks
    transcript = load_transcript("data/transcripts/ml_lecture.json")
    chunks = chunk_transcript(transcript, chunk_size=300, overlap=30)

    # Phase 5 — embed chunks
    chunks = embed_chunks(chunks)

    # Phase 6 — generate notes
    notes = generate_notes(chunks, language="en")

    # Phase 7 — save outputs
    paths = save_full_output(
        notes=notes,
        transcript=transcript,
        chunks=chunks,
        video_name="ml_lecture"
    )

    print(f"\n--- OUTPUTS SAVED ---")
    print(f"📄 JSON: {paths['json']}")
    print(f"📝 Markdown: {paths['markdown']}")
    print(f"\nOpen data/outputs/ to see your files!")


if __name__ == "__main__":
    main()