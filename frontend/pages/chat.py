import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.vectorstore.pinecone_handler import query_pinecone
from backend.llm.groq_engine import answer_question


def render_chat(language: str = "en"):
    """
    Renders the RAG Q&A chat interface.
    """
    st.title("💬 Ask About Your Video")
    st.markdown("Ask any question about the video content.")
    st.markdown("---")

    if "video_name" not in st.session_state:
        st.warning("⚠️ Please process a video first from the Home page.")
        return

    video_name = st.session_state["video_name"]
    st.info(f"📹 Chatting about: **{video_name}**")

    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    # Display chat history
    for message in st.session_state["chat_history"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if query := st.chat_input("Ask a question about the video..."):
        # Add user message
        st.session_state["chat_history"].append({
            "role": "user",
            "content": query
        })
        with st.chat_message("user"):
            st.markdown(query)

        # Get answer
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                relevant_chunks = query_pinecone(
                    query=query,
                    video_id=video_name,
                    top_k=3
                )
                answer = answer_question(
                    query=query,
                    chunks=relevant_chunks,
                    language=language
                )
                st.markdown(answer)

        # Add assistant message
        st.session_state["chat_history"].append({
            "role": "assistant",
            "content": answer
        })