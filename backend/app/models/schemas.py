from pydantic import BaseModel

class InterviewStartRequest(BaseModel):
    field: str
    experience: str
    position: str
