import os
from typing import Literal
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="IA Brasileira API", version="0.1.0")
allowed_origins = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "https://contactstiago01-source.github.io,http://localhost:5500,http://127.0.0.1:5500").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_credentials=False, allow_methods=["GET","POST"], allow_headers=["Content-Type"])
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openrouter/free"

class Message(BaseModel):
    role: Literal["user","assistant"]
    content: str = Field(min_length=1, max_length=8000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[Message] = Field(default_factory=list, max_length=20)
    mode: Literal["auto","fast","reasoning","coding"] = "reasoning"

@app.get("/")
async def root():
    return {"name":"IA Brasileira API","status":"online","provider":"OpenRouter"}

@app.get("/health")
async def health():
    return {"status":"ok","provider_configured":bool(os.getenv("OPENROUTER_API_KEY"))}

@app.get("/api/models")
async def models():
    return {"provider":"OpenRouter","selected":MODEL,"models":[{"id":MODEL,"name":"OpenRouter Free Router","description":"Seleciona automaticamente um modelo gratuito disponível."}]}

@app.post("/api/chat")
async def chat(payload: ChatRequest):
    api_key=os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="API não configurada. Adicione OPENROUTER_API_KEY nas variáveis secretas do servidor.")
    prompts={
      "auto":"Responda em português brasileiro, com clareza e precisão.",
      "fast":"Responda em português brasileiro, de forma direta e concisa.",
      "reasoning":"Analise cuidadosamente a solicitação antes de responder. Apresente conclusões, justificativas resumidas e etapas úteis, sem revelar raciocínio interno privado. Responda em português brasileiro.",
      "coding":"Atue como assistente de programação. Forneça soluções corretas, explique decisões importantes e inclua código executável quando apropriado. Responda em português brasileiro."
    }
    messages=[{"role":"system","content":prompts[payload.mode]}]
    messages.extend([m.model_dump() for m in payload.history])
    messages.append({"role":"user","content":payload.message})
    headers={"Authorization":f"Bearer {api_key}","Content-Type":"application/json","HTTP-Referer":"https://contactstiago01-source.github.io/IA_BRASILEIRA/","X-Title":"IA Brasileira"}
    body={"model":MODEL,"messages":messages,"temperature":0.4,"max_tokens":1200}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0,connect=15.0)) as client:
            response=await client.post(OPENROUTER_URL,headers=headers,json=body)
        if response.status_code>=400:
            detail="O provedor recusou a solicitação. Verifique os limites da conta ou tente novamente."
            try:
                detail=response.json().get("error",{}).get("message",detail)[:400]
            except Exception:
                pass
            raise HTTPException(status_code=response.status_code,detail=detail)
        data=response.json()
        answer=data["choices"][0]["message"]["content"]
        if isinstance(answer,list):
            answer="\n".join(p.get("text","") for p in answer if isinstance(p,dict))
        return {"reply":answer or "O modelo não retornou texto. Tente novamente.","provider":"OpenRouter","model":data.get("model",MODEL),"usage":data.get("usage")}
    except httpx.TimeoutException:
        raise HTTPException(status_code=504,detail="Tempo limite excedido pelo provedor. Tente novamente.")
    except httpx.RequestError:
        raise HTTPException(status_code=502,detail="Não foi possível conectar ao OpenRouter.")
