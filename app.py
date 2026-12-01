
import streamlit as st
import traceback

from agent_service import ask_agent


# Page configuration
st.set_page_config(
    page_title="Student AI Assistant",
    page_icon="🎓",
    layout="centered"
)


# Session state
if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "system",
            "content": (
                "You are a Student Management AI Assistant. "

                "Always use MCP tools to retrieve student information. "

                "Never guess or modify student names, IDs, or marks. "

                "Use the exact data returned by MCP tools. "

                "If a student is not found, clearly say Student not found. "

                "Never associate one student's marks with another student. "

                "Give short and accurate answers."
            )
        }
    ]

if "chat_history" not in st.session_state:

    st.session_state.chat_history = []


# Sidebar
with st.sidebar:

    st.title("🎓 Student AI")

    st.caption("Powered by Gemma 3 + MCP")

    st.divider()

    st.subheader("Available Features")

    st.write("📋 Student information")
    st.write("➕ Add students")
    st.write("✏️ Update student marks")
    st.write("🗑️ Delete students")
    st.write("📊 Calculate average marks")

    st.divider()

    if st.button("Clear Chat", use_container_width=True):

        st.session_state.messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful Student Management AI Assistant. "
                    "Use available MCP tools to answer student-related "
                    "questions accurately. Never invent student data."
                )
            }
        ]

        st.session_state.chat_history = []

        st.rerun()


# Main page
st.title("🎓 Student Management AI Assistant")

st.caption("Ask questions about students")


# Display chat history
for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# Chat input
user_question = st.chat_input(
    "Ask something about students..."
)


if user_question:

    # Display user message
    with st.chat_message("user"):

        st.markdown(user_question)

    st.session_state.chat_history.append({
        "role": "user",
        "content": user_question
    })

    try:

        with st.chat_message("assistant"):

            with st.spinner("AI is thinking..."):

                answer = ask_agent(
                    user_question,
                    st.session_state.messages
                )

                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:

        st.error(f"Something went wrong: {e}")

        st.code(traceback.format_exc())
