from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    email: str = Field(unique=True, index=True)
    created_at: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat()
    )


class Player(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    position: str  # GK | DEF | MID | FWD
    country: str = Field(index=True)
    base_price: float  # preco original (nao muda)
    current_price: float  # preco atual (varia por rodada)
    photo_url: str = ""
    is_available: bool = Field(default=True)  # pode ser escalado


class Round(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    number: int = Field(unique=True)  # 1 a 7
    name: str  # "Fase de Grupos - 1a rodada", etc.
    status: str = Field(default="upcoming")  # upcoming | open | locked | finished
    start_date: str  # ISO date
    end_date: str  # ISO date


class Team(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    user_id: int = Field(foreign_key="user.id", index=True)
    round_id: int = Field(foreign_key="round.id", index=True)
    captain_id: int = Field(foreign_key="player.id")
    total_cost: float  # custo total dos 15 jogadores
    total_points: Optional[float] = Field(default=None)  # calculado apos rodada
    created_at: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat()
    )


class TeamPlayer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    team_id: int = Field(foreign_key="team.id", index=True)
    player_id: int = Field(foreign_key="player.id", index=True)
    is_starter: bool = Field(default=True)  # True = titular, False = reserva
    position_in_team: str  # GK | DEF | MID | FWD


class PlayerScore(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    player_id: int = Field(foreign_key="player.id", index=True)
    round_id: int = Field(foreign_key="round.id", index=True)
    played: bool = Field(default=False)  # entrou em campo?
    goals: int = Field(default=0)
    assists: int = Field(default=0)
    clean_sheet: bool = Field(default=False)
    yellow_cards: int = Field(default=0)
    red_cards: int = Field(default=0)
    own_goals: int = Field(default=0)
    total_points: float = Field(default=0.0)  # calculado pelo sistema


class League(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    code: str = Field(unique=True, index=True)  # codigo de 6 caracteres alfanumerico
    owner_id: int = Field(foreign_key="user.id")
    created_at: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat()
    )


class LeagueMember(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    league_id: int = Field(foreign_key="league.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    joined_at: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat()
    )


class Joker(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    league_id: int = Field(foreign_key="league.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    round_id: int = Field(foreign_key="round.id", index=True)
    player_id: int = Field(foreign_key="player.id")  # jogador coringa
