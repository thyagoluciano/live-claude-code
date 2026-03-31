"""
Testes para o router de leagues.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models import League, LeagueMember, Player, Round, Team, TeamPlayer, User


# ---------------------------------------------------------------------------
# Helpers de criacao de dados
# ---------------------------------------------------------------------------


def _create_user(session: Session, name: str = "Torcedor Test", email: str = "test@test.com") -> User:
    user = User(name=name, email=email)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def _create_league(session: Session, name: str, owner_id: int, code: str = "ABC123") -> League:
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


def _create_round(session: Session, number: int = 1, status: str = "finished") -> Round:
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


def _create_player(session: Session, name: str, position: str, price: float = 5.0) -> Player:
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


def _create_team_with_points(
    session: Session,
    user: User,
    round_obj: Round,
    total_points: float,
    suffix: str = "",
) -> Team:
    """Cria um time com pontuacao ja definida (simulando calculo feito)."""
    # Criar jogadores minimos para o time
    gk = _create_player(session, f"GK{suffix}", "GK")
    team = Team(
        name=f"Time {user.name}{suffix}",
        user_id=user.id,
        round_id=round_obj.id,
        captain_id=gk.id,
        total_cost=55.0,
        total_points=total_points,
    )
    session.add(team)
    session.commit()
    session.refresh(team)
    return team


# ---------------------------------------------------------------------------
# Testes de criacao de liga
# ---------------------------------------------------------------------------


class TestCreateLeague:
    def test_create_league_returns_code(self, client: TestClient, session: Session):
        """Criacao de liga deve retornar um codigo de 6 caracteres alfanumericos."""
        user = _create_user(session)

        resp = client.post(
            "/leagues",
            json={"name": "Liga dos Amigos"},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 201
        data = resp.json()
        assert "code" in data
        code = data["code"]
        assert len(code) == 6
        assert code.isalnum()
        assert code == code.upper()

    def test_create_league_owner_is_member(self, client: TestClient, session: Session):
        """O dono da liga deve ser adicionado automaticamente como membro."""
        user = _create_user(session)

        resp = client.post(
            "/leagues",
            json={"name": "Liga dos Amigos"},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 201
        data = resp.json()
        assert data["owner_id"] == user.id
        assert data["members_count"] == 1

    def test_create_league_returns_correct_fields(self, client: TestClient, session: Session):
        """Resposta de criacao deve conter todos os campos obrigatorios."""
        user = _create_user(session)

        resp = client.post(
            "/leagues",
            json={"name": "Minha Liga"},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Minha Liga"
        assert data["id"] is not None
        assert data["owner_id"] == user.id

    def test_create_league_user_not_found(self, client: TestClient, session: Session):
        """Criar liga com usuario inexistente deve retornar 404."""
        resp = client.post(
            "/leagues",
            json={"name": "Liga Fantasma"},
            headers={"X-User-Id": "9999"},
        )
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Testes de entrada em liga
# ---------------------------------------------------------------------------


class TestJoinLeague:
    def test_join_league_by_code(self, client: TestClient, session: Session):
        """Usuario deve conseguir entrar em liga com codigo valido."""
        owner = _create_user(session, name="Dono", email="dono@test.com")
        joiner = _create_user(session, name="Entrante", email="entrante@test.com")
        league = _create_league(session, name="Liga Aberta", owner_id=owner.id, code="OPEN01")
        _add_member(session, league.id, owner.id)

        resp = client.post(
            "/leagues/join",
            json={"code": "OPEN01"},
            headers={"X-User-Id": str(joiner.id)},
        )

        assert resp.status_code == 200
        data = resp.json()
        assert data["league_id"] == league.id
        assert data["league_name"] == "Liga Aberta"
        assert data["members_count"] == 2

    def test_join_league_invalid_code(self, client: TestClient, session: Session):
        """Codigo invalido deve retornar 404 com mensagem correta."""
        user = _create_user(session)

        resp = client.post(
            "/leagues/join",
            json={"code": "XXXYYY"},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 404
        assert "Liga nao encontrada com o codigo informado" in resp.json()["detail"]

    def test_join_league_duplicate(self, client: TestClient, session: Session):
        """Usuario que ja e membro deve receber 409."""
        user = _create_user(session)
        league = _create_league(session, name="Liga Dupla", owner_id=user.id, code="DUPL01")
        _add_member(session, league.id, user.id)

        resp = client.post(
            "/leagues/join",
            json={"code": "DUPL01"},
            headers={"X-User-Id": str(user.id)},
        )

        assert resp.status_code == 409
        assert "Voce ja participa desta liga" in resp.json()["detail"]


# ---------------------------------------------------------------------------
# Testes de ligas do usuario
# ---------------------------------------------------------------------------


class TestGetMyLeagues:
    def test_get_my_leagues(self, client: TestClient, session: Session):
        """Deve retornar todas as ligas em que o usuario e membro."""
        user = _create_user(session)
        league1 = _create_league(session, name="Liga 1", owner_id=user.id, code="LG0001")
        league2 = _create_league(session, name="Liga 2", owner_id=user.id, code="LG0002")
        _add_member(session, league1.id, user.id)
        _add_member(session, league2.id, user.id)

        resp = client.get("/leagues/my", headers={"X-User-Id": str(user.id)})

        assert resp.status_code == 200
        data = resp.json()
        assert len(data["leagues"]) == 2
        names = {lg["name"] for lg in data["leagues"]}
        assert names == {"Liga 1", "Liga 2"}

    def test_get_my_leagues_empty(self, client: TestClient, session: Session):
        """Usuario sem ligas deve retornar lista vazia."""
        user = _create_user(session)

        resp = client.get("/leagues/my", headers={"X-User-Id": str(user.id)})

        assert resp.status_code == 200
        data = resp.json()
        assert data["leagues"] == []

    def test_get_my_leagues_has_my_position(self, client: TestClient, session: Session):
        """Cada liga retornada deve conter o campo my_position."""
        user = _create_user(session)
        league = _create_league(session, name="Liga Pos", owner_id=user.id, code="LGPOS1")
        _add_member(session, league.id, user.id)

        resp = client.get("/leagues/my", headers={"X-User-Id": str(user.id)})

        assert resp.status_code == 200
        data = resp.json()
        assert len(data["leagues"]) == 1
        assert "my_position" in data["leagues"][0]
        assert data["leagues"][0]["my_position"] == 1


# ---------------------------------------------------------------------------
# Testes de ranking de liga
# ---------------------------------------------------------------------------


class TestGetLeagueRanking:
    def test_get_league_ranking(self, client: TestClient, session: Session):
        """Ranking deve listar membros ordenados por pontos decrescentes."""
        owner = _create_user(session, name="Joao", email="joao@test.com")
        member2 = _create_user(session, name="Maria", email="maria@test.com")
        league = _create_league(session, name="Liga Ranking", owner_id=owner.id, code="RANK01")
        _add_member(session, league.id, owner.id)
        _add_member(session, league.id, member2.id)

        round_obj = _create_round(session)
        _create_team_with_points(session, owner, round_obj, total_points=130.0, suffix="_owner")
        _create_team_with_points(session, member2, round_obj, total_points=90.0, suffix="_m2")

        resp = client.get(f"/leagues/{league.id}/ranking")

        assert resp.status_code == 200
        data = resp.json()
        assert data["league_id"] == league.id
        assert data["league_name"] == "Liga Ranking"
        assert len(data["ranking"]) == 2

        # Primeiro lugar deve ser quem tem mais pontos
        assert data["ranking"][0]["user_id"] == owner.id
        assert data["ranking"][0]["total_points"] == 130.0
        assert data["ranking"][0]["position"] == 1

        assert data["ranking"][1]["user_id"] == member2.id
        assert data["ranking"][1]["total_points"] == 90.0
        assert data["ranking"][1]["position"] == 2

    def test_get_league_ranking_not_found(self, client: TestClient, session: Session):
        """Liga inexistente deve retornar 404."""
        resp = client.get("/leagues/9999/ranking")
        assert resp.status_code == 404

    def test_get_league_ranking_has_joker_field(self, client: TestClient, session: Session):
        """Cada entrada do ranking deve ter o campo total_points_with_joker."""
        user = _create_user(session)
        league = _create_league(session, name="Liga Joker", owner_id=user.id, code="JOKR01")
        _add_member(session, league.id, user.id)

        resp = client.get(f"/leagues/{league.id}/ranking")

        assert resp.status_code == 200
        data = resp.json()
        assert len(data["ranking"]) == 1
        entry = data["ranking"][0]
        assert "total_points_with_joker" in entry
        # Sem joker ativo, deve ser igual ao total_points
        assert entry["total_points_with_joker"] == entry["total_points"]

    def test_league_ranking_separate_from_general(self, client: TestClient, session: Session):
        """Usuario em duas ligas tem rankings independentes entre si."""
        user_a = _create_user(session, name="UserA", email="a@test.com")
        user_b = _create_user(session, name="UserB", email="b@test.com")
        user_c = _create_user(session, name="UserC", email="c@test.com")

        # Liga 1: user_a e user_b
        league1 = _create_league(session, name="Liga 1", owner_id=user_a.id, code="LIG001")
        _add_member(session, league1.id, user_a.id)
        _add_member(session, league1.id, user_b.id)

        # Liga 2: user_a e user_c
        league2 = _create_league(session, name="Liga 2", owner_id=user_a.id, code="LIG002")
        _add_member(session, league2.id, user_a.id)
        _add_member(session, league2.id, user_c.id)

        round_obj = _create_round(session)
        _create_team_with_points(session, user_a, round_obj, total_points=100.0, suffix="_a")
        _create_team_with_points(session, user_b, round_obj, total_points=150.0, suffix="_b")
        _create_team_with_points(session, user_c, round_obj, total_points=200.0, suffix="_c")

        # Ranking da Liga 1: user_b (150) > user_a (100)
        resp1 = client.get(f"/leagues/{league1.id}/ranking")
        assert resp1.status_code == 200
        data1 = resp1.json()
        assert len(data1["ranking"]) == 2
        assert data1["ranking"][0]["user_id"] == user_b.id
        assert data1["ranking"][1]["user_id"] == user_a.id

        # Ranking da Liga 2: user_c (200) > user_a (100) — user_b nao aparece
        resp2 = client.get(f"/leagues/{league2.id}/ranking")
        assert resp2.status_code == 200
        data2 = resp2.json()
        assert len(data2["ranking"]) == 2
        assert data2["ranking"][0]["user_id"] == user_c.id
        assert data2["ranking"][1]["user_id"] == user_a.id

        # user_c nao deve aparecer no ranking da liga 1
        user_ids_league1 = {e["user_id"] for e in data1["ranking"]}
        assert user_c.id not in user_ids_league1
