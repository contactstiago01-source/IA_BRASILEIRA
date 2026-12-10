import httpx
from fastapi import HTTPException
from server.core import config

async def generate(client: httpx.AsyncClient, messages: list[dict]) -> tuple[str, str]:
    if not config.OPENROUTER_API_KEY:
        raise HTTPException(status_code=503, detail="OpenRouter não configurado: cadastre OPENROUTER_API_KEY no ambiente do backend.")
    response = await client.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://contactstiago01-source.github.io/IA_BRASILEIRA/",
            "X-Title": "IA Brasileira",
        },
        json={
            "model": config.DEFAULT_OPENROUTER_MODEL,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 1600,
        },
    )
    if response.status_code >= 400:
        detail = "O OpenRouter recusou a solicitação. Confira a chave, o modelo e os limites da conta."
        try:
            detail = response.json().get("error", {}).get("message", detail)[:400]
        except (ValueError, AttributeError):
            pass
        raise HTTPException(status_code=502, detail=detail)
    data = response.json()
    answer = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    if isinstance(answer, list):
        answer = "\\n".join(part.get("text", "") for part in answer if isinstance(part, dict))
    if not answer:
        raise HTTPException(status_code=502, detail="O OpenRouter não retornou conteúdo textual.")
    return answer, data.get("model", config.DEFAULT_OPENROUTER_MODEL)
