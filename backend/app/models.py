from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    email: str = Field(unique=True, index=True)
    password_hash: str = Field(default="")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class Player(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    position: str  # "GK" | "DEF" | "MID" | "FWD"
    country: str = Field(index=True)
    base_price: float
    current_price: float
    photo_url: str = ""
    is_available: bool = Field(default=True)


class Round(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    number: int = Field(unique=True)
    name: str
    status: str = Field(default="upcoming")  # upcoming | open | locked | finished
    start_date: str
    end_date: str


class Team(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    user_id: int = Field(foreign_key="user.id", index=True)
    round_id: int = Field(foreign_key="round.id", index=True)
    captain_id: int = Field(foreign_key="player.id")
    total_cost: float
    total_points: Optional[float] = Field(default=None)
    formation: str = Field(default="4-3-3")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class TeamPlayer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    team_id: int = Field(foreign_key="team.id", index=True)
    player_id: int = Field(foreign_key="player.id", index=True)
    is_starter: bool = Field(default=True)
    position_in_team: str


class PlayerScore(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    player_id: int = Field(foreign_key="player.id", index=True)
    round_id: int = Field(foreign_key="round.id", index=True)
    played: bool = Field(default=False)
    goals: int = Field(default=0)
    assists: int = Field(default=0)
    clean_sheet: bool = Field(default=False)
    yellow_cards: int = Field(default=0)
    red_cards: int = Field(default=0)
    own_goals: int = Field(default=0)
    total_points: float = Field(default=0.0)


class League(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    code: str = Field(unique=True, index=True)
    owner_id: int = Field(foreign_key="user.id")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class LeagueMember(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    league_id: int = Field(foreign_key="league.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    joined_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class Joker(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    league_id: int = Field(foreign_key="league.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    round_id: int = Field(foreign_key="round.id", index=True)
    player_id: int = Field(foreign_key="player.id")
