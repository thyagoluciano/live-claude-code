from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from ..database import get_session
from ..models import Team, User

router = APIRouter()


class UserCreate(BaseModel):
    name: str
    email: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str


class UserDetailResponse(BaseModel):
    id: int
    name: str
    email: str
    total_points: float
    ranking_position: Optional[int]


@router.post("", response_model=UserResponse, status_code=201)
def create_user(body: UserCreate, session: Session = Depends(get_session)) -> UserResponse:
    existing = session.exec(select(User).where(User.email == body.email)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email ja cadastrado")

    user = User(name=body.name, email=body.email)
    session.add(user)
    session.commit()
    session.refresh(user)
    return UserResponse(id=user.id, name=user.name, email=user.email)


@router.get("/{user_id}", response_model=UserDetailResponse)
def get_user(user_id: int, session: Session = Depends(get_session)) -> UserDetailResponse:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario nao encontrado")

    # Somar pontos de todos os times do usuario
    teams = session.exec(select(Team).where(Team.user_id == user_id)).all()
    total_points = sum(t.total_points or 0.0 for t in teams)

    # Ranking: contar usuarios com mais pontos
    all_users = session.exec(select(User)).all()
    user_points: list[tuple[int, float]] = []
    for u in all_users:
        u_teams = session.exec(select(Team).where(Team.user_id == u.id)).all()
        pts = sum(t.total_points or 0.0 for t in u_teams)
        user_points.append((u.id, pts))

    user_points.sort(key=lambda x: x[1], reverse=True)
    ranking_position = next(
        (i + 1 for i, (uid, _) in enumerate(user_points) if uid == user_id), None
    )

    return UserDetailResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        total_points=total_points,
        ranking_position=ranking_position,
    )
