import streamlit as st


def render_notes_card(notes: str):
    """Renders structured notes section."""
    st.markdown("## 📝 Structured Notes")
    with st.container(border=True):
        st.markdown(notes)


def render_timestamps_card(timestamps: str):
    """Renders key timestamps section."""
    st.markdown("## ⏱️ Key Timestamps")
    with st.container(border=True):
        st.markdown(timestamps)


def render_action_items_card(action_items: str):
    """Renders action items section."""
    st.markdown("## ✅ Action Items")
    with st.container(border=True):
        st.markdown(action_items)


def render_processing_status(step: str, status: str = "running"):
    """Renders a processing status message."""
    icons = {
        "running": "⏳",
        "done": "✅",
        "error": "❌"
    }
    icon = icons.get(status, "⏳")
    st.markdown(f"{icon} {step}")