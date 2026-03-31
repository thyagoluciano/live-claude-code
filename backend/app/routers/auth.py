import hashlib

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from ..database import get_session
from ..models import User

router = APIRouter()


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


class RegisterBody(BaseModel):
    name: str
    email: str
    password: str


class LoginBody(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    id: int
    name: str
    email: str


@router.post("/register", response_model=AuthResponse, status_code=201)
def register(body: RegisterBody, session: Session = Depends(get_session)) -> AuthResponse:
    existing = session.exec(select(User).where(User.email == body.email)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email ja cadastrado")

    user = User(
        name=body.name,
        email=body.email,
        password_hash=_hash_password(body.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return AuthResponse(id=user.id, name=user.name, email=user.email)


@router.post("/login", response_model=AuthResponse)
def login(body: LoginBody, session: Session = Depends(get_session)) -> AuthResponse:
    user = session.exec(select(User).where(User.email == body.email)).first()
    if not user or user.password_hash != _hash_password(body.password):
        raise HTTPException(status_code=401, detail="Credenciais invalidas")

    return AuthResponse(id=user.id, name=user.name, email=user.email)
