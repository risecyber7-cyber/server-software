from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUserDep, DbDep
from app.models.report import Report
from app.models.scan import Scan
from app.schemas.report import ReportResponse
from app.services.report_service import html_to_pdf_base64


router = APIRouter()


@router.get("/{scan_id}", response_model=ReportResponse)
def get_report(scan_id: int, db: DbDep, current_user: CurrentUserDep) -> ReportResponse:
    scan = db.query(Scan).filter(Scan.id == scan_id, Scan.user_id == current_user.id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")

    report = db.query(Report).filter(Report.scan_id == scan.id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not generated yet")

    return ReportResponse(
        scan_id=scan.id,
        json_content=report.json_content,
        html_content=report.html_content,
        pdf_base64=html_to_pdf_base64(report.html_content),
    )
