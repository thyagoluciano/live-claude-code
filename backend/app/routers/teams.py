from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from ..database import get_session
from ..models import Player, Round, Team, TeamPlayer

router = APIRouter()

BUDGET_LIMIT = 100.0
REQUIRED_STARTERS = 11
VALID_FORMATIONS = {
    "4-3-3":   {"GK": 1, "DEF": 4, "MID": 3, "FWD": 3},
    "4-4-2":   {"GK": 1, "DEF": 4, "MID": 4, "FWD": 2},
    "3-5-2":   {"GK": 1, "DEF": 3, "MID": 5, "FWD": 2},
    "4-2-3-1": {"GK": 1, "DEF": 4, "MID": 5, "FWD": 1},
    "5-3-2":   {"GK": 1, "DEF": 5, "MID": 3, "FWD": 2},
}
RESERVE_POSITIONS = ["GK", "DEF", "MID", "FWD"]


class ReservesBody(BaseModel):
    GK: Optional[int] = None
    DEF: Optional[int] = None
    MID: Optional[int] = None
    FWD: Optional[int] = None


class TeamCreate(BaseModel):
    name: str
    round_id: int
    captain_id: int
    starters: List[int]
    reserves: ReservesBody
    formation: str = "4-3-3"


class TeamPlayerResponse(BaseModel):
    player_id: int
    name: str
    position: str
    country: str
    current_price: float
    is_starter: bool
    position_in_team: str


class TeamResponse(BaseModel):
    id: int
    name: str
    user_id: int
    round_id: int
    captain_id: int
    total_cost: float
    total_points: Optional[float]
    formation: str
    created_at: str
    players: List[TeamPlayerResponse]


def _fetch_player_or_400(session: Session, player_id: int) -> Player:
    player = session.get(Player, player_id)
    if not player:
        raise HTTPException(status_code=400, detail=f"Jogador id {player_id} nao encontrado")
    if not player.is_available:
        raise HTTPException(status_code=400, detail=f"Jogador id {player_id} nao disponivel")
    return player


def _build_team_response(team: Team, session: Session) -> TeamResponse:
    team_players_db = session.exec(
        select(TeamPlayer).where(TeamPlayer.team_id == team.id)
    ).all()

    players_out: list[TeamPlayerResponse] = []
    for tp in team_players_db:
        p = session.get(Player, tp.player_id)
        if p:
            players_out.append(
                TeamPlayerResponse(
                    player_id=p.id,
                    name=p.name,
                    position=p.position,
                    country=p.country,
                    current_price=p.current_price,
                    is_starter=tp.is_starter,
                    position_in_team=tp.position_in_team,
                )
            )

    return TeamResponse(
        id=team.id,
        name=team.name,
        user_id=team.user_id,
        round_id=team.round_id,
        captain_id=team.captain_id,
        total_cost=team.total_cost,
        total_points=team.total_points,
        formation=team.formation or "4-3-3",
        created_at=team.created_at,
        players=players_out,
    )


# IMPORTANTE: rotas /my/current e /my/history DEVEM estar antes de /{team_id}
@router.get("/my/current", response_model=TeamResponse)
def get_my_current_team(
    session: Session = Depends(get_session),
    user_id: int = Header(..., alias="X-User-Id"),
) -> TeamResponse:
    # Busca rodada ativa
    round_obj = session.exec(
        select(Round).where(Round.status.in_(["open", "locked"]))
    ).first()
    if not round_obj:
        raise HTTPException(status_code=404, detail="Nenhuma rodada ativa no momento")

    team = session.exec(
        select(Team).where(Team.user_id == user_id, Team.round_id == round_obj.id)
    ).first()
    if not team:
        raise HTTPException(status_code=404, detail="Voce nao tem time na rodada atual")

    return _build_team_response(team, session)


@router.get("/my/history", response_model=List[TeamResponse])
def get_my_history(
    session: Session = Depends(get_session),
    user_id: int = Header(..., alias="X-User-Id"),
) -> List[TeamResponse]:
    teams = session.exec(select(Team).where(Team.user_id == user_id)).all()
    return [_build_team_response(t, session) for t in teams]


@router.post("", response_model=TeamResponse, status_code=201)
def create_team(
    body: TeamCreate,
    session: Session = Depends(get_session),
    user_id: int = Header(..., alias="X-User-Id"),
) -> TeamResponse:
    # 1. Validar rodada
    round_obj = session.get(Round, body.round_id)
    if not round_obj or round_obj.status != "open":
        name = round_obj.name if round_obj else f"id {body.round_id}"
        raise HTTPException(
            status_code=409,
            detail=f"Rodada {name} nao esta aberta para escalacao",
        )

    # 2. Validar 11 titulares
    if len(body.starters) != REQUIRED_STARTERS:
        raise HTTPException(
            status_code=400,
            detail=f"Sao necessarios exatamente {REQUIRED_STARTERS} titulares, recebido {len(body.starters)}",
        )

    # 3. Reservas (campos opcionais — None significa sem reserva naquela posição)
    reserve_ids: Dict[str, Optional[int]] = {
        "GK": body.reserves.GK,
        "DEF": body.reserves.DEF,
        "MID": body.reserves.MID,
        "FWD": body.reserves.FWD,
    }

    # 4. Verificar duplicados ANTES de checar formacao
    all_ids = list(body.starters) + [pid for pid in reserve_ids.values() if pid is not None]
    seen: set[int] = set()
    for pid in all_ids:
        if pid in seen:
            raise HTTPException(status_code=400, detail=f"Jogador duplicado no time: id {pid}")
        seen.add(pid)

    # 5. Validar formacao escolhida
    if body.formation not in VALID_FORMATIONS:
        raise HTTPException(
            status_code=422,
            detail="Formacao invalida. Opcoes validas: 4-3-3, 4-4-2, 3-5-2, 4-2-3-1, 5-3-2",
        )

    required_formation = VALID_FORMATIONS[body.formation]

    # Carregar jogadores titulares e validar composicao por posicao
    starter_players: list[Player] = [_fetch_player_or_400(session, pid) for pid in body.starters]
    actual_formation: Dict[str, int] = {"GK": 0, "DEF": 0, "MID": 0, "FWD": 0}
    for p in starter_players:
        actual_formation[p.position] = actual_formation.get(p.position, 0) + 1

    for pos, required in required_formation.items():
        actual = actual_formation.get(pos, 0)
        if actual != required:
            raise HTTPException(
                status_code=400,
                detail=f"Formação {body.formation} requer {required} {pos}, mas foram enviados {actual}",
            )

    # 6. Carregar reservas (apenas posições informadas)
    reserve_players: list[tuple[str, Player]] = []
    for pos in RESERVE_POSITIONS:
        if reserve_ids[pos] is not None:
            p = _fetch_player_or_400(session, reserve_ids[pos])
            reserve_players.append((pos, p))

    # 6. captain_id deve estar entre titulares
    if body.captain_id not in body.starters:
        raise HTTPException(
            status_code=400,
            detail=f"Capitao (id {body.captain_id}) nao esta entre os titulares",
        )

    # 7. Validar orcamento
    total_cost = sum(p.current_price for p in starter_players) + sum(
        p.current_price for _, p in reserve_players
    )
    if total_cost > BUDGET_LIMIT:
        raise HTTPException(
            status_code=400,
            detail=f"Orcamento excedido. Total: ${total_cost:.1f}M, Limite: ${BUDGET_LIMIT:.0f}M",
        )

    # Se usuario ja tem time nessa rodada, deletar antigo
    existing_team = session.exec(
        select(Team).where(Team.user_id == user_id, Team.round_id == body.round_id)
    ).first()
    if existing_team:
        old_tps = session.exec(
            select(TeamPlayer).where(TeamPlayer.team_id == existing_team.id)
        ).all()
        for tp in old_tps:
            session.delete(tp)
        session.delete(existing_team)
        session.commit()

    # Criar time
    team = Team(
        name=body.name,
        user_id=user_id,
        round_id=body.round_id,
        captain_id=body.captain_id,
        total_cost=total_cost,
        formation=body.formation,
    )
    session.add(team)
    session.commit()
    session.refresh(team)

    # Criar TeamPlayers para titulares
    for player in starter_players:
        tp = TeamPlayer(
            team_id=team.id,
            player_id=player.id,
            is_starter=True,
            position_in_team=player.position,
        )
        session.add(tp)

    # Criar TeamPlayers para reservas
    for pos, player in reserve_players:
        tp = TeamPlayer(
            team_id=team.id,
            player_id=player.id,
            is_starter=False,
            position_in_team=pos,
        )
        session.add(tp)

    session.commit()
    session.refresh(team)

    return _build_team_response(team, session)


@router.get("/{team_id}", response_model=TeamResponse)
def get_team(team_id: int, session: Session = Depends(get_session)) -> TeamResponse:
    team = session.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Time nao encontrado")

    return _build_team_response(team, session)
