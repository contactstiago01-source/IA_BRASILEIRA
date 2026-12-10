import httpx
from fastapi import HTTPException
from server.providers import gemini, openrouter

PROVIDERS = {"gemini": gemini.generate, "openrouter": openrouter.generate}

async def generate(provider: str, messages: list[dict], model: str | None = None) -> tuple[str, str]:
    adapter = PROVIDERS.get(provider)
    if adapter is None: raise HTTPException(status_code=400, detail="Provedor não suportado.")
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=15.0)) as client:
            return await adapter(client, messages, model)
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="O provedor excedeu o tempo limite. Tente novamente.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Não foi possível conectar ao provedor selecionado.")
