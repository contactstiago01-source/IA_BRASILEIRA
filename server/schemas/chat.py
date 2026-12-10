from typing import Literal
from pydantic import BaseModel, Field

ProviderName = Literal["gemini", "openrouter"]
ModeName = Literal["auto", "fast", "reasoning", "coding"]

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[Message] = Field(default_factory=list, max_length=20)
    mode: ModeName = "reasoning"
    provider: ProviderName = "gemini"

class ChatResponse(BaseModel):
    reply: str
    provider: str
    model: str
