from pydantic import BaseModel

class MessageCreate(BaseModel):
    topicId: str
    content: str
    role: str 
