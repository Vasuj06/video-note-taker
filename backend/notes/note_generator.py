import json
from pathlib import Path
from datetime import datetime
from loguru import logger


OUTPUTS_PATH = Path("data/outputs")


def save_notes_json(notes: dict, video_name: str) -> str:
    """
    Saves generated notes as JSON file.
    Returns path to saved file.
    """
    OUTPUTS_PATH.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = OUTPUTS_PATH / f"{video_name}_notes_{timestamp}.json"

    output = {
        "video_name": video_name,
        "generated_at": timestamp,
        "notes": notes["notes"],
        "timestamps": notes["timestamps"],
        "action_items": notes["action_items"],
        "raw": notes["raw"]
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    logger.success(f"Notes saved as JSON: {output_path}")
    return str(output_path)


def save_notes_markdown(notes: dict, video_name: str) -> str:
    """
    Saves generated notes as clean Markdown file.
    Returns path to saved file.
    """
    OUTPUTS_PATH.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = OUTPUTS_PATH / f"{video_name}_notes_{timestamp}.md"

    md_content = f"""# Video Notes — {video_name}
> Generated on: {datetime.now().strftime("%B %d, %Y at %H:%M")}

---

## 📝 Structured Notes
{notes["notes"]}

---

## ⏱️ Key Timestamps
{notes["timestamps"]}

---

## ✅ Action Items
{notes["action_items"]}
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    logger.success(f"Notes saved as Markdown: {output_path}")
    return str(output_path)


def save_full_output(
    notes: dict,
    transcript: dict,
    chunks: list[dict],
    video_name: str
) -> dict:
    """
    Master function — saves all outputs.
    Returns dict with all saved file paths.
    """
    logger.info(f"Saving all outputs for: {video_name}")

    json_path = save_notes_json(notes, video_name)
    md_path = save_notes_markdown(notes, video_name)

    paths = {
        "json": json_path,
        "markdown": md_path
    }

    logger.success(f"All outputs saved for: {video_name}")
    return paths