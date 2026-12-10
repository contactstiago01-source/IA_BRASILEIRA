import re
import httpx
from fastapi import HTTPException
from server.core import config

async def generate(client: httpx.AsyncClient, messages: list[dict], model: str | None = None) -> tuple[str, str]:
    if not config.GEMINI_API_KEY:
        raise HTTPException(status_code=503, detail="Gemini não configurado: cadastre GOOGLE_API_KEY no ambiente do backend.")
    selected_model = model or config.DEFAULT_GEMINI_MODEL
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,120}", selected_model):
        raise HTTPException(status_code=422, detail="Identificador de modelo Gemini inválido.")
    system_text = messages[0]["content"] if messages and messages[0]["role"] == "system" else "Responda em português brasileiro."
    history = messages[1:] if messages and messages[0]["role"] == "system" else messages
    contents = [{"role": "model" if item["role"] == "assistant" else "user", "parts": [{"text": item["content"]}]} for item in history]
    response = await client.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{selected_model}:generateContent",
        headers={"x-goog-api-key": config.GEMINI_API_KEY},
        json={"systemInstruction": {"parts": [{"text": system_text}]}, "contents": contents, "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1800}},
    )
    if response.status_code >= 400:
        detail = "O Gemini recusou a solicitação. Confira a chave, o modelo e os limites da conta."
        try: detail = response.json().get("error", {}).get("message", detail)[:400]
        except (ValueError, AttributeError): pass
        raise HTTPException(status_code=502, detail=detail)
    data = response.json()
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    answer = "\n".join(part.get("text", "") for part in parts if part.get("text"))
    if not answer: raise HTTPException(status_code=502, detail="O Gemini não retornou conteúdo textual.")
    return answer, selected_model
