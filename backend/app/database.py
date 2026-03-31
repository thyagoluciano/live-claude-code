import json
from pathlib import Path
from typing import Generator

from sqlmodel import SQLModel, Session, create_engine, select

DATABASE_URL = "sqlite:///./cartola.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

DATA_DIR = Path(__file__).parent / "data"

# Regras de pontuacao por posicao
SCORING_RULES = {
    "goal": {
        "GK": 6,
        "DEF": 6,
        "MID": 4,
        "FWD": 4,
    },
    "assist": 3,
    "clean_sheet": {
        "GK": 5,
        "DEF": 3,
    },
    "yellow_card": -1,
    "red_card": -3,
    "own_goal": -2,
}


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def _calculate_player_points(position: str, goals: int, assists: int,
                              clean_sheet: bool, yellow_cards: int,
                              red_cards: int, own_goals: int) -> float:
    points = 0.0

    goal_pts = SCORING_RULES["goal"].get(position, 4)
    points += goals * goal_pts

    points += assists * SCORING_RULES["assist"]

    if clean_sheet and position in SCORING_RULES["clean_sheet"]:
        points += SCORING_RULES["clean_sheet"][position]

    points += yellow_cards * SCORING_RULES["yellow_card"]
    points += red_cards * SCORING_RULES["red_card"]
    points += own_goals * SCORING_RULES["own_goal"]

    return points


def seed_data() -> None:
    from .models import Player, Round, PlayerScore

    with Session(engine) as session:
        # --- Seed Players ---
        existing_players = session.exec(select(Player)).first()
        if not existing_players:
            players_path = DATA_DIR / "players.json"
            players_data = json.loads(players_path.read_text(encoding="utf-8"))

            for p in players_data:
                player = Player(
                    name=p["name"],
                    position=p["position"],
                    country=p["country"],
                    base_price=p["base_price"],
                    current_price=p["base_price"],
                    photo_url=p.get("photo_url", ""),
                    is_available=True,
                )
                session.add(player)

            session.commit()

        # --- Seed Rounds e PlayerScores ---
        existing_rounds = session.exec(select(Round)).first()
        if not existing_rounds:
            rounds_path = DATA_DIR / "rounds.json"
            rounds_data = json.loads(rounds_path.read_text(encoding="utf-8"))

            for r in rounds_data:
                round_obj = Round(
                    number=r["number"],
                    name=r["name"],
                    status=r["status"],
                    start_date=r["start_date"],
                    end_date=r["end_date"],
                )
                session.add(round_obj)

            session.commit()

            # Processar eventos para criar PlayerScores nas rodadas finished
            all_rounds = session.exec(select(Round)).all()
            round_map = {ro.number: ro for ro in all_rounds}

            all_players = session.exec(select(Player)).all()
            player_map = {p.name.lower(): p for p in all_players}

            for r in rounds_data:
                if r["status"] != "finished":
                    continue

                round_obj = round_map[r["number"]]
                # Acumuladores: player_id -> dict de stats
                stats: dict[int, dict] = {}

                def get_stats(pid: int) -> dict:
                    if pid not in stats:
                        stats[pid] = {
                            "goals": 0, "assists": 0, "yellow_cards": 0,
                            "red_cards": 0, "own_goals": 0, "played": True,
                        }
                    return stats[pid]

                for match in r.get("matches", []):
                    for event in match.get("events", []):
                        pname = event["player_name"].lower()
                        player = player_map.get(pname)
                        if not player:
                            continue
                        s = get_stats(player.id)
                        etype = event["type"]
                        if etype == "goal":
                            s["goals"] += 1
                        elif etype == "assist":
                            s["assists"] += 1
                        elif etype == "yellow_card":
                            s["yellow_cards"] += 1
                        elif etype == "red_card":
                            s["red_cards"] += 1
                        elif etype == "own_goal":
                            s["own_goals"] += 1

                # Processar clean sheets
                clean_sheets_data = r.get("clean_sheets", {})
                gk_cs = [n.lower() for n in clean_sheets_data.get("GK", [])]
                def_cs = [n.lower() for n in clean_sheets_data.get("DEF", [])]

                # Adicionar todos jogadores que participaram dos jogos ao stats
                # Jogadores mencionados nos eventos ja estao em stats
                # Jogadores em clean_sheets tambem participaram
                for pname_raw in gk_cs + def_cs:
                    player = player_map.get(pname_raw)
                    if player:
                        get_stats(player.id)  # garante entrada no mapa

                # Criar PlayerScore para cada jogador com stats
                for pid, s in stats.items():
                    player = session.get(Player, pid)
                    if not player:
                        continue

                    clean_sheet = False
                    pname_lower = player.name.lower()
                    if player.position == "GK" and pname_lower in gk_cs:
                        clean_sheet = True
                    elif player.position == "DEF" and pname_lower in def_cs:
                        clean_sheet = True

                    total_pts = _calculate_player_points(
                        position=player.position,
                        goals=s["goals"],
                        assists=s["assists"],
                        clean_sheet=clean_sheet,
                        yellow_cards=s["yellow_cards"],
                        red_cards=s["red_cards"],
                        own_goals=s["own_goals"],
                    )

                    ps = PlayerScore(
                        player_id=pid,
                        round_id=round_obj.id,
                        played=s["played"],
                        goals=s["goals"],
                        assists=s["assists"],
                        clean_sheet=clean_sheet,
                        yellow_cards=s["yellow_cards"],
                        red_cards=s["red_cards"],
                        own_goals=s["own_goals"],
                        total_points=total_pts,
                    )
                    session.add(ps)

            session.commit()
