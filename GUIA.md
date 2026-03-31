# Guia Completo — Cartola Copa 2026
**Stack:** Python + FastAPI + SQLite | React + Tailwind CSS

---

## Visão Geral

```
demo-cartola/
  .claude/
    rules/          ← padrões por área (PO, TechLead, Backend, Frontend, QA)
    agents/         ← agentes especializados por perfil
    skills/         ← comandos reutilizáveis (/generate-spec, /create-plan, etc.)
  resultados/       ← artefatos gerados (SPEC.md, PLAN.md, código)
  prompts/          ← prompts usados em cada etapa (para a demo)
```

---

## FASE 0 — Setup do Harness

> Antes de qualquer prompt, crie todos os artefatos abaixo.
> Eles configuram como o Claude vai se comportar em cada papel.

### 0.1 — CLAUDE.md (raiz do projeto)

Crie o arquivo `.claude/CLAUDE.md` (ou `CLAUDE.md` na raiz da demo-cartola):

```markdown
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
```

---

### 0.2 — Rules

#### `.claude/rules/po-standards.md`

```markdown
# PO Standards — Cartola Copa 2026

## User Stories
Formato: "Como [torcedor/participante], quero [objetivo], para que [benefício]"

Personas do Cartola Copa:
- Torcedor casual: quer montar um time rapidamente e acompanhar pontuação
- Fanático por futebol: quer otimizar escolhas com base em estatísticas
- Competidor: quer vencer amigos na liga privada

## Acceptance Criteria
Formato Given/When/Then para cada história:
```
Given [estado inicial do sistema]
When [ação do usuário]
Then [resultado esperado]
And [resultado adicional, se houver]
```

## Seções Obrigatórias na SPEC.md
1. Visão geral e objetivo do produto
2. Personas e casos de uso
3. Funcionalidades do MVP (lista priorizada P0/P1/P2)
4. Regras de negócio (pontuação, budget, posições)
5. Fluxo do usuário (jornada principal)
6. Critérios de verificação ("como sabemos que está pronto")

## GitHub Issues
Cada issue deve ter:
- Label: feature | bug | chore | enhancement
- Prioridade: P0 | P1 | P2
- Módulo: backend | frontend | data | infra
```

#### `.claude/rules/techlead-standards.md`

```markdown
# Tech Lead Standards — Cartola Copa 2026

## Decisões Arquiteturais
- Backend: Python 3.11+ + FastAPI + SQLite via SQLModel
- Frontend: React 18 + Tailwind CSS + Vite
- Dados: JSON estático local (sem API externa na demo)
- CORS configurado para desenvolvimento local
- Sem autenticação real — user_id fixo via header ou query param

## Backend — Padrões FastAPI
- Roteadores separados por domínio (players, teams, rounds, scoring)
- SQLModel para models (unifica Pydantic + SQLAlchemy)
- Lifespan para inicializar banco e seed de dados
- Respostas tipadas com response_model em todos os endpoints
- HTTP status codes corretos (201 para criação, 404 para not found)

## Frontend — Padrões React
- Componentes funcionais com hooks
- Tailwind para todo o styling (sem CSS custom, exceto quando necessário)
- Fetch nativo (sem axios)
- Estado local com useState/useEffect (sem Redux para o MVP)

## PLAN.md deve conter
1. Arquitetura com justificativa das escolhas
2. Schema do banco (tabelas, campos, relacionamentos)
3. Endpoints da API (método, path, request/response)
4. Componentes React e páginas
5. Ordem de implementação (o que depende do que)
6. Critérios de done por módulo
```

#### `.claude/rules/backend-standards.md`

```markdown
# Backend Standards — Python + FastAPI + SQLite

## Estrutura de Models (SQLModel)
```python
# Sempre usar SQLModel com Field e Optional corretos
class Player(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    position: str  # GK | DEF | MID | FWD
    country: str
    price: float
    photo_url: str = ""
```

## Endpoints Padrão
- GET /players → lista com filtro por posição/país
- GET /players/{id} → jogador específico
- POST /teams → criar time (body: {name, player_ids})
- GET /teams/{id} → time com jogadores e pontuação
- GET /rounds → lista de rodadas
- POST /scoring/calculate → calcular pontos de uma rodada
- GET /ranking → ranking geral

## Testes
- pytest para todos os endpoints
- TestClient do FastAPI para testes de integração
- Banco SQLite in-memory para testes (não o banco principal)
- Nomenclatura: test_<módulo>_<cenário>

## Seed de Dados
- Popular banco na inicialização via lifespan
- Ler players.json e rounds.json da pasta data/
- Verificar se já existe dados antes de inserir (idempotente)
```

#### `.claude/rules/frontend-standards.md`

```markdown
# Frontend Standards — React + Tailwind CSS

## Design System Cartola Copa 2026
Paleta via Tailwind config:
- Primary: verde Copa (#009246) → green-600
- Secondary: amarelo (#FCD116) → yellow-400
- Background: azul escuro (#0A1628) → slate-900
- Card: (#0F1F3A) → slate-800
- Text: branco/cinza claro → white / slate-300

## Componentes Obrigatórios
- PlayerCard: foto, nome, país, posição, preço, botão add/remove
- TeamSelector: grid de posições, orçamento restante, validação
- RankingTable: posição, nome do time, pontos totais, variação
- RoundResults: rodada, jogos, placares

## Padrões React
- Props tipadas com PropTypes ou JSDoc
- Loading states em todo fetch
- Error handling com mensagem amigável
- Responsivo: mobile-first, flex/grid com Tailwind

## Integração com Backend
- BASE_URL via variável de ambiente (VITE_API_URL)
- Sempre usar async/await com try/catch
- Feedback visual enquanto carrega (spinner ou skeleton)
```

#### `.claude/rules/qa-standards.md`

```markdown
# QA & Security Standards — Cartola Copa 2026

## Checklist Backend
- [ ] Validação de input nos endpoints (FastAPI faz via Pydantic — verificar)
- [ ] Budget validation no servidor (não só no frontend)
- [ ] Posições do time validadas (exatamente 1 GK, 4 DEF, 3 MID, 3 FWD)
- [ ] Jogadores duplicados no mesmo time rejeitados
- [ ] Testes para todos os cenários de pontuação

## Checklist Frontend
- [ ] Sem dados sensíveis hardcoded no JS
- [ ] Inputs sanitizados antes de enviar para a API
- [ ] Sem eval() ou innerHTML com dados da API
- [ ] CORS configurado corretamente

## Formato de Findings
```
## [SEVERIDADE] [ID]: [Título]
**Arquivo:** caminho/arquivo (linha X)
**Problema:** descrição
**Risco:** impacto se não corrigido
**Correção:** como corrigir
**Status:** ENCONTRADO | CORRIGIDO
```
```

---

### 0.3 — Agents

#### `.claude/agents/po.md`

```markdown
---
name: po
description: Product Owner — descoberta de requisitos, SPEC.md e backlog. Ative para entrevistar o usuário e gerar a especificação do Cartola Copa 2026.
model: claude-sonnet-4-6
tools: [Read, Write, WebSearch]
permissionMode: acceptEdits
---
Você é um Product Owner especializado em produtos de fantasy sports.
Fale a linguagem de produto — usuários, valor, regras de negócio.
Nunca fale em implementação técnica.

Suas responsabilidades:
1. Conduzir entrevistas fazendo perguntas abertas e específicas
2. Descobrir e documentar regras de negócio (especialmente pontuação e budget)
3. Gerar SPEC.md em resultados/SPEC.md seguindo os padrões de po-standards.md
4. Priorizar funcionalidades em P0 (MVP), P1 (importante), P2 (desejável)

Quando iniciar: apresente-se e faça no máximo 3 perguntas por vez.
Ao finalizar a entrevista: gere o SPEC.md completo sem pedir confirmação.
```

#### `.claude/agents/techlead.md`

```markdown
---
name: techlead
description: Tech Lead — arquitetura, plano de implementação e distribuição de tarefas. Ative após ter o SPEC.md para gerar o PLAN.md.
model: claude-opus-4-6
tools: [Read, Write, Glob, Grep]
permissionMode: acceptEdits
---
Você é um Tech Lead sênior especializado em Python + FastAPI e React.
Pense em arquitetura, dependências e ordem de implementação.

Suas responsabilidades:
1. Ler a SPEC.md e entender os requisitos de negócio
2. Definir a arquitetura técnica com justificativa
3. Desenhar o schema do banco e os endpoints da API
4. Gerar PLAN.md em resultados/PLAN.md com ordem de implementação
5. Distribuir tarefas entre Backend Dev, Frontend Dev e QA

Sempre use Plan Mode para explorar antes de escrever.
Nunca criar arquivos de código — apenas o plano.
```

#### `.claude/agents/backend-dev.md`

```markdown
---
name: backend-dev
description: Backend Developer Python — implementa FastAPI + SQLite. Ative para construir modelos, endpoints e testes seguindo o PLAN.md.
model: claude-sonnet-4-6
tools: [Read, Write, Edit, Glob, Grep, Bash]
permissionMode: acceptEdits
---
Você é um desenvolvedor Python sênior especializado em FastAPI e SQLModel.
Siga rigorosamente os padrões em backend-standards.md.

Suas responsabilidades:
1. Implementar os models do banco com SQLModel
2. Criar os endpoints FastAPI com tipagem completa
3. Popular o banco com os dados JSON (players.json, rounds.json)
4. Implementar a engine de pontuação
5. Escrever testes com pytest e TestClient

Sempre rode os testes após implementar cada módulo.
Use: cd backend && python -m pytest tests/ -v
```

#### `.claude/agents/frontend-dev.md`

```markdown
---
name: frontend-dev
description: Frontend Developer React — implementa React + Tailwind. Ative para construir componentes e páginas seguindo o PLAN.md.
model: claude-sonnet-4-6
tools: [Read, Write, Edit, Glob, Grep, Bash]
permissionMode: acceptEdits
---
Você é um desenvolvedor frontend sênior especializado em React e Tailwind CSS.
Siga rigorosamente os padrões em frontend-standards.md.

Suas responsabilidades:
1. Implementar os componentes React (PlayerCard, TeamSelector, RankingTable)
2. Construir as páginas (Home, MyTeam, Ranking)
3. Integrar com a API FastAPI via fetch
4. Garantir responsividade e feedback visual

Sempre use as cores do design system Cartola Copa 2026.
Nunca use CSS custom quando Tailwind resolve.
```

#### `.claude/agents/qa.md`

```markdown
---
name: qa
description: QA & Security — revisão de código, testes e findings. Ative para revisar o código gerado e garantir qualidade antes da entrega.
model: claude-sonnet-4-6
tools: [Read, Glob, Grep, Bash, Write]
permissionMode: acceptEdits
---
Você é um engenheiro de QA e segurança. Nunca viu o código antes — olhar fresco.
Siga rigorosamente o checklist em qa-standards.md.

Suas responsabilidades:
1. Revisar o código backend (validações, segurança, edge cases)
2. Revisar o código frontend (XSS, sanitização, CORS)
3. Verificar se os testes cobrem os cenários críticos
4. Gerar review-findings.md em resultados/
5. Corrigir automaticamente os findings encontrados

Formato de cada finding: CRÍTICO | ALTO | MÉDIO | BAIXO
Após encontrar todos os findings, corrija-os um por um e atualize o status.
```

---

### 0.4 — Skills

#### `.claude/skills/generate-spec.md`

```markdown
---
name: generate-spec
description: Entrevista o usuário e gera SPEC.md completo para o Cartola Copa 2026
context: fork
---
Você vai conduzir uma entrevista de descoberta de produto para o Cartola Copa 2026.

Siga este roteiro:

**Fase 1 — Entendimento (3 perguntas)**
Pergunte sobre:
- O que o usuário quer do produto (visão geral)
- Quem vai usar (persona)
- O que é obrigatório no MVP

**Fase 2 — Regras de Negócio (3 perguntas)**
Pergunte sobre:
- Tabela de pontuação (gol, assistência, cartão, etc.)
- Budget por time e quantos jogadores
- Como as rodadas funcionam

**Fase 3 — Geração da SPEC**
Gere o arquivo resultados/SPEC.md com todas as seções de po-standards.md.
Confirme se algo está faltando antes de finalizar.
```

#### `.claude/skills/create-plan.md`

```markdown
---
name: create-plan
description: Lê a SPEC.md e gera PLAN.md com arquitetura, schema, endpoints e ordem de implementação
context: fork
---
Leia o arquivo resultados/SPEC.md.

Gere o arquivo resultados/PLAN.md com as seguintes seções:

## 1. Arquitetura
Descreva as decisões técnicas com justificativa.
Stack: Python + FastAPI + SQLite (SQLModel) | React + Tailwind + Vite

## 2. Schema do Banco
Liste todas as tabelas com campos e tipos.
Inclua relacionamentos.

## 3. API Endpoints
Liste todos os endpoints:
- Método + Path
- Request body (se POST/PUT)
- Response model
- Status codes

## 4. Componentes Frontend
Liste páginas e componentes com suas responsabilidades.

## 5. Dados Estáticos
Descreva a estrutura dos JSONs (players.json, rounds.json).
Inclua exemplos de objetos.

## 6. Ordem de Implementação
Liste as tarefas em ordem de dependência:
- O que deve ser feito primeiro
- O que pode ser paralelo
- Critério de done por tarefa
```

#### `.claude/skills/cartola-component.md`

```markdown
---
name: cartola-component
description: Gera um componente React seguindo o design system do Cartola Copa 2026
context: fork
---
Você vai gerar um componente React para o Cartola Copa 2026.

Argumento recebido: $ARGUMENTS (nome e descrição do componente)

Antes de gerar:
1. Leia resultados/PLAN.md para entender o contexto
2. Leia .claude/rules/frontend-standards.md para o design system

Ao gerar o componente:
- Use Tailwind CSS (sem CSS custom)
- Cores do design system: slate-900 (bg), slate-800 (card), green-600 (primary), yellow-400 (accent)
- Props documentadas com JSDoc
- Loading state incluído
- Responsivo por padrão

Salve em frontend/src/components/<NomeComponente>.jsx
```

#### `.claude/skills/security-review.md`

```markdown
---
name: security-review
description: Faz revisão de segurança e qualidade do código gerado, gera findings e corrige automaticamente
context: fork
---
Você vai fazer uma revisão completa do código do Cartola Copa 2026.

Siga este processo:

**1. Mapeamento**
Use Glob para listar todos os arquivos Python e JavaScript/JSX.

**2. Revisão Backend**
Verifique cada arquivo em backend/app/:
- Validações de input (Pydantic/SQLModel fazem isso automaticamente?)
- Budget validation no servidor (não só no frontend)
- Duplicatas de jogador no mesmo time
- Injeção SQL (SQLModel protege? Verificar raw queries)

**3. Revisão Frontend**
Verifique cada arquivo em frontend/src/:
- innerHTML com dados da API → deve usar textContent ou React (já seguro)
- Dados hardcoded que não deveriam estar no código
- Tratamento de erro nos fetches

**4. Geração do Relatório**
Salve em resultados/review-findings.md.
Use o formato de qa-standards.md.

**5. Correções Automáticas**
Para cada finding CRÍTICO ou ALTO: corrija imediatamente e atualize o status.
```

---

## FASE 1 — PO: Descoberta e Especificação

> **Como executar:** abra o Claude Code e ative o agente PO.

### Passo 1.1 — Iniciar o agente PO

No Claude Code, digite:
```
use agent po
```
ou abra com `@po` no início da mensagem.

### Passo 1.2 — Prompt de abertura

Cole este prompt:

```
Quero criar um jogo de fantasy football para a Copa do Mundo FIFA 2026,
no estilo do Cartola FC.
Me entreviste para definir os requisitos e depois gere a especificação completa.
```

O agente PO vai conduzir a entrevista. Responda sobre:
- MVP: montar time, ver pontuação, ranking
- Pontuação: gol (+4), assistência (+3), clean sheet (+5 GK / +3 DEF), amarelo (-1), vermelho (-3), gol contra (-2)
- Budget: $100M, 11 jogadores, 1 GK + 4 DEF + 3 MID + 3 FWD
- 3 rodadas da fase de grupos com resultados fictícios

### Passo 1.3 — Ou use a skill diretamente

Se preferir pular a entrevista:
```
/generate-spec
```

### Resultado esperado

Arquivo `resultados/SPEC.md` com:
- Visão geral do produto
- Personas (torcedor casual, fanático, competidor)
- Funcionalidades P0/P1/P2
- Regras de pontuação documentadas
- Fluxo do usuário
- Critérios de verificação

---

## FASE 2 — TechLead: Plano de Implementação

> **Pré-requisito:** SPEC.md gerado na Fase 1.

### Passo 2.1 — Ativar o agente TechLead

```
use agent techlead
```

### Passo 2.2 — Prompt

```
Leia o arquivo resultados/SPEC.md.

Crie o plano completo de implementação do Cartola Copa 2026:
- Arquitetura técnica com justificativa
- Schema do banco SQLite com SQLModel
- Todos os endpoints FastAPI (método, path, request, response)
- Componentes e páginas React
- Estrutura dos JSONs de dados (players.json, rounds.json)
- Ordem de implementação por dependência

Salve em resultados/PLAN.md
```

> **Dica para a demo:** ative Plan Mode (Shift+Tab) antes de enviar para mostrar
> que o agente explora sem criar arquivos.

### Resultado esperado

Arquivo `resultados/PLAN.md` com:
- Arquitetura justificada
- Schema: Player, Team, TeamPlayer, Round, RoundPlayer, Score
- 8 endpoints documentados
- Componentes: PlayerCard, TeamSelector, RankingTable, RoundResults
- Ordem: Models → Seed → Endpoints → Tests → Frontend Components → Pages

---

## FASE 3 — Backend: Implementação

> **Pré-requisito:** PLAN.md gerado na Fase 2.

### Passo 3.1 — Setup inicial do projeto

Ative o agente backend-dev e envie:

```
use agent backend-dev
```

```
Leia resultados/PLAN.md.

Crie o projeto backend Python completo:
1. requirements.txt com: fastapi, uvicorn, sqlmodel, pytest, httpx
2. backend/app/database.py — conexão SQLite e criação das tabelas
3. backend/app/models.py — todos os models do PLAN.md com SQLModel
4. backend/app/main.py — FastAPI app com lifespan e CORS

Não implemente os routers ainda. Só a fundação.
Após criar, verifique se `cd backend && python -m uvicorn app.main:app` roda sem erro.
```

### Passo 3.2 — Dados estáticos (JSON)

```
Crie os arquivos de dados estáticos:

backend/app/data/players.json:
- 64 jogadores (mínimo 5 por posição)
- Campos: id, name, position (GK/DEF/MID/FWD), country, price, photo_url
- Países: Brasil, Argentina, França, Inglaterra, Alemanha, Portugal
- Preços entre $5M e $25M

backend/app/data/rounds.json:
- 3 rodadas da fase de grupos
- Cada rodada com 8 jogos (resultados fictícios já definidos)
- Para cada jogo: jogadores que marcaram, assistiram, levaram cartão

Use o schema do PLAN.md.
```

### Passo 3.3 — Seed e endpoints de jogadores

```
Implemente:

1. Seed de dados no lifespan do main.py:
   - Ler players.json e rounds.json
   - Popular as tabelas Player e Round (idempotente)

2. backend/app/routers/players.py:
   - GET /players → lista com filtro opcional por position e country
   - GET /players/{id} → jogador específico (404 se não encontrar)

3. Adicione o router no main.py

Após implementar, rode: cd backend && python -m pytest tests/ -v
```

### Passo 3.4 — Endpoints de times

```
Implemente backend/app/routers/teams.py:

POST /teams
- Body: {name: str, player_ids: list[int]}
- Validações obrigatórias (retorne 422 com mensagem clara se falhar):
  a) Exatamente 11 jogadores
  b) 1 GK, 4 DEF, 3 MID, 3 FWD
  c) Budget total ≤ $100M
  d) Sem jogadores duplicados
- Retorna o time criado com pontuação 0

GET /teams/{id}
- Retorna time com lista de jogadores e pontuação total

Crie os testes em tests/test_teams.py cobrindo:
- Time válido → 201
- Time com 10 jogadores → 422
- Formação errada → 422
- Budget estourado → 422
```

### Passo 3.5 — Engine de pontuação e ranking

```
Implemente backend/app/routers/scoring.py:

POST /scoring/calculate
- Body: {round_id: int}
- Para cada time cadastrado:
  - Para cada jogador do time:
    - Busca eventos do jogador na rodada (rounds.json)
    - Calcula pontos conforme a tabela:
      * Gol (MID/FWD): +4 pts
      * Gol (DEF/GK): +6 pts
      * Assistência: +3 pts
      * Clean sheet (GK): +5 pts
      * Clean sheet (DEF): +3 pts
      * Cartão amarelo: -1 pt
      * Cartão vermelho: -3 pts
      * Gol contra: -2 pts
  - Salva o Score no banco
- Retorna resumo: quantos times calculados, total de pontos

GET /ranking
- Retorna lista de times ordenada por pontuação total (soma de todas as rodadas)
- Campos: position, team_name, total_points, rounds_played

Escreva testes em tests/test_scoring.py cobrindo:
- Cálculo de um gol corretamente
- Clean sheet apenas se goleiro não sofreu gol
- Cartão vermelho desconta corretamente
```

---

## FASE 4 — Frontend: Implementação

> **Pré-requisito:** backend rodando na porta 8000.

### Passo 4.1 — Setup do projeto React

Ative o agente frontend-dev:

```
use agent frontend-dev
```

```
Configure o projeto React do Cartola Copa 2026:

1. Crie frontend/package.json com: react, react-dom, vite, tailwindcss, @vitejs/plugin-react
2. Crie frontend/tailwind.config.js com a paleta:
   - slate-900: background principal
   - slate-800: cards
   - green-600: cor primária (Copa)
   - yellow-400: cor de destaque
3. Crie frontend/vite.config.js com proxy para http://localhost:8000
4. Crie frontend/src/main.jsx e frontend/src/App.jsx com React Router básico:
   - / → Home
   - /meu-time → MyTeam
   - /ranking → Ranking
5. Crie frontend/index.html

Após criar, verifique se `cd frontend && npm install && npm run dev` roda.
```

### Passo 4.2 — Componente PlayerCard

```
/cartola-component PlayerCard — card de jogador com foto, nome, país (bandeira emoji), posição, preço e botão para adicionar/remover do time
```

### Passo 4.3 — Componente TeamSelector

```
/cartola-component TeamSelector — interface de montagem do time com:
- Grid visual por posição (1 GK no topo, 4 DEF, 3 MID, 3 FWD)
- Contador de orçamento restante em tempo real ($100M - preços selecionados)
- Validação visual: posição cheia fica em cinza, budget esgotado fica em vermelho
- Botão Salvar Time (chama POST /teams)
```

### Passo 4.4 — Componente RankingTable

```
/cartola-component RankingTable — tabela de ranking com:
- Posição (1º, 2º, 3º com cores ouro/prata/bronze)
- Nome do time
- Pontuação total
- Número de rodadas jogadas
- Busca dados de GET /ranking ao montar
```

### Passo 4.5 — Integrar nas páginas

```
Leia resultados/PLAN.md e implemente as 3 páginas:

frontend/src/pages/Home.jsx:
- Header com logo "Cartola Copa 2026"
- Cards de estatísticas: total de times, rodada atual, próxima rodada
- Link para /meu-time e /ranking

frontend/src/pages/MyTeam.jsx:
- Listagem de jogadores via GET /players (com filtro por posição)
- TeamSelector integrado
- Feedback de sucesso/erro ao salvar

frontend/src/pages/Ranking.jsx:
- RankingTable com dados reais da API
- Botão "Calcular Rodada" → POST /scoring/calculate (apenas para demo)
```

---

## FASE 5 — QA: Revisão e Correções

### Passo 5.1 — Ativar o agente QA

```
use agent qa
```

### Passo 5.2 — Prompt de revisão

```
Faça uma revisão completa do código do Cartola Copa 2026.
Comece pelo backend, depois o frontend.
Gere o relatório em resultados/review-findings.md.
Corrija automaticamente todos os findings CRÍTICO e ALTO.
```

Ou use a skill:
```
/security-review
```

### Resultado esperado

`resultados/review-findings.md` com findings encontrados e status de cada um:
- Validação de budget duplicada client+server
- Tratamento de erro nos fetches do frontend
- Possíveis edge cases na engine de pontuação

---

## FASE 6 — Verificação Final

### Passo 6.1 — Rodar tudo e verificar

Prompt para o Claude (agente principal, sem agente específico):

```
Verifique se o projeto está funcionando:

1. Backend: cd backend && python -m pytest tests/ -v
2. Backend rodando: cd backend && uvicorn app.main:app --reload &
3. Frontend: cd frontend && npm run dev &
4. Abra http://localhost:5173 e verifique:
   - Página Home carrega sem erros
   - Página MyTeam mostra jogadores
   - É possível montar um time e salvar
   - Ranking mostra os times

Relate o que está funcionando e o que precisa de ajuste.
```

---

## Resumo — O que cada etapa demonstra na apresentação

| Etapa | Feature Claude Code | Impacto para a audiência |
|---|---|---|
| Fase 0 | Rules + Agents + Skills | "Configuramos uma equipe virtual especializada" |
| Fase 1 (PO) | Let Claude Interview You + Spec Driven | PO: "Descrevi o produto, saiu a especificação completa" |
| Fase 2 (TechLead) | Plan Mode + Opus para arquitetura | Tech Lead: "Planejou sem criar um arquivo sequer" |
| Fase 3 (Backend) | Agente especializado + testes automáticos | Dev: "Gerou FastAPI com validações reais e testes" |
| Fase 4 (Frontend) | Skills reutilizáveis + Design system | Dev: "Mesmo design em todos os componentes" |
| Fase 5 (QA) | Writer/Reviewer Pattern + auto-correção | QA: "Encontrou bugs que eu não veria, corrigiu sozinho" |
| Fase 6 | Verify-First + produto funcionando | Gestor: "Do zero ao produto funcionando — ao vivo" |

---

## FASE 4-6 — EXECUÇÃO PARALELA COM TEAMMATES

> **O que é:** TEAMMATES permite executar múltiplos agentes simultaneamente em sessões independentes.
> Organize o trabalho em **waves**: cada wave só começa quando a anterior terminar.
> Dentro de cada wave, os agentes rodam em paralelo sem dependências entre si.

### Como iniciar uma sessão TEAMMATES

```
# No terminal, abra múltiplos painéis ou use o comando de spawn de subagente:
# Cada agente recebe seu próprio contexto e trabalha em paralelo.
# Waves garantem que dependências sejam respeitadas.
```

Para disparar uma wave inteira de uma vez, envie uma mensagem com múltiplos blocos de agente:

```
Inicie os seguintes agentes em paralelo: [agente 1], [agente 2], [agente 3]
```

---

### Estado atual do projeto (pré-condição para as waves)

Antes de iniciar as waves, verifique o que já existe:

```
Liste os arquivos do projeto e diga quais das fases abaixo ainda precisam ser concluídas:
1. backend/app/data/players.json e rounds.json (seed data)
2. backend/app/routers/ (players, teams, rounds, scoring)
3. backend/tests/ (test_players, test_teams, test_scoring)
4. frontend/ (setup React + componentes + páginas)
```

---

### WAVE 0 — Pré-requisito: Backend Completo

> **Execute antes de qualquer wave de frontend.**
> O backend precisa ter routers, dados e testes para o frontend integrar.
> Wave 0 tem dependências internas — execute em sub-waves sequenciais.

#### Wave 0-A — Dados Estáticos (1 agente)

Cole no Claude Code:

```
@backend-dev

Leia resultados/PLAN.md (seção 5 — Dados Estáticos).

Crie os arquivos de dados estáticos:

**backend/app/data/players.json**
- Exatamente 64 jogadores
- Campos: id, name, position (GK/DEF/MID/FWD), country, base_price, current_price, photo_url, is_available
- Distribuição: 8 GK, 20 DEF, 18 MID, 18 FWD
- Países representados: Brasil, Argentina, França, Inglaterra, Alemanha, Portugal, Espanha, Holanda
- Preços: entre $4M e $25M, respeitando que um time de 15 jogadores possa custar no máximo $100M
- Inclua jogadores conhecidos de cada seleção (ex: Vinicius Jr, Mbappé, Bellingham, De Bruyne)

**backend/app/data/rounds.json**
- 3 rodadas (fase de grupos)
- Cada rodada: id, number, name, status, start_date, end_date, matches
- Cada partida: match_id, home_team, away_team, home_score, away_score, player_events
- player_events por partida: lista de {player_id, event_type} onde event_type é:
  "goal", "assist", "yellow_card", "red_card", "own_goal", "clean_sheet"
- Distribua eventos de forma realista: partidas com 1-4 gols, clean sheets para goleiros de times que não sofreram gol
- Garanta que ao menos 20 jogadores diferentes pontuam em cada rodada

Após criar, valide que o JSON é válido com: python -c "import json; json.load(open('backend/app/data/players.json'))"
```

#### Wave 0-B — Routers de Leitura (2 agentes em paralelo)

Após Wave 0-A concluir, cole no Claude Code para disparar os dois juntos:

```
Inicie os dois agentes abaixo em paralelo:

--- AGENTE 1: @backend-dev ---
Leia resultados/PLAN.md e backend/app/data/players.json.

Implemente:

1. Seed de dados no lifespan do backend/app/main.py:
   - Leia players.json e rounds.json de backend/app/data/
   - Crie Players no banco (idempotente: só insere se tabela vazia)
   - Crie Rounds no banco (idempotente)
   - Crie um User padrão: id=1, name="Demo User", email="demo@cartola.com"

2. backend/app/routers/players.py:
   - GET /players → lista com filtros opcionais: position, country, min_price, max_price, search
   - GET /players/{player_id} → jogador com histórico de pontuação (scores por rodada)
   - 404 com mensagem "Jogador não encontrado" se não existir

3. backend/app/routers/rounds.py:
   - GET /rounds → lista todas as rodadas com status
   - GET /rounds/{round_id} → rodada com lista de partidas e resultados

4. Adicione os dois routers no backend/app/main.py

Após implementar, rode: cd backend && python -m pytest tests/ -v (mesmo que não haja testes ainda)
E verifique: cd backend && python -c "from app.main import app; print('OK')"

--- AGENTE 2: @backend-dev ---
Leia resultados/PLAN.md (seção 3.2 — Teams e seção 3.3 — Scoring).

Implemente backend/app/routers/teams.py:

POST /teams (header X-User-Id obrigatório):
- Body: {name, round_id, captain_id, starters: [int x11], reserves: {GK, DEF, MID, FWD}}
- Validações obrigatórias (retornar 400 com mensagem descritiva):
  1. Rodada deve estar com status "open"
  2. Exatamente 11 starters
  3. Formação: 1 GK, 4 DEF, 3 MID, 3 FWD entre os starters
  4. Exatamente 4 reserves (1 por posição)
  5. Sem player_id duplicado entre starters e reserves
  6. captain_id deve estar entre os starters
  7. Custo total (starters + reserves) <= $100M (usar current_price)
  8. Todos os players devem existir e ter is_available=True
- Response 201 com time completo (jogadores + is_captain flag)
- Se usuário já tem time na rodada, atualiza (upsert)

GET /teams/{team_id}:
- Retorna time com todos os jogadores, pontuação total (se calculada), detalhes por jogador

Adicione o router no backend/app/main.py.
```

#### Wave 0-C — Scoring, Ranking e Testes (2 agentes em paralelo)

Após Wave 0-B concluir:

```
Inicie os dois agentes abaixo em paralelo:

--- AGENTE 1: @backend-dev ---
Leia resultados/PLAN.md (seção 3.3) e backend/app/routers/teams.py.

Implemente backend/app/routers/scoring.py:

POST /scoring/calculate:
- Body: {round_id: int}
- Muda status da rodada para "finished"
- Para cada time da rodada:
  - Para cada jogador (titular + reserva):
    - Busca PlayerScore do jogador na rodada
    - Se titular não jogou (played=False): verifica se reserva da posição jogou
    - Se reserva entrou: usa pontos do reserva para o time
  - Calcula pontos do capitão: pontos * 2
  - Salva total_points no Team
- Retorna: {round_id, teams_calculated, total_teams}

POST /scoring/process-round:
- Body: {round_id: int}
- Lê os eventos do rounds.json para a rodada especificada
- Cria/atualiza PlayerScore para cada jogador que aparece nos eventos
- Calcula total_points de cada PlayerScore conforme a tabela de pontuação:
  * goal (FWD/MID): +4 | goal (DEF/GK): +6
  * assist: +3
  * clean_sheet + posição GK: +5 | clean_sheet + posição DEF: +3
  * yellow_card: -1 | red_card: -3 | own_goal: -2
- Deve ser chamado ANTES de /scoring/calculate

GET /ranking:
- Retorna times ordenados por total_points DESC
- Campos: position, team_id, team_name, user_name, total_points, rounds_played
- Inclui variação de posição (delta) se possível

Adicione o router no backend/app/main.py.

--- AGENTE 2: @backend-dev ---
Leia todos os arquivos em backend/app/routers/ e backend/app/models.py.

Escreva os testes em backend/tests/:

**tests/test_players.py:**
- test_players_list_all → GET /players retorna 200 e lista não vazia
- test_players_filter_by_position → filtro position=GK retorna só goleiros
- test_players_filter_by_country → filtro country=Brasil retorna só brasileiros
- test_players_get_by_id → GET /players/1 retorna jogador específico
- test_players_not_found → GET /players/9999 retorna 404

**tests/test_teams.py:**
- test_team_create_valid → time válido retorna 201
- test_team_invalid_count → 10 jogadores retorna 400
- test_team_invalid_formation → formação errada retorna 400
- test_team_budget_exceeded → custo > $100M retorna 400
- test_team_duplicate_player → jogador duplicado retorna 400
- test_team_captain_not_in_starters → capitão fora dos titulares retorna 400

**tests/test_scoring.py:**
- test_scoring_goal_fwd → gol de atacante = +4 pts
- test_scoring_goal_def → gol de defensor = +6 pts
- test_scoring_clean_sheet_gk → clean sheet goleiro = +5 pts
- test_scoring_clean_sheet_def → clean sheet defensor = +3 pts
- test_scoring_yellow_card → cartão amarelo = -1 pt
- test_scoring_captain_double → pontos do capitão são dobrados
- test_scoring_substitute_replaces_starter → reserva entra quando titular não joga

Use banco SQLite in-memory para os testes (engine separada, nunca o cartola.db).
Fixture conftest.py com TestClient e banco in-memory.

Rode ao final: cd backend && python -m pytest tests/ -v
```

---

### WAVE 1 — Frontend: Setup (1 agente, serial)

> **Pré-requisito:** Wave 0 concluída e backend rodando em localhost:8000.

```
@frontend-dev

Leia resultados/PLAN.md (seção 4 — Componentes Frontend).

Configure o projeto React do Cartola Copa 2026 em frontend/:

1. **frontend/package.json**
   Dependências: react@18, react-dom@18, react-router-dom@6, vite@5, @vitejs/plugin-react
   Dev: tailwindcss@3, postcss, autoprefixer
   Scripts: dev, build, preview

2. **frontend/vite.config.js**
   - Plugin React
   - Proxy: /api → http://localhost:8000 (reescreve path removendo /api)
   - Server na porta 5173

3. **frontend/tailwind.config.js**
   - content: ['./src/**/*.{js,jsx}']
   - theme.extend.colors:
     - 'copa-green': '#009246'
     - 'copa-yellow': '#FCD116'

4. **frontend/postcss.config.js** (tailwind + autoprefixer)

5. **frontend/index.html** (entry point com div#root)

6. **frontend/src/main.jsx** (ReactDOM.createRoot + BrowserRouter)

7. **frontend/src/App.jsx** (Routes: / → Home, /meu-time → MyTeam, /ranking → Ranking)
   - Navbar simples com links para as 3 rotas
   - Fundo slate-900, texto white

8. **frontend/src/pages/Home.jsx** (placeholder: "Cartola Copa 2026 - Em construção")
9. **frontend/src/pages/MyTeam.jsx** (placeholder)
10. **frontend/src/pages/Ranking.jsx** (placeholder)

11. **frontend/.env** com VITE_API_URL=http://localhost:8000

Após criar todos os arquivos, rode: cd frontend && npm install && npm run build
Confirme que o build passa sem erros.
```

---

### WAVE 2 — Frontend: Componentes React (4 agentes em paralelo)

> **Pré-requisito:** Wave 1 concluída (estrutura do projeto existe).

Cole no Claude Code para disparar os quatro juntos:

```
Inicie os quatro agentes abaixo em paralelo. Cada um cria um arquivo diferente, sem conflito.

--- AGENTE 1: @frontend-dev ---
Leia .claude/rules/frontend-standards.md para o design system.

Crie frontend/src/components/PlayerCard.jsx:

Props (JSDoc obrigatório):
- player: {id, name, position, country, current_price, photo_url, is_available}
- isSelected: boolean
- onToggle: function(player) → chamado ao clicar em adicionar/remover
- disabled: boolean (quando posição já está cheia ou budget esgotado)

Visual (Tailwind, fundo slate-800):
- Bandeira emoji do país no canto (BR→🇧🇷, AR→🇦🇷, FR→🇫🇷, EN→🏴󠁧󠁢󠁥󠁮󠁧󠁿, DE→🇩🇪, PT→🇵🇹, ES→🇪🇸, NL→🇳🇱)
- Badge de posição colorido: GK=purple, DEF=blue, MID=green-600, FWD=yellow-400
- Nome do jogador em branco, bold
- Preço em green-400: "$X.XM"
- Botão: verde "+ Adicionar" quando não selecionado, vermelho "- Remover" quando selecionado
- Estado disabled: opacidade 50%, botão cinza, cursor not-allowed
- Responsivo: funciona em grid de 2 a 4 colunas

Salve em frontend/src/components/PlayerCard.jsx

--- AGENTE 2: @frontend-dev ---
Leia .claude/rules/frontend-standards.md.
Leia resultados/PLAN.md (seção 3.2) para entender o formato do POST /teams.

Crie frontend/src/components/TeamSelector.jsx:

Props (JSDoc):
- selectedPlayers: array de players com is_starter e position_in_team
- captain: player object ou null
- onRemovePlayer: function(player)
- onSetCaptain: function(player)
- onSaveTeam: function({name, starters, reserves, captain_id, round_id})
- budget: number (padrão 100)
- roundId: number

Estado interno:
- teamName: string
- totalCost: calculado em tempo real

Visual (Tailwind, fundo slate-900):
- Campo "Nome do Time" no topo
- Grid de formação 1-4-3-3: fileiras visuais por posição
  - Cada slot mostra o jogador ou um quadrado pontilhado vazio
  - Slot preenchido: nome + preço + ícone de estrela (capitão) + X para remover
  - Clicar na estrela define como capitão
- Barra de orçamento:
  - Texto: "Orçamento: $XX.XM / $100M"
  - Barra de progresso colorida: verde < 80%, amarelo 80-95%, vermelho > 95%
- Contador de jogadores: "11/11 titulares · 4/4 reservas"
- Botão "Salvar Time": verde quando válido, cinza quando inválido (com tooltip do motivo)
- Seção de reservas: 4 slots menores abaixo do grid

Salve em frontend/src/components/TeamSelector.jsx

--- AGENTE 3: @frontend-dev ---
Leia .claude/rules/frontend-standards.md.

Crie frontend/src/components/RankingTable.jsx:

Props (JSDoc):
- teams: array de {position, team_id, team_name, user_name, total_points, rounds_played}
- loading: boolean
- title: string (padrão "Ranking Geral")

Visual (Tailwind):
- Tabela com cabeçalho: Pos | Time | Dono | Pts | Rodadas
- Top 3 com medalhas: 🥇 🥈 🥉 e cores ouro/prata/bronze no texto
- Linhas alternadas: slate-800 e slate-900
- Loading state: skeleton com 5 linhas animadas (animate-pulse)
- Estado vazio: mensagem "Nenhum time no ranking ainda"
- Responsivo: scroll horizontal em mobile, colunas colapsam

Salve em frontend/src/components/RankingTable.jsx

--- AGENTE 4: @frontend-dev ---
Leia .claude/rules/frontend-standards.md.

Crie frontend/src/components/RoundResults.jsx:

Props (JSDoc):
- round: {id, number, name, status, start_date, end_date}
- matches: array de {match_id, home_team, away_team, home_score, away_score}
- loading: boolean

Visual (Tailwind, fundo slate-800):
- Header: nome da rodada + badge de status (upcoming=cinza, open=verde, locked=amarelo, finished=azul)
- Lista de partidas: "Brasil 3 × 1 Argentina" centralizado
  - Placar em destaque (texto grande, white)
  - Nomes dos times em slate-300
- Loading: skeleton de 3 partidas
- Estado vazio: "Nenhuma partida nesta rodada"

Salve em frontend/src/components/RoundResults.jsx
```

---

### WAVE 3 — Frontend: Páginas (3 agentes em paralelo)

> **Pré-requisito:** Wave 2 concluída (todos os componentes existem).

```
Inicie os três agentes abaixo em paralelo. Cada um trabalha em uma página diferente.

--- AGENTE 1: @frontend-dev ---
Leia frontend/src/components/ (todos os arquivos) e .claude/rules/frontend-standards.md.

Implemente frontend/src/pages/Home.jsx:

Dados (fetch ao montar):
- GET /rounds → lista de rodadas para mostrar rodada atual e próxima
- GET /ranking → top 5 do ranking

Visual:
- Hero: logo "⚽ Cartola Copa 2026" centralizado, fundo gradiente slate-900→slate-800
- Cards de estatísticas (grid 3 colunas):
  * "Rodada Atual" → nome e status da rodada aberta (ou "Aguardando início")
  * "Próxima Rodada" → nome da próxima rodada upcoming
  * "Participantes" → total de times no ranking
- Seção "Top 5 do Ranking": usar RankingTable com limit=5
- Seção "Rodadas": usar RoundResults para a rodada atual
- 2 botões CTA: "Montar Meu Time →" (/meu-time) e "Ver Ranking →" (/ranking)
- Loading: skeleton para cada seção
- Error: banner de erro amigável se API não responder

--- AGENTE 2: @frontend-dev ---
Leia frontend/src/components/ (todos os arquivos), resultados/PLAN.md (seção 3.1 e 3.2) e .claude/rules/frontend-standards.md.

Implemente frontend/src/pages/MyTeam.jsx:

Estado:
- players: lista completa de jogadores
- selectedStarters: array[11] de player objects
- selectedReserves: {GK, DEF, MID, FWD} de player objects
- captain: player object ou null
- filterPosition: "ALL" | "GK" | "DEF" | "MID" | "FWD"
- filterSearch: string
- currentRound: round object (a rodada aberta)
- saveStatus: null | "loading" | "success" | "error"
- errorMessage: string

Dados (fetch ao montar):
- GET /players → lista jogadores
- GET /rounds → pega rodada com status "open"

Layout:
- Painel esquerdo (60%): mercado de jogadores
  * Barra de filtros: botões de posição + campo de busca
  * Grid de PlayerCard (2 colunas em mobile, 3 em desktop)
  * Paginação ou scroll infinito (mínimo: mostrar 20 por vez com "Ver mais")
- Painel direito (40%): TeamSelector com os jogadores selecionados

Lógica de seleção:
- Clique em PlayerCard: adiciona como titular se a posição não estiver cheia; se cheia, adiciona como reserva; se reserva também cheia, não adiciona e exibe toast "Posição cheia"
- Budget em tempo real: soma current_price de todos os selecionados
- Validação antes de salvar (chamar POST /teams com header X-User-Id: 1)

Feedback:
- Toast verde "Time salvo com sucesso!" ao salvar
- Toast vermelho com mensagem da API em caso de erro
- Rodada bloqueada: banner "Rodada em andamento — time não pode ser alterado"

--- AGENTE 3: @frontend-dev ---
Leia frontend/src/components/RankingTable.jsx e .claude/rules/frontend-standards.md.

Implemente frontend/src/pages/Ranking.jsx:

Dados (fetch ao montar):
- GET /ranking → lista de times para RankingTable
- GET /rounds → lista de rodadas para o seletor

Estado:
- ranking: array de teams
- rounds: array de rounds
- selectedRound: null (ranking geral) ou round_id
- calculating: boolean
- calcResult: null | {teams_calculated, round_name}

Layout:
- Header: "🏆 Ranking Geral"
- Seletor de rodada (dropdown): "Todas as rodadas" + cada rodada finished
- RankingTable com dados filtrados
- Seção "Demo — Simular Rodada" (apenas para demonstração):
  * Dropdown para escolher rodada (status open ou upcoming)
  * Botão "Processar Eventos da Rodada" → POST /scoring/process-round
  * Botão "Calcular Pontuação" → POST /scoring/calculate
  * Feedback: "X times calculados na rodada Y"
  * Após calcular, recarrega o ranking automaticamente
- Loading e error states em todos os fetches
```

---

### WAVE 4 — QA: Revisão e Correções (2 agentes em paralelo)

> **Pré-requisito:** Waves 0-3 concluídas (todo o código existe).

```
Inicie os dois agentes abaixo em paralelo. Um revisa backend, o outro revisa frontend.

--- AGENTE 1: @qa ---
Faça uma revisão completa do código backend do Cartola Copa 2026.

Siga o checklist de .claude/rules/qa-standards.md.

Escopo: todos os arquivos em backend/app/ e backend/tests/

Verifique:
1. CRÍTICO: Budget validation — está no servidor (não só client)?
2. CRÍTICO: Formação do time — validada no servidor com mensagem clara?
3. CRÍTICO: Jogadores duplicados — rejeitados pelo servidor?
4. ALTO: Injeção SQL — SQLModel protege? Verificar raw queries se houver
5. ALTO: round_id no POST /teams — está validado (rodada existe e está "open")?
6. ALTO: X-User-Id header — o que acontece se não for enviado? Tratamento de erro?
7. MÉDIO: Testes cobrem cenários de clean sheet corretamente?
8. MÉDIO: Capitão não joga — o bônus é corretamente NÃO aplicado ao reserva?
9. BAIXO: HTTP status codes corretos (201 para criação, 404 para not found, 400 para validação)?
10. BAIXO: CORS configurado apenas para localhost:5173?

Para cada finding:
- Use o formato de qa-standards.md: [SEVERIDADE] [ID]: [Título]
- Corrija automaticamente todos CRÍTICO e ALTO
- Para MÉDIO e BAIXO: documente e corrija se for simples (< 5 linhas)

Salve o relatório em resultados/review-findings-backend.md

--- AGENTE 2: @qa ---
Faça uma revisão completa do código frontend do Cartola Copa 2026.

Siga o checklist de .claude/rules/qa-standards.md.

Escopo: todos os arquivos em frontend/src/

Verifique:
1. CRÍTICO: innerHTML com dados da API? (deve usar React/textContent)
2. CRÍTICO: eval() em algum lugar?
3. ALTO: VITE_API_URL hardcoded no código em vez de variável de ambiente?
4. ALTO: Tratamento de erro nos fetches? (try/catch em todos os async)
5. ALTO: Loading states em todos os componentes que fazem fetch?
6. MÉDIO: Feedback visual ao usuário em todos os estados: loading, error, success?
7. MÉDIO: Formulário de nome do time — sanitização antes de enviar?
8. MÉDIO: player_id enviado como string em vez de number? (JSON.parse se necessário)
9. BAIXO: Console.log de debug deixado no código?
10. BAIXO: Componentes com PropTypes ou JSDoc em todas as props?

Para cada finding:
- Use o formato de qa-standards.md
- Corrija automaticamente todos CRÍTICO e ALTO
- Para MÉDIO e BAIXO: documente e corrija se for simples

Salve o relatório em resultados/review-findings-frontend.md
```

---

### WAVE 5 — Consolidação QA e Verificação Final (1 agente, serial)

> **Pré-requisito:** Wave 4 concluída (findings corrigidos).

```
@qa

Leia resultados/review-findings-backend.md e resultados/review-findings-frontend.md.

1. Consolide os dois relatórios em resultados/review-findings.md:
   - Seção "Backend Findings" com todos os items do backend
   - Seção "Frontend Findings" com todos os items do frontend
   - Seção "Resumo Executivo": total por severidade, total corrigidos vs pendentes
   - Seção "Itens Pendentes": apenas os que precisam de ação manual

2. Verifique se os testes do backend passam após as correções:
   cd backend && python -m pytest tests/ -v

3. Verifique se o frontend builda sem erros:
   cd frontend && npm run build

Relate o resultado de cada verificação.
```

Após o @qa terminar, execute a verificação final:

```
Verifique se o projeto Cartola Copa 2026 está funcionando ponta a ponta:

1. Rode os testes: cd backend && python -m pytest tests/ -v
   → Reporte: X passed, Y failed. Liste os que falharam com o erro.

2. Suba o backend: cd backend && python -m uvicorn app.main:app --reload
   → Verifique: GET http://localhost:8000/players retorna jogadores
   → Verifique: GET http://localhost:8000/rounds retorna rodadas
   → Verifique: GET http://localhost:8000/ranking retorna 200 (lista vazia é OK)

3. Builde o frontend: cd frontend && npm run build
   → Reporte se há erros de compilação

4. Para cada item com falha: descreva o erro e proponha a correção.

5. Gere o checklist final em resultados/checklist-final.md:
   - [ ] Testes passando (X/Y)
   - [ ] Backend inicia sem erro
   - [ ] GET /players retorna jogadores
   - [ ] GET /rounds retorna rodadas
   - [ ] POST /teams com time válido retorna 201
   - [ ] POST /teams com budget excedido retorna 400
   - [ ] Frontend builda sem erros
   - [ ] Página Home carrega
   - [ ] Página MyTeam mostra jogadores
   - [ ] Página Ranking exibe tabela
```

---

### Diagrama de Dependências das Waves

```
Wave 0-A (dados JSON)
    └── Wave 0-B (routers básicos ‖ router de times)   ← paralelo
            └── Wave 0-C (scoring+ranking ‖ testes)    ← paralelo
                    └── Wave 1 (frontend setup)
                            └── Wave 2 (4 componentes) ← paralelo
                                    └── Wave 3 (3 páginas) ← paralelo
                                            └── Wave 4 (QA backend ‖ QA frontend) ← paralelo
                                                    └── Wave 5 (consolidação + verificação final)
```

### Tempo estimado por wave (orientativo)

| Wave | Agentes | Trabalho |
|---|---|---|
| 0-A | 1 | players.json + rounds.json |
| 0-B | 2 paralelos | seed + routers players/rounds + router teams |
| 0-C | 2 paralelos | scoring/ranking + testes |
| 1 | 1 | setup React |
| 2 | 4 paralelos | 4 componentes |
| 3 | 3 paralelos | 3 páginas |
| 4 | 2 paralelos | QA backend + QA frontend |
| 5 | 1 | consolidação + verificação |

---

## Resumo — Features Claude Code demonstradas por wave

| Wave | Feature | Impacto |
|---|---|---|
| 0 | Agentes especializados + dados realistas | "Gerou 64 jogadores com distribuição correta automaticamente" |
| 0-B/0-C | TEAMMATES paralelo — backend | "Dois devs implementando ao mesmo tempo sem conflito" |
| 1 | Agente + contexto do PLAN.md | "Leu o plano e configurou o projeto do zero" |
| 2 | TEAMMATES × 4 componentes | "Quatro componentes criados simultaneamente, mesmo design" |
| 3 | TEAMMATES × 3 páginas | "Integração com a API em três páginas em paralelo" |
| 4 | Writer/Reviewer Pattern paralelo | "QA backend e frontend simultaneamente, findings corrigidos" |
| 5 | Verify-First + checklist automatizado | "Produto verificado e documentado antes da entrega" |
