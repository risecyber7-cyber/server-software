from collections import Counter

from fastapi import APIRouter

from app.api.deps import CurrentUserDep, DbDep
from app.models.finding import Finding
from app.models.scan import Scan
from app.schemas.dashboard import DashboardMetricsResponse


router = APIRouter()


@router.get("/metrics", response_model=DashboardMetricsResponse)
def metrics(db: DbDep, current_user: CurrentUserDep) -> DashboardMetricsResponse:
    scans = db.query(Scan).filter(Scan.user_id == current_user.id).all()
    scan_ids = [item.id for item in scans]

    findings = db.query(Finding).filter(Finding.scan_id.in_(scan_ids)).all() if scan_ids else []
    severities = Counter([f.severity for f in findings])

    return DashboardMetricsResponse(
        total_scans=len(scans),
        completed_scans=sum(1 for item in scans if item.status == "completed"),
        failed_scans=sum(1 for item in scans if item.status == "failed"),
        findings_by_severity={
            "Low": severities.get("Low", 0),
            "Medium": severities.get("Medium", 0),
            "High": severities.get("High", 0),
            "Critical": severities.get("Critical", 0),
        },
    )
