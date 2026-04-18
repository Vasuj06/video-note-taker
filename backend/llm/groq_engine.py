from groq import Groq
from loguru import logger
from backend.config import settings


# Initialize Groq client
client = Groq(api_key=settings.GROQ_API_KEY)


import time

def generate_notes(chunks: list[dict], language: str = "en") -> dict:
    """
    Generates structured notes from all chunks in batches.
    Combines results into final output.
    """
    lang_instruction = "Respond in English." if language == "en" else "Respond in the same language as the transcript."

    all_notes = []
    all_timestamps = []
    all_action_items = []

    # Process chunks in batches of 2
    batch_size = 2
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]

        context = ""
        for chunk in batch:
            context += f"[{chunk['start_timestamp']} - {chunk['end_timestamp']}]\n"
            context += f"{chunk['text']}\n\n"

        prompt = f"""You are an expert note-taker. Analyze this video transcript segment.

{lang_instruction}

TRANSCRIPT SEGMENT:
{context}

Generate the following:

1. STRUCTURED NOTES:
   - Key concepts with clear headings
   - Bullet points for important details

2. KEY TIMESTAMPS:
   - Format: [HH:MM:SS] - Brief description

3. ACTION ITEMS:
   - Tasks or follow-up actions from this segment

Keep it concise."""

        logger.info(f"Processing batch {i//batch_size + 1}/{-(-len(chunks)//batch_size)}...")

        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert note-taker and content summarizer."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=1000
            )

            raw = response.choices[0].message.content
            parsed = parse_llm_output(raw)

            all_notes.append(parsed["notes"])
            all_timestamps.append(parsed["timestamps"])
            all_action_items.append(parsed["action_items"])

            # Wait to avoid TPM rate limit
            time.sleep(5)

        except Exception as e:
            logger.error(f"Batch {i//batch_size + 1} failed: {e}")
            time.sleep(10)
            continue

    logger.success("All batches processed successfully")

    return {
        "notes": "\n\n".join(all_notes),
        "timestamps": "\n".join(all_timestamps),
        "action_items": "\n".join(all_action_items),
        "raw": "\n\n".join(all_notes)
    }


def parse_llm_output(raw_output: str) -> dict:
    """
    Parses raw LLM output into structured sections.
    Returns dict with notes, timestamps, action_items.
    """
    sections = {
        "notes": "",
        "timestamps": "",
        "action_items": "",
        "raw": raw_output
    }

    lines = raw_output.split("\n")
    current_section = None

    for line in lines:
        line_lower = line.lower()
        if "structured notes" in line_lower:
            current_section = "notes"
        elif "key timestamps" in line_lower:
            current_section = "timestamps"
        elif "action items" in line_lower:
            current_section = "action_items"
        elif current_section:
            sections[current_section] += line + "\n"

    return sections


def answer_question(query: str, chunks: list[dict], language: str = "en") -> str:
    """
    Answers a user question based on retrieved chunks.
    Used for RAG Q&A chat in Phase 8.
    """
    context = ""
    for chunk in chunks:
        context += f"[{chunk['start_timestamp']}]\n{chunk['text']}\n\n"

    lang_instruction = "Respond in English." if language == "en" else "Respond in the same language as the transcript."

    prompt = f"""You are a helpful assistant answering questions about a video.
{lang_instruction}

Use ONLY the following transcript excerpts to answer the question.
Always mention the timestamp where the answer is found.

TRANSCRIPT EXCERPTS:
{context}

QUESTION: {query}

Answer concisely and always reference the timestamp."""

    logger.info(f"Answering question: {query}")

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful video content assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=500
    )

    answer = response.choices[0].message.content
    logger.success("Question answered successfully")
    return answer