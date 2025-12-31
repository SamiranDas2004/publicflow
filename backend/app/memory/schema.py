from pydantic import BaseModel


class MemoryItem(BaseModel):
    content: str
    metadata: dict | None = None
