from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUserDep, DbDep
from app.models.finding import Finding
from app.models.scan import Scan
from app.models.target import Target
from app.schemas.scan import ScanCreateRequest, ScanResponse, FindingResponse
from app.services.target_service import require_verified_target


router = APIRouter()


@router.post("", response_model=ScanResponse)
def create_scan(payload: ScanCreateRequest, db: DbDep, current_user: CurrentUserDep) -> ScanResponse:
    target = db.query(Target).filter(Target.id == payload.target_id, Target.user_id == current_user.id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target not found")

    require_verified_target(target)

    scan = Scan(user_id=current_user.id, target_id=target.id, status="queued")
    db.add(scan)
    db.commit()
    db.refresh(scan)

    from app.core.celery_client import celery_client
    celery_client.send_task("workers.tasks.run_scan_task", args=[scan.id])
    return ScanResponse.model_validate(scan)


@router.get("", response_model=list[ScanResponse])
def list_scans(db: DbDep, current_user: CurrentUserDep) -> list[ScanResponse]:
    scans = db.query(Scan).filter(Scan.user_id == current_user.id).order_by(Scan.created_at.desc()).all()
    return [ScanResponse.model_validate(item) for item in scans]


@router.get("/{scan_id}", response_model=ScanResponse)
def get_scan(scan_id: int, db: DbDep, current_user: CurrentUserDep) -> ScanResponse:
    scan = db.query(Scan).filter(Scan.id == scan_id, Scan.user_id == current_user.id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")
    return ScanResponse.model_validate(scan)


@router.post("/{scan_id}/cancel", response_model=ScanResponse)
def cancel_scan(scan_id: int, db: DbDep, current_user: CurrentUserDep) -> ScanResponse:
    scan = db.query(Scan).filter(Scan.id == scan_id, Scan.user_id == current_user.id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")

    if scan.status in {"completed", "failed"}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Scan already finished")

    scan.status = "cancelled"
    scan.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(scan)
    return ScanResponse.model_validate(scan)


@router.get("/{scan_id}/findings", response_model=list[FindingResponse])
def get_findings(scan_id: int, db: DbDep, current_user: CurrentUserDep) -> list[FindingResponse]:
    scan = db.query(Scan).filter(Scan.id == scan_id, Scan.user_id == current_user.id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")

    findings = db.query(Finding).filter(Finding.scan_id == scan.id).all()
    return [FindingResponse.model_validate(item) for item in findings]
