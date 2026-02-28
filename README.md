 Enterprise AI Contract Compliance Agent (RAG)

An enterprise-style **Retrieval-Augmented Generation (RAG)** system where:

- A supplier uploads a contract (PDF)
- The AI agent understands the supplier's question
- Retrieves relevant company policies from a vector database
- Generates compliance-aware answers using contextual reasoning

This project simulates a real-world enterprise compliance assistant used for vendor and contract management.

---

## 🚀 Features

- 📄 PDF contract ingestion
- 🔎 Semantic search using embeddings
- 🧠 Context-aware policy retrieval
- 🤖 AI-powered compliance question answering
- 📚 Multi-document reasoning
- 🌐 Streamlit-based interactive UI

---
## 🛠 Tech Stack

- Python
- Streamlit
- LangChain
- ChromaDB (Vector Database)
- Sentence Transformers (Embeddings)
- OpenAI API

---

## ⚙️ How to Run the Project

Follow these steps to run the application locally.

---

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/deepak230902/Enteprise_AI_Agent.git
cd Enteprise_AI_Agent
```


### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 3️⃣ Setup Environment Variables
Create a `.env` file in the project root directory and add:
```env
OPENAI_API_KEY=your_api_key_here
```

### 4️⃣ Ingest Company Documents: Run the ingestion script to create embeddings and build the vector database
```bash
python ingest.py
```
You only need to run this once unless documents are modified.

### 5️⃣ Run the Application
```bash
streamlit run app.py
```
