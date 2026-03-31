"""
Testes para o router de teams.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models import Player, Round, Team, TeamPlayer, User


def _create_user(session: Session, name: str = "Torcedor Test", email: str = "test@test.com") -> User:
    user = User(name=name, email=email)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def _create_open_round(session: Session) -> Round:
    round_obj = Round(
        number=4,
        name="Oitavas de Final",
        status="open",
        start_date="2026-06-28",
        end_date="2026-07-02",
    )
    session.add(round_obj)
    session.commit()
    session.refresh(round_obj)
    return round_obj


def _create_finished_round(session: Session) -> Round:
    round_obj = Round(
        number=1,
        name="Fase de Grupos - 1a Rodada",
        status="finished",
        start_date="2026-06-11",
        end_date="2026-06-14",
    )
    session.add(round_obj)
    session.commit()
    session.refresh(round_obj)
    return round_obj


def _create_players(session: Session) -> dict[str, list[Player]]:
    """Cria jogadores baratos para compor times dentro do budget."""
    data = [
        # GKs
        ("GK1", "GK", "Brasil", 5.0),
        ("GK2", "GK", "Argentina", 5.0),
        # DEFs
        ("DEF1", "DEF", "Brasil", 5.0),
        ("DEF2", "DEF", "Brasil", 5.0),
        ("DEF3", "DEF", "Brasil", 5.0),
        ("DEF4", "DEF", "Brasil", 5.0),
        ("DEF5", "DEF", "Argentina", 5.0),
        # MIDs
        ("MID1", "MID", "Brasil", 5.0),
        ("MID2", "MID", "Brasil", 5.0),
        ("MID3", "MID", "Brasil", 5.0),
        ("MID4", "MID", "Argentina", 5.0),
        # FWDs
        ("FWD1", "FWD", "Brasil", 5.0),
        ("FWD2", "FWD", "Brasil", 5.0),
        ("FWD3", "FWD", "Brasil", 5.0),
        ("FWD4", "FWD", "Argentina", 5.0),
    ]
    by_pos: dict[str, list[Player]] = {"GK": [], "DEF": [], "MID": [], "FWD": []}
    for name, pos, country, price in data:
        p = Player(name=name, position=pos, country=country, base_price=price, current_price=price)
        session.add(p)
        by_pos[pos].append(p)
    session.commit()
    for pos_list in by_pos.values():
        for p in pos_list:
            session.refresh(p)
    return by_pos


def _valid_team_body(players: dict[str, list[Player]], round_id: int, name: str = "Meu Time") -> dict:
    """Monta payload válido: 1GK 4DEF 3MID 3FWD + 4 reservas, total = 15 * 5 = $75M."""
    starters = (
        [players["GK"][0].id]
        + [p.id for p in players["DEF"][:4]]
        + [p.id for p in players["MID"][:3]]
        + [p.id for p in players["FWD"][:3]]
    )
    return {
        "name": name,
        "round_id": round_id,
        "captain_id": starters[0],
        "starters": starters,
        "reserves": {
            "GK": players["GK"][1].id,
            "DEF": players["DEF"][4].id,
            "MID": players["MID"][3].id,
            "FWD": players["FWD"][3].id,
        },
    }


class TestCreateTeam:
    def test_create_team_valid(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        body = _valid_team_body(players, round_obj.id)
        response = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Meu Time"
        assert data["user_id"] == user.id
        assert data["round_id"] == round_obj.id
        assert len(data["players"]) == 15  # 11 titulares + 4 reservas
        starters = [p for p in data["players"] if p["is_starter"]]
        assert len(starters) == 11

    def test_create_team_invalid_formation(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        # Criar um terceiro GK para usar como substituto sem gerar duplicata
        extra_gk = Player(name="GK3", position="GK", country="Brasil", base_price=5.0, current_price=5.0)
        session.add(extra_gk)
        session.commit()
        session.refresh(extra_gk)

        body = _valid_team_body(players, round_obj.id)
        # Substituir DEF1 por GK3 — formacao fica 2GK 3DEF 3MID 3FWD (invalida)
        body["starters"][1] = extra_gk.id

        response = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert response.status_code == 400
        assert "Formacao invalida" in response.json()["detail"]

    def test_create_team_budget_exceeded(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        # Criar jogadores muito caros
        expensive = []
        for i, (pos, count) in enumerate([("GK", 2), ("DEF", 5), ("MID", 4), ("FWD", 4)]):
            for j in range(count):
                p = Player(
                    name=f"Caro{pos}{j}",
                    position=pos,
                    country="Brasil",
                    base_price=12.0,
                    current_price=12.0,
                )
                session.add(p)
                expensive.append(p)
        session.commit()
        for p in expensive:
            session.refresh(p)

        # Montar time caro: 15 * 12 = $180M > $100M
        by_pos: dict[str, list] = {"GK": [], "DEF": [], "MID": [], "FWD": []}
        for p in expensive:
            by_pos[p.position].append(p)

        body = _valid_team_body(by_pos, round_obj.id)
        response = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert response.status_code == 400
        assert "Orcamento excedido" in response.json()["detail"]

    def test_create_team_duplicate_player(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        body = _valid_team_body(players, round_obj.id)
        # Duplicar DEF1 no lugar de DEF2 — mesma posicao para nao alterar a formacao
        # starters: [GK1, DEF1, DEF2, DEF3, DEF4, MID1, MID2, MID3, FWD1, FWD2, FWD3]
        # indices:   0     1     2     3     4     5     6     7     8     9     10
        body["starters"][2] = body["starters"][1]  # DEF2 = DEF1 (duplicado)

        response = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert response.status_code == 400
        assert "Jogador duplicado no time" in response.json()["detail"]

    def test_create_team_captain_not_in_starters(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        body = _valid_team_body(players, round_obj.id)
        # Capitao eh um reserva, nao titular
        body["captain_id"] = players["GK"][1].id

        response = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert response.status_code == 400
        detail = response.json()["detail"]
        assert "Capitao" in detail
        assert "nao esta entre os titulares" in detail

    def test_create_team_round_not_open(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_finished_round(session)
        players = _create_players(session)

        body = _valid_team_body(players, round_obj.id)
        response = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert response.status_code == 409
        assert "nao esta aberta" in response.json()["detail"]

    def test_create_team_wrong_number_of_starters(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        body = _valid_team_body(players, round_obj.id)
        # Remover um titular
        body["starters"] = body["starters"][:10]

        response = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert response.status_code == 400
        assert "11 titulares" in response.json()["detail"]


class TestGetTeam:
    def test_get_team_by_id(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        body = _valid_team_body(players, round_obj.id)
        create_resp = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert create_resp.status_code == 201
        team_id = create_resp.json()["id"]

        response = client.get(f"/teams/{team_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == team_id
        assert len(data["players"]) == 15

    def test_get_team_not_found(self, client: TestClient, session: Session):
        response = client.get("/teams/9999")
        assert response.status_code == 404

    def test_get_my_current_team(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        body = _valid_team_body(players, round_obj.id)
        create_resp = client.post(
            "/teams",
            json=body,
            headers={"X-User-Id": str(user.id)},
        )
        assert create_resp.status_code == 201

        response = client.get("/teams/my/current", headers={"X-User-Id": str(user.id)})
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == user.id
        assert data["round_id"] == round_obj.id

    def test_get_my_current_team_no_active_round(self, client: TestClient, session: Session):
        user = _create_user(session)
        # Sem rodada ativa
        response = client.get("/teams/my/current", headers={"X-User-Id": str(user.id)})
        assert response.status_code == 404

    def test_get_my_current_team_no_team(self, client: TestClient, session: Session):
        user = _create_user(session)
        _create_open_round(session)
        # Rodada ativa, mas sem time escalado
        response = client.get("/teams/my/current", headers={"X-User-Id": str(user.id)})
        assert response.status_code == 404

    def test_update_team_replaces_old(self, client: TestClient, session: Session):
        """Criar novo time na mesma rodada substitui o anterior."""
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        # Primeiro time
        body = _valid_team_body(players, round_obj.id, name="Time Original")
        resp1 = client.post("/teams", json=body, headers={"X-User-Id": str(user.id)})
        assert resp1.status_code == 201

        # Segundo time na mesma rodada
        body2 = _valid_team_body(players, round_obj.id, name="Time Atualizado")
        resp2 = client.post("/teams", json=body2, headers={"X-User-Id": str(user.id)})
        assert resp2.status_code == 201

        # Deve haver apenas um time do usuario nessa rodada
        history_resp = client.get("/teams/my/history", headers={"X-User-Id": str(user.id)})
        assert history_resp.status_code == 200
        teams_in_round = [t for t in history_resp.json() if t["round_id"] == round_obj.id]
        assert len(teams_in_round) == 1

        # Time atual deve ser o novo
        current_resp = client.get("/teams/my/current", headers={"X-User-Id": str(user.id)})
        assert current_resp.status_code == 200
        assert current_resp.json()["name"] == "Time Atualizado"

    def test_get_my_history(self, client: TestClient, session: Session):
        user = _create_user(session)
        round_obj = _create_open_round(session)
        players = _create_players(session)

        body = _valid_team_body(players, round_obj.id)
        client.post("/teams", json=body, headers={"X-User-Id": str(user.id)})

        response = client.get("/teams/my/history", headers={"X-User-Id": str(user.id)})
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["user_id"] == user.id
