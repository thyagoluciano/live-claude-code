"""
Testes para o router de players.
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models import Player, Round, PlayerScore


def _create_players(session: Session) -> list[Player]:
    """Cria 32 jogadores de teste — mesma estrutura do players.json."""
    data = [
        # Brasil
        ("Alisson Becker", "GK", "Brasil", 9.5),
        ("Weverton", "GK", "Brasil", 5.0),
        ("Marquinhos", "DEF", "Brasil", 8.5),
        ("Eder Militao", "DEF", "Brasil", 7.5),
        ("Casemiro", "MID", "Brasil", 8.0),
        ("Raphinha", "MID", "Brasil", 9.0),
        ("Vinicius Jr", "FWD", "Brasil", 14.0),
        ("Rodrygo", "FWD", "Brasil", 11.0),
        # Argentina
        ("Dibu Martinez", "GK", "Argentina", 9.0),
        ("Cristian Romero", "DEF", "Argentina", 8.0),
        ("Nahuel Molina", "DEF", "Argentina", 6.5),
        ("Rodrigo De Paul", "MID", "Argentina", 8.5),
        ("Thiago Almada", "MID", "Argentina", 7.0),
        ("Lautaro Martinez", "FWD", "Argentina", 13.0),
        ("Angel Di Maria", "FWD", "Argentina", 7.5),
        # Franca
        ("Mike Maignan", "GK", "Franca", 8.5),
        ("Jules Kounde", "DEF", "Franca", 8.0),
        ("Theo Hernandez", "DEF", "Franca", 7.5),
        ("Eduardo Camavinga", "MID", "Franca", 8.0),
        ("Aurelien Tchouameni", "MID", "Franca", 8.5),
        ("Kylian Mbappe", "FWD", "Franca", 15.0),
        ("Ousmane Dembele", "FWD", "Franca", 9.5),
        # Alemanha
        ("Manuel Neuer", "GK", "Alemanha", 7.5),
        ("Antonio Rudiger", "DEF", "Alemanha", 7.0),
        ("Alphonso Davies", "DEF", "Alemanha", 7.5),
        ("Joshua Kimmich", "MID", "Alemanha", 9.0),
        ("Kai Havertz", "FWD", "Alemanha", 9.0),
        # Inglaterra
        ("Jordan Pickford", "GK", "Inglaterra", 7.0),
        ("Kyle Walker", "DEF", "Inglaterra", 6.5),
        ("Kieran Trippier", "DEF", "Inglaterra", 6.0),
        ("Jude Bellingham", "MID", "Inglaterra", 12.0),
        ("Bukayo Saka", "FWD", "Inglaterra", 10.5),
    ]
    players = []
    for name, pos, country, price in data:
        p = Player(
            name=name,
            position=pos,
            country=country,
            base_price=price,
            current_price=price,
        )
        session.add(p)
        players.append(p)
    session.commit()
    for p in players:
        session.refresh(p)
    return players


class TestListPlayers:
    def test_list_players_returns_all(self, client: TestClient, session: Session):
        _create_players(session)
        response = client.get("/players")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 32
        assert len(data["players"]) == 32

    def test_filter_by_position(self, client: TestClient, session: Session):
        _create_players(session)
        response = client.get("/players?position=GK")
        assert response.status_code == 200
        data = response.json()
        # 6 GKs: Alisson, Weverton (Brasil), Dibu Martinez (Argentina),
        # Mike Maignan (Franca), Manuel Neuer (Alemanha), Jordan Pickford (Inglaterra)
        assert data["total"] == 6
        for p in data["players"]:
            assert p["position"] == "GK"

    def test_filter_by_country(self, client: TestClient, session: Session):
        _create_players(session)
        response = client.get("/players?country=Brasil")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 8
        for p in data["players"]:
            assert p["country"] == "Brasil"

    def test_filter_by_price_range(self, client: TestClient, session: Session):
        _create_players(session)
        response = client.get("/players?min_price=13.0&max_price=15.0")
        assert response.status_code == 200
        data = response.json()
        # Vinicius Jr (14), Lautaro (13), Kylian Mbappe (15)
        assert data["total"] == 3
        for p in data["players"]:
            assert p["current_price"] >= 13.0
            assert p["current_price"] <= 15.0

    def test_search_by_name(self, client: TestClient, session: Session):
        _create_players(session)
        response = client.get("/players?search=vinicius")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["players"][0]["name"] == "Vinicius Jr"

    def test_search_by_name_case_insensitive(self, client: TestClient, session: Session):
        _create_players(session)
        response = client.get("/players?search=MBAPPE")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["players"][0]["name"] == "Kylian Mbappe"

    def test_list_players_empty_db(self, client: TestClient, session: Session):
        response = client.get("/players")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["players"] == []


class TestGetPlayer:
    def test_get_player_by_id(self, client: TestClient, session: Session):
        players = _create_players(session)
        player_id = players[0].id
        response = client.get(f"/players/{player_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == player_id
        assert data["name"] == "Alisson Becker"
        assert data["position"] == "GK"
        assert "scores" in data

    def test_get_player_with_scores(self, client: TestClient, session: Session):
        players = _create_players(session)
        player = players[0]

        # Criar rodada e score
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

        ps = PlayerScore(
            player_id=player.id,
            round_id=round_obj.id,
            played=True,
            goals=0,
            assists=1,
            clean_sheet=True,
            yellow_cards=0,
            red_cards=0,
            own_goals=0,
            total_points=8.0,
        )
        session.add(ps)
        session.commit()

        response = client.get(f"/players/{player.id}")
        assert response.status_code == 200
        data = response.json()
        assert len(data["scores"]) == 1
        assert data["scores"][0]["round_name"] == "Fase de Grupos - 1a Rodada"
        assert data["scores"][0]["total_points"] == 8.0

    def test_get_player_not_found(self, client: TestClient, session: Session):
        response = client.get("/players/9999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Jogador nao encontrado"
