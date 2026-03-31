from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from ..database import get_session, _calculate_player_points
from ..models import Player, PlayerScore, Round, Team, TeamPlayer, User

router = APIRouter()
router_ranking = APIRouter()


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------

class CalculateRequest(BaseModel):
    round_id: int


class TopScorer(BaseModel):
    player_name: str
    points: float


class CalculateResponse(BaseModel):
    round_id: int
    teams_calculated: int
    top_scorer: Optional[TopScorer]


class UpdatePricesRequest(BaseModel):
    round_id: int


class PriceChange(BaseModel):
    player_name: str
    old_price: float
    new_price: float
    delta: float


class UpdatePricesResponse(BaseModel):
    round_id: int
    players_updated: int
    average_points: float
    biggest_rise: Optional[PriceChange]
    biggest_drop: Optional[PriceChange]


class RankingEntry(BaseModel):
    position: int
    user_id: int
    user_name: str
    total_points: float
    variation: int  # positive = rose, negative = fell, 0 = stable


class RankingResponse(BaseModel):
    ranking: List[RankingEntry]
    total_participants: int
    page: int
    per_page: int


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_player_score(session: Session, player_id: int, round_id: int) -> Optional[PlayerScore]:
    return session.exec(
        select(PlayerScore).where(
            PlayerScore.player_id == player_id,
            PlayerScore.round_id == round_id,
        )
    ).first()


def _recalculate_player_score(ps: PlayerScore, position: str) -> float:
    """Re-calcula total_points de um PlayerScore usando a regra canonica."""
    if not ps.played:
        return 0.0
    return _calculate_player_points(
        position=position,
        goals=ps.goals,
        assists=ps.assists,
        clean_sheet=ps.clean_sheet,
        yellow_cards=ps.yellow_cards,
        red_cards=ps.red_cards,
        own_goals=ps.own_goals,
    )


# ---------------------------------------------------------------------------
# POST /scoring/calculate
# ---------------------------------------------------------------------------

@router.post("/calculate", response_model=CalculateResponse)
def calculate_scoring(
    body: CalculateRequest,
    session: Session = Depends(get_session),
) -> CalculateResponse:
    round_obj = session.get(Round, body.round_id)
    if not round_obj:
        raise HTTPException(status_code=404, detail=f"Rodada id {body.round_id} nao encontrada")

    if round_obj.status not in ("finished", "locked"):
        raise HTTPException(
            status_code=409,
            detail=(
                f"Rodada '{round_obj.name}' deve estar em status 'finished' ou 'locked' "
                f"para calcular pontuacao. Status atual: {round_obj.status}"
            ),
        )

    # 1. Garantir que todos os PlayerScores da rodada tenham total_points calculados
    player_scores = session.exec(
        select(PlayerScore).where(PlayerScore.round_id == body.round_id)
    ).all()

    for ps in player_scores:
        player = session.get(Player, ps.player_id)
        if not player:
            continue
        ps.total_points = _recalculate_player_score(ps, player.position)
        session.add(ps)

    session.commit()

    # Montar mapa player_id -> PlayerScore para uso no calculo dos times
    score_map: dict[int, PlayerScore] = {ps.player_id: ps for ps in player_scores}

    # 2. Calcular pontos de cada time da rodada
    teams = session.exec(
        select(Team).where(Team.round_id == body.round_id)
    ).all()

    teams_calculated = 0

    for team in teams:
        team_players = session.exec(
            select(TeamPlayer).where(TeamPlayer.team_id == team.id)
        ).all()

        starters = [tp for tp in team_players if tp.is_starter]
        reserves = [tp for tp in team_players if not tp.is_starter]

        # Indice de reservas por posicao: posicao -> TeamPlayer
        reserve_by_pos: dict[str, TeamPlayer] = {}
        for tp in reserves:
            reserve_by_pos[tp.position_in_team] = tp

        team_total = 0.0

        for tp in starters:
            ps = score_map.get(tp.player_id)

            if ps and ps.played:
                # Titular jogou — contar seus pontos
                pts = ps.total_points
                # Bonus de capitao: dobrar os pontos do titular
                if tp.player_id == team.captain_id:
                    pts *= 2
                team_total += pts
            else:
                # Titular nao jogou — tentar substituir pelo reserva da mesma posicao
                reserve_tp = reserve_by_pos.get(tp.position_in_team)
                if reserve_tp:
                    reserve_ps = score_map.get(reserve_tp.player_id)
                    if reserve_ps and reserve_ps.played:
                        # Reserva entra SEM bonus de capitao
                        team_total += reserve_ps.total_points
                    # Se reserva tambem nao jogou: posicao pontua 0
                # Se nao tem reserva da posicao: posicao pontua 0

        team.total_points = team_total
        session.add(team)
        teams_calculated += 1

    # 3. Marcar rodada como finished
    round_obj.status = "finished"
    session.add(round_obj)
    session.commit()

    # 4. Determinar top scorer (entre PlayerScores da rodada)
    top_scorer: Optional[TopScorer] = None
    if player_scores:
        best_ps = max(player_scores, key=lambda ps: ps.total_points)
        best_player = session.get(Player, best_ps.player_id)
        if best_player:
            top_scorer = TopScorer(
                player_name=best_player.name,
                points=best_ps.total_points,
            )

    return CalculateResponse(
        round_id=body.round_id,
        teams_calculated=teams_calculated,
        top_scorer=top_scorer,
    )


# ---------------------------------------------------------------------------
# POST /scoring/update-prices
# ---------------------------------------------------------------------------

@router.post("/update-prices", response_model=UpdatePricesResponse)
def update_prices(
    body: UpdatePricesRequest,
    session: Session = Depends(get_session),
) -> UpdatePricesResponse:
    round_obj = session.get(Round, body.round_id)
    if not round_obj:
        raise HTTPException(status_code=404, detail=f"Rodada id {body.round_id} nao encontrada")

    if round_obj.status != "finished":
        raise HTTPException(
            status_code=409,
            detail=f"Rodada deve estar 'finished' para atualizar precos. Status atual: {round_obj.status}",
        )

    # Jogadores que jogaram na rodada
    played_scores = session.exec(
        select(PlayerScore).where(
            PlayerScore.round_id == body.round_id,
            PlayerScore.played == True,
        )
    ).all()

    if not played_scores:
        return UpdatePricesResponse(
            round_id=body.round_id,
            players_updated=0,
            average_points=0.0,
            biggest_rise=None,
            biggest_drop=None,
        )

    avg_pts = sum(ps.total_points for ps in played_scores) / len(played_scores)

    biggest_rise: Optional[PriceChange] = None
    biggest_drop: Optional[PriceChange] = None
    players_updated = 0

    for ps in played_scores:
        player = session.get(Player, ps.player_id)
        if not player:
            continue

        old_price = player.current_price
        diff = ps.total_points - avg_pts

        if diff > 0:
            new_price = old_price + 0.1 * diff
        else:
            new_price = old_price - 0.1 * abs(diff)

        new_price = max(1.0, new_price)
        delta = new_price - old_price

        player.current_price = new_price
        session.add(player)
        players_updated += 1

        change = PriceChange(
            player_name=player.name,
            old_price=old_price,
            new_price=new_price,
            delta=delta,
        )

        if biggest_rise is None or delta > biggest_rise.delta:
            biggest_rise = change
        if biggest_drop is None or delta < biggest_drop.delta:
            biggest_drop = change

    session.commit()

    return UpdatePricesResponse(
        round_id=body.round_id,
        players_updated=players_updated,
        average_points=avg_pts,
        biggest_rise=biggest_rise,
        biggest_drop=biggest_drop,
    )


# ---------------------------------------------------------------------------
# GET /ranking
# ---------------------------------------------------------------------------

@router_ranking.get("/ranking", response_model=RankingResponse)
def get_ranking(
    page: int = 1,
    per_page: int = 20,
    session: Session = Depends(get_session),
) -> RankingResponse:
    # Buscar todos os times com pontuacao calculada
    all_teams = session.exec(select(Team)).all()

    # Agregar pontos por user_id
    points_by_user: dict[int, float] = {}
    for team in all_teams:
        if team.total_points is not None:
            uid = team.user_id
            points_by_user[uid] = points_by_user.get(uid, 0.0) + team.total_points

    if not points_by_user:
        return RankingResponse(
            ranking=[],
            total_participants=0,
            page=page,
            per_page=per_page,
        )

    # Ordenar por pontuacao decrescente
    sorted_users = sorted(points_by_user.items(), key=lambda x: x[1], reverse=True)
    total_participants = len(sorted_users)

    # Paginacao
    start = (page - 1) * per_page
    end = start + per_page
    page_users = sorted_users[start:end]

    ranking: list[RankingEntry] = []
    for idx, (uid, pts) in enumerate(page_users):
        global_position = start + idx + 1
        user = session.get(User, uid)
        user_name = user.name if user else f"User {uid}"

        ranking.append(
            RankingEntry(
                position=global_position,
                user_id=uid,
                user_name=user_name,
                total_points=pts,
                variation=0,
            )
        )

    return RankingResponse(
        ranking=ranking,
        total_participants=total_participants,
        page=page,
        per_page=per_page,
    )
