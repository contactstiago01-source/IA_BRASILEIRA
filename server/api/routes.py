from fastapi import APIRouter
from server.core import config
from server.schemas.chat import ChatRequest
from server.services.chat import answer_chat
from server.services.research import answer_research

router = APIRouter()

@router.get("/")
async def root():
    return {
        "name": config.APP_NAME,
        "version": config.APP_VERSION,
        "status": "online",
        "message": "API experimental da IA Brasileira",
    }

@router.get("/health")
async def health():
    return {
        "status": "ok",
        "version": config.APP_VERSION,
        "providers": {
            "gemini_configured": bool(config.GEMINI_API_KEY),
            "openrouter_configured": bool(config.OPENROUTER_API_KEY),
            "research_configured": bool(config.EXA_API_KEY),
        },
    }

@router.get("/api/models")
async def models():
    return {
        "providers": [
            {
                "id": "gemini",
                "name": "Google Gemini",
                "configured": bool(config.GEMINI_API_KEY),
                "models": [{"id": config.DEFAULT_GEMINI_MODEL, "name": "Gemini Flash"}],
            },
            {
                "id": "openrouter",
                "name": "OpenRouter",
                "configured": bool(config.OPENROUTER_API_KEY),
                "models": [{"id": config.DEFAULT_OPENROUTER_MODEL, "name": "OpenRouter Free Router"}],
            },
        ]
    }

@router.post("/api/chat")
async def chat(payload: ChatRequest):
    return await answer_chat(payload)

@router.post("/api/research")
async def research(payload: ChatRequest):
    return await answer_research(payload)
