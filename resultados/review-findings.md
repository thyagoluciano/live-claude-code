# Review de Qualidade e Segurança — Cartola Copa 2026

**Data:** 2026-03-31
**Revisor:** QA & Security Engineer (olhar fresco)
**Escopo:** Backend (FastAPI/Python) + Frontend (React/Vite)

---

## Resumo Executivo

| Severidade | Quantidade |
|---|---|
| CRITICO | 2 |
| ALTO | 2 |
| MEDIO | 4 |
| BAIXO | 3 |
| INFO | 2 |
| **Total** | **13** |

**Testes backend:** 80/80 passando
**Build frontend:** Sucesso (sem erros de compilacao)

---

## Findings Detalhados

---

## [CRITICO] F-001: Payload do POST /teams incompativel entre frontend e backend

**Arquivo:** `frontend/src/pages/MyTeam.jsx` (linha 174-180) e `backend/app/routers/teams.py` (linha 25-30)

**Problema:**
O frontend envia o seguinte payload para `POST /teams`:
```json
{
  "name": "...",
  "player_ids": [1, 2, 3, ...],
  "reserve_ids": [4, 5, 6, 7],
  "captain_id": 1,
  "round_id": 1
}
```
O backend espera (`TeamCreate`):
```json
{
  "name": "...",
  "starters": [1, 2, 3, ...],
  "reserves": { "GK": 10, "DEF": 11, "MID": 12, "FWD": 13 },
  "captain_id": 1,
  "round_id": 1
}
```
Os campos `player_ids` e `reserve_ids` nao existem no modelo `TeamCreate`. O Pydantic vai ignorar campos extras por padrao e `starters` ficara vazio, causando rejeicao imediata com erro 400 ("Sao necessarios exatamente 11 titulares").

**Risco:** A funcionalidade de montar time esta completamente quebrada para o usuario final. Nenhum time pode ser criado via interface.

**Correcao:** Alinhar o payload do frontend com o schema do backend, enviando `starters` como lista de IDs e `reserves` como objeto `{GK, DEF, MID, FWD}` com um ID por posicao. Alternativamente, refatorar o backend para aceitar o formato do frontend.

**Status:** ENCONTRADO

---

## [CRITICO] F-002: Response de GET /leagues/my nao e extraida corretamente no frontend

**Arquivo:** `frontend/src/pages/League.jsx` (linha 37) e `backend/app/routers/leagues.py` (linha 50-51)

**Problema:**
O backend retorna `MyLeaguesResponse` com a estrutura `{ "leagues": [...] }`. O frontend faz:
```js
const data = await fetchMyLeagues(USER_ID);
setLeagues(data);          // data = { leagues: [...] }, nao um array
```
O estado `leagues` recebe o objeto inteiro ao inves do array. Na renderizacao, `leagues.map(...)` vai lancar `TypeError: leagues.map is not a function`.

**Risco:** A pagina de Ligas falha completamente para qualquer usuario. Nenhuma liga pode ser exibida, criada ou ingressada via interface.

**Correcao:** Alterar a linha para `setLeagues(data.leagues ?? [])` no `League.jsx`, alinhando com o padrao ja usado em outras paginas (ex: `data.items ?? []`).

**Status:** ENCONTRADO

---

## [ALTO] F-003: Validacao de posicao do jogador nao e feita no servidor (endpoint GET /players)

**Arquivo:** `backend/app/routers/players.py` (linha 44-56)

**Problema:**
O parametro `position` do endpoint `GET /players` e aceito como `Optional[str]` sem validacao dos valores permitidos (`GK`, `DEF`, `MID`, `FWD`). Um cliente pode enviar `position=ADMIN` ou uma string arbitraria longa, resultando em query valida (sem resultados) sem qualquer feedback de erro adequado.

**Risco:** Ausencia de feedback para clientes mal-configurados; potencial para abuso com strings longas (DoS de string). Nao ha risco de SQL injection pois o ORM parametriza a query, mas a ausencia de validacao viola o principio de fail-fast.

**Correcao:** Usar `Literal["GK", "DEF", "MID", "FWD"]` ou um `Enum` como tipo do parametro `position`. O FastAPI validara automaticamente e retornara 422 para valores invalidos.

**Status:** ENCONTRADO

---

## [ALTO] F-004: `datetime.utcnow()` depreciado em Python 3.12 (4 ocorrencias)

**Arquivo:** `backend/app/models.py` (linhas 10, 41, 71, 78)

**Problema:**
O codigo usa `datetime.utcnow()` que esta oficialmente depreciado desde Python 3.12 e sera removido em versao futura. Os 89 warnings gerados nos testes confirmam o impacto. O metodo retorna um datetime sem timezone (naive), o que pode causar comparacoes incorretas com datetimes timezone-aware em futuras integrações.

**Risco:** O codigo vai parar de funcionar em versoes futuras do Python. Dados de timestamp podem ser interpretados incorretamente em ambientes que esperem timezone-aware datetimes.

**Correcao:** Substituir `datetime.utcnow().isoformat()` por `datetime.now(datetime.UTC).isoformat()` nas quatro ocorrencias em `models.py`.

**Status:** ENCONTRADO

---

## [MEDIO] F-005: `userId` hardcoded como `1` em tres paginas do frontend

**Arquivo:**
- `frontend/src/pages/MyTeam.jsx` (linha 15)
- `frontend/src/pages/Ranking.jsx` (linha 6)
- `frontend/src/pages/League.jsx` (linha 16)

**Problema:**
`DEFAULT_USER_ID = 1` / `USER_ID = 1` esta fixo nas tres paginas. Todos os usuarios que acessam a aplicacao operam como o mesmo usuario (id=1), criando conflito de dados. Qualquer novo usuario que tentar criar um time ira sobrescrever o time do user_id=1 na rodada atual.

**Risco:** Perda de dados entre usuarios distintos. Privacidade comprometida — um usuario ve os dados de outro. Impossibilidade de ter multiplos participantes no MVP de demonstracao.

**Correcao:** Documentado como limitacao de MVP conforme qa-standards.md indica como aceitavel. Para producao, implementar autenticacao real e recuperar `userId` de um contexto de autenticacao (JWT, session, etc.).

**Status:** ENCONTRADO (LIMITACAO DE MVP — documentado)

---

## [MEDIO] F-006: Ausencia de limite de tamanho nos campos de texto do backend

**Arquivo:** `backend/app/routers/users.py` (linha 13-15), `backend/app/routers/leagues.py` (linha 20-21), `backend/app/routers/teams.py` (linha 25)

**Problema:**
Os modelos Pydantic `UserCreate.name`, `UserCreate.email`, `CreateLeagueRequest.name` e `TeamCreate.name` nao definem `max_length`. Um cliente malicioso pode enviar strings de megabytes nesses campos.

**Risco:** Consumo excessivo de memoria e disco; potencial DoS para uma API sem rate limiting. Dados grotescos persistidos no banco SQLite.

**Correcao:** Usar `Field(max_length=100)` (ou valor apropriado) nos campos de texto dos modelos de entrada. O frontend ja usa `maxLength={60}` na UI de criar liga, mas o backend nao replica essa restricao.

**Status:** ENCONTRADO

---

## [MEDIO] F-007: `GET /users/{user_id}` tem complexidade O(N*M) — N usuarios x M times

**Arquivo:** `backend/app/routers/users.py` (linha 56-63)

**Problema:**
Para calcular o `ranking_position` do usuario, o endpoint carrega todos os usuarios com `select(User)` e para cada um executa uma nova query para buscar seus times. Com N usuarios e M times por usuario, o numero de queries e N+1 (N queries de times + 1 query de usuarios).

**Risco:** Degradacao severa de performance com crescimento da base de usuarios. Para 1000 usuarios, sao 1001 queries a cada chamada do endpoint.

**Correcao:** Usar uma query agregada com `GROUP BY` e `SUM` via SQLAlchemy, ou replicar a logica ja presente em `scoring.py` que calcula `points_by_user` em uma unica varredura de `all_teams`. Tambem considerar caching do ranking com invalidacao por rodada.

**Status:** ENCONTRADO

---

## [MEDIO] F-008: `fetchMyLeagues` em League.jsx ignora o campo `players` da response e nao trata erro de item individual

**Arquivo:** `frontend/src/pages/League.jsx` (linha 52-55)

**Problema:**
No `handleSelectLeague`, quando `fetchLeagueRanking` falha, o erro e silenciado e `setLeagueRanking([])` e chamado sem exibir mensagem ao usuario:
```js
} catch (err) {
  setLeagueRanking([]);  // erro engolido, sem setError
}
```

**Risco:** Falha silenciosa — o usuario ve ranking vazio sem entender se houve erro ou se a liga nao tem membros. Dificulta diagnostico de problemas.

**Correcao:** Adicionar `setError(err.message)` no catch de `handleSelectLeague` para exibir mensagem de erro ao usuario.

**Status:** ENCONTRADO

---

## [BAIXO] F-009: Parametro `search` nao sanitizado antes da query de busca de jogadores

**Arquivo:** `backend/app/routers/players.py` (linha 63-66)

**Problema:**
O filtro `search` e aplicado em Python apos a query SQL (filtragem em memoria). Nao ha risco de SQL injection, mas a busca e realizada sem limite de tamanho na string de busca nem restricao de caracteres especiais de regex.

**Risco:** Baixo. Nao ha risco de injecao com ORM. Strings muito longas em `search` consomem CPU desnecessariamente durante o filtro em memoria.

**Correcao:** Adicionar `max_length` ao parametro `search` via `Query(max_length=100)`. Considerar mover o filtro de busca para a query SQL usando `LIKE` para melhor eficiencia.

**Status:** ENCONTRADO

---

## [BAIXO] F-010: Gerador de codigo de liga usa `random` em vez de `secrets`

**Arquivo:** `backend/app/routers/leagues.py` (linha 91-98)

**Problema:**
`random.choices` usa o gerador de numeros pseudo-aleatorios do Python, que nao e criptograficamente seguro. Para codigos de acesso a ligas privadas, isso representa risco teorico de predicao do proximo codigo gerado.

**Risco:** Um atacante com acesso aos codigos gerados anteriormente poderia prever codigos futuros e ingressar em ligas sem convite. O espaco de possibilidades (36^6 = ~2.1 bilhoes) mitiga o risco pratico, mas a pratica e contraria a boas praticas de segurança.

**Correcao:** Substituir `random.choices(chars, k=6)` por `"".join(secrets.choice(chars) for _ in range(6))` usando o modulo `secrets` da biblioteca padrao.

**Status:** ENCONTRADO

---

## [BAIXO] F-011: `photo_url` do jogador renderizado em `<img src>` sem validacao de URL

**Arquivo:** `frontend/src/components/PlayerCard.jsx` (linha 95-100)

**Problema:**
O atributo `photo_url` vem da API e e colocado diretamente em `<img src={player.photo_url}>`. Nao ha validacao de que a URL e HTTPS ou pertence a um dominio confiavel. O `onError` limpa o src mas nao previne o carregamento inicial.

**Risco:** Tracking de usuarios via pixels externos (URLs de terceiros podem logar o IP do usuario). Baixo risco de XSS pois atributos `src` de `img` nao executam scripts. Para dados controlados pelo seed, o risco e minimo.

**Correcao:** No backend, validar `photo_url` como URL HTTPS durante o seed ou em um campo Pydantic com `AnyHttpUrl`. No frontend, o comportamento atual com `onError` e adequado para MVP.

**Status:** ENCONTRADO

---

## [INFO] F-012: CORS configurado corretamente para desenvolvimento

**Arquivo:** `backend/app/main.py` (linha 24-30)

**Problema:** Nenhum — item de verificacao concluido com sucesso.

`allow_origins=["http://localhost:5173"]` restringe corretamente as origens aceitas. `allow_methods=["*"]` e `allow_headers=["*"]` sao aceitaveis para ambiente de desenvolvimento/demo.

**Risco:** Para producao, `allow_methods` e `allow_headers` devem ser explicitamente listados.

**Status:** CONFORME (para MVP/desenvolvimento)

---

## [INFO] F-013: Ausencia de rate limiting nos endpoints publicos

**Arquivo:** `backend/app/main.py`

**Problema:**
Nenhum middleware de rate limiting esta configurado. Endpoints como `POST /users`, `POST /leagues/join` e `GET /players` podem ser chamados de forma irrestrita.

**Risco:** Para producao, ausencia de rate limiting facilita brute-force de codigos de liga (espaco de 36^6) e abuso geral da API. Aceitavel para MVP de demonstracao.

**Status:** LIMITACAO DE MVP — nao critico para demonstracao

---

## Resultado dos Testes Backend

```
80 passed, 89 warnings in 0.71s
```

**Cobertura por modulo:**
- `test_models.py`: 15 testes — modelos e regras de pontuacao individuais
- `test_players.py`: 10 testes — listagem e filtros de jogadores
- `test_teams.py`: 12 testes — criacao, validacao de formacao, budget, duplicados, capitao
- `test_scoring.py`: 23 testes — pontuacao individual, calculo de time, capitao, reservas, ranking
- `test_leagues.py`: 14 testes — criacao, ingresso, ranking de liga, joker

**Cenarios criticos cobertos:**
- [x] Formacao invalida rejeitada (400)
- [x] Budget excedido rejeitado (400)
- [x] Jogadores duplicados rejeitados (400)
- [x] Capitao fora dos titulares rejeitado (400)
- [x] Rodada nao encontrada (404)
- [x] Rodada com status errado (409)
- [x] Dobro de pontos do capitao
- [x] Substituicao automatica por reserva
- [x] Codigo invalido de liga (404)
- [x] Ingresso duplicado em liga (409)

**Cenarios NAO cobertos (gaps de teste):**
- [ ] Nenhum teste de integracao end-to-end para o payload real que o frontend envia (F-001)
- [ ] Nenhum teste para `GET /users/{id}` com calculo de ranking
- [ ] Nenhum teste para `POST /scoring/update-prices`

**Warnings:** 89 warnings de `datetime.utcnow()` depreciado (F-004)

---

## Resultado do Build Frontend

```
vite v8.0.3 building for production
40 modules transformed
dist/index.html          0.45 kB
dist/assets/index.css   18.93 kB (gzip: 4.45 kB)
dist/assets/index.js   271.79 kB (gzip: 83.41 kB)
Built in 521ms
```

**Status: BUILD BEM-SUCEDIDO**

Apesar do build passar, os findings F-001 e F-002 causam falhas funcionais em runtime que o compilador nao detecta.

---

## Checklist Final de Conformidade

### Backend
| Item | Status |
|---|---|
| POST /teams valida formacao no servidor | PASS |
| POST /teams valida budget no servidor | PASS |
| POST /teams rejeita jogadores duplicados | PASS |
| POST /teams rejeita capitao fora dos titulares | PASS |
| POST /scoring/calculate trata rodada inexistente | PASS |
| POST /leagues/join trata codigo invalido corretamente | PASS |
| Sem SQL injection (ORM/parameterized queries) | PASS |
| Sem dados sensiveis expostos (sem senha em resposta) | PASS |
| CORS restrito para localhost:5173 | PASS |
| Sem eval() ou execucao de codigo arbitrario | PASS |
| Todos os endpoints tem response_model | PASS |
| HTTP status codes corretos | PASS |
| Seed idempotente (nao duplica dados) | PASS |

### Frontend
| Item | Status |
|---|---|
| Sem dados sensiveis hardcoded (senhas, tokens, chaves) | PASS |
| Sem eval() ou innerHTML com dados da API | PASS |
| userId=1 hardcoded documentado como limitacao de MVP | INFO |
| Loading states em todas as chamadas async | PASS |
| Error handling com mensagem amigavel | PARCIAL (F-008) |
| Sem imports quebrados ou componentes faltando | PASS |

---

## Recomendacoes Finais (por prioridade)

1. **[IMEDIATO — CRITICO]** Corrigir o payload do `POST /teams` no frontend (`MyTeam.jsx` linha 174-180) para usar `starters` e `reserves: {GK, DEF, MID, FWD}` conforme o schema do backend.

2. **[IMEDIATO — CRITICO]** Corrigir o consumo de `fetchMyLeagues` em `League.jsx` linha 37 para extrair `data.leagues` em vez de usar `data` diretamente.

3. **[CURTO PRAZO — ALTO]** Adicionar validacao de enum para o parametro `position` em `GET /players` usando `Literal` ou `Enum`.

4. **[CURTO PRAZO — ALTO]** Substituir `datetime.utcnow()` por `datetime.now(datetime.UTC)` nas quatro ocorrencias em `models.py` para eliminar os 89 warnings e preparar o codigo para Python futuro.

5. **[MEDIO PRAZO — MEDIO]** Adicionar `max_length` em todos os campos de texto dos modelos Pydantic de entrada.

6. **[MEDIO PRAZO — BAIXO]** Substituir `random.choices` por `secrets.choice` no gerador de codigos de liga.

7. **[PRE-PRODUCAO]** Implementar autenticacao real para eliminar o `userId=1` fixo. Adicionar rate limiting nos endpoints publicos.
