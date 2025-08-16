from pydantic import BaseModel

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str

class FeedbackCreate(BaseModel):
    category: str
    description: str