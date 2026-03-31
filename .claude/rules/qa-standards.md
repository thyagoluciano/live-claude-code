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
