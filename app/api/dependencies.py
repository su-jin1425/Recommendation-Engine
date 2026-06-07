from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from uuid import uuid4

from fastapi import Depends, Header, HTTPException, Request, status

from app.analytics.performance import AnalyticsService
from app.core.config import Settings, get_settings
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.models.domain import User
from app.recommendation.hybrid import HybridRecommendationEngine
from app.repositories.memory import InMemoryRecommendationRepository
from app.services.bootstrap import build_demo_repository
from app.services.cache import InMemoryRecommendationCache
from app.services.recommendation_service import RecommendationService


@dataclass(slots=True)
class ApplicationServices:
    repository: InMemoryRecommendationRepository
    recommendation_service: RecommendationService
    analytics_service: AnalyticsService
    password_hashes: dict[str, str]


def build_services() -> ApplicationServices:
    repository = build_demo_repository()
    cache = InMemoryRecommendationCache()
    recommendation_service = RecommendationService(
        repository=repository,
        engine=HybridRecommendationEngine(),
        cache=cache,
    )
    analytics_service = AnalyticsService(repository)
    password_hashes = {
        user.email: hash_password("ChangeMe123")
        for user in repository.users.values()
    }
    return ApplicationServices(
        repository=repository,
        recommendation_service=recommendation_service,
        analytics_service=analytics_service,
        password_hashes=password_hashes,
    )


def get_services(request: Request) -> ApplicationServices:
    return request.app.state.services


def get_recommendation_service(
    services: ApplicationServices = Depends(get_services),
) -> RecommendationService:
    return services.recommendation_service


def get_analytics_service(
    services: ApplicationServices = Depends(get_services),
) -> AnalyticsService:
    return services.analytics_service


def register_user(
    *,
    name: str,
    email: str,
    password: str,
    services: ApplicationServices,
) -> User:
    if email in services.password_hashes:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="email already registered")
    user = User(id=str(uuid4()), name=name, email=email)
    services.repository.users[user.id] = user
    services.password_hashes[email] = hash_password(password)
    return user


def authenticate_user(*, email: str, password: str, services: ApplicationServices) -> User | None:
    password_hash = services.password_hashes.get(email)
    if password_hash is None or not verify_password(password, password_hash):
        return None
    return next((user for user in services.repository.users.values() if user.email == email), None)


def issue_token(*, user: User, settings: Settings) -> str:
    return create_access_token(
        subject=user.id,
        secret_key=settings.secret_key,
        expires_delta=timedelta(minutes=settings.access_token_minutes),
        roles=user.roles,
    )


def get_current_user(
    authorization: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
    services: ApplicationServices = Depends(get_services),
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="missing bearer token")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token, secret_key=settings.secret_key)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    user = services.repository.users.get(payload["sub"])
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="user not found")
    return user

