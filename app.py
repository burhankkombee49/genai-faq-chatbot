import os
import streamlit as st
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory

# 1. LOAD API KEY
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    st.error("GOOGLE_API_KEY not found in .env file")
    st.stop()

# 2. INITIALIZE GEMINI
# Primary: Cutting-edge preview (fast & smart, but may have structured output + limited free quota)
llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview",  # Valid as of Dec 2025
    google_api_key=API_KEY,
    temperature=0.7
)


# 3. PROMPT WITH HISTORY PLACEHOLDER
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful FAQ assistant."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])

chain = prompt | llm

if "store" not in st.session_state:
    st.session_state.store = {}

def get_session_history(session_id: str):
    if session_id not in st.session_state.store:
        st.session_state.store[session_id] = InMemoryChatMessageHistory()
    
    current_history = st.session_state.store[session_id]
    if len(current_history.messages) > 2:
        current_history.messages = current_history.messages[-2:]  # Keep last human + AI
    
    return current_history

chatbot = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history"
)

st.title("🤖 FAQ Chatbot")

if "display_history" not in st.session_state:
    st.session_state.display_history = []

# Show previous messages
for msg in st.session_state.display_history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# User input
if user_input := st.chat_input("Ask a question:"):
    st.session_state.display_history.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    try:
        response = chatbot.invoke(
            {"input": user_input},
            config={"configurable": {"session_id": "user_session"}}
        )
        
        # HANDLE STRUCTURED RESPONSES (critical for Gemini 3 previews)
        raw_content = response.content
        if isinstance(raw_content, dict):
            ai_response = raw_content.get("text", str(raw_content))  # Extract plain text
        elif isinstance(raw_content, list):
            ai_response = "".join(part.get("text", "") for part in raw_content if isinstance(part, dict))
        else:
            ai_response = str(raw_content)  # Fallback
        
        # Display & store clean text
        st.session_state.display_history.append({"role": "assistant", "content": ai_response})
        with st.chat_message("assistant"):
            st.write(ai_response)
            
    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.code(str(response.content) if 'response' in locals() else "No response")  # Debug raw