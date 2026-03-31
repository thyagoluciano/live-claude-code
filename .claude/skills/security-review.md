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
