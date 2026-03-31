# PLAN.md -- Cartola Copa 2026

**Versao:** 1.0  
**Data:** 2026-03-30  
**Autor:** Tech Lead  
**Status:** Aprovado para implementacao

---

## 1. Arquitetura Tecnica

### 1.1 Visao Geral

```
+-------------------+        HTTP/JSON        +-------------------+
|                   |  <------------------->  |                   |
|  Frontend (SPA)   |                         |  Backend (API)    |
|  React 18 + Vite  |                         |  FastAPI + SQLite |
|  Tailwind CSS     |                         |  SQLModel (ORM)   |
|  Port 5173        |                         |  Port 8000        |
+-------------------+                         +-------------------+
                                                       |
                                                       v
                                              +-------------------+
                                              |  SQLite Database  |
                                              |  cartola.db       |
                                              +-------------------+
                                                       ^
                                                       |
                                              +-------------------+
                                              |  Seed Data (JSON) |
                                              |  players.json     |
                                              |  rounds.json      |
                                              +-------------------+
```

### 1.2 Justificativa das Escolhas

| Tecnologia | Justificativa |
|---|---|
| **Python 3.11+** | Tipagem moderna com `Optional`, performance melhorada, ecossistema maduro para APIs |
| **FastAPI** | Validacao automatica via Pydantic, documentacao OpenAPI gerada, async nativo, ideal para MVP rapido |
| **SQLite** | Zero configuracao, arquivo unico, suficiente para demo/MVP sem necessidade de servidor de banco |
| **SQLModel** | Unifica SQLAlchemy (ORM) + Pydantic (validacao) em uma unica classe, reduz boilerplate |
| **React 18** | Componentes funcionais com hooks, ecossistema maduro, renderizacao eficiente |
| **Vite** | Build rapido com HMR, configuracao minima, suporte nativo a JSX e env vars |
| **Tailwind CSS** | Utility-first elimina CSS custom, design system via config, responsivo nativo |
| **Fetch nativo** | Sem dependencia extra (sem axios), API moderna e suficiente para o MVP |

### 1.3 Decisoes Arquiteturais

- **Sem autenticacao real:** user_id fixo via header `X-User-Id` ou query param. Simplifica o MVP sem comprometer a estrutura. A tabela User existe para manter integridade referencial.
- **Dados estaticos via JSON:** players.json e rounds.json simulam dados de uma API externa (API-Football). O seed carrega na inicializacao via lifespan.
- **CORS aberto para localhost:** Apenas `http://localhost:5173` permitido em desenvolvimento.
- **Estado local no React:** useState/useEffect sem Redux. O estado e simples o suficiente para o MVP.

---

## 2. Schema do Banco de Dados (SQLite + SQLModel)

### 2.1 Diagrama de Relacionamentos

```
User 1---N Team
User 1---N LeagueMember
Round 1---N Team
Round 1---N PlayerScore
Player 1---N TeamPlayer
Player 1---N PlayerScore
Team 1---N TeamPlayer
League 1---N LeagueMember
League + User + Round 1---0..1 Joker
```

### 2.2 Tabelas e Campos

#### User

```python
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    email: str = Field(unique=True, index=True)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
```

**Nota:** Sem campo de senha. O user_id e enviado via header `X-User-Id`. Em producao, isso seria substituido por JWT.

#### Player

```python
class Player(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    position: str  # "GK" | "DEF" | "MID" | "FWD"
    country: str = Field(index=True)
    base_price: float  # preco original (nao muda)
    current_price: float  # preco atual (varia por rodada)
    photo_url: str = ""
    is_available: bool = Field(default=True)  # pode ser escalado
```

**Validacao:** `position` deve ser um dos valores: GK, DEF, MID, FWD. `current_price` >= 1.0 (minimo $1M).

#### Round

```python
class Round(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    number: int = Field(unique=True)  # 1 a 7
    name: str  # "Fase de Grupos - 1a rodada", "Oitavas de Final", etc.
    status: str = Field(default="upcoming")  # "upcoming" | "open" | "locked" | "finished"
    start_date: str  # ISO date
    end_date: str    # ISO date
```

**Status do ciclo:** upcoming -> open (mercado aberto) -> locked (jogos iniciaram) -> finished (pontuacao calculada).

#### Team

```python
class Team(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    user_id: int = Field(foreign_key="user.id", index=True)
    round_id: int = Field(foreign_key="round.id", index=True)
    captain_id: int = Field(foreign_key="player.id")
    total_cost: float  # custo total dos 15 jogadores
    total_points: Optional[float] = Field(default=None)  # calculado apos rodada
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
```

**Constraint:** Combinacao unica de (user_id, round_id) -- um usuario so tem um time por rodada.

#### TeamPlayer

```python
class TeamPlayer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    team_id: int = Field(foreign_key="team.id", index=True)
    player_id: int = Field(foreign_key="player.id", index=True)
    is_starter: bool = Field(default=True)   # True = titular, False = reserva
    position_in_team: str  # "GK" | "DEF" | "MID" | "FWD"
```

**Regras:**
- 11 registros com `is_starter=True` (1 GK, 4 DEF, 3 MID, 3 FWD)
- 4 registros com `is_starter=False` (1 GK, 1 DEF, 1 MID, 1 FWD)
- `player_id` unico dentro do mesmo `team_id`

#### PlayerScore

```python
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
```

**Constraint:** Combinacao unica de (player_id, round_id).

#### League

```python
class League(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    code: str = Field(unique=True, index=True)  # codigo de 6 caracteres alfanumerico
    owner_id: int = Field(foreign_key="user.id")
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
```

#### LeagueMember

```python
class LeagueMember(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    league_id: int = Field(foreign_key="league.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    joined_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
```

**Constraint:** Combinacao unica de (league_id, user_id).

#### Joker

```python
class Joker(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    league_id: int = Field(foreign_key="league.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    round_id: int = Field(foreign_key="round.id", index=True)
    player_id: int = Field(foreign_key="player.id")  # jogador coringa
```

**Constraint:** Combinacao unica de (league_id, user_id, round_id) -- um coringa por liga por usuario por rodada.

---

## 3. Endpoints da API

### 3.1 Roteador: Players (`/players`)

#### GET /players

Lista jogadores com filtros opcionais.

| Param | Tipo | Obrigatorio | Descricao |
|---|---|---|---|
| `position` | query string | Nao | Filtro por posicao: GK, DEF, MID, FWD |
| `country` | query string | Nao | Filtro por pais |
| `min_price` | query float | Nao | Preco minimo |
| `max_price` | query float | Nao | Preco maximo |
| `search` | query string | Nao | Busca por nome (case insensitive, contains) |

**Response 200:**

```json
{
  "players": [
    {
      "id": 1,
      "name": "Vinicius Jr",
      "position": "FWD",
      "country": "Brasil",
      "current_price": 15.0,
      "base_price": 12.0,
      "photo_url": "",
      "is_available": true
    }
  ],
  "total": 30
}
```

#### GET /players/{player_id}

Retorna um jogador especifico com historico de pontuacao.

**Response 200:**

```json
{
  "id": 1,
  "name": "Vinicius Jr",
  "position": "FWD",
  "country": "Brasil",
  "current_price": 15.0,
  "base_price": 12.0,
  "photo_url": "",
  "is_available": true,
  "scores": [
    {
      "round_id": 1,
      "round_name": "Fase de Grupos - 1a rodada",
      "played": true,
      "goals": 1,
      "assists": 0,
      "total_points": 4.0
    }
  ]
}
```

**Response 404:** `{"detail": "Jogador nao encontrado"}`

---

### 3.2 Roteador: Teams (`/teams`)

#### POST /teams

Cria ou atualiza o time do usuario para uma rodada.

**Header:** `X-User-Id: int`

**Request Body:**

```json
{
  "name": "Meu Time Copa",
  "round_id": 1,
  "captain_id": 1,
  "starters": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
  "reserves": {
    "GK": 12,
    "DEF": 13,
    "MID": 14,
    "FWD": 15
  }
}
```

**Validacoes no servidor (obrigatorias):**
1. Rodada deve estar com status "open"
2. Exatamente 11 starters
3. Formacao correta: 1 GK, 4 DEF, 3 MID, 3 FWD entre titulares
4. Exatamente 4 reserves (1 por posicao)
5. Sem jogadores duplicados (entre titulares e reservas)
6. captain_id deve estar na lista de starters
7. Custo total (titulares + reservas) <= $100M
8. Todos os jogadores devem existir e estar disponiveis

**Response 201:**

```json
{
  "id": 1,
  "name": "Meu Time Copa",
  "user_id": 1,
  "round_id": 1,
  "captain_id": 1,
  "total_cost": 95.5,
  "players": [
    {
      "player_id": 1,
      "name": "Vinicius Jr",
      "position": "FWD",
      "is_starter": true,
      "is_captain": true,
      "current_price": 15.0
    }
  ]
}
```

**Response 400:** `{"detail": "Orcamento excedido. Total: $102.5M, Limite: $100M"}`  
**Response 400:** `{"detail": "Formacao invalida. Esperado: 1 GK, 4 DEF, 3 MID, 3 FWD. Recebido: 1 GK, 3 DEF, 4 MID, 3 FWD"}`  
**Response 400:** `{"detail": "Jogador duplicado no time: id 5"}`  
**Response 400:** `{"detail": "Capitao (id 12) nao esta entre os titulares"}`  
**Response 409:** `{"detail": "Rodada 1 nao esta aberta para escalacao. Status atual: locked"}`

#### GET /teams/{team_id}

Retorna o time com todos os jogadores e pontuacao (se ja calculada).

**Response 200:**

```json
{
  "id": 1,
  "name": "Meu Time Copa",
  "user_id": 1,
  "round_id": 1,
  "round_name": "Fase de Grupos - 1a rodada",
  "captain_id": 1,
  "total_cost": 95.5,
  "total_points": 42.0,
  "players": [
    {
      "player_id": 1,
      "name": "Vinicius Jr",
      "position": "FWD",
      "country": "Brasil",
      "is_starter": true,
      "is_captain": true,
      "played": true,
      "was_substituted": false,
      "points": 8.0,
      "points_with_captain": 16.0,
      "events": {
        "goals": 1,
        "assists": 1,
        "yellow_cards": 0,
        "red_cards": 0,
        "clean_sheet": false,
        "own_goals": 0
      }
    }
  ]
}
```

#### GET /teams/my/current

Retorna o time do usuario na rodada atual (atalho).

**Header:** `X-User-Id: int`

**Response 200:** Mesmo schema de GET /teams/{team_id}  
**Response 404:** `{"detail": "Nenhum time encontrado para a rodada atual"}`

#### GET /teams/my/history

Retorna todos os times do usuario em todas as rodadas (F15).

**Header:** `X-User-Id: int`

**Response 200:**

```json
{
  "teams": [
    {
      "id": 1,
      "round_id": 1,
      "round_name": "Fase de Grupos - 1a rodada",
      "total_points": 42.0,
      "captain": "Vinicius Jr"
    }
  ]
}
```

---

### 3.3 Roteador: Rounds (`/rounds`)

#### GET /rounds

Lista todas as rodadas.

**Response 200:**

```json
{
  "rounds": [
    {
      "id": 1,
      "number": 1,
      "name": "Fase de Grupos - 1a rodada",
      "status": "finished",
      "start_date": "2026-06-11",
      "end_date": "2026-06-14"
    }
  ]
}
```

#### GET /rounds/{round_id}

Retorna detalhes de uma rodada com resultados dos jogos e pontuacao dos jogadores.

**Response 200:**

```json
{
  "id": 1,
  "number": 1,
  "name": "Fase de Grupos - 1a rodada",
  "status": "finished",
  "start_date": "2026-06-11",
  "end_date": "2026-06-14",
  "matches": [
    {
      "home_team": "Brasil",
      "away_team": "Serbia",
      "home_score": 2,
      "away_score": 0,
      "events": [
        {"player_id": 1, "player_name": "Vinicius Jr", "type": "goal", "minute": 23},
        {"player_id": 3, "player_name": "Rodrygo", "type": "assist", "minute": 23}
      ]
    }
  ],
  "player_scores": [
    {
      "player_id": 1,
      "player_name": "Vinicius Jr",
      "total_points": 4.0,
      "played": true
    }
  ]
}
```

#### GET /rounds/current

Retorna a rodada ativa (status "open" ou "locked").

**Response 200:** Mesmo schema de GET /rounds/{round_id}  
**Response 404:** `{"detail": "Nenhuma rodada ativa no momento"}`

---

### 3.4 Roteador: Scoring (`/scoring`)

#### POST /scoring/calculate

Calcula a pontuacao de todos os jogadores de uma rodada e atualiza os times.

**Request Body:**

```json
{
  "round_id": 1
}
```

**Logica de calculo:**
1. Para cada PlayerScore da rodada, calcular total_points com base nos eventos e posicao
2. Para cada Team da rodada:
   a. Para cada titular: se `played=True`, somar pontos (dobrar se capitao)
   b. Se titular nao jogou: buscar reserva da mesma posicao, somar pontos do reserva (sem bonus de capitao)
   c. Se reserva tambem nao jogou: posicao pontua zero
3. Atualizar `team.total_points`
4. Atualizar status da rodada para "finished"

**Response 200:**

```json
{
  "round_id": 1,
  "teams_calculated": 15,
  "top_scorer": {
    "player_name": "Mbappe",
    "points": 10.0
  }
}
```

#### POST /scoring/update-prices

Atualiza os precos dos jogadores apos uma rodada (F14).

**Request Body:**

```json
{
  "round_id": 1
}
```

**Logica:**
1. Calcular media de pontos de todos os jogadores que jogaram na rodada
2. Jogadores acima da media: preco sobe (ex: +10% do excedente)
3. Jogadores abaixo da media: preco desce (ex: -10% do deficit)
4. Preco minimo: $1M

**Response 200:**

```json
{
  "round_id": 1,
  "players_updated": 30,
  "average_points": 3.5,
  "biggest_rise": {"name": "Mbappe", "old_price": 14.0, "new_price": 15.4},
  "biggest_drop": {"name": "Jogador X", "old_price": 5.0, "new_price": 4.2}
}
```

#### GET /ranking

Ranking geral de todos os usuarios.

**Query params:**
- `page` (int, default 1)
- `per_page` (int, default 20)

**Response 200:**

```json
{
  "ranking": [
    {
      "position": 1,
      "user_id": 3,
      "user_name": "Joao",
      "team_name": "Os Craques",
      "total_points": 125.0,
      "rounds_played": 3,
      "variation": 2
    }
  ],
  "total_participants": 50,
  "page": 1,
  "per_page": 20
}
```

**Campo `variation`:** Diferenca de posicoes em relacao a rodada anterior. Positivo = subiu, negativo = caiu, 0 = manteve.

---

### 3.5 Roteador: Leagues (`/leagues`)

#### POST /leagues

Cria uma liga privada.

**Header:** `X-User-Id: int`

**Request Body:**

```json
{
  "name": "Liga dos Amigos"
}
```

**Response 201:**

```json
{
  "id": 1,
  "name": "Liga dos Amigos",
  "code": "A3F7K9",
  "owner_id": 1,
  "members_count": 1
}
```

#### POST /leagues/join

Entra em uma liga por codigo.

**Header:** `X-User-Id: int`

**Request Body:**

```json
{
  "code": "A3F7K9"
}
```

**Response 200:**

```json
{
  "league_id": 1,
  "league_name": "Liga dos Amigos",
  "members_count": 2
}
```

**Response 404:** `{"detail": "Liga nao encontrada com o codigo informado"}`  
**Response 409:** `{"detail": "Voce ja participa desta liga"}`

#### GET /leagues/my

Lista as ligas do usuario.

**Header:** `X-User-Id: int`

**Response 200:**

```json
{
  "leagues": [
    {
      "id": 1,
      "name": "Liga dos Amigos",
      "code": "A3F7K9",
      "members_count": 5,
      "my_position": 2
    }
  ]
}
```

#### GET /leagues/{league_id}/ranking

Ranking da liga privada.

**Response 200:**

```json
{
  "league_id": 1,
  "league_name": "Liga dos Amigos",
  "ranking": [
    {
      "position": 1,
      "user_id": 3,
      "user_name": "Joao",
      "total_points": 130.0,
      "total_points_with_joker": 138.0,
      "variation": 0
    }
  ]
}
```

**Nota:** `total_points_with_joker` inclui os pontos do coringa substituindo titulares ausentes. Esse valor e usado para o ranking da liga.

#### POST /leagues/{league_id}/joker

Define o jogador coringa para uma rodada na liga.

**Header:** `X-User-Id: int`

**Request Body:**

```json
{
  "round_id": 1,
  "player_id": 5
}
```

**Validacoes:**
1. Usuario deve ser membro da liga
2. Rodada deve estar com status "open"
3. Jogador deve existir e estar disponivel

**Response 200:**

```json
{
  "league_id": 1,
  "round_id": 1,
  "joker_player": {
    "id": 5,
    "name": "Mbappe",
    "position": "FWD"
  }
}
```

---

### 3.6 Roteador: Users (`/users`)

#### POST /users

Cria um usuario (cadastro simplificado, sem auth real).

**Request Body:**

```json
{
  "name": "Joao Silva",
  "email": "joao@email.com"
}
```

**Response 201:**

```json
{
  "id": 1,
  "name": "Joao Silva",
  "email": "joao@email.com"
}
```

**Response 409:** `{"detail": "Email ja cadastrado"}`

#### GET /users/{user_id}

Retorna dados do usuario.

**Response 200:**

```json
{
  "id": 1,
  "name": "Joao Silva",
  "email": "joao@email.com",
  "total_points": 125.0,
  "ranking_position": 3
}
```

---

## 4. Estrutura dos JSONs de Dados Estaticos

### 4.1 players.json

Arquivo com 32 jogadores distribuidos em 5 selecoes, cobrindo todas as posicoes.

```json
{
  "players": [
    {
      "id": 1,
      "name": "Alisson",
      "position": "GK",
      "country": "Brasil",
      "base_price": 9.0,
      "photo_url": ""
    },
    {
      "id": 2,
      "name": "Marquinhos",
      "position": "DEF",
      "country": "Brasil",
      "base_price": 8.0,
      "photo_url": ""
    },
    {
      "id": 3,
      "name": "Rodrygo",
      "position": "MID",
      "country": "Brasil",
      "base_price": 11.0,
      "photo_url": ""
    },
    {
      "id": 4,
      "name": "Vinicius Jr",
      "position": "FWD",
      "country": "Brasil",
      "base_price": 15.0,
      "photo_url": ""
    }
  ]
}
```

**Distribuicao obrigatoria (32 jogadores):**

| Pais | GK | DEF | MID | FWD | Total |
|---|---|---|---|---|---|
| Brasil | 2 | 2 | 2 | 2 | 8 |
| Argentina | 1 | 2 | 2 | 2 | 7 |
| Franca | 1 | 2 | 2 | 2 | 7 |
| Alemanha | 1 | 2 | 1 | 1 | 5 |
| Inglaterra | 1 | 2 | 1 | 1 | 5 |

**Total por posicao:** 6 GK, 10 DEF, 8 MID, 8 FWD = 32 jogadores.

**Faixa de precos sugerida:**

| Posicao | Preco min | Preco max |
|---|---|---|
| GK | $4M | $10M |
| DEF | $4M | $9M |
| MID | $5M | $12M |
| FWD | $6M | $15M |

### 4.2 rounds.json

Arquivo com 7 rodadas. As primeiras 3 rodadas devem ter status "finished" com resultados completos para permitir testes de pontuacao. A rodada 4 deve estar "open" (rodada atual). As rodadas 5-7 devem estar "upcoming".

```json
{
  "rounds": [
    {
      "id": 1,
      "number": 1,
      "name": "Fase de Grupos - 1a rodada",
      "status": "finished",
      "start_date": "2026-06-11",
      "end_date": "2026-06-14",
      "matches": [
        {
          "home_team": "Brasil",
          "away_team": "Serbia",
          "home_score": 2,
          "away_score": 0,
          "events": [
            {
              "player_id": 4,
              "type": "goal",
              "minute": 23
            },
            {
              "player_id": 3,
              "type": "assist",
              "minute": 23
            },
            {
              "player_id": 4,
              "type": "goal",
              "minute": 78
            },
            {
              "player_id": 2,
              "type": "assist",
              "minute": 78
            }
          ]
        },
        {
          "home_team": "Argentina",
          "away_team": "Alemanha",
          "home_score": 1,
          "away_score": 1,
          "events": [
            {
              "player_id": 12,
              "type": "goal",
              "minute": 34
            },
            {
              "player_id": 25,
              "type": "goal",
              "minute": 67
            },
            {
              "player_id": 13,
              "type": "yellow_card",
              "minute": 55
            }
          ]
        }
      ],
      "player_participation": [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 25, 26, 27, 28, 29, 30]
    }
  ]
}
```

**Tipos de evento validos:** `goal`, `assist`, `yellow_card`, `red_card`, `own_goal`.

**Campo `player_participation`:** Lista de IDs de jogadores que entraram em campo na rodada. Usado para determinar `played=True` e calcular clean sheets.

**Calculo de clean sheet:** Um jogador GK ou DEF tem `clean_sheet=True` se:
- Ele jogou na rodada (`played=True`)
- Seu pais nao sofreu gol em nenhum jogo da rodada

---

## 5. Componentes e Paginas React

### 5.1 Estrutura de Arquivos

```
frontend/
  src/
    components/
      PlayerCard.jsx        # Card de jogador no mercado
      TeamSelector.jsx      # Grid de formacao para montar time
      RankingTable.jsx      # Tabela de ranking (geral ou liga)
      RoundResults.jsx      # Resultados dos jogos de uma rodada
      LeagueCard.jsx        # Card de liga privada
      BudgetBar.jsx         # Barra de orcamento restante
      PositionSlot.jsx      # Slot de posicao no TeamSelector
      Spinner.jsx           # Loading spinner reutilizavel
      ErrorMessage.jsx      # Mensagem de erro reutilizavel
      Navbar.jsx            # Navegacao principal
    pages/
      Home.jsx              # Dashboard com rodada atual e resumo
      MyTeam.jsx            # Montagem e visualizacao do time
      Market.jsx            # Lista de jogadores disponiveis
      Ranking.jsx           # Ranking geral
      League.jsx            # Ligas privadas (criar, entrar, ranking)
    services/
      api.js                # Funcoes de chamada a API
    App.jsx                 # Rotas e layout principal
    main.jsx                # Entry point (ReactDOM.createRoot)
  public/
    favicon.ico
  index.html
  package.json
  tailwind.config.js
  vite.config.js
  .env                      # VITE_API_URL=http://localhost:8000
```

### 5.2 Descricao dos Componentes

#### PlayerCard

```jsx
/**
 * Card de jogador com informacoes e acao de add/remove.
 *
 * @param {Object} props
 * @param {Object} props.player - {id, name, position, country, current_price, photo_url}
 * @param {boolean} props.isSelected - Se o jogador esta no time
 * @param {boolean} props.isCaptain - Se o jogador e capitao
 * @param {function} props.onToggle - Callback ao clicar add/remove
 * @param {function} props.onSetCaptain - Callback ao definir capitao
 * @param {boolean} props.disabled - Desabilitar interacao (orcamento estourado, posicao cheia)
 */
```

**Visual:** Card com fundo slate-800, borda colorida por posicao (green para GK, blue para DEF, yellow para MID, red para FWD). Badge de posicao, bandeira do pais, preco em destaque.

#### TeamSelector

```jsx
/**
 * Grid visual de formacao 1-4-3-3 com slots para cada posicao.
 * Mostra titulares, reservas, capitao e orcamento.
 *
 * @param {Object} props
 * @param {Array} props.starters - Array de 11 jogadores titulares
 * @param {Object} props.reserves - {GK: player, DEF: player, MID: player, FWD: player}
 * @param {number} props.captainId - ID do capitao
 * @param {number} props.budget - Orcamento restante
 * @param {function} props.onRemovePlayer - Callback para remover jogador
 * @param {function} props.onSetCaptain - Callback para definir capitao
 * @param {function} props.onConfirm - Callback para confirmar time
 * @param {Array} props.errors - Lista de erros de validacao
 */
```

**Visual:** Layout de campo de futebol estilizado. Slots organizados em linhas: 1 GK no fundo, 4 DEF, 3 MID, 3 FWD na frente. Reservas em linha abaixo separada. BudgetBar no topo.

#### RankingTable

```jsx
/**
 * Tabela de ranking com posicao, nome, pontos e variacao.
 *
 * @param {Object} props
 * @param {Array} props.ranking - Array de {position, user_name, team_name, total_points, variation}
 * @param {number} props.currentUserId - Para destacar a linha do usuario atual
 * @param {boolean} props.isLeague - Se e ranking de liga (mostra pontos com coringa)
 * @param {boolean} props.loading - Estado de carregamento
 */
```

#### RoundResults

```jsx
/**
 * Exibe resultados dos jogos de uma rodada.
 *
 * @param {Object} props
 * @param {Object} props.round - {id, name, status, matches: [...]}
 * @param {boolean} props.loading
 */
```

#### LeagueCard

```jsx
/**
 * Card de liga privada com nome, codigo, membros e posicao do usuario.
 *
 * @param {Object} props
 * @param {Object} props.league - {id, name, code, members_count, my_position}
 * @param {function} props.onClick - Navegar para detalhes da liga
 */
```

#### BudgetBar

```jsx
/**
 * Barra visual de orcamento. Verde quando ok, amarelo quando < 20%, vermelho quando estourado.
 *
 * @param {Object} props
 * @param {number} props.total - Orcamento total (100)
 * @param {number} props.spent - Valor gasto
 */
```

### 5.3 Descricao das Paginas

#### Home.jsx

- Resumo da rodada atual (status, jogos, pontuacao do time do usuario)
- Link rapido para montar/editar time se rodada aberta
- Mini ranking (top 5)
- Ultimos resultados

#### MyTeam.jsx

- Se rodada aberta: modo edicao com TeamSelector
- Se rodada locked/finished: modo visualizacao com pontuacao
- Abas para alternar entre rodadas (historico)

#### Market.jsx

- Lista de jogadores com filtros (posicao, pais, preco, busca por nome)
- Grid de PlayerCards
- Indicador visual de jogadores ja selecionados
- Resumo do orcamento no topo

#### Ranking.jsx

- RankingTable com paginacao
- Filtro por rodada (pontuacao acumulada ate rodada X)
- Destaque na posicao do usuario logado

#### League.jsx

- Lista de ligas do usuario (LeagueCards)
- Botao "Criar Liga" (modal com nome)
- Botao "Entrar em Liga" (modal com codigo)
- Ao clicar em uma liga: ranking da liga + configuracao de coringa

### 5.4 services/api.js

```javascript
const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

// Header com user_id (simulando autenticacao)
function getHeaders(userId) {
  return {
    "Content-Type": "application/json",
    "X-User-Id": String(userId),
  };
}

// Players
export async function fetchPlayers(filters = {}) { /* GET /players?... */ }
export async function fetchPlayer(id) { /* GET /players/{id} */ }

// Teams
export async function createTeam(userId, teamData) { /* POST /teams */ }
export async function fetchTeam(teamId) { /* GET /teams/{teamId} */ }
export async function fetchMyCurrentTeam(userId) { /* GET /teams/my/current */ }
export async function fetchMyTeamHistory(userId) { /* GET /teams/my/history */ }

// Rounds
export async function fetchRounds() { /* GET /rounds */ }
export async function fetchRound(id) { /* GET /rounds/{id} */ }
export async function fetchCurrentRound() { /* GET /rounds/current */ }

// Ranking
export async function fetchRanking(page, perPage) { /* GET /ranking */ }

// Leagues
export async function createLeague(userId, name) { /* POST /leagues */ }
export async function joinLeague(userId, code) { /* POST /leagues/join */ }
export async function fetchMyLeagues(userId) { /* GET /leagues/my */ }
export async function fetchLeagueRanking(leagueId) { /* GET /leagues/{id}/ranking */ }
export async function setJoker(userId, leagueId, roundId, playerId) { /* POST /leagues/{id}/joker */ }

// Users
export async function createUser(name, email) { /* POST /users */ }
export async function fetchUser(id) { /* GET /users/{id} */ }
```

---

## 6. Ordem de Implementacao

### Fase 1 -- Setup e Modelos de Dados (Backend Dev)

**Duracao estimada:** 1 dia  
**Dependencias:** Nenhuma (ponto de partida)

| # | Tarefa | Arquivo | Responsavel |
|---|--------|---------|-------------|
| 1.1 | Criar estrutura de pastas do backend | `backend/` | Backend Dev |
| 1.2 | Configurar `requirements.txt` | `backend/requirements.txt` | Backend Dev |
| 1.3 | Implementar `database.py` (engine SQLite, create_db_and_tables) | `backend/app/database.py` | Backend Dev |
| 1.4 | Implementar todos os models em `models.py` | `backend/app/models.py` | Backend Dev |
| 1.5 | Implementar `main.py` com lifespan (criar tabelas + seed) | `backend/app/main.py` | Backend Dev |
| 1.6 | Criar `players.json` com 32 jogadores | `backend/app/data/players.json` | Backend Dev |
| 1.7 | Criar `rounds.json` com 7 rodadas | `backend/app/data/rounds.json` | Backend Dev |
| 1.8 | Implementar funcao de seed (carregar JSONs para o banco) | `backend/app/database.py` | Backend Dev |
| 1.9 | Configurar CORS no main.py | `backend/app/main.py` | Backend Dev |

**Criterio de done:**
- `uvicorn app.main:app --reload` sobe sem erros
- Banco SQLite criado com todas as tabelas
- Dados de seed carregados (32 jogadores, 7 rodadas)
- Swagger UI acessivel em `/docs`

### Fase 2 -- Backend Core: Players, Users, Rounds, Teams (Backend Dev)

**Duracao estimada:** 2 dias  
**Dependencias:** Fase 1 concluida

| # | Tarefa | Arquivo | Responsavel |
|---|--------|---------|-------------|
| 2.1 | Roteador `/users` (POST, GET) | `backend/app/routers/users.py` | Backend Dev |
| 2.2 | Roteador `/players` (GET lista com filtros, GET por id) | `backend/app/routers/players.py` | Backend Dev |
| 2.3 | Roteador `/rounds` (GET lista, GET por id, GET current) | `backend/app/routers/rounds.py` | Backend Dev |
| 2.4 | Roteador `/teams` (POST criar, GET por id, GET my/current, GET my/history) | `backend/app/routers/teams.py` | Backend Dev |
| 2.5 | Validacao de formacao no POST /teams | `backend/app/routers/teams.py` | Backend Dev |
| 2.6 | Validacao de orcamento no POST /teams | `backend/app/routers/teams.py` | Backend Dev |
| 2.7 | Validacao de duplicatas no POST /teams | `backend/app/routers/teams.py` | Backend Dev |
| 2.8 | Testes: test_players.py | `backend/tests/test_players.py` | Backend Dev |
| 2.9 | Testes: test_teams.py (formacao, budget, duplicatas) | `backend/tests/test_teams.py` | Backend Dev |

**Criterio de done:**
- Todos os endpoints respondem com status codes corretos
- Filtros de jogadores funcionam (posicao, pais, preco, busca)
- Time criado com validacao completa (formacao, budget, duplicatas, capitao)
- Testes passando com banco in-memory

### Fase 3 -- Scoring e Ranking (Backend Dev)

**Duracao estimada:** 1.5 dias  
**Dependencias:** Fase 2 concluida (precisa de teams e rounds)

| # | Tarefa | Arquivo | Responsavel |
|---|--------|---------|-------------|
| 3.1 | POST /scoring/calculate (pontuacao por jogador) | `backend/app/routers/scoring.py` | Backend Dev |
| 3.2 | Logica de substituicao automatica (titular ausente -> reserva) | `backend/app/routers/scoring.py` | Backend Dev |
| 3.3 | Logica de capitao (dobrar pontos) | `backend/app/routers/scoring.py` | Backend Dev |
| 3.4 | Logica de clean sheet (verificar gols sofridos do pais) | `backend/app/routers/scoring.py` | Backend Dev |
| 3.5 | GET /ranking (ranking geral com variacao) | `backend/app/routers/scoring.py` | Backend Dev |
| 3.6 | Testes: test_scoring.py (todos os cenarios da tabela de pontuacao) | `backend/tests/test_scoring.py` | Backend Dev |

**Cenarios de teste obrigatorios (test_scoring.py):**

```
test_scoring_goal_forward         -> +4 pontos
test_scoring_goal_defender        -> +6 pontos
test_scoring_goal_goalkeeper      -> +6 pontos
test_scoring_assist               -> +3 pontos
test_scoring_clean_sheet_gk       -> +5 pontos
test_scoring_clean_sheet_def      -> +3 pontos
test_scoring_yellow_card          -> -1 ponto
test_scoring_red_card             -> -3 pontos
test_scoring_own_goal             -> -2 pontos
test_scoring_captain_doubles      -> pontos x2
test_scoring_captain_absent       -> reserva sem bonus de capitao
test_scoring_sub_auto_reserve     -> reserva entra quando titular ausente
test_scoring_sub_both_absent      -> posicao pontua zero
test_scoring_player_not_played    -> zero pontos (sem penalizacao)
test_scoring_multiple_events      -> gol + assist + yellow = 4+3-1 = 6
```

**Criterio de done:**
- Pontuacao calculada corretamente para todos os eventos
- Substituicao automatica funciona (titular ausente -> reserva)
- Capitao com pontos dobrados; reserva substituindo capitao sem bonus
- Ranking geral ordenado por pontos acumulados
- Todos os 15 testes de scoring passando

### Fase 4 -- Frontend Base (Frontend Dev)

**Duracao estimada:** 3 dias  
**Dependencias:** Fase 2 concluida (endpoints de players, teams, rounds disponíveis)

| # | Tarefa | Arquivo | Responsavel |
|---|--------|---------|-------------|
| 4.1 | Setup projeto Vite + React + Tailwind | `frontend/` | Frontend Dev |
| 4.2 | Configurar tailwind.config.js com paleta do design system | `frontend/tailwind.config.js` | Frontend Dev |
| 4.3 | Criar .env com VITE_API_URL | `frontend/.env` | Frontend Dev |
| 4.4 | Implementar services/api.js | `frontend/src/services/api.js` | Frontend Dev |
| 4.5 | Componentes base: Spinner, ErrorMessage, Navbar | `frontend/src/components/` | Frontend Dev |
| 4.6 | Componente PlayerCard | `frontend/src/components/PlayerCard.jsx` | Frontend Dev |
| 4.7 | Componente BudgetBar | `frontend/src/components/BudgetBar.jsx` | Frontend Dev |
| 4.8 | Componente TeamSelector (grid de formacao) | `frontend/src/components/TeamSelector.jsx` | Frontend Dev |
| 4.9 | Componente RankingTable | `frontend/src/components/RankingTable.jsx` | Frontend Dev |
| 4.10 | Componente RoundResults | `frontend/src/components/RoundResults.jsx` | Frontend Dev |
| 4.11 | Pagina Home.jsx | `frontend/src/pages/Home.jsx` | Frontend Dev |
| 4.12 | Pagina Market.jsx (filtros + grid de PlayerCards) | `frontend/src/pages/Market.jsx` | Frontend Dev |
| 4.13 | Pagina MyTeam.jsx (TeamSelector + confirmacao) | `frontend/src/pages/MyTeam.jsx` | Frontend Dev |
| 4.14 | Pagina Ranking.jsx | `frontend/src/pages/Ranking.jsx` | Frontend Dev |
| 4.15 | App.jsx com React Router e layout | `frontend/src/App.jsx` | Frontend Dev |

**Criterio de done:**
- Todas as paginas renderizam sem erros
- Navegacao entre paginas funciona
- Dados carregados da API e exibidos corretamente
- Loading states visiveis em todas as chamadas async
- Erros da API exibidos com mensagem amigavel
- Layout responsivo (mobile e desktop)
- Montagem de time funcional: selecionar, remover, capitao, confirmar
- Validacao visual de orcamento (BudgetBar muda de cor)

### Fase 5 -- Ligas Privadas (Backend Dev + Frontend Dev)

**Duracao estimada:** 2 dias  
**Dependencias:** Fase 3 + Fase 4 concluidas

| # | Tarefa | Arquivo | Responsavel |
|---|--------|---------|-------------|
| 5.1 | Roteador `/leagues` (POST criar, POST join, GET my, GET ranking) | `backend/app/routers/leagues.py` | Backend Dev |
| 5.2 | Logica de geracao de codigo unico (6 chars alfanumerico) | `backend/app/routers/leagues.py` | Backend Dev |
| 5.3 | Testes: test_leagues.py | `backend/tests/test_leagues.py` | Backend Dev |
| 5.4 | Componente LeagueCard | `frontend/src/components/LeagueCard.jsx` | Frontend Dev |
| 5.5 | Pagina League.jsx (lista, criar, entrar, ranking) | `frontend/src/pages/League.jsx` | Frontend Dev |
| 5.6 | Adicionar rotas de leagues em api.js | `frontend/src/services/api.js` | Frontend Dev |

**Criterio de done:**
- Criar liga gera codigo unico
- Entrar por codigo funciona; codigo invalido retorna 404
- Ranking da liga separado do geral
- Frontend exibe ligas, permite criar e entrar

### Fase 6 -- Features P1: Variacao de Preco e Coringa (Backend Dev + Frontend Dev)

**Duracao estimada:** 1.5 dias  
**Dependencias:** Fase 5 concluida

| # | Tarefa | Arquivo | Responsavel |
|---|--------|---------|-------------|
| 6.1 | POST /scoring/update-prices | `backend/app/routers/scoring.py` | Backend Dev |
| 6.2 | Logica de variacao (media, +/-, piso $1M) | `backend/app/routers/scoring.py` | Backend Dev |
| 6.3 | POST /leagues/{id}/joker + logica de substituicao por coringa | `backend/app/routers/leagues.py` | Backend Dev |
| 6.4 | Calculo de ranking da liga com coringa | `backend/app/routers/leagues.py` | Backend Dev |
| 6.5 | Testes: test_price_variation.py | `backend/tests/test_price_variation.py` | Backend Dev |
| 6.6 | Testes: test_joker.py | `backend/tests/test_joker.py` | Backend Dev |
| 6.7 | UI de selecao de coringa na pagina League | `frontend/src/pages/League.jsx` | Frontend Dev |
| 6.8 | Indicadores de variacao de preco no Market | `frontend/src/pages/Market.jsx` | Frontend Dev |

**Cenarios de teste do coringa:**

```
test_joker_replaces_absent_starter     -> coringa entra no lugar do titular ausente
test_joker_priority_over_reserve       -> coringa tem prioridade sobre reserva
test_joker_not_played                  -> coringa nao jogou, reserva entra
test_joker_all_absent                  -> titular, coringa e reserva ausentes = zero
test_joker_only_in_league_ranking      -> ranking geral nao e afetado
test_joker_different_per_league        -> coringa pode variar entre ligas do mesmo usuario
```

**Criterio de done:**
- Precos atualizados corretamente apos rodada
- Nenhum preco abaixo de $1M
- Coringa funciona com prioridade correta (coringa > reserva)
- Coringa afeta apenas ranking da liga, nao o geral
- UI permite selecionar coringa por liga por rodada

---

## 7. Criterios de Done por Modulo

### 7.1 Backend -- Models e Database

- [ ] Todas as 9 tabelas criadas no SQLite
- [ ] Constraints de unicidade funcionando (user+round, player+round, league+user, etc.)
- [ ] Seed idempotente: rodar duas vezes nao duplica dados
- [ ] 32 jogadores e 7 rodadas carregados corretamente

### 7.2 Backend -- Players

- [ ] GET /players retorna lista completa
- [ ] Filtros por position, country, min_price, max_price, search funcionam isolados e combinados
- [ ] GET /players/{id} retorna 404 para id inexistente
- [ ] Response models tipados com response_model

### 7.3 Backend -- Teams

- [ ] POST /teams rejeita formacao invalida com mensagem clara
- [ ] POST /teams rejeita orcamento acima de $100M com valor excedido na mensagem
- [ ] POST /teams rejeita jogadores duplicados
- [ ] POST /teams rejeita capitao fora dos titulares
- [ ] POST /teams rejeita quando rodada nao esta "open"
- [ ] POST /teams aceita time valido e retorna 201
- [ ] GET /teams/{id} retorna time com jogadores e pontuacao
- [ ] GET /teams/my/current retorna time da rodada ativa

### 7.4 Backend -- Scoring

- [ ] Todos os 15 cenarios de teste passando (secao 6, Fase 3)
- [ ] Substituicao automatica por reserva funciona
- [ ] Capitao com pontos dobrados
- [ ] Capitao ausente: reserva sem bonus
- [ ] Clean sheet calculado corretamente (baseado em gols sofridos pelo pais)
- [ ] Ranking geral ordenado e com variacao calculada

### 7.5 Backend -- Leagues

- [ ] Codigo unico de 6 caracteres gerado
- [ ] Entrar por codigo funciona; codigo invalido retorna 404
- [ ] Mesmo usuario nao pode entrar duas vezes na mesma liga (409)
- [ ] Ranking da liga calculado separadamente

### 7.6 Backend -- Variacao de Preco

- [ ] Precos atualizados apos rodada com base na media
- [ ] Nenhum jogador com preco < $1M
- [ ] Jogadores que nao jogaram mantem preco

### 7.7 Backend -- Coringa

- [ ] Coringa substitui titular ausente com prioridade sobre reserva
- [ ] Coringa nao afeta ranking geral
- [ ] Configuravel por liga (mesmo usuario, ligas diferentes, coringas diferentes)

### 7.8 Frontend -- Componentes

- [ ] PlayerCard exibe todos os dados e responde a add/remove
- [ ] TeamSelector valida formacao visualmente (slots preenchidos/vazios)
- [ ] BudgetBar muda cor conforme orcamento (verde > amarelo > vermelho)
- [ ] RankingTable destaca usuario atual
- [ ] Todos os componentes com PropTypes ou JSDoc
- [ ] Loading state (Spinner) em todas as chamadas async
- [ ] Error state com mensagem amigavel em caso de falha

### 7.9 Frontend -- Paginas

- [ ] Home exibe resumo da rodada atual e mini ranking
- [ ] Market exibe jogadores com filtros funcionais
- [ ] MyTeam permite montar time completo e confirmar
- [ ] MyTeam bloqueia edicao quando rodada nao esta aberta
- [ ] Ranking exibe ranking geral com paginacao
- [ ] League permite criar, entrar e ver ranking de ligas
- [ ] Navegacao entre paginas sem erros
- [ ] Layout responsivo em mobile (375px) e desktop (1280px)

### 7.10 QA -- Checklist de Seguranca

- [ ] Validacao de input nos endpoints (Pydantic via SQLModel)
- [ ] Budget validation no servidor (nao apenas frontend)
- [ ] Posicoes validadas no servidor
- [ ] Jogadores duplicados rejeitados no servidor
- [ ] Sem dados sensiveis hardcoded no JS
- [ ] Sem eval() ou innerHTML com dados da API
- [ ] CORS configurado apenas para origem permitida
- [ ] Testes para todos os cenarios de pontuacao

---

## 8. Distribuicao de Tarefas por Papel

### Backend Dev

| Fase | Tarefas | Estimativa |
|---|---|---|
| Fase 1 | Setup, models, database, seed, JSONs | 1 dia |
| Fase 2 | Roteadores players, users, rounds, teams + testes | 2 dias |
| Fase 3 | Scoring, ranking, substituicao, capitao + testes | 1.5 dias |
| Fase 5 | Leagues (criar, entrar, ranking) + testes | 1 dia |
| Fase 6 | Variacao de preco, coringa + testes | 1.5 dias |
| **Total** | | **7 dias** |

### Frontend Dev

| Fase | Tarefas | Estimativa |
|---|---|---|
| Fase 4 | Setup, componentes base, todas as paginas P0 | 3 dias |
| Fase 5 | LeagueCard, pagina League | 1 dia |
| Fase 6 | UI de coringa, variacao de preco no Market | 0.5 dia |
| **Total** | | **4.5 dias** |

### QA

| Fase | Tarefas | Estimativa |
|---|---|---|
| Fase 2-3 | Revisao de testes backend, cenarios nao cobertos | 1 dia |
| Fase 4 | Teste manual de fluxos frontend, responsividade | 1 dia |
| Fase 5-6 | Testes de ligas e coringa, checklist de seguranca | 1 dia |
| **Total** | | **3 dias** |

---

## 9. Dependencias e Pacotes

### Backend (`requirements.txt`)

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlmodel==0.0.22
pytest==8.3.0
httpx==0.27.0
```

### Frontend (`package.json` -- dependencias principais)

```json
{
  "dependencies": {
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "react-router-dom": "^6.26.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.0",
    "autoprefixer": "^10.4.0",
    "postcss": "^8.4.0",
    "prop-types": "^15.8.0",
    "tailwindcss": "^3.4.0",
    "vite": "^5.4.0"
  }
}
```

### tailwind.config.js

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        copa: {
          green: "#009246",
          yellow: "#FCD116",
          dark: "#0A1628",
          card: "#0F1F3A",
        },
      },
    },
  },
  plugins: [],
};
```
