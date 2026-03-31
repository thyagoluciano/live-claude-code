# Cartola Copa 2026

Fantasy football para a Copa do Mundo FIFA 2026.
Stack: Python + FastAPI + SQLite | React + Tailwind CSS

## Estrutura do Projeto

```
backend/
  app/
    main.py           ← entry point FastAPI
    database.py       ← conexão SQLite + SQLModel
    models.py         ← Player, Team, Round, Score
    routers/
      players.py      ← GET /players
      teams.py        ← POST /teams, GET /teams/{id}
      rounds.py       ← GET /rounds, GET /rounds/{id}
      scoring.py      ← POST /scoring/calculate, GET /ranking
    data/
      players.json    ← dados estáticos simulando API-Football
      rounds.json     ← rodadas e resultados fictícios
  tests/
    test_scoring.py
    test_players.py
    test_teams.py
  requirements.txt
frontend/
  src/
    components/
      PlayerCard.jsx
      TeamSelector.jsx
      RankingTable.jsx
      RoundResults.jsx
    pages/
      Home.jsx
      MyTeam.jsx
      Ranking.jsx
    App.jsx
    main.jsx
  package.json
  tailwind.config.js
```

## Regras de Pontuação

| Evento | Pontos |
|---|---|
| Gol (atacante/meia) | +4 |
| Gol (defensor/goleiro) | +6 |
| Assistência | +3 |
| Clean Sheet (goleiro) | +5 |
| Clean Sheet (defensor) | +3 |
| Cartão amarelo | -1 |
| Cartão vermelho | -3 |
| Gol contra | -2 |

## Budget do Time
- Orçamento: $100M por equipe
- 11 jogadores obrigatórios
- Posições: 1 GK, 4 DEF, 3 MID, 3 FWD
