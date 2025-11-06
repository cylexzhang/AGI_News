from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from app.news_graph import get_ai_news

load_dotenv()

app = FastAPI(title="AI News API", description="LangGraph-powered AI News Application")

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/api/news")
async def get_news():
    """
    Fetch and process AI news using LangGraph
    This endpoint will be traced in LangSmith
    """
    result = await get_ai_news()
    return result

@app.get("/api/config")
async def get_config():
    """Get configuration status"""
    return {
        "langsmith_enabled": os.getenv("LANGSMITH_TRACING", "false") == "true",
        "langsmith_project": os.getenv("LANGSMITH_PROJECT", ""),
        "deepseek_configured": bool(os.getenv("DEEPSEEK_API_KEY")),
    }
