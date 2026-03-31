"""
Testes para a funcionalidade de Coringa (Joker) — Wave 6.

Cobre:
- POST /leagues/{league_id}/joker
- Impacto no GET /leagues/{league_id}/ranking (total_points_with_joker)
- Ranking geral (/ranking) nao inclui pontos do joker
"""
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models import (
    Joker,
    League,
    LeagueMember,
    Player,
    PlayerScore,
    Round,
    Team,
    TeamPlayer,
    User,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _create_user(session: Session, name: str = "Torcedor", email: str = "t@test.com") -> User:
    user = User(name=name, email=email)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def _create_round(session: Session, number: int = 1, status: str = "open") -> Round:
    round_obj = Round(
        number=number,
        name=f"Rodada {number}",
        status=status,
        start_date="2026-06-11",
        end_date="2026-06-14",
    )
    session.add(round_obj)
    session.commit()
    session.refresh(round_obj)
    return round_obj


def _create_player(
    session: Session,
    name: str,
    position: str = "FWD",
    price: float = 5.0,
) -> Player:
    player = Player(
        name=name,
        position=position,
        country="Brasil",
        base_price=price,
        current_price=price,
    )
    session.add(player)
    session.commit()
    session.refresh(player)
    return player


def _create_league(
    session: Session,
    name: str,
    owner_id: int,
    code: str = "TST001",
) -> League:
    league = League(name=name, code=code, owner_id=owner_id)
    session.add(league)
    session.commit()
    session.refresh(league)
    return league


def _add_member(session: Session, league_id: int, user_id: int) -> LeagueMember:
    member = LeagueMember(league_id=league_id, user_id=user_id)
    session.add(member)
    session.commit()
    session.refresh(member)
    return member


def _create_player_score(
    session: Session,
    player: Player,
    round_obj: Round,
    played: bool = True,
    total_points: float = 0.0,
) -> PlayerScore:
    ps = PlayerScore(
        player_id=player.id,
        round_id=round_obj.id,
        played=played,
        total_points=total_points,
    )
    session.add(ps)
    session.commit()
    session.refresh(ps)
    return ps


def _create_team(
    session: Session,
    user: User,
    round_obj: Round,
    starters: list[Player],
    reserves: list[Player],
    captain: Player,
    total_points: float = 0.0,
) -> Team:
    """Cria um time com titulares e reservas."""
    total_cost = sum(p.current_price for p in starters + reserves)
    team = Team(
        name=f"Time de {user.name}",
        user_id=user.id,
        round_id=round_obj.id,
        captain_id=captain.id,
        total_cost=total_cost,
        total_points=total_points,
    )
    session.add(team)
    session.commit()
    session.refresh(team)

    for player in starters:
        tp = TeamPlayer(
            team_id=team.id,
            player_id=player.id,
            is_starter=True,
            position_in_team=player.position,
        )
        session.add(tp)

    for player in reserves:
        tp = TeamPlayer(
            team_id=team.id,
            player_id=player.id,
            is_starter=False,
            position_in_team=player.position,
        )
        session.add(tp)

    session.commit()
    session.refresh(team)
    return team


def _create_joker(
    session: Session,
    league_id: int,
    user_id: int,
    round_id: int,
    player_id: int,
) -> Joker:
    joker = Joker(
        league_id=league_id,
        user_id=user_id,
        round_id=round_id,
        player_id=player_id,
    )
    session.add(joker)
    session.commit()
    session.refresh(joker)
    return joker


# ---------------------------------------------------------------------------
# Testes do endpoint POST /leagues/{league_id}/joker
# ---------------------------------------------------------------------------


class TestJokerEndpoint:
    def test_joker_set_success(self, client: TestClient, session: Session):
        """Usuario membro deve conseguir definir o coringa com sucesso."""
        user = _create_user(session)
        league = _create_league(session, "Liga Joker", owner_id=user.id)
        _add_member(session, league.id, user.id)
        round_obj = _create_round(session, status="open")
        joker_player = _create_player(session, "Mbappé", position="FWD")

        resp = client.post(
            f"/leagues/{league.id}/joker",
            json={"round_id": round_obj.id, "player_id": joker_player.id},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 200
        data = resp.json()
        assert data["league_id"] == league.id
        assert data["round_id"] == round_obj.id
        assert data["joker_player"]["id"] == joker_player.id
        assert data["joker_player"]["name"] == "Mbappé"
        assert data["joker_player"]["position"] == "FWD"

    def test_joker_update_replaces_previous(self, client: TestClient, session: Session):
        """Definir coringa novamente para mesma rodada deve atualizar o anterior."""
        user = _create_user(session)
        league = _create_league(session, "Liga Update", owner_id=user.id)
        _add_member(session, league.id, user.id)
        round_obj = _create_round(session, status="open")
        p1 = _create_player(session, "Jogador 1", position="MID")
        p2 = _create_player(session, "Jogador 2", position="FWD")

        # Definir coringa p1
        client.post(
            f"/leagues/{league.id}/joker",
            json={"round_id": round_obj.id, "player_id": p1.id},
            headers={"X-User-Id": str(user.id)},
        )

        # Redefinir para p2
        resp = client.post(
            f"/leagues/{league.id}/joker",
            json={"round_id": round_obj.id, "player_id": p2.id},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 200
        assert resp.json()["joker_player"]["id"] == p2.id

        # Deve existir apenas um joker para este trio (league, user, round)
        jokers = session.exec(
            session.query(Joker).where(  # type: ignore[attr-defined]
                Joker.league_id == league.id,
                Joker.user_id == user.id,
                Joker.round_id == round_obj.id,
            ) if False else  # fallback para select
            __import__("sqlmodel", fromlist=["select"]).select(Joker).where(
                Joker.league_id == league.id,
                Joker.user_id == user.id,
                Joker.round_id == round_obj.id,
            )
        ).all()
        assert len(jokers) == 1
        assert jokers[0].player_id == p2.id

    def test_joker_non_member_forbidden(self, client: TestClient, session: Session):
        """Usuario que nao e membro da liga deve receber 403."""
        owner = _create_user(session, name="Dono", email="dono@test.com")
        outsider = _create_user(session, name="Fora", email="fora@test.com")
        league = _create_league(session, "Liga Fechada", owner_id=owner.id, code="FCHD01")
        _add_member(session, league.id, owner.id)
        round_obj = _create_round(session, status="open")
        player = _create_player(session, "Qualquer")

        resp = client.post(
            f"/leagues/{league.id}/joker",
            json={"round_id": round_obj.id, "player_id": player.id},
            headers={"X-User-Id": str(outsider.id)},
        )

        assert resp.status_code == 403

    def test_joker_round_not_open_rejected(self, client: TestClient, session: Session):
        """Rodada que nao esta 'open' deve retornar 400."""
        user = _create_user(session)
        league = _create_league(session, "Liga Status", owner_id=user.id)
        _add_member(session, league.id, user.id)
        round_obj = _create_round(session, status="finished")
        player = _create_player(session, "Qualquer")

        resp = client.post(
            f"/leagues/{league.id}/joker",
            json={"round_id": round_obj.id, "player_id": player.id},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 400
        assert "open" in resp.json()["detail"]

    def test_joker_player_not_found(self, client: TestClient, session: Session):
        """Jogador inexistente deve retornar 404."""
        user = _create_user(session)
        league = _create_league(session, "Liga 404", owner_id=user.id)
        _add_member(session, league.id, user.id)
        round_obj = _create_round(session, status="open")

        resp = client.post(
            f"/leagues/{league.id}/joker",
            json={"round_id": round_obj.id, "player_id": 9999},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 404

    def test_joker_league_not_found(self, client: TestClient, session: Session):
        """Liga inexistente deve retornar 404."""
        user = _create_user(session)
        round_obj = _create_round(session, status="open")
        player = _create_player(session, "Qualquer")

        resp = client.post(
            "/leagues/9999/joker",
            json={"round_id": round_obj.id, "player_id": player.id},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Testes de logica do coringa no ranking da liga
# ---------------------------------------------------------------------------


class TestJokerRankingLogic:
    def test_joker_replaces_absent_starter(self, client: TestClient, session: Session):
        """Coringa entra no lugar do titular ausente e adiciona seus pontos ao time."""
        user = _create_user(session)
        league = _create_league(session, "Liga Coringa", owner_id=user.id)
        _add_member(session, league.id, user.id)

        # Usar rodada com status finished para o time ter pontuacao calculada
        round_obj = _create_round(session, status="finished")

        # Titular FWD que nao jogou
        starter_absent = _create_player(session, "Titular Ausente", position="FWD")
        # Coringa FWD que jogou com 8 pontos
        joker_player = _create_player(session, "Coringa FWD", position="FWD")
        # GK obrigatorio para time
        gk = _create_player(session, "GK Time", position="GK")

        # Time: titular ausente + GK; sem reserva FWD
        # total_points pre-calculado: GK_capitao(5pts)*2=10, FWD_ausente=0 → total=10
        # (simula que /scoring/calculate ja foi chamado com GK capitao dobrando os pontos)
        team = _create_team(
            session, user, round_obj,
            starters=[starter_absent, gk],
            reserves=[],
            captain=gk,
            total_points=10.0,  # GK capitao (5pts * 2 = 10), titular ausente = 0
        )

        # PlayerScores
        _create_player_score(session, starter_absent, round_obj, played=False, total_points=0.0)
        _create_player_score(session, joker_player, round_obj, played=True, total_points=8.0)
        _create_player_score(session, gk, round_obj, played=True, total_points=5.0)

        # Definir coringa via sessao direta (rodada esta finished, nao open)
        _create_joker(session, league.id, user.id, round_obj.id, joker_player.id)

        resp = client.get(f"/leagues/{league.id}/ranking")
        assert resp.status_code == 200
        data = resp.json()
        ranking = data["ranking"]
        assert len(ranking) == 1

        entry = ranking[0]
        # total_points base = team.total_points = 10.0 (pre-calculado)
        assert entry["total_points"] == 10.0
        # total_points_with_joker: recalcula o time com joker
        # GK_capitao: 5*2=10, FWD_ausente → coringa entra com 8pts → total = 18
        assert entry["total_points_with_joker"] == 18.0

    def test_joker_priority_over_reserve(self, client: TestClient, session: Session):
        """Coringa tem prioridade sobre a reserva de posicao quando o titular esta ausente."""
        user = _create_user(session)
        league = _create_league(session, "Liga Prioridade", owner_id=user.id, code="PRIO01")
        _add_member(session, league.id, user.id)

        round_obj = _create_round(session, status="finished")

        starter_absent = _create_player(session, "Titular Ausente", position="MID")
        reserve_mid = _create_player(session, "Reserva MID", position="MID")
        joker_mid = _create_player(session, "Coringa MID", position="MID")
        gk = _create_player(session, "GK", position="GK")

        team = _create_team(
            session, user, round_obj,
            starters=[starter_absent, gk],
            reserves=[reserve_mid],
            captain=gk,
            total_points=0.0,
        )

        _create_player_score(session, starter_absent, round_obj, played=False, total_points=0.0)
        _create_player_score(session, reserve_mid, round_obj, played=True, total_points=4.0)
        _create_player_score(session, joker_mid, round_obj, played=True, total_points=10.0)
        _create_player_score(session, gk, round_obj, played=True, total_points=0.0)

        # Coringa definido para este usuario nesta liga/rodada
        _create_joker(session, league.id, user.id, round_obj.id, joker_mid.id)

        resp = client.get(f"/leagues/{league.id}/ranking")
        assert resp.status_code == 200
        data = resp.json()
        entry = data["ranking"][0]

        # Sem joker: reserva entraria com 4pts. Com joker: coringa entra com 10pts
        # total_points base: GK(0) + reserva_mid(4) = 4 (ja que titular ausente e reserva jogou)
        # Mas _build_ranking usa team.total_points para base — que e 0.0 (calculado sem joker)
        # Para total_points_with_joker: coringa (10) > reserva (4) → usa coringa
        assert entry["total_points_with_joker"] == 10.0

    def test_joker_not_played_falls_back_to_reserve(self, client: TestClient, session: Session):
        """Se o coringa nao jogou, deve cair para a reserva da posicao normalmente."""
        user = _create_user(session)
        league = _create_league(session, "Liga Fallback", owner_id=user.id, code="FALL01")
        _add_member(session, league.id, user.id)

        round_obj = _create_round(session, status="finished")

        starter_absent = _create_player(session, "Titular Ausente 2", position="FWD")
        reserve_fwd = _create_player(session, "Reserva FWD 2", position="FWD")
        joker_fwd = _create_player(session, "Coringa Ausente FWD", position="FWD")
        gk = _create_player(session, "GK 2", position="GK")

        team = _create_team(
            session, user, round_obj,
            starters=[starter_absent, gk],
            reserves=[reserve_fwd],
            captain=gk,
            total_points=0.0,
        )

        _create_player_score(session, starter_absent, round_obj, played=False, total_points=0.0)
        _create_player_score(session, reserve_fwd, round_obj, played=True, total_points=6.0)
        _create_player_score(session, joker_fwd, round_obj, played=False, total_points=0.0)
        _create_player_score(session, gk, round_obj, played=True, total_points=0.0)

        _create_joker(session, league.id, user.id, round_obj.id, joker_fwd.id)

        resp = client.get(f"/leagues/{league.id}/ranking")
        assert resp.status_code == 200
        entry = resp.json()["ranking"][0]

        # Coringa nao jogou → reserva entra com 6 pts
        assert entry["total_points_with_joker"] == 6.0

    def test_joker_all_absent(self, client: TestClient, session: Session):
        """Titular + coringa + reserva todos ausentes → posicao pontua 0."""
        user = _create_user(session)
        league = _create_league(session, "Liga Todos Ausentes", owner_id=user.id, code="AUS001")
        _add_member(session, league.id, user.id)

        round_obj = _create_round(session, status="finished")

        starter_absent = _create_player(session, "Titular Ausente 3", position="DEF")
        reserve_def = _create_player(session, "Reserva DEF 3", position="DEF")
        joker_def = _create_player(session, "Coringa DEF Ausente", position="DEF")
        gk = _create_player(session, "GK 3", position="GK")

        team = _create_team(
            session, user, round_obj,
            starters=[starter_absent, gk],
            reserves=[reserve_def],
            captain=gk,
            total_points=0.0,
        )

        _create_player_score(session, starter_absent, round_obj, played=False, total_points=0.0)
        _create_player_score(session, reserve_def, round_obj, played=False, total_points=0.0)
        _create_player_score(session, joker_def, round_obj, played=False, total_points=0.0)
        _create_player_score(session, gk, round_obj, played=True, total_points=0.0)

        _create_joker(session, league.id, user.id, round_obj.id, joker_def.id)

        resp = client.get(f"/leagues/{league.id}/ranking")
        assert resp.status_code == 200
        entry = resp.json()["ranking"][0]

        # Nenhum jogou: GK(0) + DEF_ausente_sem_substituto(0) = 0
        assert entry["total_points_with_joker"] == 0.0

    def test_joker_only_in_league_ranking(self, client: TestClient, session: Session):
        """Ranking geral (/ranking) NAO deve incluir pontos do joker."""
        user = _create_user(session)
        league = _create_league(session, "Liga Isolada", owner_id=user.id, code="ISOL01")
        _add_member(session, league.id, user.id)

        round_obj = _create_round(session, status="finished")

        starter_absent = _create_player(session, "Titular Ausente 4", position="FWD")
        joker_player = _create_player(session, "Coringa Isolado", position="FWD")
        gk = _create_player(session, "GK 4", position="GK")

        # total_points ja calculado = 5 (apenas GK capitao jogou)
        team = _create_team(
            session, user, round_obj,
            starters=[starter_absent, gk],
            reserves=[],
            captain=gk,
            total_points=5.0,
        )

        _create_player_score(session, starter_absent, round_obj, played=False, total_points=0.0)
        _create_player_score(session, joker_player, round_obj, played=True, total_points=12.0)
        _create_player_score(session, gk, round_obj, played=True, total_points=5.0)

        _create_joker(session, league.id, user.id, round_obj.id, joker_player.id)

        # Ranking da liga: deve incluir joker
        resp_league = client.get(f"/leagues/{league.id}/ranking")
        assert resp_league.status_code == 200
        league_entry = resp_league.json()["ranking"][0]
        assert league_entry["total_points_with_joker"] > league_entry["total_points"]

        # Ranking geral: deve usar apenas total_points do time (sem joker)
        resp_general = client.get("/ranking")
        assert resp_general.status_code == 200
        general_data = resp_general.json()
        assert len(general_data["ranking"]) == 1
        # Ranking geral usa team.total_points que e 5.0 (sem joker)
        assert general_data["ranking"][0]["total_points"] == 5.0

    def test_joker_different_per_league(self, client: TestClient, session: Session):
        """Mesmo usuario pode ter joker diferente em cada liga."""
        user = _create_user(session)

        league1 = _create_league(session, "Liga A", owner_id=user.id, code="LIGA_A")
        league2 = _create_league(session, "Liga B", owner_id=user.id, code="LIGA_B")
        _add_member(session, league1.id, user.id)
        _add_member(session, league2.id, user.id)

        round_obj = _create_round(session, status="open")

        p1 = _create_player(session, "Coringa Liga A", position="MID")
        p2 = _create_player(session, "Coringa Liga B", position="FWD")

        # Definir joker diferente em cada liga
        resp1 = client.post(
            f"/leagues/{league1.id}/joker",
            json={"round_id": round_obj.id, "player_id": p1.id},
            headers={"X-User-Id": str(user.id)},
        )
        resp2 = client.post(
            f"/leagues/{league2.id}/joker",
            json={"round_id": round_obj.id, "player_id": p2.id},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp1.status_code == 200
        assert resp2.status_code == 200
        assert resp1.json()["joker_player"]["id"] == p1.id
        assert resp2.json()["joker_player"]["id"] == p2.id

        # Verificar no banco que existem dois jokers distintos
        from sqlmodel import select as sqlselect
        jokers = session.exec(
            sqlselect(Joker).where(
                Joker.user_id == user.id,
                Joker.round_id == round_obj.id,
            )
        ).all()
        assert len(jokers) == 2
        league_ids = {j.league_id for j in jokers}
        assert league1.id in league_ids
        assert league2.id in league_ids
