from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import create_db_and_tables, seed_data
from .routers import users, players, rounds, teams, scoring, leagues, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    seed_data()
    yield


app = FastAPI(
    title="Cartola Copa 2026",
    description="Fantasy football para a Copa do Mundo FIFA 2026",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(players.router, prefix="/players", tags=["players"])
app.include_router(rounds.router, prefix="/rounds", tags=["rounds"])
app.include_router(teams.router, prefix="/teams", tags=["teams"])
app.include_router(scoring.router, prefix="/scoring", tags=["scoring"])
app.include_router(scoring.router_ranking, tags=["ranking"])
app.include_router(leagues.router, prefix="/leagues", tags=["leagues"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "cartola-copa-2026"}
