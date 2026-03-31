"""
Testes para o router de scoring e endpoint de ranking.
"""
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models import Player, PlayerScore, Round, Team, TeamPlayer, User


# ---------------------------------------------------------------------------
# Helpers de criacao de dados
# ---------------------------------------------------------------------------

def _create_user(session: Session, name: str = "Torcedor Test", email: str = "test@test.com") -> User:
    user = User(name=name, email=email)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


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


def _create_player(
    session: Session,
    name: str,
    position: str,
    price: float = 5.0,
    country: str = "Brasil",
) -> Player:
    player = Player(
        name=name,
        position=position,
        country=country,
        base_price=price,
        current_price=price,
    )
    session.add(player)
    session.commit()
    session.refresh(player)
    return player


def _create_player_score(
    session: Session,
    player: Player,
    round_obj: Round,
    played: bool = True,
    goals: int = 0,
    assists: int = 0,
    clean_sheet: bool = False,
    yellow_cards: int = 0,
    red_cards: int = 0,
    own_goals: int = 0,
) -> PlayerScore:
    ps = PlayerScore(
        player_id=player.id,
        round_id=round_obj.id,
        played=played,
        goals=goals,
        assists=assists,
        clean_sheet=clean_sheet,
        yellow_cards=yellow_cards,
        red_cards=red_cards,
        own_goals=own_goals,
        total_points=0.0,  # sera recalculado pelo endpoint
    )
    session.add(ps)
    session.commit()
    session.refresh(ps)
    return ps


def _create_minimal_team(
    session: Session,
    user: User,
    round_obj: Round,
    starters: list[tuple[Player, bool]],  # (player, is_captain)
    reserves: list[Player],
    captain: Player,
) -> Team:
    """
    starters: lista de Players que serao titulares.
    reserves: lista de Players que serao reservas (um por posicao).
    captain: Player que e capitao (deve estar em starters).
    """
    total_cost = sum(p.current_price for p, _ in starters) + sum(p.current_price for p in reserves)
    team = Team(
        name="Time Teste",
        user_id=user.id,
        round_id=round_obj.id,
        captain_id=captain.id,
        total_cost=total_cost,
    )
    session.add(team)
    session.commit()
    session.refresh(team)

    for player, _ in starters:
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


def _full_team_players(session: Session) -> dict[str, list[Player]]:
    """Cria um conjunto completo de jogadores para montar um time 1GK-4DEF-3MID-3FWD + 4 reservas."""
    data = [
        ("GK_Starter", "GK"),
        ("GK_Reserve", "GK"),
        ("DEF_1", "DEF"),
        ("DEF_2", "DEF"),
        ("DEF_3", "DEF"),
        ("DEF_4", "DEF"),
        ("DEF_Reserve", "DEF"),
        ("MID_1", "MID"),
        ("MID_2", "MID"),
        ("MID_3", "MID"),
        ("MID_Reserve", "MID"),
        ("FWD_1", "FWD"),
        ("FWD_2", "FWD"),
        ("FWD_3", "FWD"),
        ("FWD_Reserve", "FWD"),
    ]
    by_pos: dict[str, list[Player]] = {"GK": [], "DEF": [], "MID": [], "FWD": []}
    for name, pos in data:
        p = _create_player(session, name, pos)
        by_pos[pos].append(p)
    return by_pos


def _build_full_team(
    session: Session,
    user: User,
    round_obj: Round,
    players: dict[str, list[Player]],
    captain: Player,
) -> Team:
    """Monta um time completo de 11 titulares + 4 reservas."""
    starters = (
        [(players["GK"][0], False)]
        + [(p, False) for p in players["DEF"][:4]]
        + [(p, False) for p in players["MID"][:3]]
        + [(p, False) for p in players["FWD"][:3]]
    )
    reserves = [
        players["GK"][1],
        players["DEF"][4],
        players["MID"][3],
        players["FWD"][3],
    ]
    return _create_minimal_team(session, user, round_obj, starters, reserves, captain)


# ---------------------------------------------------------------------------
# Testes de calculo de pontos individuais (unit-style via endpoint)
# ---------------------------------------------------------------------------

class TestScoringIndividualEvents:
    def test_scoring_goal_forward(self, client: TestClient, session: Session):
        """FWD que marca gol deve receber +4 pontos."""
        round_obj = _create_round(session, status="locked")
        fwd = _create_player(session, "FWD Striker", "FWD")
        _create_player_score(session, fwd, round_obj, goals=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(fwd)
        # Verificar via top_scorer
        data = resp.json()
        assert data["top_scorer"]["player_name"] == "FWD Striker"
        assert data["top_scorer"]["points"] == 4.0

    def test_scoring_goal_midfielder(self, client: TestClient, session: Session):
        """MID que marca gol deve receber +4 pontos."""
        round_obj = _create_round(session, status="locked")
        mid = _create_player(session, "MID Scorer", "MID")
        _create_player_score(session, mid, round_obj, goals=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == 4.0

    def test_scoring_goal_defender(self, client: TestClient, session: Session):
        """DEF que marca gol deve receber +6 pontos."""
        round_obj = _create_round(session, status="locked")
        defender = _create_player(session, "DEF Scorer", "DEF")
        _create_player_score(session, defender, round_obj, goals=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == 6.0

    def test_scoring_goal_goalkeeper(self, client: TestClient, session: Session):
        """GK que marca gol deve receber +6 pontos."""
        round_obj = _create_round(session, status="locked")
        gk = _create_player(session, "GK Scorer", "GK")
        _create_player_score(session, gk, round_obj, goals=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == 6.0

    def test_scoring_assist(self, client: TestClient, session: Session):
        """Assistencia vale +3 independente da posicao."""
        round_obj = _create_round(session, status="locked")
        mid = _create_player(session, "MID Assist", "MID")
        _create_player_score(session, mid, round_obj, assists=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == 3.0

    def test_scoring_clean_sheet_gk(self, client: TestClient, session: Session):
        """Clean sheet para GK vale +5."""
        round_obj = _create_round(session, status="locked")
        gk = _create_player(session, "GK Clean", "GK")
        _create_player_score(session, gk, round_obj, clean_sheet=True)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == 5.0

    def test_scoring_clean_sheet_def(self, client: TestClient, session: Session):
        """Clean sheet para DEF vale +3."""
        round_obj = _create_round(session, status="locked")
        defender = _create_player(session, "DEF Clean", "DEF")
        _create_player_score(session, defender, round_obj, clean_sheet=True)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == 3.0

    def test_scoring_yellow_card(self, client: TestClient, session: Session):
        """Cartao amarelo vale -1."""
        round_obj = _create_round(session, status="locked")
        player = _create_player(session, "MID Yellow", "MID")
        _create_player_score(session, player, round_obj, yellow_cards=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        # top_scorer vai mostrar o melhor (que pode ser negativo se for o unico)
        assert resp.json()["top_scorer"]["points"] == -1.0

    def test_scoring_red_card(self, client: TestClient, session: Session):
        """Cartao vermelho vale -3."""
        round_obj = _create_round(session, status="locked")
        player = _create_player(session, "MID Red", "MID")
        _create_player_score(session, player, round_obj, red_cards=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == -3.0

    def test_scoring_own_goal(self, client: TestClient, session: Session):
        """Gol contra vale -2."""
        round_obj = _create_round(session, status="locked")
        player = _create_player(session, "DEF OwnGoal", "DEF")
        _create_player_score(session, player, round_obj, own_goals=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == -2.0

    def test_scoring_player_not_played(self, client: TestClient, session: Session):
        """Jogador que nao jogou (played=False) deve ter 0 pts, sem penalizacao."""
        round_obj = _create_round(session, status="locked")
        player = _create_player(session, "FWD Absent", "FWD")
        # Criar PlayerScore com played=False e alguns eventos (que devem ser ignorados)
        _create_player_score(session, player, round_obj, played=False, goals=2, yellow_cards=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        # top_scorer mostra 0.0 pois o jogador nao jogou
        assert resp.json()["top_scorer"]["points"] == 0.0

    def test_scoring_multiple_events(self, client: TestClient, session: Session):
        """FWD com gol + assistencia + cartao amarelo: 4 + 3 - 1 = 6."""
        round_obj = _create_round(session, status="locked")
        fwd = _create_player(session, "FWD Multi", "FWD")
        _create_player_score(session, fwd, round_obj, goals=1, assists=1, yellow_cards=1)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["top_scorer"]["points"] == 6.0


# ---------------------------------------------------------------------------
# Testes de calculo de pontos do time (logica de escalacao)
# ---------------------------------------------------------------------------

class TestScoringTeamCalculation:
    def test_scoring_captain_doubles(self, client: TestClient, session: Session):
        """Capitao com 8pts base deve contribuir 16pts para o time."""
        user = _create_user(session)
        round_obj = _create_round(session, status="locked")
        players = _full_team_players(session)

        captain = players["FWD"][0]
        team = _build_full_team(session, user, round_obj, players, captain=captain)

        # Capitao (FWD): 2 gols = 8 pts base → com dobro = 16
        _create_player_score(session, captain, round_obj, goals=2)
        # Restante dos titulares: jogaram mas nao pontuaram
        for pos, plist in players.items():
            starter_count = {"GK": 1, "DEF": 4, "MID": 3, "FWD": 3}[pos]
            for p in plist[:starter_count]:
                if p.id != captain.id:
                    _create_player_score(session, p, round_obj)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(team)
        assert team.total_points == 16.0

    def test_scoring_captain_absent(self, client: TestClient, session: Session):
        """Capitao ausente → reserva da posicao entra SEM dobrar pontos."""
        user = _create_user(session)
        round_obj = _create_round(session, status="locked")
        players = _full_team_players(session)

        captain = players["FWD"][0]  # capitao sera FWD_1
        team = _build_full_team(session, user, round_obj, players, captain=captain)

        # Capitao (FWD_1) NAO jogou
        _create_player_score(session, captain, round_obj, played=False)

        # Reserva FWD (FWD_Reserve) jogou e marcou 1 gol = 4 pts
        fwd_reserve = players["FWD"][3]
        _create_player_score(session, fwd_reserve, round_obj, goals=1)

        # Demais titulares jogaram sem pontuar
        for pos, plist in players.items():
            starter_count = {"GK": 1, "DEF": 4, "MID": 3, "FWD": 3}[pos]
            for p in plist[:starter_count]:
                if p.id != captain.id:
                    _create_player_score(session, p, round_obj)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(team)
        # Reserva entrou com 4pts, SEM dobro (capitao estava ausente)
        assert team.total_points == 4.0

    def test_scoring_sub_auto_reserve(self, client: TestClient, session: Session):
        """Titular ausente (nao eh capitao) → reserva da mesma posicao entra com seus pontos."""
        user = _create_user(session)
        round_obj = _create_round(session, status="locked")
        players = _full_team_players(session)

        captain = players["GK"][0]
        team = _build_full_team(session, user, round_obj, players, captain=captain)

        # MID_1 ausente, MID_Reserve jogou marcando 1 assist = 3 pts
        mid_absent = players["MID"][0]
        mid_reserve = players["MID"][3]
        _create_player_score(session, mid_absent, round_obj, played=False)
        _create_player_score(session, mid_reserve, round_obj, assists=1)

        # Demais titulares jogaram sem pontuar
        for pos, plist in players.items():
            starter_count = {"GK": 1, "DEF": 4, "MID": 3, "FWD": 3}[pos]
            for p in plist[:starter_count]:
                if p.id != mid_absent.id:
                    _create_player_score(session, p, round_obj)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(team)
        assert team.total_points == 3.0

    def test_scoring_sub_both_absent(self, client: TestClient, session: Session):
        """Titular e reserva ambos ausentes → posicao contribui 0 pts."""
        user = _create_user(session)
        round_obj = _create_round(session, status="locked")
        players = _full_team_players(session)

        captain = players["GK"][0]
        team = _build_full_team(session, user, round_obj, players, captain=captain)

        # DEF_1 e DEF_Reserve ambos ausentes
        def_absent = players["DEF"][0]
        def_reserve = players["DEF"][4]
        _create_player_score(session, def_absent, round_obj, played=False)
        _create_player_score(session, def_reserve, round_obj, played=False)

        # Demais titulares jogaram sem pontuar
        for pos, plist in players.items():
            starter_count = {"GK": 1, "DEF": 4, "MID": 3, "FWD": 3}[pos]
            for p in plist[:starter_count]:
                if p.id != def_absent.id:
                    _create_player_score(session, p, round_obj)

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200

        session.refresh(team)
        # Com titular e reserva ausentes, posicao = 0; time inteiro = 0
        assert team.total_points == 0.0


# ---------------------------------------------------------------------------
# Testes adicionais de endpoint
# ---------------------------------------------------------------------------

class TestScoringEndpointValidation:
    def test_calculate_round_not_found(self, client: TestClient, session: Session):
        resp = client.post("/scoring/calculate", json={"round_id": 9999})
        assert resp.status_code == 404

    def test_calculate_round_wrong_status(self, client: TestClient, session: Session):
        round_obj = _create_round(session, status="open")
        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 409
        assert "Status atual: open" in resp.json()["detail"]

    def test_calculate_returns_teams_calculated(self, client: TestClient, session: Session):
        """Retorno deve indicar quantos times foram calculados."""
        user1 = _create_user(session, name="User1", email="u1@test.com")
        user2 = _create_user(session, name="User2", email="u2@test.com")
        round_obj = _create_round(session, status="locked")
        players = _full_team_players(session)

        _build_full_team(session, user1, round_obj, players, captain=players["GK"][0])

        # Criar jogadores distintos para o segundo time
        players2 = _full_team_players(session)
        # Ajustar emails para nao conflitar
        _build_full_team(session, user2, round_obj, players2, captain=players2["GK"][0])

        resp = client.post("/scoring/calculate", json={"round_id": round_obj.id})
        assert resp.status_code == 200
        assert resp.json()["teams_calculated"] == 2


class TestRanking:
    def test_ranking_empty(self, client: TestClient, session: Session):
        resp = client.get("/ranking")
        assert resp.status_code == 200
        data = resp.json()
        assert data["ranking"] == []
        assert data["total_participants"] == 0

    def test_ranking_after_calculate(self, client: TestClient, session: Session):
        """Apos calcular, ranking deve refletir pontuacao dos times."""
        user = _create_user(session)
        round_obj = _create_round(session, status="locked")
        players = _full_team_players(session)

        captain = players["FWD"][0]
        team = _build_full_team(session, user, round_obj, players, captain=captain)

        # Capitao marca 1 gol = 4 pts, dobrado = 8
        _create_player_score(session, captain, round_obj, goals=1)
        for pos, plist in players.items():
            starter_count = {"GK": 1, "DEF": 4, "MID": 3, "FWD": 3}[pos]
            for p in plist[:starter_count]:
                if p.id != captain.id:
                    _create_player_score(session, p, round_obj)

        client.post("/scoring/calculate", json={"round_id": round_obj.id})

        resp = client.get("/ranking")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_participants"] == 1
        assert data["ranking"][0]["user_id"] == user.id
        assert data["ranking"][0]["total_points"] == 8.0

    def test_ranking_pagination(self, client: TestClient, session: Session):
        """Paginacao deve limitar resultados por pagina."""
        # Criar 3 usuarios com times pontuados
        round_obj = _create_round(session, status="locked")

        for i in range(3):
            user = _create_user(session, name=f"User{i}", email=f"u{i}@test.com")
            players = _full_team_players(session)
            captain = players["FWD"][0]
            _build_full_team(session, user, round_obj, players, captain=captain)
            _create_player_score(session, captain, round_obj, goals=i + 1)
            for pos, plist in players.items():
                starter_count = {"GK": 1, "DEF": 4, "MID": 3, "FWD": 3}[pos]
                for p in plist[:starter_count]:
                    if p.id != captain.id:
                        _create_player_score(session, p, round_obj)

        client.post("/scoring/calculate", json={"round_id": round_obj.id})

        resp = client.get("/ranking?page=1&per_page=2")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["ranking"]) == 2
        assert data["total_participants"] == 3
        assert data["page"] == 1
        assert data["per_page"] == 2
