from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import JSONResponse
from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings
from dotenv import load_dotenv
import google.generativeai as genai
import os
import json

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found in environment variables.")

# Configure Gemini API with Gemini 2.0 Flash
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

# Initialize FastAPI app
app = FastAPI()

# Enable CORS (allow frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request body schema
class ChatRequest(BaseModel):
    message: str

# Load embeddings and vectorstore
try:
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectorstore = FAISS.load_local("ingest/faiss_index", embeddings, allow_dangerous_deserialization=True)
    retriever = vectorstore.as_retriever()
except Exception as e:
    raise RuntimeError(f"Failed to initialize vectorstore: {e}")

# POST endpoint
@app.post("/chat")
async def chat(chat_request: ChatRequest):
    try:
        user_question = chat_request.message.strip()
        if not user_question:
            raise HTTPException(status_code=400, detail="Question cannot be empty.")

        # RAG: retrieve relevant context
        relevant_docs = retriever.get_relevant_documents(user_question)
        context = "\n".join([doc.page_content for doc in relevant_docs])

        # --- BEGIN IMPROVED PROMPT ENGINEERING ---

        # Use a system message (pre-prompt) to set chatbot persona and guidelines.
        system_instruction = (
            "You are DocuBot, a helpful, accurate, and concise documentation assistant. "
            "Always answer as conversationally and naturally as possible, using friendly, "
            "clear explanations that reference only the provided documentation context.\n"
            "If you do not know the answer based on the documentation, state this politely "
            "and do not fabricate information. "
            "If relevant, suggest where the user might look or how they can clarify their question."
        )

        # The main prompt for Gemini, designed for better chatbot behavior
        prompt = (
            f"{system_instruction}\n\n"
            f"Context from documentation:\n"
            f"{context if context.strip() else '[No relevant documentation found]'}\n\n"
            f"User question:\n{user_question}\n\n"
            "Instructions:\n"
            "- Give clear, step-by-step answers if the question has multiple parts.\n"
            "- When relevant, provide summaries, quick tips, or reference section names from the docs.\n"
            "- If the question is vague or unanswerable, politely ask for more details.\n"
            "- If there is insufficient context, say so.\n"
            "- Avoid speculation or hallucination. Only answer based on the provided context.\n"
        )

        # --- END PROMPT ENGINEERING ---

        # Generate response
        response = model.generate_content(prompt)

        # Handle different formats of Gemini output
        if hasattr(response, "text"):
            result_text = response.text
        elif hasattr(response, "candidates") and response.candidates:
            result_text = response.candidates[0].text
        else:
            result_text = "No response generated."

        return JSONResponse(content={"response": result_text})

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {e}")
