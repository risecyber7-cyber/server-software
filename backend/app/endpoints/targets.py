from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUserDep, DbDep
from app.models.target import Target
from app.schemas.target import TargetCreateRequest, TargetResponse, TargetVerifyResponse
from app.services.target_service import TXT_PREFIX, create_target, verify_target_ownership


router = APIRouter()


@router.post("", response_model=TargetResponse)
def create_target_endpoint(payload: TargetCreateRequest, db: DbDep, current_user: CurrentUserDep) -> TargetResponse:
    target = create_target(db, current_user.id, payload.domain)
    return TargetResponse.model_validate(target)


@router.get("", response_model=list[TargetResponse])
def list_targets(db: DbDep, current_user: CurrentUserDep) -> list[TargetResponse]:
    targets = db.query(Target).filter(Target.user_id == current_user.id).order_by(Target.created_at.desc()).all()
    return [TargetResponse.model_validate(item) for item in targets]


@router.post("/{target_id}/verify", response_model=TargetVerifyResponse)
def verify_target(target_id: int, db: DbDep, current_user: CurrentUserDep) -> TargetVerifyResponse:
    target = db.query(Target).filter(Target.id == target_id, Target.user_id == current_user.id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target not found")

    verified, message = verify_target_ownership(db, target)
    return TargetVerifyResponse(verified=verified, message=f"{message}. Add TXT: {TXT_PREFIX}{target.verification_token}")
