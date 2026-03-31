from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from ..database import get_session
from ..models import Player, PlayerScore, Round

router = APIRouter()


class PlayerScoreResponse(BaseModel):
    round_id: int
    round_name: str
    played: bool
    goals: int
    assists: int
    total_points: float


class PlayerResponse(BaseModel):
    id: int
    name: str
    position: str
    country: str
    base_price: float
    current_price: float
    photo_url: str
    is_available: bool


class PlayerDetailResponse(PlayerResponse):
    scores: List[PlayerScoreResponse]


class PlayersListResponse(BaseModel):
    players: List[PlayerResponse]
    total: int


@router.get("", response_model=PlayersListResponse)
def list_players(
    position: Optional[str] = None,
    country: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    search: Optional[str] = None,
    session: Session = Depends(get_session),
) -> PlayersListResponse:
    query = select(Player)

    if position:
        query = query.where(Player.position == position)
    if country:
        query = query.where(Player.country == country)
    if min_price is not None:
        query = query.where(Player.current_price >= min_price)
    if max_price is not None:
        query = query.where(Player.current_price <= max_price)

    players = session.exec(query).all()

    if search:
        search_lower = search.lower()
        players = [p for p in players if search_lower in p.name.lower()]

    player_responses = [
        PlayerResponse(
            id=p.id,
            name=p.name,
            position=p.position,
            country=p.country,
            base_price=p.base_price,
            current_price=p.current_price,
            photo_url=p.photo_url,
            is_available=p.is_available,
        )
        for p in players
    ]

    return PlayersListResponse(players=player_responses, total=len(player_responses))


@router.get("/{player_id}", response_model=PlayerDetailResponse)
def get_player(player_id: int, session: Session = Depends(get_session)) -> PlayerDetailResponse:
    player = session.get(Player, player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Jogador nao encontrado")

    scores_db = session.exec(
        select(PlayerScore).where(PlayerScore.player_id == player_id)
    ).all()

    scores: list[PlayerScoreResponse] = []
    for ps in scores_db:
        round_obj = session.get(Round, ps.round_id)
        scores.append(
            PlayerScoreResponse(
                round_id=ps.round_id,
                round_name=round_obj.name if round_obj else "",
                played=ps.played,
                goals=ps.goals,
                assists=ps.assists,
                total_points=ps.total_points,
            )
        )

    return PlayerDetailResponse(
        id=player.id,
        name=player.name,
        position=player.position,
        country=player.country,
        base_price=player.base_price,
        current_price=player.current_price,
        photo_url=player.photo_url,
        is_available=player.is_available,
        scores=scores,
    )
