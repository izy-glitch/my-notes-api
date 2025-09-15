# schemas.py
# created by Ilayda Zehra Yilmaz

from pydantic import BaseModel, EmailStr, constr

class CreateUser(BaseModel):
    email: EmailStr
    password: constr(min_length = 8, max_length = 72)


class AuthToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


class Login(BaseModel):
    email: EmailStr
    password: constr(min_length = 8, max_length = 72)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    user_role: str
    class Config: from_attributes = True

class CreateNote(BaseModel):
    raw_text: str

class NoteResponse(BaseModel):
    id: int
    raw_text: str
    summary: str | None
    status: str
    class Config: from_attributes = True