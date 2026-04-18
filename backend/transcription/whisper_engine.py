import whisper
import json
from pathlib import Path
from loguru import logger


TRANSCRIPTS_PATH = Path("data/transcripts")


def transcribe_audio(audio_path: str, language: str = "en") -> dict:
    """
    Transcribes audio file using Whisper.
    Returns dict with full text and timestamped segments.
    Saves transcript as .json in data/transcripts/.
    """
    logger.info(f"Loading Whisper model...")
    model = whisper.load_model("base")

    logger.info(f"Transcribing: {audio_path}")

    # If language is auto, let Whisper detect it
    if language == "auto":
        result = model.transcribe(audio_path)
    else:
        result = model.transcribe(audio_path, language=language)

    # Build clean transcript structure
    transcript = {
        "audio_file": audio_path,
        "language": result.get("language", "en"),
        "full_text": result["text"].strip(),
        "segments": [
            {
                "id": seg["id"],
                "start": round(seg["start"], 2),
                "end": round(seg["end"], 2),
                "timestamp": format_timestamp(seg["start"]),
                "text": seg["text"].strip()
            }
            for seg in result["segments"]
        ]
    }

    # Save to data/transcripts/
    TRANSCRIPTS_PATH.mkdir(parents=True, exist_ok=True)
    audio_name = Path(audio_path).stem
    output_path = TRANSCRIPTS_PATH / f"{audio_name}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(transcript, f, indent=2, ensure_ascii=False)

    logger.success(f"Transcript saved: {output_path}")
    logger.info(f"Total segments: {len(transcript['segments'])}")
    logger.info(f"Detected language: {transcript['language']}")

    return transcript


def format_timestamp(seconds: float) -> str:
    """
    Converts seconds to HH:MM:SS format.
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"