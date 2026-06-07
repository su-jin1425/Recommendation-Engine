from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import (
    ApplicationServices,
    authenticate_user,
    get_current_user,
    get_services,
    issue_token,
    register_user,
)
from app.core.config import Settings, get_settings
from app.models.domain import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    services: ApplicationServices = Depends(get_services),
) -> UserResponse:
    user = register_user(
        name=request.name,
        email=str(request.email),
        password=request.password,
        services=services,
    )
    return UserResponse(id=user.id, name=user.name, email=user.email, roles=list(user.roles))


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    settings: Settings = Depends(get_settings),
    services: ApplicationServices = Depends(get_services),
) -> TokenResponse:
    user = authenticate_user(email=str(request.email), password=request.password, services=services)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials")
    return TokenResponse(access_token=issue_token(user=user, settings=settings))


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        roles=list(current_user.roles),
    )

