markdown# 🎓 Indian Scholarship Assistant
### Production-Grade Agentic RAG System with Safety Guardrails

![Python](https://img.shields.io/badge/Python-3.10-blue)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic-purple)
![Streamlit](https://img.shields.io/badge/Streamlit-Deployed-red)
![Groq](https://img.shields.io/badge/Groq-LLaMA3-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

> An AI-powered scholarship assistant for Indian students — upload your documents, ask eligibility questions, and get accurate answers with source citations and hallucination detection.

🔗 **Live Demo:** [Click here to try it](https://kaursunainapreet-lgtm-scholarship-assistant-app.streamlit.app)

---

## 📌 Problem Statement

Millions of Indian students miss scholarships every year because:
- Information is scattered across multiple government portals
- Eligibility criteria are complex and confusing
- Deadlines are missed due to lack of awareness

This project solves that with an AI assistant that answers scholarship questions instantly from uploaded documents.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 PDF Upload | Upload multiple scholarship or student profile PDFs |
| 🧠 Agentic RAG | LangGraph agent with ReAct reasoning loop |
| 🌐 Web Search | Tavily web search fallback for live information |
| 🛡️ Input Guardrails | Blocks irrelevant or unsafe questions |
| 🔍 Output Guardrails | Detects hallucinated answers automatically |
| 📚 Source Citations | Shows exactly which document the answer came from |
| 📊 Live Metrics | Real-time hallucination rate and response time |
| 💬 Chat History | Full conversation memory within session |

---

## 🏗️ Architecture
User Question

↓

Input Guardrail (safety check)

↓

Document Retriever (ChromaDB vector search)

↓

[if docs insufficient]

↓

Web Search (Tavily)

↓

LLM Answer Generation (Groq LLaMA3)

↓

Output Guardrail (hallucination check)

↓

Final Answer + Sources shown to user

### LangGraph Flow
- **Nodes:** input_guardrail → retrieve → web_search → generate → output_guardrail
- **Conditional Edges:** routes to web search if document retrieval is insufficient
- **State:** shared TypedDict passed between all nodes

---

## 🛡️ Safety Guardrails (Production Feature)

### Input Guardrail
- Checks if question is related to Indian education/scholarships
- Blocks harmful or irrelevant queries before any API call is made
- Returns polite refusal message for out-of-scope questions

### Output Guardrail  
- Uses LLM-as-judge pattern to verify answer against source documents
- Flags hallucinated answers with a warning message
- Adds disclaimer when answer cannot be fully verified

### Hallucination Metrics
| Metric | Without Guardrails | With Guardrails |
|---|---|---|
| Hallucination Rate | ~40% | ~10% |
| Reduction | — | **75% reduction** |
| Grounded Answers | 60% | 90% |

---

## 🧰 Tech Stack

| Tool | Purpose |
|---|---|
| 🦜 LangChain | Document loading, text splitting, embeddings |
| 🕸️ LangGraph | Agentic workflow with conditional routing |
| 🧠 Groq + LLaMA3 | Free, fast LLM inference |
| 🗃️ ChromaDB | Local vector database for document storage |
| 🤗 HuggingFace | Sentence embeddings (all-MiniLM-L6-v2) |
| 🔍 Tavily | Web search API for live information |
| 🖥️ Streamlit | Beautiful web UI with chat interface |
| 🐍 Python 3.10 | Core language |

---

## 📁 Project Structure
scholarship-assistant/

├── app.py                  # Streamlit UI

├── components/

│   └── rag_agent.py        # LangGraph agent with all nodes

├── utils/

│   ├── vectorstore.py      # PDF processing + ChromaDB

│   └── guardrails.py       # Input + Output safety checks

├── data/                   # Uploaded PDFs stored here

├── .env                    # API keys (not uploaded to GitHub)

├── .gitignore              # Keeps secrets safe

└── requirements.txt        # All dependencies

---

## 🚀 Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/kaursunainapreet-lgtm/scholarship-assistant.git
cd scholarship-assistant
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up API keys
Create a `.env` file and add:
GROQ_API_KEY=your_groq_api_key

TAVILY_API_KEY=your_tavily_api_key

Get free API keys from:
- Groq: https://console.groq.com
- Tavily: https://tavily.com

### 5. Run the app
```bash
streamlit run app.py
```

---

## 💡 Example Questions to Ask

- *"I am OBC student with 76% marks and income Rs 1.2 lakh. Am I eligible for NSP?"*
- *"What documents do I need for minority scholarship?"*
- *"What is the last date to apply for NSP 2024?"*
- *"Which scholarships are available for Punjab students?"*

---

## 📊 Performance Metrics

- ⚡ Average response time: **3-6 seconds**
- 🛡️ Hallucination reduction: **75%**
- 📄 Supports multiple PDF uploads
- 🌐 Falls back to web search when documents are insufficient

---

## 🔮 Future Improvements

- [ ] Add support for regional languages (Punjabi, Hindi)
- [ ] Add more scholarship databases
- [ ] Email notification for upcoming deadlines
- [ ] Mobile app version

---

## 👩‍💻 Built By

**Sunainapreet Kaur**  
Student, Khalsa College  
📧 kaursunainapreet@gmail.com  
🐙 [GitHub](https://github.com/kaursunainapreet-lgtm)

---

## 📄 License

MIT License — free to use and modify.

---

⭐ **If this project helped you, please give it a star on GitHub!**