import yt_dlp
import ffmpeg
import re
from pathlib import Path
from loguru import logger


RAW_DATA_PATH = Path("data/raw")


def clean_filename(title: str) -> str:
    """
    Removes special characters from filename.
    """
    # Replace special chars with underscore
    title = re.sub(r'[<>:"/\\|?*&｜？]', '_', title)
    # Replace multiple spaces/underscores with single
    title = re.sub(r'[\s_]+', '_', title)
    # Strip leading/trailing underscores
    title = title.strip('_')
    return title


def download_youtube_video(url: str) -> str:
    logger.info(f"Starting YouTube download: {url}")
    RAW_DATA_PATH.mkdir(parents=True, exist_ok=True)

    # First extract info to get clean title
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(url, download=False)
        raw_title = info.get("title", "audio")
        clean_title = clean_filename(raw_title)

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": str(RAW_DATA_PATH / f"{clean_title}.%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
        "quiet": False,
        "noplaylist": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    output_path = RAW_DATA_PATH / f"{clean_title}.mp3"
    logger.success(f"Download complete: {output_path}")
    return str(output_path)


def process_local_video(file_path: str) -> str:
    logger.info(f"Processing local video: {file_path}")
    RAW_DATA_PATH.mkdir(parents=True, exist_ok=True)

    input_path = Path(file_path)
    if not input_path.exists():
        logger.error(f"File not found: {file_path}")
        raise FileNotFoundError(f"File not found: {file_path}")

    clean_title = clean_filename(input_path.stem)
    output_path = RAW_DATA_PATH / f"{clean_title}.mp3"

    (
        ffmpeg
        .input(str(input_path))
        .output(str(output_path), format="mp3", audio_bitrate="192k")
        .overwrite_output()
        .run(quiet=True)
    )

    logger.success(f"Audio extracted: {output_path}")
    return str(output_path)


def get_video_input(source: str) -> str:
    if source.startswith("http://") or source.startswith("https://"):
        return download_youtube_video(source)
    else:
        return process_local_video(source)