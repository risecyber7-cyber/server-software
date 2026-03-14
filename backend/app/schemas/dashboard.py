from pydantic import BaseModel


class DashboardMetricsResponse(BaseModel):
    total_scans: int
    completed_scans: int
    failed_scans: int
    findings_by_severity: dict[str, int]
