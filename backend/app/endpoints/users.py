from fastapi import APIRouter

from app.api.deps import CurrentUserDep
from app.schemas.user import UserResponse


router = APIRouter()


@router.get("/me", response_model=UserResponse)
def profile(current_user: CurrentUserDep) -> UserResponse:
    return UserResponse.model_validate(current_user)
