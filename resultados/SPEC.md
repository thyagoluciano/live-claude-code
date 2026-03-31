# SPEC.md — Cartola Copa 2026

**Versao:** 1.0  
**Data:** 2026-03-30  
**Status:** Aprovado para desenvolvimento

---

## 1. Visao Geral e Objetivo do Produto

O Cartola Copa 2026 e um jogo de fantasy football publico inspirado no Cartola FC, voltado para a Copa do Mundo FIFA 2026. O usuario monta um time de jogadores reais a cada rodada (fase da Copa), acompanha a pontuacao com base nas performances reais dos jogadores e compete no ranking geral ou em ligas privadas com amigos.

O produto existe para transformar o ritual de assistir a Copa do Mundo em uma experiencia ativa e competitiva, onde cada partida tem significado pessoal para o usuario — independente do time que ele torce.

---

## 2. Personas e Casos de Uso

### Persona 1 — Torcedor Casual
- **Perfil:** Assiste aos jogos da Copa, mas nao acompanha estatisticas profundamente.
- **Objetivo:** Montar um time rapidamente com os jogadores que conhece e acompanhar a pontuacao sem complicacao.
- **Casos de uso principais:** Cadastro, montagem de time, visualizacao de pontuacao por rodada, ranking geral.

### Persona 2 — Fanatico por Futebol
- **Perfil:** Conhece estatisticas, elencos e escalacoes de varios paises.
- **Objetivo:** Otimizar o time a cada rodada explorando o orcamento ao maximo e escolhendo jogadores valorizados.
- **Casos de uso principais:** Consulta de preco e desempenho dos jogadores, troca estrategica do time entre rodadas, uso do capitao e reservas para maximizar pontos.

### Persona 3 — Competidor
- **Perfil:** Quer vencer amigos em um ambiente privado e competitivo.
- **Objetivo:** Criar ou entrar em uma liga privada, acompanhar o ranking da liga e usar o jogador coringa para minimizar perdas por ausencias.
- **Casos de uso principais:** Criacao e ingresso em liga privada, uso do coringa, acompanhamento do ranking da liga.

---

## 3. Funcionalidades do MVP

### P0 — Obrigatorio para o lancamento (MVP)

| ID | Funcionalidade | Descricao |
|----|----------------|-----------|
| F01 | Cadastro e login | Usuario cria conta com email e senha e faz login para acessar o produto |
| F02 | Montagem de time por rodada | Usuario escolhe 11 jogadores titulares respeitando formacao e orcamento |
| F03 | Escolha de reservas | Usuario escolhe 1 reserva por posicao (4 reservas no total: GK, DEF, MID, FWD) |
| F04 | Escolha de capitao | Usuario define 1 capitao por rodada; os pontos do capitao sao dobrados |
| F05 | Calculo de pontuacao por rodada | Sistema calcula os pontos do time com base nos eventos reais dos jogadores |
| F06 | Substituicao automatica por reserva | Se um titular nao jogar, o reserva da mesma posicao entra automaticamente |
| F07 | Mercado de jogadores | Lista de jogadores com posicao, pais, preco e disponibilidade |
| F08 | Ranking geral | Ranking publico de todos os participantes por pontuacao acumulada |
| F09 | Troca livre de time entre rodadas | Usuario pode trocar quantos jogadores quiser entre uma rodada e outra |

### P1 — Importante, entra logo apos o MVP

| ID | Funcionalidade | Descricao |
|----|----------------|-----------|
| F10 | Ligas privadas | Usuario cria uma liga, gera um codigo e compartilha com amigos para competirem em ranking separado |
| F11 | Ingresso em liga por codigo | Usuario insere o codigo de uma liga para participar dela |
| F12 | Ranking da liga privada | Ranking exclusivo dos participantes de cada liga, separado do ranking geral |
| F13 | Jogador coringa na liga privada | Dentro de uma liga privada, o usuario pode designar 1 coringa que substitui qualquer jogador ausente na rodada |
| F14 | Variacao de preco por performance | O preco de cada jogador sobe ou cai entre rodadas com base na sua pontuacao na rodada anterior |

### P2 — Desejavel, pode entrar em versoes futuras

| ID | Funcionalidade | Descricao |
|----|----------------|-----------|
| F15 | Historico de times por rodada | Usuario visualiza os times que escalou em rodadas anteriores |
| F16 | Estatisticas de jogadores | Pagina com detalhes de performance acumulada de cada jogador |
| F17 | Notificacoes de rodada | Aviso quando uma nova rodada abrir ou fechar para substituicoes |
| F18 | Perfil publico do participante | Pagina publica com nome, time atual e pontuacao acumulada |

---

## 4. Regras de Negocio

### 4.1 Composicao do Time

- O time deve ter exatamente **11 jogadores titulares** e **4 reservas** (1 por posicao).
- Formacao obrigatoria dos titulares: **1 GK, 4 DEF, 3 MID, 3 FWD**.
- Cada posicao tem exatamente 1 reserva designado: 1 reserva GK, 1 reserva DEF, 1 reserva MID, 1 reserva FWD.
- O mesmo jogador nao pode aparecer como titular e reserva simultaneamente.
- Nao e permitido ter o mesmo jogador duas vezes no time.

### 4.2 Orcamento

- Cada participante tem **$100M** de orcamento por rodada.
- O orcamento se aplica ao custo total dos **11 titulares + 4 reservas**.
- O time so pode ser confirmado se o custo total respeitar o limite de $100M.

### 4.3 Capitao

- O participante escolhe **1 capitao** entre os 11 titulares a cada rodada.
- Os pontos do capitao sao **multiplicados por 2** no calculo final da rodada.
- Se o capitao nao jogar e for substituido pelo reserva da posicao, o reserva **nao recebe** o bonus de capitao — o capitao precisa jogar para dobrar os pontos.

### 4.4 Reservas e Substituicao Automatica

- Se um titular nao jogar na rodada (por lesao, nao convocacao ou nao entrar em campo), o **reserva da mesma posicao** entra automaticamente.
- Se o reserva tambem nao jogar, a posicao fica com **zero pontos** na rodada.
- A substituicao e automatica — o participante nao precisa acionar manualmente.

### 4.5 Jogador Coringa (exclusivo de ligas privadas)

- Dentro de uma liga privada, cada participante pode designar **1 jogador coringa** por rodada.
- O coringa substitui **qualquer jogador titular ausente** na rodada, independente de posicao.
- O coringa tem prioridade sobre o reserva de posicao: se o titular nao jogar, o coringa entra; se o coringa tambem nao jogar, o reserva de posicao entra; se nenhum jogar, a posicao pontua zero.
- O coringa e uma vantagem exclusiva das ligas privadas e nao se aplica ao ranking geral.

### 4.6 Rodadas

- Cada **fase da Copa** corresponde a uma rodada do fantasy:
  - Rodada 1: Fase de Grupos — 1a rodada (Jogos 1-16)
  - Rodada 2: Fase de Grupos — 2a rodada (Jogos 17-32)
  - Rodada 3: Fase de Grupos — 3a rodada (Jogos 33-48)
  - Rodada 4: Oitavas de Final
  - Rodada 5: Quartas de Final
  - Rodada 6: Semifinais
  - Rodada 7: Final e Disputa de 3o lugar
- O participante pode trocar **todo o time** entre rodadas, sem limite de substituicoes.
- Apos o inicio da primeira partida de uma rodada, o time fica **bloqueado para alteracoes**.

### 4.7 Pontuacao

| Evento | Pontos |
|--------|--------|
| Gol marcado (atacante ou meia) | +4 |
| Gol marcado (defensor ou goleiro) | +6 |
| Assistencia | +3 |
| Clean Sheet — goleiro (time nao sofre gol) | +5 |
| Clean Sheet — defensor (time nao sofre gol) | +3 |
| Cartao amarelo | -1 |
| Cartao vermelho | -3 |
| Gol contra | -2 |

- A pontuacao do capitao e calculada normalmente e depois **dobrada**.
- Um jogador que nao entrar em campo pontua **zero** — nao ha penalizacao por ausencia.

### 4.8 Variacao de Preco dos Jogadores

- Os precos dos jogadores sao atualizados **apos o encerramento de cada rodada**.
- Jogadores com desempenho acima da media **valorizam**; abaixo da media **desvalorizam**.
- O preco minimo de qualquer jogador e **$1M** — nenhum jogador pode ter preco negativo ou zero.

### 4.9 Ligas Privadas

- Qualquer participante cadastrado pode **criar uma liga privada**.
- Ao criar, o sistema gera um **codigo unico** para a liga.
- Outros participantes entram na liga inserindo o codigo.
- Cada liga tem seu proprio ranking, calculado com a pontuacao acumulada dos participantes ao longo de todas as rodadas.
- Um participante pode participar de **multiplas ligas** simultaneamente.
- O coringa e configurado por liga — o mesmo jogador pode ser coringa em uma liga e nao em outra.

---

## 5. Fluxo do Usuario — Jornada Principal

### 5.1 Primeiro Acesso

```
1. Usuario acessa o produto
2. Cria uma conta (nome, email, senha)
3. Faz login
4. E direcionado para a tela de montagem do time da rodada atual
```

### 5.2 Montagem do Time

```
1. Usuario ve o mercado de jogadores com precos e filtros por posicao/pais
2. Seleciona 11 titulares respeitando a formacao (1 GK, 4 DEF, 3 MID, 3 FWD)
3. Seleciona 4 reservas (1 por posicao)
4. Define o capitao entre os 11 titulares
5. Confirma o time — sistema valida formacao e orcamento
6. Time salvo e bloqueado quando a rodada comecar
```

### 5.3 Acompanhamento da Rodada

```
1. Durante a rodada, usuario acompanha a pontuacao do seu time em tempo real (ou apos os jogos)
2. Ve quais jogadores pontuaram, com detalhamento dos eventos
3. Ve sua posicao no ranking geral
4. Se estiver em ligas privadas, ve a posicao em cada liga
```

### 5.4 Troca de Time Entre Rodadas

```
1. Apos o encerramento da rodada, o mercado abre
2. Precos dos jogadores sao atualizados
3. Usuario troca os jogadores que quiser (sem limite)
4. Usuario redefine capitao e reservas
5. Confirma o novo time antes do inicio da proxima rodada
```

### 5.5 Liga Privada

```
1. Usuario cria uma liga e recebe o codigo
2. Compartilha o codigo com amigos
3. Amigos entram na liga pelo codigo
4. A partir da proxima rodada, todos competem no ranking da liga
5. Em cada rodada, o usuario designa seu jogador coringa para a liga
```

---

## 6. Criterios de Verificacao

### F01 — Cadastro e Login
- Given um novo usuario no produto
- When ele preenche nome, email e senha validos e confirma o cadastro
- Then uma conta e criada e ele e redirecionado para a tela principal
- And um email ja cadastrado deve ser rejeitado com mensagem clara

- Given um usuario cadastrado
- When ele insere email e senha corretos
- Then ele acessa o produto autenticado
- And credenciais invalidas exibem mensagem de erro sem revelar qual campo esta errado

### F02 — Montagem do Time
- Given a rodada esta aberta para escalacao
- When o usuario seleciona 11 jogadores com formacao valida e dentro do orcamento
- Then o sistema aceita o time e exibe confirmacao
- And o time fica visivel na tela "Meu Time"

- Given o usuario tenta confirmar um time com 10 jogadores
- When ele clica em confirmar
- Then o sistema bloqueia e exibe mensagem indicando a posicao faltante

- Given o usuario tenta confirmar um time com custo total acima de $100M
- When ele clica em confirmar
- Then o sistema bloqueia e exibe o valor excedido

### F03 — Reservas
- Given o usuario esta montando o time
- When ele tenta confirmar sem designar o reserva de uma posicao
- Then o sistema bloqueia e indica qual posicao esta sem reserva

### F04 — Capitao
- Given o usuario esta montando o time
- When ele tenta confirmar sem definir um capitao
- Then o sistema bloqueia e solicita a escolha do capitao

- Given o capitao do usuario pontuou 8 pontos na rodada
- When a pontuacao e calculada
- Then o capitao aparece com 16 pontos no resumo da rodada

### F05 — Pontuacao
- Given a rodada encerrou
- When o sistema calcula os pontos
- Then cada jogador recebe pontos conforme a tabela de pontuacao
- And jogadores que nao entraram em campo recebem zero pontos

### F06 — Substituicao por Reserva
- Given um titular do usuario nao jogou na rodada
- When a pontuacao e calculada
- Then o reserva da mesma posicao entra e seus pontos sao contabilizados no lugar do titular

- Given tanto o titular quanto o reserva da posicao nao jogaram
- When a pontuacao e calculada
- Then a posicao pontua zero e o sistema exibe que nenhum jogador da posicao estava disponivel

### F09 — Troca de Time Entre Rodadas
- Given a rodada anterior encerrou e a proxima ainda nao comecou
- When o usuario substitui qualquer jogador do time
- Then o sistema aceita a mudanca e salva o novo time
- And o orcamento e recalculado com os novos precos dos jogadores

### F10 / F11 — Ligas Privadas
- Given um usuario autenticado
- When ele cria uma liga e compartilha o codigo com um amigo
- Then o amigo consegue entrar na liga pelo codigo
- And ambos aparecem no ranking da liga a partir da proxima rodada

### F13 — Coringa na Liga
- Given o usuario esta em uma liga privada e designou um coringa
- When um titular seu nao joga na rodada
- Then o coringa entra no lugar e seus pontos sao contabilizados para o ranking da liga
- And o ranking geral nao e afetado pelo coringa

### F14 — Variacao de Preco
- Given a rodada encerrou
- When o mercado reabrir para a proxima rodada
- Then jogadores com alta pontuacao terao preco maior que na rodada anterior
- And nenhum jogador tera preco abaixo de $1M

---

## 7. Fora do Escopo (por decisao)

- Transferencia de dinheiro entre participantes
- Modo draft (escolha sequencial de jogadores)
- Integracao com redes sociais para login
- Apostas ou elementos de monetizacao
- Aplicativo mobile nativo (o produto e web-first)
