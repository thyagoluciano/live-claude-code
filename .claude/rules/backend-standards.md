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
