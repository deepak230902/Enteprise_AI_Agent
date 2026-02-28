#RUN: 
# 1. pip install -r requirements.txt
# 2. streamlit run app.py
#--------------------------------------------------
import streamlit as st
from pypdf import PdfReader
from google import genai
import os
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
# Configure Gemini API
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("API key not found. Check your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)


embedding = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)

db = Chroma(
    persist_directory="vector_db",
    embedding_function=embedding
)

st.title("AI PDF Querying")

user_question = st.text_input(
    "How may I help you"
)
uploaded_file = st.file_uploader("Upload PDF", type="pdf")

if uploaded_file is not None:
    reader = PdfReader(uploaded_file)
    text = ""

    for page in reader.pages:
        text += page.extract_text()

    if uploaded_file and user_question and st.button("Check PDF"):
        with st.spinner("Checking..."):

            docs = db.similarity_search(user_question, k=3)

            policy_context = "\n\n".join([doc.page_content for doc in docs])

            prompt = f"""
            You are an enterprise contract compliance auditor.

            User Question:
            {user_question}

            Relevant Company Policies:
            {policy_context}

            Supplier Contract:
            {text[:4000]}

            Tasks:
            1. Answer the user's question.
            2. Use ONLY the provided company policies.
            3. Clearly explain reasoning.
            """
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=prompt,
            )
            st.subheader("Result:")
            st.write(response.text)
