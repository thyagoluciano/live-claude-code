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
