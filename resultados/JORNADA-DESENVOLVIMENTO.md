# Jornada de Desenvolvimento — Cartola Copa 2026

> Passo a passo de como um sistema full-stack foi construído do zero usando Claude Code,
> do levantamento de requisitos até a implementação completa com autenticação.

---

## Visão Geral

| Item | Detalhe |
|---|---|
| **Projeto** | Cartola Copa 2026 — Fantasy football para Copa do Mundo FIFA 2026 |
| **Stack** | FastAPI + SQLite (SQLModel) \| React 18 + Vite + Tailwind CSS |
| **Sessões** | 5 sessões de trabalho |
| **Resultado** | Sistema full-stack funcional, 100 testes passando |

---

## Sessão 1 — Descoberta de Requisitos com o PO

**Objetivo:** Entender o produto, definir personas e gerar a especificação.

O agente `po` conduziu uma entrevista estruturada com o Product Owner, explorando o conceito de fantasy football inspirado no Cartola FC, adaptado à dinâmica da Copa do Mundo.

**Decisões tomadas nesta sessão:**
- Ciclo de competição: novo time a cada fase da Copa (Grupos → Oitavas → Quartas → Semi → Final)
- Monetização via ranking público e ligas privadas entre amigos
- Autenticação via cadastro/login com email e senha
- Capitão com dobro de pontos; reservas automáticas por posição
- Coringa em ligas privadas (substitui qualquer ausente com prioridade sobre reserva)
- Preços dos jogadores variam conforme performance a cada rodada
- Trocas ilimitadas de jogadores entre rodadas

**Personas definidas:**
1. **Torcedor casual** — quer montar time rápido e acompanhar pontuação
2. **Fanático** — quer otimizar escolhas com base em estatísticas
3. **Competidor** — quer vencer amigos na liga privada

**Artefato gerado:**
- `resultados/SPEC.md` — Especificação completa com 18 funcionalidades priorizadas (P0/P1/P2)

---

## Sessão 2 — Planejamento Técnico com o Tech Lead

**Objetivo:** Transformar a especificação em um plano técnico executável por múltiplos agentes.

O agente `techlead` analisou a SPEC.md e produziu um plano detalhado cobrindo arquitetura, banco de dados, API e frontend.

**Arquitetura definida:**

```
Backend:  Python 3.11 + FastAPI + SQLite via SQLModel
Frontend: React 18 + Vite + Tailwind CSS
Dados:    JSON estático local (sem API externa na demo)
Auth:     Simples — user_id via header (sem JWT no MVP)
```

**Schema do banco (9 tabelas):**

| Tabela | Responsabilidade |
|---|---|
| User | Cadastro e autenticação |
| Player | Jogadores com país, posição e preço |
| Round | Rodadas da Copa com status |
| Team | Times criados por usuário por rodada |
| TeamPlayer | Relação time ↔ jogador (titular/reserva/capitão) |
| PlayerScore | Pontuação por jogador por rodada |
| League | Ligas privadas com código de convite |
| LeagueMember | Participantes das ligas |
| Joker | Uso do coringa por liga/rodada |

**19 endpoints em 6 roteadores:**
`/auth`, `/players`, `/users`, `/teams`, `/rounds`, `/scoring`, `/leagues`

**Componentes React definidos:**
- 5 páginas: Home, MyTeam, Market, Ranking, League
- 10 componentes: PlayerCard, TeamSelector, RankingTable, RoundResults, LeagueCard, BudgetBar, etc.

**Artefato gerado:**
- `resultados/PLAN.md` — Plano técnico com schemas, exemplos JSON, critérios de done por módulo

---

## Sessão 3 — Implementação em 6 Waves Paralelas

**Objetivo:** Implementar o sistema completo usando múltiplos agentes especializados trabalhando em paralelo (TEAMMATES).

Esta foi a sessão central de execução. O sistema foi construído em 6 waves progressivas:

### Wave 1 — Setup e Fundação
- Criação do ambiente virtual Python
- Models SQLModel: `User`, `Player`, `Round`, `Team`, `TeamPlayer`, `PlayerScore`, `League`, `LeagueMember`, `Joker`
- Banco SQLite + seed de dados: 32 jogadores em 5 seleções, 7 rodadas fictícias com eventos

### Wave 2 — Backend Core
- `GET /players` com filtros por posição e país
- `GET/POST /teams` — criar e consultar times
- `GET /rounds` — listar rodadas e resultados

### Wave 3 — Scoring e Ranking
- `POST /scoring/calculate` — calcula pontos por evento (gol, assistência, cartão etc.)
- `GET /ranking` — ranking geral público
- Tabela de pontuação conforme SPEC:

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

### Wave 4 — Frontend Base
- Setup React 18 + Vite + Tailwind CSS
- Paleta visual Copa: verde (#009246), amarelo (#FCD116), azul escuro (#0A1628)
- Integração com todos os endpoints do backend

### Wave 5 — Ligas Privadas
- `POST /leagues` — criar liga com código único
- `POST /leagues/{id}/join` — entrar via código
- `GET /leagues/{id}/ranking` — ranking interno da liga

### Wave 6 — Variação de Preço e Coringa
- `POST /scoring/update-prices` — atualiza preços dos jogadores após cada rodada
- `POST /leagues/{id}/joker` — registra uso do coringa (substitui ausente com prioridade)
- UI com selector de coringa e indicadores de variação de preço no Market

**Resultado da sessão:**
- 7 roteadores + 9 tabelas no banco
- 5 páginas + 10 componentes React
- **100 testes passando**

---

## Sessão 4 — Correção de Bug: Salvar Time com Reservas

**Objetivo:** Corrigir erro 422 ao tentar salvar time com reservas opcionais.

**Problema identificado:**
O frontend enviava reservas parciais (ex: `{"MID": 5}`) mas o schema do backend exigia todos os campos obrigatórios (`GK`, `DEF`, `MID`, `FWD`), retornando erro 422.

**Causa raiz:**
```python
# Antes — campos obrigatórios causavam 422 com reservas parciais
class ReservesBody(BaseModel):
    GK: int
    DEF: int
    MID: int
    FWD: int
```

**Correção aplicada:**
```python
# Depois — campos opcionais aceitam reservas parciais
class ReservesBody(BaseModel):
    GK: Optional[int] = None
    DEF: Optional[int] = None
    MID: Optional[int] = None
    FWD: Optional[int] = None
```

**Arquivo modificado:** `backend/app/routers/teams.py`

---

## Sessão 5 — Implementação da Autenticação

**Objetivo:** Implementar o fluxo de cadastro e login que estava na SPEC mas ainda não havia sido implementado.

A funcionalidade `F01: Cadastro e login com email/senha` estava priorizada como P0 na SPEC mas não havia sido coberta na implementação inicial.

**O que foi construído:**

`POST /auth/register`
- Hash da senha com SHA256
- Rejeita emails duplicados (HTTP 409)
- Retorna usuário criado (HTTP 201)

`POST /auth/login`
- Valida credenciais contra o hash armazenado
- Retorna o usuário em caso de sucesso
- Retorna HTTP 401 com mensagem genérica em caso de falha ("Credenciais inválidas")

**Arquivos criados/modificados:**
- `backend/app/routers/auth.py` — novo roteador de autenticação
- `backend/app/models.py` — campo `password_hash` adicionado ao model `User`
- `backend/app/main.py` — registro do roteador `/auth`

**Todos os 100 testes anteriores continuaram passando.**

---

## Resultado Final

```
Cartola Copa 2026
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py          ← 9 tabelas SQLModel
│   │   ├── routers/
│   │   │   ├── auth.py        ← registro e login
│   │   │   ├── players.py     ← listagem com filtros
│   │   │   ├── users.py
│   │   │   ├── teams.py       ← montagem de times
│   │   │   ├── rounds.py      ← rodadas e resultados
│   │   │   ├── scoring.py     ← cálculo de pontos
│   │   │   └── leagues.py     ← ligas privadas
│   │   └── data/
│   │       ├── players.json   ← 32 jogadores, 5 seleções
│   │       └── rounds.json    ← 7 rodadas fictícias
│   └── tests/                 ← 100 testes passando
└── frontend/
    └── src/
        ├── pages/             ← Home, MyTeam, Market, Ranking, League
        └── components/        ← PlayerCard, TeamSelector, RankingTable...
```

| Métrica | Valor |
|---|---|
| Sessões de trabalho | 5 |
| Linhas de código (backend) | ~1.200 |
| Endpoints implementados | 19 |
| Testes automatizados | 100 |
| Componentes React | 10 |
| Páginas | 5 |
| Tabelas no banco | 9 |
