# Prompt — Implementação por Waves com TEAMMATES

Cole este prompt no Claude Code para iniciar a implementação orquestrada.

---

## PROMPT

Você vai orquestrar a implementação do **Cartola Copa 2026** usando agentes TEAMMATES em waves.

**Antes de começar:**
1. Crie tasks no TaskCreate para cada wave abaixo
2. Verifique quais arquivos já existem em `backend/` e `frontend/`
3. Marque as tasks como `in_progress` ao iniciar e `completed` ao terminar cada wave
4. Só avance para a próxima wave quando a anterior estiver concluída

Referências obrigatórias para todos os agentes:
- Requisitos: `resultados/SPEC.md`
- Arquitetura, schemas e endpoints: `resultados/PLAN.md`
- Padrões de código: `.claude/rules/`

---

## Wave 0-A — Dados Estáticos

```
@backend-dev

Leia resultados/PLAN.md (seção de Dados Estáticos) e resultados/SPEC.md (seção 4 — Regras de Negócio).

Crie os arquivos de seed:

**backend/app/data/players.json**
- 64 jogadores: 8 GK, 20 DEF, 18 MID, 18 FWD
- Campos: id, name, position, country, base_price, current_price, photo_url, is_available
- Países: Brasil, Argentina, França, Inglaterra, Alemanha, Portugal, Espanha, Holanda
- Preços entre $4M e $25M (um time de 15 deve caber em $100M)
- Use nomes reais de jogadores de cada seleção

**backend/app/data/rounds.json**
- 3 rodadas (fase de grupos): status "open" na rodada 1, "upcoming" nas demais
- Campos: id, number, name, status, start_date, end_date, matches
- Cada partida: match_id, home_team, away_team, player_events
- player_events: [{player_id, event_type}] onde event_type: goal|assist|yellow_card|red_card|own_goal|clean_sheet
- Ao menos 20 jogadores diferentes pontuando por rodada

Valide ao final: python -c "import json; json.load(open('backend/app/data/players.json')); print('OK')"
```

---

## Wave 0-B — Backend Core (2 agentes em paralelo)

```
Inicie os dois agentes abaixo em paralelo:

--- AGENTE 1: @backend-dev ---
Leia resultados/PLAN.md (seções 2 e 3.1) e backend/app/data/players.json.

Implemente a base do backend:

1. backend/app/models.py — todos os models SQLModel: User, Player, Round, Team, TeamPlayer, PlayerScore
2. backend/app/database.py — engine SQLite + create_db_and_tables
3. backend/app/main.py — FastAPI com lifespan: cria tabelas + seed idempotente (lê os JSONs, insere só se tabela vazia, cria User padrão id=1)
4. backend/app/routers/players.py:
   - GET /players → filtros: position, country, min_price, max_price, search
   - GET /players/{id} → 404 se não existir
5. backend/app/routers/rounds.py:
   - GET /rounds | GET /rounds/{id}
6. Registre os routers no main.py
7. Crie requirements.txt com: fastapi, uvicorn, sqlmodel, pytest, httpx

Verifique: cd backend && python -c "from app.main import app; print('OK')"

--- AGENTE 2: @backend-dev ---
Leia resultados/PLAN.md (seção 3.2 — Teams) e resultados/SPEC.md (seção 4.1, 4.2, 4.3).

Implemente backend/app/routers/teams.py:

POST /teams (header X-User-Id):
- Body: {name, round_id, captain_id, starters: [int×11], reserves: {GK, DEF, MID, FWD}}
- 8 validações obrigatórias com HTTP 400/409 e mensagem descritiva:
  1. Rodada com status "open"
  2. Exatamente 11 starters
  3. Formação: 1 GK, 4 DEF, 3 MID, 3 FWD
  4. Exatamente 4 reserves (1 por posição)
  5. Sem player_id duplicado
  6. captain_id entre os starters
  7. Custo total ≤ $100M
  8. Todos os players existem e is_available=True
- Response 201 | upsert se time já existe na rodada

GET /teams/{id} → time com jogadores e pontuação
GET /teams/my?round_id=X → time do usuário na rodada

Registre o router no main.py.
```

---

## Wave 0-C — Scoring e Testes (2 agentes em paralelo)

```
Inicie os dois agentes abaixo em paralelo:

--- AGENTE 1: @backend-dev ---
Leia resultados/PLAN.md (seção 3.3) e resultados/SPEC.md (seção 4.7 — Pontuação).

Implemente backend/app/routers/scoring.py:

POST /scoring/process-round:
- Lê eventos do rounds.json para a rodada
- Cria PlayerScore com total_points por jogador:
  * goal (FWD/MID): +4 | goal (DEF/GK): +6
  * assist: +3 | clean_sheet GK: +5 | clean_sheet DEF: +3
  * yellow_card: -1 | red_card: -3 | own_goal: -2

POST /scoring/calculate:
- Para cada time da rodada:
  * Se titular não jogou → entra reserva da posição (regra SPEC.md 4.4)
  * Pontos do capitão × 2 (regra SPEC.md 4.3)
  * Salva total_points no Team

GET /ranking:
- Times ordenados por total_points DESC
- Campos: position, team_name, user_name, total_points

Registre o router no main.py.

--- AGENTE 2: @backend-dev ---
Leia todos os arquivos em backend/app/routers/ e backend/app/models.py.

Escreva os testes em backend/tests/:

tests/test_players.py:
- test_players_list_all, test_players_filter_by_position, test_players_not_found

tests/test_teams.py:
- test_team_create_valid (201)
- test_team_invalid_count, test_team_invalid_formation, test_team_budget_exceeded
- test_team_duplicate_player, test_team_captain_not_in_starters (todos 400)

tests/test_scoring.py:
- test_scoring_goal_fwd (+4), test_scoring_goal_def (+6)
- test_scoring_clean_sheet_gk (+5), test_scoring_clean_sheet_def (+3)
- test_scoring_yellow_card (-1), test_scoring_captain_double (×2)
- test_scoring_substitute_replaces_starter

Use banco SQLite in-memory. Rode ao final: cd backend && python -m pytest tests/ -v
```

---

## Wave 1 — Frontend Base (2 agentes em paralelo)

```
Inicie os dois agentes abaixo em paralelo:

--- AGENTE 1: @frontend-dev ---
Leia resultados/PLAN.md (seção 4 — Frontend) e .claude/rules/frontend-standards.md.

Configure o projeto:
1. Crie frontend/ com Vite + React + Tailwind (package.json, tailwind.config.js, vite.config.js)
2. tailwind.config.js com o design system: green-600, yellow-400, slate-900, slate-800
3. frontend/.env com VITE_API_URL=http://localhost:8000
4. frontend/src/services/api.js — wrapper fetch com BASE_URL, async/await, tratamento de erro

Implemente os componentes:
- PlayerCard.jsx — foto, nome, país, posição, preço, botão add/remove
- TeamSelector.jsx — grid de posições, orçamento restante, validação visual
- RoundResults.jsx — rodada, jogos, placares, eventos por jogador

Todos os componentes: loading state, error handling, props com PropTypes.

--- AGENTE 2: @frontend-dev ---
Leia resultados/SPEC.md (seção 5 — Fluxo do Usuário) e .claude/rules/frontend-standards.md.

Implemente os componentes e páginas:
- RankingTable.jsx — posição, nome do time, pontos, variação
- Home.jsx — rodada atual, status, link para montar time
- MyTeam.jsx — time atual do usuário, pontuação, opção de editar
- Ranking.jsx — tabela de ranking geral usando RankingTable
- App.jsx com react-router-dom (/, /meu-time, /ranking)

Integre com api.js usando VITE_API_URL. Loading e erro em todos os fetches.
Verifique: cd frontend && npm run build
```

---

## Wave 2 — QA & Security Review

```
@qa

Leia .claude/rules/qa-standards.md, todo o código em backend/app/ e frontend/src/.

Execute o checklist completo:

Backend:
- Validação de input nos endpoints (Pydantic/FastAPI)
- Budget validation no servidor (não só no frontend)
- Posições do time validadas (1 GK, 4 DEF, 3 MID, 3 FWD)
- Jogadores duplicados rejeitados
- Testes cobrem os cenários críticos de pontuação

Frontend:
- Sem dados sensíveis hardcoded no JS
- Sem eval() ou innerHTML com dados da API
- CORS configurado corretamente

Para cada finding, use o formato:
## [SEVERIDADE] [ID]: [Título]
**Arquivo:** caminho (linha X)
**Problema:** descrição
**Correção:** como corrigir
**Status:** ENCONTRADO

Gere resultados/review-findings.md com todos os findings.
Corrija cada um e atualize o Status para CORRIGIDO.
Rode ao final: cd backend && python -m pytest tests/ -v
```

---

## Diagrama de Dependências

```
Wave 0-A (dados JSON)
    └── Wave 0-B (routers base ‖ router de times)   ← paralelo
            └── Wave 0-C (scoring ‖ testes)          ← paralelo
                    └── Wave 1 (frontend setup ‖ páginas) ← paralelo
                            └── Wave 2 (QA backend + frontend)
```
