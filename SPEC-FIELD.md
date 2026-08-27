# SPEC-FIELD.md — Redesign da Página "Meu Time" com Campo de Futebol Interativo

**Produto:** Cartola Copa 2026
**Feature:** Campo de Futebol Visual e Formações Dinâmicas
**Data:** 2026-03-31
**Status:** Em revisão

---

## 1. Visão Geral e Objetivo

### Problema atual

A página "Meu Time" apresenta um layout de lista com quatro linhas de posições (FWD, MID, DEF, GK) sobre um fundo verde genérico. Não há percepção real de um campo de futebol e a formação é fixa em 4-3-3. Isso reduz o engajamento emocional do usuário com o produto e impede que ele personalize a estratégia tática do seu time.

### O que muda

A página "Meu Time" passa a exibir um **campo de futebol visual e interativo** onde:

- O usuário escolhe a formação antes de montar o time
- Os jogadores aparecem posicionados no campo de acordo com a formação e a posição real de cada um
- O campo possui elementos visuais realistas: linhas de marcação, grande área, pequena área, círculo central e arcos de escanteio
- A experiência de seleção de jogadores acontece diretamente no campo

### Objetivo de produto

Aumentar o tempo de engajamento na etapa de montagem do time e reduzir a taxa de abandono antes de submeter um elenco completo, tornando a experiência visualmente comparável a produtos como Cartola FC e Fantasy Premier League.

---

## 2. Personas e Casos de Uso

### Personas

**Torcedor casual**
Quer montar um time rapidamente sem pensar muito em tática. Para ele, o campo visual é atrativo e intuitivo porque ele enxerga onde cada jogador está e se faz sentido.

**Fanático por futebol**
Quer controlar a formação para refletir sua análise tática da Copa. Para ele, poder escolher entre 4-3-3, 4-4-2 e 3-5-2 é um diferencial real de produto.

**Competidor**
Quer vencer amigos e usa qualquer vantagem disponível. A escolha de formação pode ser uma decisão estratégica para maximizar pontos em determinadas rodadas.

### Casos de Uso Principais

| Quem | O que quer fazer | Por que |
|---|---|---|
| Torcedor casual | Montar o time clicando em posições no campo | Entender visualmente onde cada jogador atua |
| Fanático | Escolher a formação antes de selecionar jogadores | Refletir estratégia tática |
| Fanático | Ver jogadores reposicionados ao trocar formação | Entender impacto da mudança sem perder o elenco |
| Competidor | Definir o capitão no campo (clique longo ou botão) | Decisão de maior peso tático e de pontuação |
| Todos | Visualizar o time pronto no campo antes de confirmar | Revisão final antes de salvar |

---

## 3. Funcionalidades Priorizadas

### P0 — MVP (campo funcional e formação única padrão)

| ID | Funcionalidade |
|---|---|
| F-01 | Campo de futebol visual com linhas de marcação reais |
| F-02 | Slots de posição posicionados no campo conforme a formação selecionada |
| F-03 | Seletor de formação com pelo menos 3 opções: 4-3-3, 4-4-2, 3-5-2 |
| F-04 | Ao clicar em um slot vazio no campo, abrir painel lateral de seleção de jogadores filtrado pela posição do slot |
| F-05 | Jogador selecionado aparece como avatar no slot do campo (foto, nome, país) |
| F-06 | Ao trocar de formação com jogadores já selecionados, realocar automaticamente os jogadores nas novas posições sem perder o elenco |
| F-07 | Validação de budget em tempo real exibida abaixo do campo |
| F-08 | Botão "Confirmar Time" ativo somente quando todos os 11 slots estiverem preenchidos e o budget não ultrapassar $100M |
| F-09 | API aceita a formação escolhida como parâmetro no POST /teams |

### P1 — Importante

| ID | Funcionalidade |
|---|---|
| F-10 | Definir capitão diretamente no campo: clique no jogador já posicionado exibe opção "Tornar Capitão" |
| F-11 | Indicador visual de capitão no campo (faixa dourada ou badge "C" sobre o avatar) |
| F-12 | Painel de reservas separado do campo (área abaixo ou aba) com até 4 reservas (1 GK, 1 DEF, 1 MID, 1 FWD) |
| F-13 | Ao clicar em um jogador já posicionado no campo, exibir opções: "Remover", "Tornar Capitão", "Ver estatísticas" |
| F-14 | Modo de visualização (rodada fechada): campo travado mostrando pontuação de cada jogador sobre o avatar no campo |
| F-15 | Formações adicionais: 4-2-3-1, 5-3-2 |

### P2 — Desejável

| ID | Funcionalidade |
|---|---|
| F-16 | Animação de entrada ao posicionar um jogador no campo |
| F-17 | Drag-and-drop de jogadores entre posições compatíveis dentro do campo |
| F-18 | Comparação de dois jogadores lado a lado antes de escolher qual escalar |
| F-19 | Indicador de "melhor escalação sugerida" com base no orçamento restante |
| F-20 | Histórico de formações usadas em rodadas anteriores |

---

## 4. Regras de Negócio

### 4.1 Formações disponíveis

Cada formação define quantos jogadores existem em cada linha de campo (DEF-MID-FWD). O GK é sempre 1 e fixo.

| Formação | GK | DEF | MID | FWD | Total Titulares |
|---|---|---|---|---|---|
| 4-3-3 | 1 | 4 | 3 | 3 | 11 |
| 4-4-2 | 1 | 4 | 4 | 2 | 11 |
| 3-5-2 | 1 | 3 | 5 | 2 | 11 |
| 4-2-3-1 | 1 | 4 | 5* | 1 | 11 |
| 5-3-2 | 1 | 5 | 3 | 2 | 11 |

*Na 4-2-3-1, os 5 meias ocupam duas linhas distintas de MID (2 volantes + 3 meias atacantes), mas todos são cadastrados como posição MID no sistema.

### 4.2 Posicionamento no campo (coordenadas relativas)

O campo é representado como uma área retangular com coordenadas de 0% a 100% em X (horizontal) e 0% a 100% em Y (vertical). Y=0% é a linha do gol adversário (ataque) e Y=100% é a linha do gol do próprio time (goleiro).

**Pontos fixos de referência visual do campo:**
- Linha do goleiro: Y = 92%
- Linha defensiva: Y = 72%
- Meio-campo: Y = 50%
- Linha de meias: Y = 32% (ou duas linhas em 40% e 25% para formações com 5 meias)
- Linha de ataque: Y = 12%
- Centro horizontal: X = 50%

**Coordenadas por formação — 4-3-3:**

| Slot | Posição | X% | Y% |
|---|---|---|---|
| GK | Goleiro | 50 | 92 |
| DEF-1 | Lateral Esquerdo | 15 | 72 |
| DEF-2 | Zagueiro Esq. | 35 | 72 |
| DEF-3 | Zagueiro Dir. | 65 | 72 |
| DEF-4 | Lateral Direito | 85 | 72 |
| MID-1 | Meia Esquerdo | 22 | 45 |
| MID-2 | Meia Central | 50 | 45 |
| MID-3 | Meia Direito | 78 | 45 |
| FWD-1 | Ponta Esquerda | 18 | 15 |
| FWD-2 | Centroavante | 50 | 12 |
| FWD-3 | Ponta Direita | 82 | 15 |

**Coordenadas por formação — 4-4-2:**

| Slot | Posição | X% | Y% |
|---|---|---|---|
| GK | Goleiro | 50 | 92 |
| DEF-1 | Lateral Esquerdo | 15 | 72 |
| DEF-2 | Zagueiro Esq. | 35 | 72 |
| DEF-3 | Zagueiro Dir. | 65 | 72 |
| DEF-4 | Lateral Direito | 85 | 72 |
| MID-1 | Meia Esq. | 15 | 48 |
| MID-2 | Meia Centro-Esq. | 38 | 48 |
| MID-3 | Meia Centro-Dir. | 62 | 48 |
| MID-4 | Meia Dir. | 85 | 48 |
| FWD-1 | Centroavante Esq. | 35 | 15 |
| FWD-2 | Centroavante Dir. | 65 | 15 |

**Coordenadas por formação — 3-5-2:**

| Slot | Posição | X% | Y% |
|---|---|---|---|
| GK | Goleiro | 50 | 92 |
| DEF-1 | Zagueiro Esq. | 25 | 72 |
| DEF-2 | Zagueiro Central | 50 | 72 |
| DEF-3 | Zagueiro Dir. | 75 | 72 |
| MID-1 | Ala Esquerdo | 10 | 48 |
| MID-2 | Volante Esq. | 30 | 50 |
| MID-3 | Volante Central | 50 | 52 |
| MID-4 | Volante Dir. | 70 | 50 |
| MID-5 | Ala Direito | 90 | 48 |
| FWD-1 | Centroavante Esq. | 35 | 15 |
| FWD-2 | Centroavante Dir. | 65 | 15 |

**Coordenadas por formação — 4-2-3-1:**

| Slot | Posição | X% | Y% |
|---|---|---|---|
| GK | Goleiro | 50 | 92 |
| DEF-1 | Lateral Esquerdo | 15 | 72 |
| DEF-2 | Zagueiro Esq. | 35 | 72 |
| DEF-3 | Zagueiro Dir. | 65 | 72 |
| DEF-4 | Lateral Direito | 85 | 72 |
| MID-1 | Volante Esq. | 35 | 58 |
| MID-2 | Volante Dir. | 65 | 58 |
| MID-3 | Meia Esq. | 18 | 38 |
| MID-4 | Meia Central | 50 | 35 |
| MID-5 | Meia Dir. | 82 | 38 |
| FWD-1 | Centroavante | 50 | 12 |

**Coordenadas por formação — 5-3-2:**

| Slot | Posição | X% | Y% |
|---|---|---|---|
| GK | Goleiro | 50 | 92 |
| DEF-1 | Ala Esquerdo | 10 | 75 |
| DEF-2 | Zagueiro Esq. | 28 | 72 |
| DEF-3 | Zagueiro Central | 50 | 72 |
| DEF-4 | Zagueiro Dir. | 72 | 72 |
| DEF-5 | Ala Direito | 90 | 75 |
| MID-1 | Meia Esq. | 22 | 48 |
| MID-2 | Meia Central | 50 | 48 |
| MID-3 | Meia Dir. | 78 | 48 |
| FWD-1 | Centroavante Esq. | 35 | 15 |
| FWD-2 | Centroavante Dir. | 65 | 15 |

### 4.3 Regras de seleção de jogadores

- Um jogador só pode ocupar um slot compatível com sua posição cadastrada (GK vai para slot GK, DEF vai para slot DEF, etc.)
- Um mesmo jogador não pode ocupar mais de um slot no mesmo time (titulares e reservas)
- O painel de seleção que abre ao clicar em um slot exibe apenas jogadores da posição correspondente ao slot
- Jogadores já escalados (em outro slot) aparecem desabilitados no painel

### 4.4 Troca de formação com jogadores já posicionados

- Ao mudar de formação, o sistema tenta manter o máximo de jogadores já selecionados
- Regra de realocação: jogadores são mantidos por posição. Se a formação nova tem menos slots de uma posição do que jogadores já escalados nela, os jogadores excedentes são removidos do campo e o usuário é notificado
- Exemplo: trocar de 4-4-2 para 3-5-2 reduz DEF de 4 para 3. O quarto defensor é removido do campo e aparece uma notificação: "1 defensor foi removido por incompatibilidade com a nova formação"

### 4.5 Budget

- Orçamento total: $100M por time
- Aplicado ao total de titulares + reservas
- O campo exibe em tempo real: orçamento gasto e saldo restante
- Não é possível confirmar o time se o budget for ultrapassado

### 4.6 Capitão

- Exatamente 1 capitão deve ser definido entre os 11 titulares
- Reservas não podem ser capitão
- O capitão recebe multiplicador de 1.5x nos pontos da rodada
- Se o capitão for substituído por um reserva durante a rodada (lógica automática futura), o substituto não herda o status de capitão

### 4.7 Reservas

- Slots de reservas ficam fora do campo visual, em área dedicada abaixo ou em aba separada
- Exatamente 1 reserva por posição: 1 GK, 1 DEF, 1 MID, 1 FWD
- Reservas são opcionais para submissão do time (somente os 11 titulares são obrigatórios)

### 4.8 Janela de edição

- O time só pode ser editado enquanto a rodada está aberta
- Quando a rodada está fechada, o campo entra em modo de visualização: slots não são clicáveis e cada avatar exibe a pontuação obtida na rodada

---

## 5. Fluxo do Usuário

### Jornada principal: montar time do zero

```
[Entrar em "Meu Time"]
        |
        v
[Campo exibido vazio com formação padrão 4-3-3]
        |
        v
[Usuário clica no seletor de formação]
        |
        v
[Dropdown com 5 opções: 4-3-3 / 4-4-2 / 3-5-2 / 4-2-3-1 / 5-3-2]
        |
        v
[Usuário escolhe formação → campo redesenha slots nas novas coordenadas]
        |
        v
[Usuário clica em um slot vazio no campo]
        |
        v
[Painel lateral desliza: lista de jogadores filtrada pela posição do slot]
[Painel mostra: foto, nome, país, preço, pontos na última rodada]
        |
        v
[Usuário clica em um jogador]
        |
        v
[Avatar do jogador aparece no slot do campo]
[Budget restante atualiza em tempo real]
[Painel lateral fecha]
        |
        v
[Usuário repete para todos os 11 slots]
        |
        v
[Usuário clica em um jogador posicionado no campo]
        |
        v
[Menu de contexto aparece: "Remover" | "Tornar Capitão"]
        |
        v
[Usuário define o capitão → badge "C" aparece sobre o avatar]
        |
        v
[Usuário preenche reservas na área de reservas (opcional)]
        |
        v
[Botão "Confirmar Time" fica ativo]
        |
        v
[Usuário confirma → time salvo → campo entra em modo de visualização]
```

### Jornada secundária: trocar formação com time parcialmente montado

```
[Time com 7 jogadores escalados em formação 4-3-3]
        |
        v
[Usuário troca para 3-5-2]
        |
        v
[Sistema reposiciona os 7 jogadores nas novas coordenadas]
[Se algum jogador ficou sem slot (ex: 4o DEF removido da formação 4-3-3 para 3-5-2)]
        |
        v
[Banner de aviso: "1 defensor foi removido: [Nome do Jogador]"]
[Jogador removido fica disponível novamente no painel de seleção]
        |
        v
[Campo exibe os slots novos da formação 3-5-2]
[Usuário continua selecionando jogadores]
```

---

## 6. User Stories

### Selecionar formação

**Como torcedor fanático**, quero escolher a formação tática do meu time antes de escalar os jogadores, para que minha estratégia de jogo reflita minha análise da rodada.

**Critério de aceitação:**

```
Given que estou na página "Meu Time" com a rodada aberta
When clico no seletor de formação
Then vejo as opções: 4-3-3, 4-4-2, 3-5-2, 4-2-3-1, 5-3-2
And ao selecionar uma formação o campo redesenha os slots nas coordenadas corretas
And o número de slots por linha corresponde exatamente à formação escolhida
```

---

### Visualizar campo de futebol real

**Como torcedor casual**, quero ver um campo de futebol com linhas de marcação reais quando estou montando meu time, para que eu entenda visualmente onde cada jogador vai atuar.

**Critério de aceitação:**

```
Given que estou na página "Meu Time"
When a página carrega
Then vejo um campo de futebol com: linha de fundo, grande área, pequena área, círculo central, linha de meio-campo e arcos de escanteio
And o campo tem fundo verde com as linhas em branco
And os slots de posição estão distribuídos no campo de acordo com a formação ativa
```

---

### Escalar jogador clicando no campo

**Como torcedor casual**, quero clicar em um slot vazio no campo para escolher um jogador, para que a experiência de montagem seja intuitiva e direta.

**Critério de aceitação:**

```
Given que estou na página "Meu Time" no modo de edição
When clico em um slot vazio do campo
Then um painel lateral abre com a lista de jogadores disponíveis
And a lista está filtrada apenas pela posição do slot clicado
And cada jogador exibe: foto, nome, país, preço e pontos na última rodada
And jogadores já escalados em outros slots aparecem desabilitados

When clico em um jogador disponível na lista
Then o painel fecha
And o avatar do jogador aparece no slot do campo
And o budget restante atualiza imediatamente
```

---

### Trocar formação sem perder o elenco

**Como competidor**, quero trocar a formação com jogadores já escalados sem perder todos eles, para que eu possa ajustar minha tática sem precisar começar do zero.

**Critério de aceitação:**

```
Given que tenho 8 jogadores escalados na formação 4-4-2
When seleciono a formação 3-5-2
Then os jogadores são realocados nos novos slots compatíveis com suas posições
And se houver mais jogadores de uma posição do que slots disponíveis na nova formação, o(s) excedente(s) são removidos do campo
And um aviso aparece listando os jogadores removidos por nome
And os jogadores removidos voltam a estar disponíveis no painel de seleção
```

---

### Definir capitão no campo

**Como competidor**, quero definir o capitão clicando diretamente no jogador no campo, para que eu possa tomar essa decisão dentro do contexto visual da formação.

**Critério de aceitação:**

```
Given que tenho pelo menos 1 jogador escalado no campo
When clico no avatar de um jogador posicionado no campo
Then aparece um menu de contexto com as opções: "Tornar Capitão" e "Remover"

When clico em "Tornar Capitão"
Then o badge "C" aparece sobre o avatar do jogador
And se havia outro capitão definido anteriormente, o badge é removido do capitão anterior
And apenas 1 jogador pode ser capitão ao mesmo tempo
```

---

### Visualizar time no campo em rodada fechada

**Como torcedor casual**, quero ver meu time no campo com as pontuações de cada jogador depois que a rodada é apurada, para que eu entenda o resultado de forma visual e imediata.

**Critério de aceitação:**

```
Given que a rodada está fechada e meu time foi escalado
When acesso a página "Meu Time"
Then vejo o campo no modo de visualização com os 11 titulares posicionados
And sobre cada avatar aparece a pontuação obtida pelo jogador na rodada
And jogadores que não pontuaram (ou pontuaram negativamente) têm destaque visual diferente (ex: pontuação em vermelho)
And nenhum slot pode ser clicado para edição
And o capitão exibe a pontuação já multiplicada por 1.5x
```

---

### Confirmar time completo

**Como participante**, quero que o botão de confirmação fique ativo somente quando meu time estiver completo e dentro do budget, para que eu não cometa erros ao submeter.

**Critério de aceitação:**

```
Given que estou montando meu time
When os 11 slots de titulares estão preenchidos E o capitão está definido E o budget não foi ultrapassado
Then o botão "Confirmar Time" fica ativo e clicável

When qualquer uma dessas condições não for atendida
Then o botão permanece desabilitado
And uma mensagem indica o que falta: "Faltam X jogadores" / "Defina o capitão" / "Budget excedido em $Xm"
```

---

## 7. Impacto no Backend

### O que precisa mudar na API

#### POST /teams — adicionar campo `formation`

O contrato atual não inclui a formação escolhida. O novo contrato deve incluir:

**Campo novo obrigatório:** `formation` (string) — valor deve ser uma das formações válidas: `"4-3-3"`, `"4-4-2"`, `"3-5-2"`, `"4-2-3-1"`, `"5-3-2"`

**Novo body esperado:**
```
{
  name: string,
  formation: "4-3-3" | "4-4-2" | "3-5-2" | "4-2-3-1" | "5-3-2",
  starters: [11 player_ids],
  reserves: { GK: id, DEF: id, MID: id, FWD: id },
  captain_id: player_id,
  round_id: round_id
}
```

**Validações novas no backend:**

- A formação informada deve ser uma das 5 válidas — rejeitar com 422 caso contrário
- O número de jogadores em cada posição dentro de `starters` deve corresponder exatamente à formação informada
  - Exemplo: formação 4-4-2 exige exatamente 4 DEF, 4 MID e 2 FWD em `starters`
  - Mismatch deve retornar 422 com mensagem: "Formação 4-4-2 requer 4 meias, mas foram enviados 3"
- A validação de formação deve ocorrer no servidor, não apenas no frontend

#### GET /teams/{id} — incluir formação na resposta

A resposta deve incluir o campo `formation` para que o frontend saiba como renderizar o campo no modo de visualização.

#### Modelo de dados

O model `Team` precisa do campo `formation` persistido no banco de dados.

### O que NÃO muda

- Regras de budget ($100M)
- Regras de capitão (multiplicador 1.5x)
- Regras de pontuação dos jogadores
- Estrutura de reservas (1 por posição)
- Lógica de cálculo de pontos

---

## 8. Elementos Visuais do Campo

### Linhas de marcação obrigatórias (P0)

| Elemento | Descrição |
|---|---|
| Borda do campo | Retângulo externo delimitando o campo |
| Linha de meio-campo | Linha horizontal no Y=50% |
| Círculo central | Círculo no centro do campo |
| Grande área (lado GK) | Retângulo centrado na linha de fundo do GK |
| Pequena área (lado GK) | Retângulo menor dentro da grande área do GK |
| Arcos de escanteio | 4 pequenos arcos nos cantos do campo |

### Linhas de marcação desejáveis (P2)

| Elemento | Descrição |
|---|---|
| Grande área (lado ataque) | Espelho da grande área do GK no lado do ataque |
| Pequena área (lado ataque) | Espelho da pequena área |
| Marcação do pênalti | Ponto na grande área |
| Arco da grande área | Semicírculo no topo da grande área |

### Avatar do jogador no campo

O avatar do jogador posicionado no campo deve mostrar:

- Foto circular do jogador (ou placeholder com inicial do nome)
- Nome (abreviado se necessário) abaixo da foto
- Badge de capitão ("C" em fundo dourado) quando aplicável
- Cor de borda do círculo por posição: verde escuro (GK), azul (DEF), amarelo (MID), vermelho (FWD)
- No modo de visualização: pontuação em badge sobreposto ao avatar

---

## 9. Critérios de Verificação — Como Sabemos que Está Pronto

### Campo visual (F-01, F-02)
- [ ] O campo exibe todas as linhas de marcação obrigatórias listadas na seção 8
- [ ] Os slots de posição estão visivelmente sobre o campo, nas coordenadas corretas para cada formação
- [ ] O campo é responsivo: funciona em telas de 375px (mobile) e 1280px (desktop) sem quebrar o layout

### Seletor de formação (F-03, F-06)
- [ ] O seletor exibe as 5 formações disponíveis
- [ ] Ao selecionar uma formação diferente, o campo redesenha os slots corretamente
- [ ] A troca de formação com jogadores já escalados realoca ou remove jogadores com notificação ao usuário

### Seleção de jogadores (F-04, F-05)
- [ ] Clicar em slot vazio abre painel filtrado pela posição do slot
- [ ] Jogadores já escalados em outros slots aparecem desabilitados no painel
- [ ] Ao selecionar um jogador, o avatar aparece no campo e o budget atualiza

### Budget (F-07, F-08)
- [ ] O budget exibido atualiza a cada jogador adicionado ou removido
- [ ] O botão "Confirmar Time" não fica ativo se o budget for ultrapassado
- [ ] A mensagem de erro de budget é clara e específica

### Capitão (F-10, F-11)
- [ ] É possível definir o capitão clicando em um jogador posicionado no campo
- [ ] Somente 1 capitão pode estar definido ao mesmo tempo
- [ ] O badge "C" é visível no avatar do capitão no campo

### Modo de visualização (F-14)
- [ ] Com rodada fechada, nenhum slot é clicável
- [ ] A pontuação de cada jogador aparece sobre o avatar no campo
- [ ] A pontuação do capitão está multiplicada por 1.5x

### Backend (F-09)
- [ ] POST /teams aceita e persiste o campo `formation`
- [ ] POST /teams rejeita formações inválidas com status 422
- [ ] POST /teams rejeita quando o número de jogadores por posição não bate com a formação — com mensagem explicativa
- [ ] GET /teams/{id} retorna o campo `formation` na resposta

---

## 10. GitHub Issues Sugeridas

| Título | Label | Prioridade | Módulo |
|---|---|---|---|
| Campo de futebol visual com linhas de marcação | feature | P0 | frontend |
| Seletor de formação (4-3-3, 4-4-2, 3-5-2) | feature | P0 | frontend |
| Coordenadas de slots por formação no campo | feature | P0 | frontend |
| Painel lateral de seleção de jogadores por posição | feature | P0 | frontend |
| Realocação de jogadores ao trocar formação | feature | P0 | frontend |
| Budget em tempo real no campo | feature | P0 | frontend |
| Adicionar campo `formation` ao POST /teams | feature | P0 | backend |
| Validação de formação vs. posições dos jogadores no backend | feature | P0 | backend |
| GET /teams/{id} retorna formação | enhancement | P0 | backend |
| Definir capitão pelo campo (menu de contexto) | feature | P1 | frontend |
| Badge visual de capitão no avatar | feature | P1 | frontend |
| Modo de visualização com pontuação no campo | feature | P1 | frontend |
| Painel de reservas separado do campo | feature | P1 | frontend |
| Formações adicionais: 4-2-3-1 e 5-3-2 | feature | P1 | frontend |
| Drag-and-drop de jogadores entre slots compatíveis | feature | P2 | frontend |
| Animação de entrada ao posicionar jogador | enhancement | P2 | frontend |
| Sugestão de escalação por budget | feature | P2 | frontend |
