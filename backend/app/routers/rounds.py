import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from ..database import get_session
from ..models import PlayerScore, Round

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent / "data"


class RoundResponse(BaseModel):
    id: int
    number: int
    name: str
    status: str
    start_date: str
    end_date: str


class PlayerScoreInRound(BaseModel):
    player_id: int
    played: bool
    goals: int
    assists: int
    clean_sheet: bool
    yellow_cards: int
    red_cards: int
    own_goals: int
    total_points: float


class RoundDetailResponse(BaseModel):
    id: int
    number: int
    name: str
    status: str
    start_date: str
    end_date: str
    matches: List[Dict[str, Any]]
    player_scores: List[PlayerScoreInRound]


class RoundsListResponse(BaseModel):
    rounds: List[RoundResponse]


def _load_rounds_json() -> list[dict]:
    path = DATA_DIR / "rounds.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _build_round_detail(round_obj: Round, session: Session) -> RoundDetailResponse:
    rounds_data = _load_rounds_json()
    round_json = next((r for r in rounds_data if r["number"] == round_obj.number), None)
    matches = round_json.get("matches", []) if round_json else []

    scores_db = session.exec(
        select(PlayerScore).where(PlayerScore.round_id == round_obj.id)
    ).all()

    player_scores = [
        PlayerScoreInRound(
            player_id=ps.player_id,
            played=ps.played,
            goals=ps.goals,
            assists=ps.assists,
            clean_sheet=ps.clean_sheet,
            yellow_cards=ps.yellow_cards,
            red_cards=ps.red_cards,
            own_goals=ps.own_goals,
            total_points=ps.total_points,
        )
        for ps in scores_db
    ]

    return RoundDetailResponse(
        id=round_obj.id,
        number=round_obj.number,
        name=round_obj.name,
        status=round_obj.status,
        start_date=round_obj.start_date,
        end_date=round_obj.end_date,
        matches=matches,
        player_scores=player_scores,
    )


@router.get("", response_model=RoundsListResponse)
def list_rounds(session: Session = Depends(get_session)) -> RoundsListResponse:
    rounds = session.exec(select(Round).order_by(Round.number)).all()
    return RoundsListResponse(
        rounds=[
            RoundResponse(
                id=r.id,
                number=r.number,
                name=r.name,
                status=r.status,
                start_date=r.start_date,
                end_date=r.end_date,
            )
            for r in rounds
        ]
    )


# IMPORTANTE: /current DEVE estar registrado ANTES de /{round_id}
@router.get("/current", response_model=RoundDetailResponse)
def get_current_round(session: Session = Depends(get_session)) -> RoundDetailResponse:
    round_obj = session.exec(
        select(Round).where(Round.status.in_(["open", "locked"]))
    ).first()
    if not round_obj:
        raise HTTPException(status_code=404, detail="Nenhuma rodada ativa no momento")

    return _build_round_detail(round_obj, session)


@router.get("/{round_id}", response_model=RoundDetailResponse)
def get_round(round_id: int, session: Session = Depends(get_session)) -> RoundDetailResponse:
    round_obj = session.get(Round, round_id)
    if not round_obj:
        raise HTTPException(status_code=404, detail="Rodada nao encontrada")

    return _build_round_detail(round_obj, session)
