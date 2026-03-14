from fastapi import APIRouter, Depends, HTTPException, Request, status
from jose import JWTError

from app.api.deps import DbDep, apply_rate_limit
from app.core.security import decode_token
from app.schemas.auth import UserRegisterRequest, UserLoginRequest, TokenResponse, RefreshRequest
from app.services.auth_service import authenticate_user, create_user_tokens, register_user


router = APIRouter()


@router.post("/register", response_model=TokenResponse)
def register(request: Request, payload: UserRegisterRequest, db: DbDep) -> TokenResponse:
    apply_rate_limit(request, "auth-register", limit=10, window_seconds=60)
    user = register_user(db, email=payload.email.lower(), password=payload.password)
    tokens = create_user_tokens(user.id)
    return TokenResponse(**tokens)


@router.post("/login", response_model=TokenResponse)
def login(request: Request, payload: UserLoginRequest, db: DbDep) -> TokenResponse:
    apply_rate_limit(request, "auth-login", limit=20, window_seconds=60)
    user = authenticate_user(db, email=payload.email.lower(), password=payload.password)
    tokens = create_user_tokens(user.id)
    return TokenResponse(**tokens)


@router.post("/refresh", response_model=TokenResponse)
def refresh(request: Request, payload: RefreshRequest, db: DbDep) -> TokenResponse:
    apply_rate_limit(request, "auth-refresh", limit=30, window_seconds=60)
    try:
        data = decode_token(payload.refresh_token)
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc

    if data.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    user_id = data.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    tokens = create_user_tokens(int(user_id))
    return TokenResponse(**tokens)
