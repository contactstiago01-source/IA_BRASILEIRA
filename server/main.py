import os
from typing import Literal
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="IA Brasileira API", version="0.3.0")
allowed_origins = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "https://contactstiago01-source.github.io,http://localhost:5500,http://127.0.0.1:5500").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models"
EXA_SEARCH_URL = "https://api.exa.ai/search"
OPENROUTER_MODEL = "openrouter/free"
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[Message] = Field(default_factory=list, max_length=20)
    mode: Literal["auto", "fast", "reasoning", "coding"] = "reasoning"
    provider: Literal["gemini", "openrouter"] = "gemini"

@app.get("/")
async def root():
    return {"name": "IA Brasileira API", "status": "online", "providers": ["Gemini", "OpenRouter", "Exa"]}

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "providers": {
            "gemini_configured": bool(os.getenv("GOOGLE_API_KEY")),
            "openrouter_configured": bool(os.getenv("OPENROUTER_API_KEY")),
            "research_configured": bool(os.getenv("EXA_API_KEY"))
        }
    }

@app.get("/api/models")
async def models():
    return {
        "providers": [
            {"id": "gemini", "name": "Google Gemini", "models": [{"id": GEMINI_MODEL, "name": "Gemini Flash"}]},
            {"id": "openrouter", "name": "OpenRouter", "models": [{"id": OPENROUTER_MODEL, "name": "OpenRouter Free Router"}]}
        ]
    }

def openrouter_headers(api_key: str):
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://contactstiago01-source.github.io/IA_BRASILEIRA/",
        "X-Title": "IA Brasileira"
    }

MODE_PROMPTS = {
    "auto": "Responda em português brasileiro, com clareza e precisão.",
    "fast": "Responda em português brasileiro, de forma direta e concisa.",
    "reasoning": "Analise cuidadosamente a solicitação antes de responder. Apresente conclusões, justificativas resumidas e etapas úteis, sem revelar raciocínio interno privado. Responda em português brasileiro.",
    "coding": "Atue como assistente de programação. Forneça soluções corretas, explique decisões importantes e inclua código executável quando apropriado. Responda em português brasileiro."
}

async def generate_answer(client: httpx.AsyncClient, provider: str, messages: list[dict]):
    if provider == "gemini":
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise HTTPException(status_code=503, detail="Gemini não configurado. Adicione GOOGLE_API_KEY nas variáveis secretas do servidor.")
        system_instruction = messages[0]["content"] if messages and messages[0]["role"] == "system" else "Responda em português brasileiro."
        conversation = messages[1:] if messages and messages[0]["role"] == "system" else messages
        contents = []
        for item in conversation:
            role = "model" if item["role"] == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": item["content"]}]})
        response = await client.post(
            f"{GEMINI_URL}/{GEMINI_MODEL}:generateContent",
            headers={"x-goog-api-key": api_key},
            json={
                "systemInstruction": {"parts": [{"text": system_instruction}]},
                "contents": contents,
                "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1800}
            }
        )
        if response.status_code >= 400:
            detail = "O Gemini recusou a solicitação. Verifique a chave, os limites e a disponibilidade do modelo."
            try:
                detail = response.json().get("error", {}).get("message", detail)[:400]
            except Exception:
                pass
            raise HTTPException(status_code=response.status_code, detail=detail)
        data = response.json()
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        answer = "\n".join(part.get("text", "") for part in parts if part.get("text"))
        return answer or "O Gemini não retornou texto. Tente novamente.", {"model": GEMINI_MODEL}

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="OpenRouter não configurado. Adicione OPENROUTER_API_KEY nas variáveis secretas do servidor.")
    response = await client.post(
        OPENROUTER_URL,
        headers=openrouter_headers(api_key),
        json={"model": OPENROUTER_MODEL, "messages": messages, "temperature": 0.3, "max_tokens": 1600}
    )
    if response.status_code >= 400:
        detail = "O OpenRouter recusou a solicitação. Verifique a chave, os limites e a disponibilidade do modelo."
        try:
            detail = response.json().get("error", {}).get("message", detail)[:400]
        except Exception:
            pass
        raise HTTPException(status_code=response.status_code, detail=detail)
    data = response.json()
    answer = data["choices"][0]["message"]["content"]
    if isinstance(answer, list):
        answer = "\n".join(part.get("text", "") for part in answer if isinstance(part, dict))
    return answer or "O modelo não retornou texto. Tente novamente.", data

@app.post("/api/chat")
async def chat(payload: ChatRequest):
    messages = [{"role": "system", "content": MODE_PROMPTS[payload.mode]}]
    messages.extend([item.model_dump() for item in payload.history])
    messages.append({"role": "user", "content": payload.message})
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=15.0)) as client:
            answer, data = await generate_answer(client, payload.provider, messages)
        return {"reply": answer, "provider": payload.provider, "model": data.get("model", GEMINI_MODEL if payload.provider == "gemini" else OPENROUTER_MODEL)}
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Tempo limite excedido pelo provedor. Tente novamente.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Não foi possível conectar ao provedor selecionado.")

@app.post("/api/research")
async def research(payload: ChatRequest):
    exa_key = os.getenv("EXA_API_KEY")
    if not exa_key:
        raise HTTPException(status_code=503, detail="Pesquisa web não configurada. Adicione EXA_API_KEY nas variáveis secretas do servidor.")
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=15.0)) as client:
            search_response = await client.post(
                EXA_SEARCH_URL,
                headers={"x-api-key": exa_key, "Content-Type": "application/json"},
                json={"query": payload.message, "type": "auto", "numResults": 6, "contents": {"highlights": {"maxCharacters": 1800}}}
            )
            if search_response.status_code >= 400:
                raise HTTPException(status_code=search_response.status_code, detail="A pesquisa Exa falhou. Verifique a chave e os limites da conta.")
            results = search_response.json().get("results", [])
            if not results:
                raise HTTPException(status_code=404, detail="A pesquisa não encontrou fontes. Reformule a pergunta.")
            sources = []
            for index, item in enumerate(results, start=1):
                title = item.get("title") or "Fonte sem título"
                url = item.get("url") or ""
                highlights = item.get("highlights") or []
                excerpt = "\n".join(highlights) if isinstance(highlights, list) else str(highlights)
                sources.append(f"[{index}] {title}\nURL: {url}\nTrechos: {excerpt[:2200]}")
            system = (
                "Você é o assistente de pesquisa da IA Brasileira. Responda em português brasileiro, "
                "usando as fontes fornecidas. Separe fatos de inferências, indique incertezas e não invente dados. "
                "Inclua citações numeradas [1], [2] no texto e, ao final, uma seção Fontes com título e URL de cada fonte usada. "
                "Se as fontes forem insuficientes ou divergentes, diga isso claramente."
            )
            messages = [{"role": "system", "content": system + "\n\nFONTES RECUPERADAS:\n" + "\n\n".join(sources)}]
            messages.extend([item.model_dump() for item in payload.history[-8:]])
            messages.append({"role": "user", "content": payload.message})
            answer, data = await generate_answer(client, payload.provider, messages)
            return {
                "reply": answer,
                "provider": "Exa + " + payload.provider,
                "model": data.get("model", GEMINI_MODEL if payload.provider == "gemini" else OPENROUTER_MODEL),
                "sources": [{"title": item.get("title"), "url": item.get("url"), "publishedDate": item.get("publishedDate")} for item in results]
            }
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="A pesquisa ou a geração da resposta excedeu o tempo limite.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Não foi possível conectar ao serviço de pesquisa ou ao modelo.")
