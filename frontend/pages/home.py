import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.ingestion.video_handler import get_video_input
from backend.transcription.whisper_engine import transcribe_audio
from backend.chunking.text_chunker import load_transcript, chunk_transcript
from backend.vectorstore.pinecone_handler import embed_chunks, upsert_chunks
from backend.llm.groq_engine import generate_notes
from backend.notes.note_generator import save_full_output
from frontend.components.display_cards import (
    render_notes_card,
    render_timestamps_card,
    render_action_items_card
)


def render_home(language: str = "en"):
    """
    Renders the home page with video input and processing.
    """
    st.title("🎥 Deep-Dive Video Note Taker")
    st.markdown("Convert any video into structured notes, timestamps & action items.")
    st.markdown("---")

    # Input section
    input_type = st.radio(
        "Select Input Type",
        options=["YouTube URL", "Local Video File"],
        horizontal=True
    )

    source = None

    if input_type == "YouTube URL":
        url = st.text_input(
            "Paste YouTube URL",
            placeholder="https://www.youtube.com/watch?v=..."
        )
        if url:
            source = url

    else:
        uploaded_file = st.file_uploader(
            "Upload Video File",
            type=["mp4", "mkv", "avi", "mov", "mp3", "wav"]
        )
        if uploaded_file:
            # Save uploaded file temporarily
            temp_path = f"data/raw/{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.read())
            source = temp_path

    # Process button
    if source and st.button("🚀 Generate Notes", type="primary", use_container_width=True):
        process_video(source, language)


def process_video(source: str, language: str):
    """
    Runs the full pipeline and displays results.
    """
    with st.status("Processing video...", expanded=True) as status:

        # Phase 2 — Download/Extract Audio
        st.write("⏳ Extracting audio...")
        audio_path = get_video_input(source)
        st.write("✅ Audio extracted")

        # Phase 3 — Transcribe
        st.write("⏳ Transcribing audio...")
        transcript = transcribe_audio(audio_path, language=language)
        st.write(f"✅ Transcribed {len(transcript['segments'])} segments")

        # Phase 4 — Chunk
        st.write("⏳ Processing transcript...")
        chunks = chunk_transcript(transcript, chunk_size=300, overlap=30)
        st.write(f"✅ Created {len(chunks)} chunks")

        # Phase 5 — Embed & Upsert
        st.write("⏳ Storing in vector database...")
        chunks = embed_chunks(chunks)
        from pathlib import Path
        video_name = Path(audio_path).stem
        upsert_chunks(chunks, video_id=video_name)
        st.write("✅ Stored in Pinecone")

        # Phase 6 — Generate Notes
        st.write("⏳ Generating notes with AI...")
        notes = generate_notes(chunks, language=language)
        st.write("✅ Notes generated")

        # Phase 7 — Save outputs
        paths = save_full_output(notes, transcript, chunks, video_name)
        st.write("✅ Outputs saved")

        status.update(label="✅ Processing complete!", state="complete")

    # Store in session state
    st.session_state["notes"] = notes
    st.session_state["chunks"] = chunks
    st.session_state["video_name"] = video_name
    st.session_state["output_paths"] = paths

    # Display results
    st.markdown("---")
    render_notes_card(notes["notes"])
    render_timestamps_card(notes["timestamps"])
    render_action_items_card(notes["action_items"])

    # Download buttons
    st.markdown("---")
    st.markdown("### 💾 Export")
    col1, col2 = st.columns(2)

    with col1:
        with open(paths["markdown"], "r", encoding="utf-8") as f:
            st.download_button(
                label="📝 Download Markdown",
                data=f.read(),
                file_name=f"{video_name}_notes.md",
                mime="text/markdown",
                use_container_width=True
            )

    with col2:
        import json
        with open(paths["json"], "r", encoding="utf-8") as f:
            st.download_button(
                label="📄 Download JSON",
                data=f.read(),
                file_name=f"{video_name}_notes.json",
                mime="application/json",
                use_container_width=True
            )