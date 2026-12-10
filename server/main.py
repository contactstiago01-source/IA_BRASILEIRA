import os
from typing import Literal
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="IA Brasileira API", version="0.2.0")
allowed_origins = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "https://contactstiago01-source.github.io,http://localhost:5500,http://127.0.0.1:5500").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
EXA_SEARCH_URL = "https://api.exa.ai/search"
MODEL = "openrouter/free"

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[Message] = Field(default_factory=list, max_length=20)
    mode: Literal["auto", "fast", "reasoning", "coding"] = "reasoning"

@app.get("/")
async def root():
    return {"name": "IA Brasileira API", "status": "online", "provider": "OpenRouter + Exa"}

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "provider_configured": bool(os.getenv("OPENROUTER_API_KEY")),
        "research_configured": bool(os.getenv("EXA_API_KEY") and os.getenv("OPENROUTER_API_KEY"))
    }

@app.get("/api/models")
async def models():
    return {"provider": "OpenRouter", "selected": MODEL, "models": [{"id": MODEL, "name": "OpenRouter Free Router", "description": "Seleciona automaticamente um modelo gratuito disponível."}]}

def openrouter_headers(api_key: str):
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://contactstiago01-source.github.io/IA_BRASILEIRA/",
        "X-Title": "IA Brasileira"
    }

async def generate_answer(client: httpx.AsyncClient, api_key: str, messages: list[dict]):
    response = await client.post(
        OPENROUTER_URL,
        headers=openrouter_headers(api_key),
        json={"model": MODEL, "messages": messages, "temperature": 0.3, "max_tokens": 1600}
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
        answer = "\\n".join(p.get("text", "") for p in answer if isinstance(p, dict))
    return answer or "O modelo não retornou texto. Tente novamente.", data

@app.post("/api/chat")
async def chat(payload: ChatRequest):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="OpenRouter não configurado. Adicione OPENROUTER_API_KEY nas variáveis secretas do servidor.")
    prompts = {
        "auto": "Responda em português brasileiro, com clareza e precisão.",
        "fast": "Responda em português brasileiro, de forma direta e concisa.",
        "reasoning": "Analise cuidadosamente a solicitação antes de responder. Apresente conclusões, justificativas resumidas e etapas úteis, sem revelar raciocínio interno privado. Responda em português brasileiro.",
        "coding": "Atue como assistente de programação. Forneça soluções corretas, explique decisões importantes e inclua código executável quando apropriado. Responda em português brasileiro."
    }
    messages = [{"role": "system", "content": prompts[payload.mode]}]
    messages.extend([m.model_dump() for m in payload.history])
    messages.append({"role": "user", "content": payload.message})
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=15.0)) as client:
            answer, data = await generate_answer(client, api_key, messages)
        return {"reply": answer, "provider": "OpenRouter", "model": data.get("model", MODEL), "usage": data.get("usage")}
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Tempo limite excedido pelo provedor. Tente novamente.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Não foi possível conectar ao OpenRouter.")

@app.post("/api/research")
async def research(payload: ChatRequest):
    exa_key = os.getenv("EXA_API_KEY")
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    if not exa_key:
        raise HTTPException(status_code=503, detail="Pesquisa web não configurada. Adicione EXA_API_KEY nas variáveis secretas do servidor.")
    if not openrouter_key:
        raise HTTPException(status_code=503, detail="Modelo de IA não configurado. Adicione OPENROUTER_API_KEY nas variáveis secretas do servidor.")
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
                excerpt = "\\n".join(highlights) if isinstance(highlights, list) else str(highlights)
                sources.append(f"[{index}] {title}\\nURL: {url}\\nTrechos: {excerpt[:2200]}")
            system = (
                "Você é o assistente de pesquisa da IA Brasileira. Responda em português brasileiro, "
                "usando as fontes fornecidas. Separe fatos de inferências, indique incertezas e não invente dados. "
                "Inclua citações numeradas [1], [2] no texto e, ao final, uma seção Fontes com título e URL de cada fonte usada. "
                "Se as fontes forem insuficientes ou divergentes, diga isso claramente."
            )
            messages = [{"role": "system", "content": system + "\\n\\nFONTES RECUPERADAS:\\n" + "\\n\\n".join(sources)}]
            messages.extend([m.model_dump() for m in payload.history[-8:]])
            messages.append({"role": "user", "content": payload.message})
            answer, data = await generate_answer(client, openrouter_key, messages)
            return {
                "reply": answer,
                "provider": "Exa + OpenRouter",
                "model": data.get("model", MODEL),
                "sources": [{"title": item.get("title"), "url": item.get("url"), "publishedDate": item.get("publishedDate")} for item in results]
            }
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="A pesquisa ou a geração da resposta excedeu o tempo limite.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Não foi possível conectar ao serviço de pesquisa ou ao modelo.")
