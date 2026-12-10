import httpx
from fastapi import HTTPException
from server.providers import gemini, openrouter

PROVIDERS = {
    "gemini": gemini.generate,
    "openrouter": openrouter.generate,
}

async def generate(provider: str, messages: list[dict]) -> tuple[str, str]:
    adapter = PROVIDERS.get(provider)
    if adapter is None:
        raise HTTPException(status_code=400, detail="Provedor não suportado.")
    timeout = httpx.Timeout(90.0, connect=15.0)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            return await adapter(client, messages)
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="O provedor excedeu o tempo limite. Tente novamente.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Não foi possível conectar ao provedor selecionado.")
