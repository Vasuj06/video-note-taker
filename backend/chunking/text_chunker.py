import json
from pathlib import Path
from loguru import logger


TRANSCRIPTS_PATH = Path("data/transcripts")


def load_transcript(transcript_path: str) -> dict:
    """
    Loads transcript JSON file.
    Returns transcript dict.
    """
    with open(transcript_path, "r", encoding="utf-8") as f:
        transcript = json.load(f)
    logger.info(f"Loaded transcript: {transcript_path}")
    logger.info(f"Total segments: {len(transcript['segments'])}")
    return transcript


def chunk_transcript(
    transcript: dict,
    chunk_size: int = 300,
    overlap: int = 30
) -> list[dict]:
    """
    Groups Whisper segments into larger chunks by word count.
    Each chunk contains:
    - text content
    - start/end timestamps
    - chunk index
    Returns list of chunk dicts.
    """
    segments = transcript["segments"]
    chunks = []
    current_chunk_texts = []
    current_chunk_words = 0
    chunk_start_time = None
    chunk_start_timestamp = None
    overlap_buffer = []

    for seg in segments:
        text = seg["text"]
        words = text.split()
        word_count = len(words)

        # Set start time for new chunk
        if chunk_start_time is None:
            chunk_start_time = seg["start"]
            chunk_start_timestamp = seg["timestamp"]

        current_chunk_texts.append(text)
        current_chunk_words += word_count

        # When chunk reaches target size
        if current_chunk_words >= chunk_size:
            chunk_text = " ".join(current_chunk_texts).strip()

            chunks.append({
                "chunk_index": len(chunks),
                "text": chunk_text,
                "start_time": chunk_start_time,
                "end_time": seg["end"],
                "start_timestamp": chunk_start_timestamp,
                "end_timestamp": seg["timestamp"],
                "word_count": current_chunk_words,
                "source": transcript["audio_file"],
                "language": transcript["language"]
            })

            logger.debug(
                f"Chunk {len(chunks)} | "
                f"{chunk_start_timestamp} → {seg['timestamp']} | "
                f"{current_chunk_words} words"
            )

            # Overlap — keep last N words for next chunk
            overlap_buffer = current_chunk_texts[-2:] if len(current_chunk_texts) > 2 else []
            current_chunk_texts = overlap_buffer.copy()
            current_chunk_words = sum(len(t.split()) for t in current_chunk_texts)
            chunk_start_time = None
            chunk_start_timestamp = None

    # Add remaining segments as final chunk
    if current_chunk_texts:
        chunk_text = " ".join(current_chunk_texts).strip()
        chunks.append({
            "chunk_index": len(chunks),
            "text": chunk_text,
            "start_time": chunk_start_time or 0,
            "end_time": segments[-1]["end"],
            "start_timestamp": chunk_start_timestamp or "00:00:00",
            "end_timestamp": segments[-1]["timestamp"],
            "word_count": current_chunk_words,
            "source": transcript["audio_file"],
            "language": transcript["language"]
        })

    logger.success(f"Total chunks created: {len(chunks)}")
    return chunks


def save_chunks(chunks: list[dict], audio_name: str) -> str:
    """
    Saves chunks as JSON in data/transcripts/.
    Returns path to saved file.
    """
    output_path = TRANSCRIPTS_PATH / f"{audio_name}_chunks.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    logger.success(f"Chunks saved: {output_path}")
    return str(output_path)