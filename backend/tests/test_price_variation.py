"""
Testes para o endpoint POST /scoring/update-prices (variacao de preco).
"""
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models import Player, PlayerScore, Round


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _create_player(
    session: Session,
    name: str,
    position: str = "FWD",
    price: float = 10.0,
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


def _create_round(session: Session, status: str = "finished", number: int = 1) -> Round:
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


# ---------------------------------------------------------------------------
# Testes
# ---------------------------------------------------------------------------


class TestPriceVariation:
    def test_price_update_above_average(self, client: TestClient, session: Session):
        """Jogador acima da media deve ter o preco aumentado."""
        round_obj = _create_round(session)
        # Jogador 1: 10 pontos, Jogador 2: 2 pontos — media = 6
        # Jogador 1: delta = 10 - 6 = +4 → novo preco = 10 + 0.1*4 = 10.4
        p1 = _create_player(session, "Player Alto", price=10.0)
        p2 = _create_player(session, "Player Baixo", price=10.0)
        _create_player_score(session, p1, round_obj, total_points=10.0)
        _create_player_score(session, p2, round_obj, total_points=2.0)

        resp = client.post("/scoring/update-prices", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(p1)
        assert p1.current_price > 10.0
        assert abs(p1.current_price - 10.4) < 0.001

    def test_price_update_below_average(self, client: TestClient, session: Session):
        """Jogador abaixo da media deve ter o preco reduzido."""
        round_obj = _create_round(session)
        # Jogador 1: 10 pontos, Jogador 2: 2 pontos — media = 6
        # Jogador 2: delta = 2 - 6 = -4 → novo preco = 10 - 0.1*4 = 9.6
        p1 = _create_player(session, "Player Alto", price=10.0)
        p2 = _create_player(session, "Player Baixo", price=10.0)
        _create_player_score(session, p1, round_obj, total_points=10.0)
        _create_player_score(session, p2, round_obj, total_points=2.0)

        resp = client.post("/scoring/update-prices", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(p2)
        assert p2.current_price < 10.0
        assert abs(p2.current_price - 9.6) < 0.001

    def test_price_floor_at_1m(self, client: TestClient, session: Session):
        """Jogador com preco muito baixo e pontuacao ruim nao deve cair abaixo de $1M."""
        round_obj = _create_round(session)
        # Jogador com preco inicial de 1.5 e media bem acima dele
        p_ruim = _create_player(session, "Player Ruim", price=1.5)
        p_bom = _create_player(session, "Player Bom", price=1.5)
        # media = (0 + 20) / 2 = 10
        # Player Ruim: 1.5 - 0.1*10 = 0.5 → piso = 1.0
        _create_player_score(session, p_ruim, round_obj, total_points=0.0)
        _create_player_score(session, p_bom, round_obj, total_points=20.0)

        resp = client.post("/scoring/update-prices", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(p_ruim)
        assert p_ruim.current_price >= 1.0

    def test_price_not_played_unchanged(self, client: TestClient, session: Session):
        """Jogador que nao jogou (played=False) nao deve ter o preco alterado."""
        round_obj = _create_round(session)
        p_ausente = _create_player(session, "Player Ausente", price=8.0)
        p_jogou = _create_player(session, "Player Jogou", price=8.0)
        # Ausente nao jogou — nao deve entrar no calculo
        _create_player_score(session, p_ausente, round_obj, played=False, total_points=0.0)
        _create_player_score(session, p_jogou, round_obj, played=True, total_points=6.0)

        resp = client.post("/scoring/update-prices", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(p_ausente)
        # Preco do ausente deve permanecer inalterado
        assert p_ausente.current_price == 8.0

    def test_price_update_returns_summary(self, client: TestClient, session: Session):
        """Resposta deve conter biggest_rise, biggest_drop, average_points e players_updated."""
        round_obj = _create_round(session)
        p1 = _create_player(session, "Craque", price=15.0)
        p2 = _create_player(session, "Fraco", price=5.0)
        p3 = _create_player(session, "Medio", price=10.0)
        # media = (12 + 0 + 6) / 3 = 6
        _create_player_score(session, p1, round_obj, total_points=12.0)
        _create_player_score(session, p2, round_obj, total_points=0.0)
        _create_player_score(session, p3, round_obj, total_points=6.0)

        resp = client.post("/scoring/update-prices", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        data = resp.json()
        assert data["round_id"] == round_obj.id
        assert data["players_updated"] == 3
        assert abs(data["average_points"] - 6.0) < 0.001
        assert data["biggest_rise"] is not None
        assert data["biggest_drop"] is not None
        assert data["biggest_rise"]["player_name"] == "Craque"
        assert data["biggest_drop"]["player_name"] == "Fraco"

    def test_price_update_round_not_finished(self, client: TestClient, session: Session):
        """Rodada que nao esta 'finished' deve retornar 409."""
        round_obj = _create_round(session, status="open")
        resp = client.post("/scoring/update-prices", json={"round_id": round_obj.id})
        assert resp.status_code == 409

    def test_price_update_round_not_found(self, client: TestClient, session: Session):
        """Rodada inexistente deve retornar 404."""
        resp = client.post("/scoring/update-prices", json={"round_id": 9999})
        assert resp.status_code == 404

    def test_price_update_no_players_played(self, client: TestClient, session: Session):
        """Rodada sem jogadores que jogaram deve retornar players_updated=0."""
        round_obj = _create_round(session)
        p = _create_player(session, "Ninguem Jogou", price=5.0)
        _create_player_score(session, p, round_obj, played=False, total_points=0.0)

        resp = client.post("/scoring/update-prices", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        data = resp.json()
        assert data["players_updated"] == 0
        assert data["biggest_rise"] is None
        assert data["biggest_drop"] is None
