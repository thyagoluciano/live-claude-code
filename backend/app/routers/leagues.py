import random
import string
from typing import List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from ..database import get_session
from ..models import Joker, League, LeagueMember, Player, PlayerScore, Round, Team, TeamPlayer, User

router = APIRouter()


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------


class CreateLeagueRequest(BaseModel):
    name: str


class CreateLeagueResponse(BaseModel):
    id: int
    name: str
    code: str
    owner_id: int
    members_count: int


class JoinLeagueRequest(BaseModel):
    code: str


class JoinLeagueResponse(BaseModel):
    league_id: int
    league_name: str
    members_count: int


class LeagueSummary(BaseModel):
    id: int
    name: str
    code: str
    members_count: int
    my_position: int


class MyLeaguesResponse(BaseModel):
    leagues: List[LeagueSummary]


class LeagueRankingEntry(BaseModel):
    position: int
    user_id: int
    user_name: str
    total_points: float
    total_points_with_joker: float
    variation: int


class LeagueRankingResponse(BaseModel):
    league_id: int
    league_name: str
    ranking: List[LeagueRankingEntry]


class JokerRequest(BaseModel):
    round_id: int
    player_id: int


class JokerPlayerInfo(BaseModel):
    id: int
    name: str
    position: str


class JokerResponse(BaseModel):
    league_id: int
    round_id: int
    joker_player: JokerPlayerInfo


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _generate_unique_code(session: Session) -> str:
    """Gera codigo unico de 6 caracteres alfanumericos (A-Z, 0-9)."""
    chars = string.ascii_uppercase + string.digits
    while True:
        code = "".join(random.choices(chars, k=6))
        existing = session.exec(select(League).where(League.code == code)).first()
        if not existing:
            return code


def _count_members(session: Session, league_id: int) -> int:
    members = session.exec(
        select(LeagueMember).where(LeagueMember.league_id == league_id)
    ).all()
    return len(members)


def _get_player_score(session: Session, player_id: int, round_id: int) -> Optional[PlayerScore]:
    return session.exec(
        select(PlayerScore).where(
            PlayerScore.player_id == player_id,
            PlayerScore.round_id == round_id,
        )
    ).first()


def _calculate_team_points_with_joker(
    session: Session,
    team: Team,
    league_id: int,
) -> float:
    """
    Calcula os pontos do time levando em conta o coringa da liga para a rodada.

    Se o usuario tem um Joker nesta liga/rodada e algum titular nao jogou,
    o coringa tem prioridade sobre a reserva da posicao.

    Se o time nao tem registros de TeamPlayer (escalacao nao definida),
    retorna team.total_points como fallback.
    """
    team_players = session.exec(
        select(TeamPlayer).where(TeamPlayer.team_id == team.id)
    ).all()

    starters = [tp for tp in team_players if tp.is_starter]
    reserves = [tp for tp in team_players if not tp.is_starter]

    # Sem escalacao definida: nao ha como aplicar logica de joker, usar total_points
    if not starters:
        return team.total_points if team.total_points is not None else 0.0

    reserve_by_pos: dict[str, TeamPlayer] = {}
    for tp in reserves:
        reserve_by_pos[tp.position_in_team] = tp

    # Verificar se ha joker para este usuario nesta liga/rodada
    joker_obj = session.exec(
        select(Joker).where(
            Joker.league_id == league_id,
            Joker.user_id == team.user_id,
            Joker.round_id == team.round_id,
        )
    ).first()

    joker_ps: Optional[PlayerScore] = None
    if joker_obj:
        joker_ps = _get_player_score(session, joker_obj.player_id, team.round_id)

    team_total = 0.0
    joker_used = False  # o coringa so pode substituir UM titular

    for tp in starters:
        ps = _get_player_score(session, tp.player_id, team.round_id)

        if ps and ps.played:
            pts = ps.total_points
            if tp.player_id == team.captain_id:
                pts *= 2
            team_total += pts
        else:
            # Titular nao jogou — tentar coringa antes da reserva
            replaced = False

            if joker_obj and not joker_used and joker_ps and joker_ps.played:
                # Coringa jogou: usa os pontos do coringa
                team_total += joker_ps.total_points
                joker_used = True
                replaced = True

            if not replaced:
                # Coringa nao disponivel ou nao jogou — tenta reserva da posicao
                reserve_tp = reserve_by_pos.get(tp.position_in_team)
                if reserve_tp:
                    reserve_ps = _get_player_score(session, reserve_tp.player_id, team.round_id)
                    if reserve_ps and reserve_ps.played:
                        team_total += reserve_ps.total_points
                # Se nenhum substituto: posicao pontua 0

    return team_total


def _build_ranking(session: Session, league_id: int) -> List[LeagueRankingEntry]:
    """Calcula o ranking dos membros de uma liga, ordenado por total_points_with_joker."""
    members = session.exec(
        select(LeagueMember).where(LeagueMember.league_id == league_id)
    ).all()

    all_teams = session.exec(select(Team)).all()

    # Pontos base (sem joker) por user_id
    base_points_by_user: dict[int, float] = {}
    for team in all_teams:
        if team.total_points is not None:
            uid = team.user_id
            base_points_by_user[uid] = base_points_by_user.get(uid, 0.0) + team.total_points

    # Pontos com joker por user_id — so para membros desta liga
    member_user_ids = {m.user_id for m in members}
    joker_points_by_user: dict[int, float] = {}

    for team in all_teams:
        uid = team.user_id
        if uid not in member_user_ids:
            continue
        if team.total_points is None:
            continue

        pts_with_joker = _calculate_team_points_with_joker(session, team, league_id)
        joker_points_by_user[uid] = joker_points_by_user.get(uid, 0.0) + pts_with_joker

    member_points: list[tuple[int, float, float]] = []
    for member in members:
        uid = member.user_id
        base_pts = base_points_by_user.get(uid, 0.0)
        joker_pts = joker_points_by_user.get(uid, base_pts)
        member_points.append((uid, base_pts, joker_pts))

    member_points.sort(key=lambda x: x[2], reverse=True)

    ranking: List[LeagueRankingEntry] = []
    for idx, (uid, base_pts, joker_pts) in enumerate(member_points):
        user = session.get(User, uid)
        user_name = user.name if user else f"User {uid}"
        ranking.append(
            LeagueRankingEntry(
                position=idx + 1,
                user_id=uid,
                user_name=user_name,
                total_points=base_pts,
                total_points_with_joker=joker_pts,
                variation=0,
            )
        )

    return ranking


# ---------------------------------------------------------------------------
# POST /leagues
# ---------------------------------------------------------------------------


@router.post("", response_model=CreateLeagueResponse, status_code=201)
def create_league(
    body: CreateLeagueRequest,
    user_id: int = Header(..., alias="X-User-Id"),
    session: Session = Depends(get_session),
) -> CreateLeagueResponse:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"Usuario id {user_id} nao encontrado")

    code = _generate_unique_code(session)

    league = League(name=body.name, code=code, owner_id=user_id)
    session.add(league)
    session.commit()
    session.refresh(league)

    member = LeagueMember(league_id=league.id, user_id=user_id)
    session.add(member)
    session.commit()

    members_count = _count_members(session, league.id)

    return CreateLeagueResponse(
        id=league.id,
        name=league.name,
        code=league.code,
        owner_id=league.owner_id,
        members_count=members_count,
    )


# ---------------------------------------------------------------------------
# POST /leagues/join
# ---------------------------------------------------------------------------


@router.post("/join", response_model=JoinLeagueResponse, status_code=200)
def join_league(
    body: JoinLeagueRequest,
    user_id: int = Header(..., alias="X-User-Id"),
    session: Session = Depends(get_session),
) -> JoinLeagueResponse:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"Usuario id {user_id} nao encontrado")

    league = session.exec(select(League).where(League.code == body.code)).first()
    if not league:
        raise HTTPException(
            status_code=404, detail="Liga nao encontrada com o codigo informado"
        )

    existing_member = session.exec(
        select(LeagueMember).where(
            LeagueMember.league_id == league.id,
            LeagueMember.user_id == user_id,
        )
    ).first()
    if existing_member:
        raise HTTPException(status_code=409, detail="Voce ja participa desta liga")

    member = LeagueMember(league_id=league.id, user_id=user_id)
    session.add(member)
    session.commit()

    members_count = _count_members(session, league.id)

    return JoinLeagueResponse(
        league_id=league.id,
        league_name=league.name,
        members_count=members_count,
    )


# ---------------------------------------------------------------------------
# GET /leagues/my  — DEVE ser registrado ANTES de /leagues/{league_id}
# ---------------------------------------------------------------------------


@router.get("/my", response_model=MyLeaguesResponse)
def get_my_leagues(
    user_id: int = Header(..., alias="X-User-Id"),
    session: Session = Depends(get_session),
) -> MyLeaguesResponse:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"Usuario id {user_id} nao encontrado")

    memberships = session.exec(
        select(LeagueMember).where(LeagueMember.user_id == user_id)
    ).all()

    leagues: List[LeagueSummary] = []
    for membership in memberships:
        league = session.get(League, membership.league_id)
        if not league:
            continue

        members_count = _count_members(session, league.id)
        ranking = _build_ranking(session, league.id)

        my_position = 1
        for entry in ranking:
            if entry.user_id == user_id:
                my_position = entry.position
                break

        leagues.append(
            LeagueSummary(
                id=league.id,
                name=league.name,
                code=league.code,
                members_count=members_count,
                my_position=my_position,
            )
        )

    return MyLeaguesResponse(leagues=leagues)


# ---------------------------------------------------------------------------
# GET /leagues/{league_id}/ranking
# ---------------------------------------------------------------------------


@router.get("/{league_id}/ranking", response_model=LeagueRankingResponse)
def get_league_ranking(
    league_id: int,
    session: Session = Depends(get_session),
) -> LeagueRankingResponse:
    league = session.get(League, league_id)
    if not league:
        raise HTTPException(status_code=404, detail=f"Liga id {league_id} nao encontrada")

    ranking = _build_ranking(session, league_id)

    return LeagueRankingResponse(
        league_id=league.id,
        league_name=league.name,
        ranking=ranking,
    )


# ---------------------------------------------------------------------------
# POST /leagues/{league_id}/joker
# ---------------------------------------------------------------------------


@router.post("/{league_id}/joker", response_model=JokerResponse)
def set_joker(
    league_id: int,
    body: JokerRequest,
    user_id: int = Header(..., alias="X-User-Id"),
    session: Session = Depends(get_session),
) -> JokerResponse:
    # Verificar se a liga existe
    league = session.get(League, league_id)
    if not league:
        raise HTTPException(status_code=404, detail=f"Liga id {league_id} nao encontrada")

    # Validacao 1: usuario deve ser membro da liga
    membership = session.exec(
        select(LeagueMember).where(
            LeagueMember.league_id == league_id,
            LeagueMember.user_id == user_id,
        )
    ).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Voce nao e membro desta liga")

    # Validacao 2: rodada deve ter status "open"
    round_obj = session.get(Round, body.round_id)
    if not round_obj:
        raise HTTPException(status_code=404, detail=f"Rodada id {body.round_id} nao encontrada")
    if round_obj.status != "open":
        raise HTTPException(
            status_code=400,
            detail=f"A rodada deve estar com status 'open' para definir o coringa. Status atual: {round_obj.status}",
        )

    # Validacao 3: jogador deve existir e estar disponivel
    player = session.get(Player, body.player_id)
    if not player:
        raise HTTPException(status_code=404, detail=f"Jogador id {body.player_id} nao encontrado")
    if not player.is_available:
        raise HTTPException(status_code=404, detail=f"Jogador id {body.player_id} nao esta disponivel")

    # Criar ou atualizar o Joker
    existing_joker = session.exec(
        select(Joker).where(
            Joker.league_id == league_id,
            Joker.user_id == user_id,
            Joker.round_id == body.round_id,
        )
    ).first()

    if existing_joker:
        existing_joker.player_id = body.player_id
        session.add(existing_joker)
    else:
        new_joker = Joker(
            league_id=league_id,
            user_id=user_id,
            round_id=body.round_id,
            player_id=body.player_id,
        )
        session.add(new_joker)

    session.commit()

    return JokerResponse(
        league_id=league_id,
        round_id=body.round_id,
        joker_player=JokerPlayerInfo(
            id=player.id,
            name=player.name,
            position=player.position,
        ),
    )
