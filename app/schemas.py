from pydantic import BaseModel
from typing import List, Optional

class JobCreateRequest(BaseModel):
    template: str
    numbers: List[str]

class JobResponse(BaseModel):
    job_id: int
    template: str
    status: str
    numbers: List[str]

class JobStatusResponse(BaseModel):
    job_id: int
    status: str
    messages: List[dict]
