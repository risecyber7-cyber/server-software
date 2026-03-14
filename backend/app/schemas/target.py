from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TargetCreateRequest(BaseModel):
    domain: str = Field(min_length=3, max_length=255)


class TargetResponse(BaseModel):
    id: int
    domain: str
    verification_token: str
    is_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TargetVerifyResponse(BaseModel):
    verified: bool
    message: str
