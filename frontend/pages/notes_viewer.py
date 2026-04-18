import streamlit as st
from frontend.components.display_cards import (
    render_notes_card,
    render_timestamps_card,
    render_action_items_card
)


def render_notes_viewer():
    """
    Renders the notes viewer page.
    """
    st.title("📋 Notes Viewer")
    st.markdown("---")

    if "notes" not in st.session_state:
        st.warning("⚠️ No notes generated yet. Please process a video first.")
        return

    notes = st.session_state["notes"]
    video_name = st.session_state.get("video_name", "Unknown")

    st.markdown(f"### 📹 Video: `{video_name}`")
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["📝 Notes", "⏱️ Timestamps", "✅ Action Items"])

    with tab1:
        render_notes_card(notes["notes"])

    with tab2:
        render_timestamps_card(notes["timestamps"])

    with tab3:
        render_action_items_card(notes["action_items"])