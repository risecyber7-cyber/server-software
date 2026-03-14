from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ScanCreateRequest(BaseModel):
    target_id: int


class ScanResponse(BaseModel):
    id: int
    target_id: int
    status: str
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FindingResponse(BaseModel):
    id: int
    finding_type: str
    endpoint: str
    severity: str
    confidence: float
    description: str
    evidence: str | None
    remediation: str | None

    model_config = ConfigDict(from_attributes=True)
