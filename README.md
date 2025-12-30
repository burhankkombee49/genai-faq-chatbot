📌 Overview

This project implements a Gen-AI–powered FAQ chatbot using LangChain and Google Gemini API, with a Streamlit-based user interface.

The chatbot answers user questions in a conversational manner and maintains minimal context, remembering only the last interaction during a session.

The goal of this project is to demonstrate:

Practical usage of a Gen-AI framework

Integration of an LLM using LangChain

Secure API handling

Clean backend-to-UI integration


🔄 Chatbot Flow

User enters a question in the UI

Streamlit sends the input to LangChain

LangChain formats the input using a prompt template

Recent conversation history (last message only) is injected

The request is sent to the Gemini LLM

Gemini generates a response

The response is displayed in the UI


User Input
   ↓
Streamlit UI
   ↓
LangChain Prompt + Memory
   ↓
Gemini API
   ↓
AI Response
   ↓
Displayed to User
