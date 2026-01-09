from pydantic import BaseModel


class DocumentCreate(BaseModel):
    content: str


class DocumentResponse(BaseModel):
    id: int
    content: str
    version: int

    class Config:
        from_attributes = True
