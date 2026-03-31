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
