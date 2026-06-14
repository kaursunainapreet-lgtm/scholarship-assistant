import streamlit as st
import os
import time
from dotenv import load_dotenv
from utils.vectorstore import create_vectorstore
from components.rag_agent import build_agent

load_dotenv()

# --- Page config ---
st.set_page_config(
    page_title="Indian Scholarship Assistant",
    page_icon="🎓",
    layout="wide"
)

# --- Custom CSS ---
st.markdown("""
<style>
    .main { background-color: #f8faff; }
    .stChatMessage { border-radius: 12px; margin-bottom: 10px; }
    .source-box {
        background: #eef2ff;
        border-left: 4px solid #4f46e5;
        border-radius: 0 8px 8px 0;
        padding: 10px 14px;
        margin-top: 8px;
        font-size: 13px;
        color: #3730a3;
    }
    .metric-box {
        background: white;
        border-radius: 10px;
        padding: 12px;
        text-align: center;
        border: 1px solid #e0e7ff;
        margin-bottom: 8px;
    }
    .metric-number { font-size: 24px; font-weight: bold; color: #4f46e5; }
    .metric-label { font-size: 12px; color: #6b7280; margin-top: 2px; }
    .header-box {
        background: linear-gradient(135deg, #1a3a6e 0%, #4f46e5 100%);
        padding: 24px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        color: white;
    }
    .badge {
        display: inline-block;
        background: rgba(255,255,255,0.2);
        border-radius: 20px;
        padding: 3px 12px;
        font-size: 12px;
        margin-right: 6px;
        margin-top: 8px;
    }
    .warning-box {
        background: #fff7ed;
        border-left: 4px solid #f97316;
        border-radius: 0 8px 8px 0;
        padding: 10px 14px;
        margin-top: 8px;
        font-size: 13px;
        color: #9a3412;
    }
</style>
""", unsafe_allow_html=True)

# --- Session state ---
if "agent" not in st.session_state:
    st.session_state.agent = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "vectorstore_ready" not in st.session_state:
    st.session_state.vectorstore_ready = False
if "total_questions" not in st.session_state:
    st.session_state.total_questions = 0
if "hallucination_count" not in st.session_state:
    st.session_state.hallucination_count = 0
if "total_time" not in st.session_state:
    st.session_state.total_time = 0
if "sources_used" not in st.session_state:
    st.session_state.sources_used = []

# --- Sidebar ---
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/Flag_of_India.svg/320px-Flag_of_India.svg.png", width=80)
    st.markdown("## 🎓 Scholarship Assistant")
    st.markdown("*AI-powered guide for Indian students*")
    st.divider()

    st.markdown("### 📄 Upload Documents")
    uploaded_files = st.file_uploader(
        "Upload scholarship or student PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:
        for uploaded_file in uploaded_files:
            save_path = os.path.join("data", uploaded_file.name)
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

        with st.spinner("⏳ Processing PDFs..."):
            for uploaded_file in uploaded_files:
                save_path = os.path.join("data", uploaded_file.name)
                create_vectorstore(save_path)
            st.session_state.agent = build_agent()
            st.session_state.vectorstore_ready = True

        st.success(f"✅ {len(uploaded_files)} PDF(s) ready!")

    st.divider()

    # --- Live Metrics ---
    st.markdown("### 📊 Live Metrics")

    total_q = st.session_state.total_questions
    hall_count = st.session_state.hallucination_count
    avg_time = round(st.session_state.total_time / total_q, 2) if total_q > 0 else 0
    hall_rate = round((hall_count / total_q) * 100) if total_q > 0 else 0
    safe_rate = 100 - hall_rate

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-number">{total_q}</div>
            <div class="metric-label">Questions Asked</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-number">{avg_time}s</div>
            <div class="metric-label">Avg Response Time</div>
        </div>""", unsafe_allow_html=True)
    col3, col4 = st.columns(2)
    with col3:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-number" style="color:#16a34a">{safe_rate}%</div>
            <div class="metric-label">Grounded Answers</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-number" style="color:#dc2626">{hall_rate}%</div>
            <div class="metric-label">Hallucination Rate</div>
        </div>""", unsafe_allow_html=True)

    st.divider()

    # --- Tech Stack ---
    st.markdown("### ⚙️ Powered By")
    st.markdown("""
    <span class="badge">🧠 Groq LLaMA3</span>
    <span class="badge">🔍 Tavily</span>
    <span class="badge">🗃️ ChromaDB</span>
    <span class="badge">🦜 LangChain</span>
    <span class="badge">🕸️ LangGraph</span>
    <span class="badge">🤗 HuggingFace</span>
    """, unsafe_allow_html=True)

    st.divider()

    # --- Clear chat ---
    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.session_state.total_questions = 0
        st.session_state.hallucination_count = 0
        st.session_state.total_time = 0
        st.rerun()

# --- Main Area ---
st.markdown("""
<div class="header-box">
    <h1 style="margin:0;font-size:28px">🎓 Indian Scholarship Assistant</h1>
    <p style="margin:6px 0 0;opacity:0.85">Upload your documents and ask anything about Indian scholarships, eligibility, deadlines, and schemes</p>
    <span class="badge">🛡️ Safety Guardrails</span>
    <span class="badge">🌐 Web Search</span>
    <span class="badge">📄 Document Search</span>
    <span class="badge">⚡ Hallucination Detection</span>
</div>
""", unsafe_allow_html=True)

if st.session_state.vectorstore_ready:

    # --- Chat history display ---
    for chat in st.session_state.chat_history:
        with st.chat_message(chat["role"]):
            st.markdown(chat["content"])
            if chat["role"] == "assistant" and chat.get("sources"):
                with st.expander("📚 View Sources"):
                    for i, src in enumerate(chat["sources"], 1):
                        st.markdown(f"""<div class="source-box">
                            <strong>Source {i}:</strong> {src[:300]}...
                        </div>""", unsafe_allow_html=True)
            if chat["role"] == "assistant" and chat.get("response_time"):
                st.caption(f"⏱️ {chat['response_time']}s  |  {'⚠️ Verify with official sources' if chat.get('hallucinated') else '✅ Grounded in documents'}")

    # --- Chat input ---
    question = st.chat_input("Ask about scholarships, eligibility, deadlines, required documents...")

    if question:
        with st.chat_message("user"):
            st.markdown(question)
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("assistant"):
            with st.spinner("🤔 Thinking..."):
                start_time = time.time()
                result = st.session_state.agent.invoke({
                    "question": question,
                    "documents": [],
                    "answer": "",
                    "safe": True,
                    "safety_message": "",
                    "needs_web": False,
                    "hallucination_flag": False
                })
                end_time = time.time()
                response_time = round(end_time - start_time, 2)

            answer = result["answer"]
            hallucinated = result.get("hallucination_flag", False)
            sources = result.get("documents", [])

            st.markdown(answer)

            if sources:
                with st.expander("📚 View Sources"):
                    for i, src in enumerate(sources[:3], 1):
                        st.markdown(f"""<div class="source-box">
                            <strong>Source {i}:</strong> {src[:300]}...
                        </div>""", unsafe_allow_html=True)

            if hallucinated:
                st.markdown("""<div class="warning-box">
                    ⚠️ Some details may need verification from official sources like scholarships.gov.in
                </div>""", unsafe_allow_html=True)

            st.caption(f"⏱️ {response_time}s  |  {'⚠️ Needs verification' if hallucinated else '✅ Grounded in documents'}")

        # Update metrics
        st.session_state.total_questions += 1
        st.session_state.total_time += response_time
        if hallucinated:
            st.session_state.hallucination_count += 1

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer,
            "sources": sources[:3],
            "response_time": response_time,
            "hallucinated": hallucinated
        })

else:
    st.markdown("""
    <div style="text-align:center;padding:60px 20px">
        <div style="font-size:64px">📄</div>
        <h2 style="color:#1a3a6e">Upload your PDFs to get started</h2>
        <p style="color:#6b7280;font-size:16px">Use the sidebar on the left to upload scholarship documents or your student profile</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 💡 Example questions you can ask:")
    col1, col2 = st.columns(2)
    with col1:
        st.info("Am I eligible for NSP scholarship with 76% marks as OBC student?")
        st.info("What documents do I need for minority scholarship?")
    with col2:
        st.info("What is the income limit for OBC scholarship?")
        st.info("What is the last date to apply for NSP 2024?")