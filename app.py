import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
import os
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from agent.graph import build_agent
from google import genai

load_dotenv()
schema = """
Database Schema:

Table: orders
- order_id
- product_name
- quantity
- status
- supplier_id

Table: inventory
- product_name
- stock

Table: suppliers
- supplier_id
- supplier_name
- email
"""
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

embedding = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)

db = Chroma(
    persist_directory="vector_db",
    embedding_function=embedding
)
# Build the agent graph
agent = build_agent()

st.title("Enterprise AI Agent")

user_question = st.text_input("How may I help you?")
uploaded_file = st.file_uploader("Upload PDF", type="pdf")

contract_text = None

if uploaded_file:
    reader = PdfReader(uploaded_file)
    contract_text = ""
    for page in reader.pages:
        contract_text += page.extract_text()

if user_question and st.button("Ask"):

    with st.spinner("Thinking..."):

        result = agent.invoke({
        "question": user_question,
        "contract": contract_text,
        "client": client,
        "db": db,
        "schema": schema,
        "history": []
        })

        st.subheader("Agent Response")
        st.write(result["answer"])