import streamlit as st


def render_sidebar():
    with st.sidebar:
        # Top — Branding
        st.image("https://img.icons8.com/fluency/96/video.png", width=60)
        st.title("Video Note Taker")
        st.markdown("---")

        # Navigation — renamed and moved to top
        st.markdown("### 🗂️ Menu")
        page = st.radio(
            "Menu",
            options=["🏠 Home", "📋 Notes Viewer", "💬 Chat"],
            label_visibility="collapsed"
        )
        st.session_state["page"] = page

        st.markdown("---")

        # Settings
        st.markdown("### ⚙️ Settings")
        language = st.selectbox(
            "Output Language",
            options=["en", "auto"],
            format_func=lambda x: "English" if x == "en" else "Auto (same as video)",
            index=0
        )

        st.markdown("---")

        # Session Info
        st.markdown("### 📊 Session Info")
        if "video_name" in st.session_state:
            st.success(f"✅ Loaded: {st.session_state['video_name']}")
        else:
            st.info("No video loaded yet")

        st.markdown("---")
        st.markdown(
            "<small>Built with Groq + Pinecone + Whisper</small>",
            unsafe_allow_html=True
        )

    return language