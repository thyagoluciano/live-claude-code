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
