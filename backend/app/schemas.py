from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ReviewResultOut(BaseModel):
    id: int
    submission_id: int
    score: int
    summary: str
    issues: str
    created_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True

class SubmissionOut(BaseModel):
    id: int
    filename: str
    language: str
    status: str
    created_at: datetime
    review_result: Optional[ReviewResultOut]

    class Config:
        orm_mode = True
        from_attributes = True

class SubmissionDetailOut(BaseModel):
    id: int
    filename: str
    language: str
    status: str
    created_at: datetime
    review_result: Optional[ReviewResultOut]
    llm_analysis: str
    suggestions: list[str]
    code: str

    class Config:
        orm_mode = True
        from_attributes = True