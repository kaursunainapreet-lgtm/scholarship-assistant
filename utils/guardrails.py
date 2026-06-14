from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY")
)

def check_input_safety(question: str) -> dict:
    response = llm.invoke(f"""
    You are a safety checker for an Indian Education and Scholarship assistant.
    
    Is this question related to Indian education, scholarships, college admissions, 
    courses, fees, or government education schemes?
    
    Question: {question}
    
    Answer with only one word: RELEVANT or IRRELEVANT
    """)
    
    result = response.content.strip().upper()
    
    if "IRRELEVANT" in result:
        return {
            "safe": False,
            "message": "I can only help with Indian education and scholarship related questions. Please ask something related to scholarships, colleges, or education schemes."
        }
    
    return {"safe": True, "message": ""}


def check_output_safety(question: str, answer: str, documents: list) -> dict:
    docs_text = "\n".join(documents) if documents else "No documents retrieved"
    
    response = llm.invoke(f"""
    You are a hallucination checker.
    
    Question: {question}
    Answer given: {answer}
    Source documents: {docs_text}
    
    Is the answer fully supported by the source documents?
    Reply with only: GROUNDED or HALLUCINATED
    """)
    
    result = response.content.strip().upper()
    
    if "HALLUCINATED" in result:
        return {
            "hallucinated": True,
            "message": "\n\n⚠️ Warning: Some information could not be verified from the uploaded documents. Please cross-check with official sources."
        }
    
    return {"hallucinated": False, "message": ""}