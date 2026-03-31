# Cartola Copa 2026

Fantasy football para a Copa do Mundo FIFA 2026. Monte seu time, acompanhe a pontuação e dispute o ranking com amigos em ligas privadas.

## Stack

- **Backend:** Python 3.12 + FastAPI + SQLite (SQLModel)
- **Frontend:** React 18 + Vite + Tailwind CSS

---

## Pré-requisitos

- Python 3.12+
- Node.js 18+

---

## Backend

### Instalação

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Executar

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

O servidor sobe em `http://localhost:8000`.  
Documentação interativa: `http://localhost:8000/docs`

Na primeira execução o banco `cartola.db` é criado automaticamente com:
- 32 jogadores de 5 seleções (Brasil, Argentina, França, Alemanha, Inglaterra)
- 7 rodadas (3 finalizadas com resultados, 1 aberta, 3 futuras)

### Testes

```bash
cd backend
source .venv/bin/activate
python -m pytest tests/ -v
```

100 testes cobrindo players, teams, scoring (15 cenários), leagues e joker.

---

## Frontend

### Instalação

```bash
cd frontend
npm install
```

### Executar

```bash
cd frontend
npm run dev
```

O app abre em `http://localhost:5173`.

> O backend deve estar rodando em `http://localhost:8000` para o frontend funcionar.

### Build de produção

```bash
cd frontend
npm run build
```

---

## Rodando os dois juntos

Em dois terminais separados:

```bash
# Terminal 1 — Backend
cd backend && source .venv/bin/activate && uvicorn app.main:app --reload

# Terminal 2 — Frontend
cd frontend && npm run dev
```

Acesse `http://localhost:5173`.

---

## Estrutura do Projeto

```
cartola-copa-fifa-2026/
  backend/
    app/
      main.py           # Entry point FastAPI
      database.py       # Conexão SQLite + seed
      models.py         # Models: User, Player, Round, Team, League...
      routers/
        players.py      # GET /players, GET /players/{id}
        users.py        # POST /users, GET /users/{id}
        rounds.py       # GET /rounds, GET /rounds/current
        teams.py        # POST /teams, GET /teams/my/current
        scoring.py      # POST /scoring/calculate, GET /ranking
        leagues.py      # POST /leagues, POST /leagues/join, GET /leagues/{id}/ranking
      data/
        players.json    # 32 jogadores
        rounds.json     # 7 rodadas com partidas e eventos
    tests/
      test_players.py
      test_teams.py
      test_scoring.py
      test_leagues.py
      test_price_variation.py
      test_joker.py
    requirements.txt
  frontend/
    src/
      components/       # PlayerCard, TeamSelector, RankingTable, BudgetBar...
      pages/            # Home, Market, MyTeam, Ranking, League
      services/
        api.js          # Funções de chamada à API
    .env                # VITE_API_URL=http://localhost:8000
  resultados/
    SPEC.md             # Especificação do produto
    PLAN.md             # Plano de arquitetura e implementação
```

---

## Regras de Pontuação

| Evento | Pontos |
|--------|--------|
| Gol (atacante ou meia) | +4 |
| Gol (defensor ou goleiro) | +6 |
| Assistência | +3 |
| Clean Sheet (goleiro) | +5 |
| Clean Sheet (defensor) | +3 |
| Cartão amarelo | -1 |
| Cartão vermelho | -3 |
| Gol contra | -2 |

- Pontos do **capitão são dobrados**
- **Orçamento:** $100M por time (11 titulares + 4 reservas)
- **Formação:** 1 GK, 4 DEF, 3 MID, 3 FWD
