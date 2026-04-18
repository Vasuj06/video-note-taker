import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from frontend.components.sidebar import render_sidebar
from frontend.pages.home import render_home
from frontend.pages.notes_viewer import render_notes_viewer
from frontend.pages.chat import render_chat


# Page config
st.set_page_config(
    page_title="Deep-Dive Video Note Taker",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)


def main():
    # Render sidebar and get settings
    language = render_sidebar()

    # Navigation
    with st.sidebar:
        st.markdown("### 🗂️ Navigation")
        page = st.radio(
            "Go to",
            options=["🏠 Home", "📋 Notes Viewer", "💬 Chat"],
            label_visibility="collapsed"
        )

    # Route to pages
    if page == "🏠 Home":
        render_home(language=language)
    elif page == "📋 Notes Viewer":
        render_notes_viewer()
    elif page == "💬 Chat":
        render_chat(language=language)


if __name__ == "__main__":
    main()