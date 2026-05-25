import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.models import ChatRequest, ChatResponse
from app.chatbot import chat
from app.conversation import memory
from app.product_store import product_store

app = FastAPI(
    title="Gluzo Beauty Chatbot",
    description="AI-powered beauty shopping assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())
    result = chat(session_id, request.message)
    return ChatResponse(**result)


@app.get("/api/products")
async def list_products():
    """List all products in the dataset."""
    return {"products": product_store.get_all_products()}


@app.get("/api/products/search")
async def search_products(q: str, top_k: int = 5):
    """Semantic search over products."""
    results = product_store.search(q, top_k=top_k)
    return {"query": q, "results": results}


@app.delete("/api/session/{session_id}")
async def clear_session(session_id: str):
    """Clear conversation history for a session."""
    memory.clear_session(session_id)
    return {"message": "Session cleared", "session_id": session_id}


@app.get("/api/health")
async def health():
    return {"status": "healthy", "products_loaded": len(product_store.df)}
