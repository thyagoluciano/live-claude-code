"""
Testes de smoke para verificar que os models e a aplicacao importam corretamente.
"""
import pytest
from sqlmodel import Session, select

from app.models import (
    User,
    Player,
    Round,
    Team,
    TeamPlayer,
    PlayerScore,
    League,
    LeagueMember,
    Joker,
)
from app.database import _calculate_player_points


class TestModelImports:
    def test_user_model_has_expected_fields(self):
        u = User(name="Test", email="test@example.com")
        assert u.name == "Test"
        assert u.email == "test@example.com"
        assert u.id is None
        assert u.created_at is not None

    def test_player_model_has_expected_fields(self):
        p = Player(
            name="Vinicius Jr",
            position="FWD",
            country="Brasil",
            base_price=14.0,
            current_price=14.0,
        )
        assert p.position == "FWD"
        assert p.is_available is True
        assert p.photo_url == ""

    def test_round_model_default_status(self):
        r = Round(
            number=1,
            name="Rodada 1",
            start_date="2026-06-11",
            end_date="2026-06-14",
        )
        assert r.status == "upcoming"

    def test_player_score_defaults(self):
        ps = PlayerScore(player_id=1, round_id=1)
        assert ps.goals == 0
        assert ps.assists == 0
        assert ps.clean_sheet is False
        assert ps.total_points == 0.0

    def test_team_player_defaults(self):
        tp = TeamPlayer(
            team_id=1,
            player_id=1,
            position_in_team="FWD",
        )
        assert tp.is_starter is True


class TestScoringCalculation:
    def test_fwd_goal_worth_4_points(self):
        pts = _calculate_player_points(
            position="FWD", goals=1, assists=0, clean_sheet=False,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 4.0

    def test_mid_goal_worth_4_points(self):
        pts = _calculate_player_points(
            position="MID", goals=1, assists=0, clean_sheet=False,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 4.0

    def test_def_goal_worth_6_points(self):
        pts = _calculate_player_points(
            position="DEF", goals=1, assists=0, clean_sheet=False,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 6.0

    def test_gk_goal_worth_6_points(self):
        pts = _calculate_player_points(
            position="GK", goals=1, assists=0, clean_sheet=False,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 6.0

    def test_assist_worth_3_points(self):
        pts = _calculate_player_points(
            position="FWD", goals=0, assists=1, clean_sheet=False,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 3.0

    def test_gk_clean_sheet_worth_5_points(self):
        pts = _calculate_player_points(
            position="GK", goals=0, assists=0, clean_sheet=True,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 5.0

    def test_def_clean_sheet_worth_3_points(self):
        pts = _calculate_player_points(
            position="DEF", goals=0, assists=0, clean_sheet=True,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 3.0

    def test_fwd_clean_sheet_worth_0_points(self):
        pts = _calculate_player_points(
            position="FWD", goals=0, assists=0, clean_sheet=True,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 0.0

    def test_yellow_card_deducts_1_point(self):
        pts = _calculate_player_points(
            position="MID", goals=0, assists=0, clean_sheet=False,
            yellow_cards=1, red_cards=0, own_goals=0,
        )
        assert pts == -1.0

    def test_red_card_deducts_3_points(self):
        pts = _calculate_player_points(
            position="MID", goals=0, assists=0, clean_sheet=False,
            yellow_cards=0, red_cards=1, own_goals=0,
        )
        assert pts == -3.0

    def test_own_goal_deducts_2_points(self):
        pts = _calculate_player_points(
            position="DEF", goals=0, assists=0, clean_sheet=False,
            yellow_cards=0, red_cards=0, own_goals=1,
        )
        assert pts == -2.0

    def test_combined_events(self):
        # 2 gols FWD = 8pts, 1 assist = 3pts, 1 amarelo = -1pt => total 10
        pts = _calculate_player_points(
            position="FWD", goals=2, assists=1, clean_sheet=False,
            yellow_cards=1, red_cards=0, own_goals=0,
        )
        assert pts == 10.0

    def test_gk_full_match(self):
        # clean sheet GK = 5pts, 1 assist = 3pts => total 8
        pts = _calculate_player_points(
            position="GK", goals=0, assists=1, clean_sheet=True,
            yellow_cards=0, red_cards=0, own_goals=0,
        )
        assert pts == 8.0

    def test_multiple_yellow_cards(self):
        # 2 amarelos = -2pts
        pts = _calculate_player_points(
            position="DEF", goals=0, assists=0, clean_sheet=False,
            yellow_cards=2, red_cards=0, own_goals=0,
        )
        assert pts == -2.0


class TestHealthEndpoint:
    def test_health_check_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "cartola-copa-2026"
