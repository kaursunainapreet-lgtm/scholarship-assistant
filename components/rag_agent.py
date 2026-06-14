import os
from typing import TypedDict, List
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from utils.vectorstore import load_vectorstore
from utils.guardrails import check_input_safety, check_output_safety

load_dotenv()

# --- LLM setup ---
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY")
)

# --- Tavily web search ---
tavily = TavilySearchResults(
    max_results=3,
    tavily_api_key=os.getenv("TAVILY_API_KEY")
)

# --- State ---
class AgentState(TypedDict):
    question:           str
    documents:          List[str]
    answer:             str
    safe:               bool
    safety_message:     str
    needs_web:          bool
    hallucination_flag: bool

# --- Node 1: Input Guardrail ---
def input_guardrail(state: AgentState) -> AgentState:
    result = check_input_safety(state["question"])
    return {
        "safe": result["safe"],
        "safety_message": result["message"]
    }

# --- Node 2: Retrieve from vectorstore ---
def retrieve_docs(state: AgentState) -> AgentState:
    vectorstore = load_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    docs = retriever.invoke(state["question"])
    doc_texts = [doc.page_content for doc in docs]
    
    # Check if docs are sufficient
    needs_web = len(doc_texts) == 0 or all(
        len(d) < 100 for d in doc_texts
    )
    
    return {
        "documents": doc_texts,
        "needs_web": needs_web
    }

# --- Node 3: Web search ---
def web_search(state: AgentState) -> AgentState:
    results = tavily.invoke(state["question"])
    web_texts = [r["content"] for r in results]
    existing = state.get("documents", [])
    return {"documents": existing + web_texts}

# --- Node 4: Generate answer ---
def generate_answer(state: AgentState) -> AgentState:
    context = "\n\n".join(state["documents"])
    
    response = llm.invoke(f"""
    You are a helpful Indian Education and Scholarship assistant.
    Answer the question using ONLY the context below.
    If the answer is not in the context, say "I don't have enough information about this. Please check official sources like scholarships.gov.in"
    
    Context:
    {context}
    
    Question: {state["question"]}
    
    Give a clear, helpful answer:
    """)
    
    return {"answer": response.content}

# --- Node 5: Output Guardrail ---
def output_guardrail(state: AgentState) -> AgentState:
    result = check_output_safety(
        state["question"],
        state["answer"],
        state["documents"]
    )
    
    if result["hallucinated"]:
        return {
            "answer": state["answer"] + result["message"],
            "hallucination_flag": True
        }
    
    return {"hallucination_flag": False}

# --- Routing functions ---
def route_safety(state: AgentState):
    if not state["safe"]:
        return "blocked"
    return "retrieve"

def route_retrieval(state: AgentState):
    if state["needs_web"]:
        return "web"
    return "generate"

# --- Blocked node ---
def blocked_response(state: AgentState) -> AgentState:
    return {"answer": state["safety_message"]}

# --- Build the graph ---
def build_agent():
    graph = StateGraph(AgentState)

    graph.add_node("guardrail_in",  input_guardrail)
    graph.add_node("retrieve",      retrieve_docs)
    graph.add_node("web",           web_search)
    graph.add_node("generate",      generate_answer)
    graph.add_node("guardrail_out", output_guardrail)
    graph.add_node("blocked",       blocked_response)

    graph.set_entry_point("guardrail_in")

    graph.add_conditional_edges("guardrail_in", route_safety, {
        "blocked":  "blocked",
        "retrieve": "retrieve"
    })

    graph.add_conditional_edges("retrieve", route_retrieval, {
        "web":      "web",
        "generate": "generate"
    })

    graph.add_edge("web",           "generate")
    graph.add_edge("generate",      "guardrail_out")
    graph.add_edge("guardrail_out", END)
    graph.add_edge("blocked",       END)

    return graph.compile()