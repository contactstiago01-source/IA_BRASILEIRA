import httpx
from fastapi import HTTPException
from server.core import config
from server.providers import generate
from server.schemas.chat import ChatRequest

async def answer_research(payload: ChatRequest) -> dict:
    if not config.EXA_API_KEY: raise HTTPException(status_code=503, detail="Pesquisa web não configurada: cadastre EXA_API_KEY no ambiente do backend.")
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(config.REQUEST_TIMEOUT_SECONDS, connect=15.0)) as client:
            response = await client.post("https://api.exa.ai/search",
                headers={"x-api-key": config.EXA_API_KEY, "Content-Type": "application/json"},
                json={"query": payload.message, "type": "auto", "numResults": 6, "contents": {"highlights": {"maxCharacters": 1800}}})
            if response.status_code >= 400: raise HTTPException(status_code=502, detail="O serviço de pesquisa não concluiu a consulta.")
            results = response.json().get("results", [])
    except httpx.TimeoutException: raise HTTPException(status_code=504, detail="A pesquisa excedeu o tempo limite.")
    except httpx.RequestError: raise HTTPException(status_code=502, detail="Não foi possível conectar ao serviço de pesquisa.")
    if not results: raise HTTPException(status_code=404, detail="Nenhuma fonte encontrada. Reformule a pesquisa.")
    blocks, sources = [], []
    for n, item in enumerate(results, 1):
        title, url = item.get("title") or "Fonte sem título", item.get("url") or ""
        highlights = item.get("highlights") or []
        excerpt = "\n".join(highlights) if isinstance(highlights, list) else str(highlights)
        blocks.append(f"[{n}] {title}\nURL: {url}\nTrechos: {excerpt[:2200]}")
        sources.append({"title": title, "url": url, "publishedDate": item.get("publishedDate")})
    system = ("Responda em português brasileiro usando as fontes. Separe fatos de inferências, indique incertezas e não invente dados. "
              "Inclua citações [1], [2] no texto e uma seção Fontes com título e URL. Informe quando as fontes forem insuficientes.")
    messages = [{"role": "system", "content": system + "\n\nFONTES RECUPERADAS:\n" + "\n\n".join(blocks)}]
    messages.extend(item.model_dump() for item in payload.history[-8:])
    messages.append({"role": "user", "content": payload.message})
    reply, model = await generate(payload.provider, messages, payload.model)
    return {"reply": reply, "provider": f"Exa + {payload.provider}", "model": model, "sources": sources}
