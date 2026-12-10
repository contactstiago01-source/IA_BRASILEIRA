from server.providers import generate
from server.providers.prompts import MODE_PROMPTS
from server.schemas.chat import ChatRequest

async def answer_chat(payload: ChatRequest) -> dict:
    messages = [{"role": "system", "content": MODE_PROMPTS[payload.mode]}]
    messages.extend(item.model_dump() for item in payload.history[-20:])
    messages.append({"role": "user", "content": payload.message})
    reply, model = await generate(payload.provider, messages, payload.model)
    return {"reply": reply, "provider": payload.provider, "model": model}
