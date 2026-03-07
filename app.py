# #RUN: 
# # 1. pip install -r requirements.txt
# # 2. streamlit run app.py
# #--------------------------------------------------
# import streamlit as st
# from pypdf import PdfReader
# from google import genai
# import os
# from dotenv import load_dotenv
# from langchain_community.vectorstores import Chroma
# from langchain_community.embeddings import HuggingFaceEmbeddings
# from langchain_huggingface import HuggingFaceEmbeddings
# from sql_tool import run_sql_query
# # Configure Gemini API
# load_dotenv()

# def run_contract_agent(question, contract_text):

#     docs = db.similarity_search(question, k=3)

#     if not docs:
#         policy_context = "No company policies found."
#     else:
#         policy_context = "\n\n".join([doc.page_content for doc in docs])

#     prompt = f"""
#     You are an enterprise contract compliance auditor.

#     User Question:
#     {question}

#     Company Policies:
#     {policy_context}

#     Supplier Contract:
#     {contract_text[:4000]}

#     Answer clearly and explain reasoning.
#     """

#     response = client.models.generate_content(
#         model="gemini-3-flash-preview",
#         contents=prompt
#     )

#     return response.text

# def run_sql_agent(question):

#     sql_prompt = f"""
#     You are an expert PostgreSQL analyst.

#     Using the schema below write SQL to answer the question.

#     Return ONLY SQL.

#     Schema:
#     {schema}

#     Question:
#     {question}
#     """

#     sql_response = client.models.generate_content(
#         model="gemini-3-flash-preview",
#         contents=sql_prompt
#     )

#     sql_query = sql_response.text.strip()
#     sql_query = sql_query.replace("```sql", "").replace("```", "").strip()
#     st.write("Generated SQL:")
#     st.code(sql_query)
#     db_result = run_sql_query(sql_query)
#     formatted_result = format_sql_result(db_result)
#     st.write("Database Result:")
#     st.code(formatted_result)
#     analysis_prompt = f"""
#     User Question:
#     {question}

#     SQL Query:
#     {sql_query}

#     Result table:
#     {formatted_result}

#     Explain the result clearly.
#     """

#     analysis_response = client.models.generate_content(
#         model="gemini-3-flash-preview",
#         contents=analysis_prompt
#     )

#     return analysis_response.text

# def format_sql_result(result):

#     if "error" in result:
#         return f"SQL Error: {result['error']}"

#     columns = result["columns"]
#     rows = result["rows"]

#     table = " | ".join(columns) + "\n"
#     table += "-" * 50 + "\n"

#     for row in rows:
#         table += " | ".join(str(cell) for cell in row) + "\n"

#     return table

# schema = """
# Database Schema:

# Table: orders
# - order_id
# - product_name
# - quantity
# - status
# - supplier_id

# Table: inventory
# - product_name
# - stock

# Table: suppliers
# - supplier_id
# - supplier_name
# - email
# """
# api_key = os.getenv("GEMINI_API_KEY")
# if not api_key:
#     st.error("API key not found. Check your .env file.")
#     st.stop()

# client = genai.Client(api_key=api_key)


# embedding = HuggingFaceEmbeddings(
#     model_name="all-MiniLM-L6-v2"
# )

# db = Chroma(
#     persist_directory="vector_db",
#     embedding_function=embedding
# )

# st.title("AI Agent")

# user_question = st.text_input(
#     "How may I help you"
# )
# uploaded_file = st.file_uploader("Upload PDF", type="pdf")

# if user_question and st.button("Ask"):
#         with st.spinner("Thinking..."):

#             if uploaded_file is not None:
#                 reader = PdfReader(uploaded_file)
#                 text = ""

#                 for page in reader.pages:
#                     text += page.extract_text()
#                 result = run_contract_agent(user_question, text)
#                 st.subheader("Agent Response")
#                 st.write(result)
#             else:
#                 result = run_sql_agent(user_question)  

            
#                 st.subheader("Agent Response")
#                 st.write(result)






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
        "schema": schema
        })

        st.subheader("Agent Response")
        st.write(result["answer"])