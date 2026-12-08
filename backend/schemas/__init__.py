from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional

class ModelSelection(BaseModel):
    model: str

class AnalysisRequest(BaseModel):
    paper_ids: list[int] = Field(min_length=1)
    mode: str = "detailed"
    topic: str = ""

class CompareRequest(BaseModel):
    paper_ids: list[int] = Field(min_length=2)

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=5000)
    paper_ids: list[int] = []

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def bcrypt_byte_limit(cls, value):
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 UTF-8 bytes.")
        return value

class RegisterRequest(LoginRequest):
    name: str = Field(min_length=1, max_length=120)
