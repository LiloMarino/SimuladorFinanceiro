<!-- ARQUIVO GERADO POR scripts/roadmap.py (skill feature-roadmap) -- NÃO EDITAR À MÃO. -->

> ⚠️ **Este arquivo é gerado automaticamente — não edite manualmente.** Toda mudança (inserir/atualizar/concluir/descartar/remover um item, cadastrar ou atualizar uma necessidade/decisão/marco, o cabeçalho) passa por `scripts/roadmap.py` (ver `SKILL.md`); uma edição direta aqui é sobrescrita sem aviso na próxima regeneração.

# Roadmap do Simulador Financeiro

> Kanban do projeto, segue a metodologia da skill `feature-roadmap`. Companion: [DECISIONS.md](DECISIONS.md) — lá está o "porquê" (necessidades `N#` e decisões `D#`); aqui fica só o "o quê construir, em que ordem e em que estado está".
>
> **Regra de sincronização:** os dois documentos usam os mesmos IDs (`N#`, `D#`) e devem sempre concordar sobre a decisão vigente de cada item.
>
> **Arquivo morto:** [DECISIONS_ARCHIVE.md](DECISIONS_ARCHIVE.md) — itens encerrados saem dos dois documentos pra lá, inteiros. Consulta por ID.
>
> **Última mudança (2026-12-25):** O ensino das opções e dos futuros virou um card próprio, com quatro cenas animadas.

## Glossário

> Descrição completa de cada `N#`/`D#` em `DECISIONS.md`; `F#` é espelho do kanban abaixo. "Condiciona" é derivado dos cards: as `F#` que citam aquele `N#`/`D#`.

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N2** | — | Jogar com amigos pela internet sem que cada um instale uma VPN | — | [F5](#f5), [F6](#f6) | — | — | — |
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F347](#f347), [F450](#f450) | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397), [F449](#f449) | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | [F56](#f56) | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F451](#f451), [F462](#f462), [F466](#f466), [F467](#f467), [F468](#f468), [F481](#f481) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F446](#f446), [F447](#f447), [F448](#f448), [F449](#f449), [F452](#f452), [F453](#f453), [F454](#f454), [F468](#f468), [F470](#f470) | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F395](#f395), [F458](#f458), [F459](#f459), [F460](#f460), [F461](#f461), [F462](#f462), [F463](#f463), [F464](#f464), [F465](#f465), [F469](#f469), [F470](#f470), [F471](#f471), [F472](#f472), [F473](#f473), [F474](#f474), [F475](#f475), [F476](#f476), [F477](#f477), [F478](#f478), [F479](#f479), [F480](#f480), [F482](#f482) | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | [F451](#f451) | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | [F445](#f445) | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F284](#f284), [F466](#f466), [F467](#f467), [F469](#f469), [F479](#f479) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F452](#f452), [F453](#f453), [F454](#f454), [F455](#f455), [F456](#f456), [F482](#f482) | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F396](#f396), [F445](#f445), [F456](#f456), [F459](#f459), [F465](#f465), [F471](#f471), [F482](#f482) | — | — | — |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.3 | — | — | — | 🔍 |
| [**F6**](#f6) | Feature | Link de convite pela internet no lobby | M27 · 5.3 | — | Médio | Bom | ⏳ |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | M27 · 5.3 | — | Baixo | Médio | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | — | Médio | Médio | 💤 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | — | — | — | 🔍 |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | — | — | — | 🔍 |
| [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar | — | — | — | — | 🔍 |
| [**F454**](#f454) | Feature | Expansão Empresas: criar uma empresa que produz de verdade | — | — | — | — | 🔍 |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | — | — | — | — | 🔍 |
| [**F456**](#f456) | Feature | Opções e futuros | M30 · 5.2 | — | Alto | Médio | ⏳ |
| [**F470**](#f470) | Feature | Partida guiada da gestora | M30 · 5.2 | — | Médio | Bom | ⏳ |
| [**F480**](#f480) | Docs | Demonstração regravada para a 5.2 | M30 · 5.2 | — | Baixo | Bom | ⏳ |
| [**F482**](#f482) | Feature | Opções e futuros no Como jogar | M30 · 5.2 | — | Médio | Bom | ⏳ |

<details>
<summary><strong>Concluído / decidido / descartado (60 itens — clique pra expandir)</strong></summary>

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1** | — | Eventos são a fonte da verdade; snapshots são derivados | — | — | — | — | ✅ |
| **D2** | — | Cálculo financeiro acontece só no backend; o frontend exibe | — | — | — | — | ✅ |
| **D3** | — | Dinheiro e quantidade trafegam como Decimal serializado em string | — | — | — | — | ✅ |
| **D4** | — | Banco de dados embarcado no executável | — | — | — | — | ✅ |
| **D6** | — | A retomada continua no dia seguinte ao último evento | — | — | — | — | ✅ |
| **D7** | — | O simulador lê as séries sem saber a origem | — | — | — | — | ✅ |
| **D8** | — | Bot, modo automático e backtest são o mesmo mecanismo | — | [F347](#f347) | — | — | ✅ |
| **D9** | — | De onde nasce uma mudança de schema | — | — | — | — | ✅ |
| **D10** | — | Como a nota geral é calculada | — | — | — | — | ✅ |
| **D11** | — | Sobre qual base o shadcn monta os componentes: Radix ou Base UI | — | — | — | — | ✅ |
| **D12** | — | Como numerar as versões | — | — | — | — | ✅ |
| **D13** | — | Um canal de tempo real só: Socket.IO, com fallback de polling | — | — | — | — | ✅ |
| **D14** | — | Como o futuro é gerado: bootstrap em blocos conjunto, com biomas e encaixe de nível | — | — | — | — | ✅ |
| **D15** | — | Lint com oxlint, formatação com oxfmt e o TypeScript 7 com a API do 6 ao lado | — | — | — | — | ✅ |
| **D16** | — | Estratégias do app no host, personalização pela API | — | [F347](#f347) | — | — | ✅ |
| **D17** | — | Os tópicos do tutorial se animam em código, com o motion | — | [F458](#f458), [F459](#f459), [F471](#f471), [F472](#f472), [F473](#f473), [F474](#f474), [F475](#f475), [F476](#f476), [F477](#f477), [F478](#f478) | — | — | ✅ |
| **D18** | — | Uma migration por versão; caminho antigo só cai numa major | — | — | — | — | ✅ |
| **D19** | — | O eleitorado são grupos, cada um com apoio e rejeição por partido | — | [F176](#f176) | — | — | ✅ |
| **D20** | — | A economia da partida é a história mais o desvio que o governo causa | — | — | — | — | ✅ |
| **D21** | — | O jogo ensina a jogar, a docs explica o modelo | — | [F463](#f463) | — | — | ✅ |
| **D22** | — | O k do impacto de preço fica sem teto, avisa acima de 0,10, e o impacto vale só do pregão seguinte | — | — | — | — | ✅ |
| **D23** | — | A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia | — | [F452](#f452) | — | — | ✅ |
| **D24** | — | Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos | — | — | — | — | ✅ |
| **D25** | — | Uma versão maior junta todas as quebras e remove a retrocompatibilidade | — | — | — | — | ✅ |
| **D26** | — | O gerador sempre gera um futuro plausível | — | — | — | — | ✅ |
| **D27** | — | A dica lê o número, o Como jogar ensina o conceito | — | [F459](#f459), [F471](#f471), [F472](#f472), [F473](#f473), [F474](#f474), [F475](#f475), [F476](#f476), [F477](#f477), [F478](#f478), [F482](#f482) | — | — | ✅ |
| **D28** | — | O ensino tem quatro camadas, e o que se ensina decide a camada | — | [F458](#f458), [F459](#f459), [F460](#f460), [F461](#f461), [F469](#f469), [F470](#f470), [F471](#f471), [F472](#f472), [F473](#f473), [F474](#f474), [F475](#f475), [F476](#f476), [F477](#f477), [F478](#f478), [F479](#f479) | — | — | ✅ |
| **D29** | — | Cada conceito real é explicado com a fonte e a data-base | — | [F445](#f445), [F453](#f453), [F455](#f455), [F466](#f466) | — | — | ✅ |
| [**F56**](#f56) | Feature | Novidades no app | M30 · 5.2 | — | — | — | ✅ |
| [**F445**](#f445) | Feature | Gestora que compra com margem e vende a descoberto | M30 · 5.2 | — | — | — | ✅ |
| [**F446**](#f446) | Melhoria | Cota de gestora que oscila todo dia | M30 · 5.2 | — | — | — | ✅ |
| [**F447**](#f447) | Melhoria | Dinheiro dos investidores com limite na emissão de cotas | M30 · 5.2 | — | — | — | ✅ |
| [**F448**](#f448) | Melhoria | Taxa e distribuição que pesam na escolha do cotista | M30 · 5.2 | — | — | — | ✅ |
| [**F449**](#f449) | Melhoria | Bots compram cota de gestora pelas regras de escolha de ações | M30 · 5.2 | — | — | — | ✅ |
| [**F450**](#f450) | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | M30 · 5.2 | — | — | — | ✅ |
| [**F451**](#f451) | Melhoria | Resultado da eleição e jornal sem disputar a tela | M30 · 5.2 | — | — | — | ✅ |
| [**F452**](#f452) | Feature | Expansão Vida e profissão, em qualquer tipo de partida | M30 · 5.2 | — | — | — | ✅ |
| [**F457**](#f457) | Correção | Correções da 5.1.0 | M30 · 5.2 | — | — | — | ✅ |
| [**F458**](#f458) | Melhoria | Cenas dos Fundamentos mais claras | M30 · 5.2 | — | — | — | ✅ |
| [**F459**](#f459) | Melhoria | Tutoriais de ordens num grupo só, com stop, alvo e proteção | M30 · 5.2 | — | — | — | ✅ |
| [**F460**](#f460) | Melhoria | Partida guiada que aponta sempre o próximo passo | M30 · 5.2 | — | — | — | ✅ |
| [**F461**](#f461) | Manutenção | Gravador da partida guiada para qualquer roteiro | M30 · 5.2 | — | — | — | ✅ |
| [**F462**](#f462) | Melhoria | Conquistas: topo da tela, termos explicados e comando de teste | M30 · 5.2 | — | — | — | ✅ |
| [**F463**](#f463) | Melhoria | Busca da docs numa janela centralizada | M30 · 5.2 | — | — | — | ✅ |
| [**F464**](#f464) | Docs | Contribuição começa por Issue ou Discussion | M30 · 5.2 | — | — | — | ✅ |
| [**F465**](#f465) | Melhoria | Catálogo de padrões de vela maior e à mão | M30 · 5.2 | — | — | — | ✅ |
| [**F466**](#f466) | Melhoria | Medidas a caminho redesenhado, com voto mais curto | M30 · 5.2 | — | — | — | ✅ |
| [**F467**](#f467) | Melhoria | Tela da estatal revista, com o resultado por ano | M30 · 5.2 | — | — | — | ✅ |
| [**F468**](#f468) | Melhoria | Telas da gestora pelo caminho de quem compra e de quem administra | M30 · 5.2 | — | — | — | ✅ |
| [**F469**](#f469) | Feature | Partida guiada "Ganhe a eleição" | M30 · 5.2 | — | — | — | ✅ |
| [**F471**](#f471) | Melhoria | Tutoriais de operar alavancado refeitos | M30 · 5.2 | — | — | — | ✅ |
| [**F472**](#f472) | Melhoria | Tutoriais de indicadores e padrão de vela com compra, venda e o erro na cena | M30 · 5.2 | — | — | — | ✅ |
| [**F473**](#f473) | Melhoria | Cena piloto do roteiro novo: Médias móveis | M30 · 5.2 | — | — | — | ✅ |
| [**F474**](#f474) | Melhoria | Ajustes nos tutoriais que já ensinam bem: renda fixa, crédito, gestora, CLT e Auxílio | M30 · 5.2 | — | — | — | ✅ |
| [**F475**](#f475) | Melhoria | Tutoriais de imposto, marcação a mercado, amortização e juro real refeitos | M30 · 5.2 | — | — | — | ✅ |
| [**F476**](#f476) | Melhoria | Tutoriais da cota da gestora refeitos: ágio, taxas, rendimento e fusão | M30 · 5.2 | — | — | — | ✅ |
| [**F477**](#f477) | Melhoria | Tutoriais de Análise refeitos: retornos, Sharpe, giro e nota | M30 · 5.2 | — | — | — | ✅ |
| [**F478**](#f478) | Melhoria | Tutorial da carreira do Recém-formado, da formatura ao doutorado | M30 · 5.2 | — | — | — | ✅ |
| [**F479**](#f479) | Feature | Partida guiada "Governe o país" | M30 · 5.2 | — | — | — | ✅ |
| [**F481**](#f481) | Melhoria | Acertos do playtest no lobby, na votação e no gráfico | M30 · 5.2 | — | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.2 — Vida e Carreira (M30)

> **Objetivo:** A profissão, o salário e as contas do mês viram uma expansão que liga em qualquer tipo de partida, e a bolsa ganha opções e futuros. A cota da gestora oscila, a emissão disputa um dinheiro finito, e as telas do governo, da estatal e da gestora mostram o que decide a compra e o voto. Os tutoriais ensinam as ordens, a presidência e a gestora, e o lobby mostra as novidades da versão.
>
> **Serve:** N23, N8, N4, N14, N15, N25, N34, N41, N43
>
> **Progresso:** 32/36 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F457**](#f457) | Correção | Correções da 5.1.0 | — | ✅ Concluído |
| 2 | [**F473**](#f473) | Melhoria | Cena piloto do roteiro novo: Médias móveis | — | ✅ Concluído |
| 3 | [**F474**](#f474) | Melhoria | Ajustes nos tutoriais que já ensinam bem: renda fixa, crédito, gestora, CLT e Auxílio | — | ✅ Concluído |
| 4 | [**F458**](#f458) | Melhoria | Cenas dos Fundamentos mais claras | — | ✅ Concluído |
| 5 | [**F459**](#f459) | Melhoria | Tutoriais de ordens num grupo só, com stop, alvo e proteção | — | ✅ Concluído |
| 6 | [**F471**](#f471) | Melhoria | Tutoriais de operar alavancado refeitos | — | ✅ Concluído |
| 7 | [**F472**](#f472) | Melhoria | Tutoriais de indicadores e padrão de vela com compra, venda e o erro na cena | — | ✅ Concluído |
| 8 | [**F475**](#f475) | Melhoria | Tutoriais de imposto, marcação a mercado, amortização e juro real refeitos | — | ✅ Concluído |
| 9 | [**F476**](#f476) | Melhoria | Tutoriais da cota da gestora refeitos: ágio, taxas, rendimento e fusão | — | ✅ Concluído |
| 10 | [**F477**](#f477) | Melhoria | Tutoriais de Análise refeitos: retornos, Sharpe, giro e nota | — | ✅ Concluído |
| 11 | [**F478**](#f478) | Melhoria | Tutorial da carreira do Recém-formado, da formatura ao doutorado | — | ✅ Concluído |
| 12 | [**F460**](#f460) | Melhoria | Partida guiada que aponta sempre o próximo passo | — | ✅ Concluído |
| 13 | [**F462**](#f462) | Melhoria | Conquistas: topo da tela, termos explicados e comando de teste | — | ✅ Concluído |
| 14 | [**F464**](#f464) | Docs | Contribuição começa por Issue ou Discussion | — | ✅ Concluído |
| 15 | [**F463**](#f463) | Melhoria | Busca da docs numa janela centralizada | — | ✅ Concluído |
| 16 | [**F465**](#f465) | Melhoria | Catálogo de padrões de vela maior e à mão | — | ✅ Concluído |
| 17 | [**F450**](#f450) | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | — | ✅ Concluído |
| 18 | [**F446**](#f446) | Melhoria | Cota de gestora que oscila todo dia | — | ✅ Concluído |
| 19 | [**F447**](#f447) | Melhoria | Dinheiro dos investidores com limite na emissão de cotas | — | ✅ Concluído |
| 20 | [**F448**](#f448) | Melhoria | Taxa e distribuição que pesam na escolha do cotista | — | ✅ Concluído |
| 21 | [**F449**](#f449) | Melhoria | Bots compram cota de gestora pelas regras de escolha de ações | — | ✅ Concluído |
| 22 | [**F451**](#f451) | Melhoria | Resultado da eleição e jornal sem disputar a tela | — | ✅ Concluído |
| 23 | [**F466**](#f466) | Melhoria | Medidas a caminho redesenhado, com voto mais curto | — | ✅ Concluído |
| 24 | [**F467**](#f467) | Melhoria | Tela da estatal revista, com o resultado por ano | — | ✅ Concluído |
| 25 | [**F468**](#f468) | Melhoria | Telas da gestora pelo caminho de quem compra e de quem administra | — | ✅ Concluído |
| 26 | [**F445**](#f445) | Feature | Gestora que compra com margem e vende a descoberto | — | ✅ Concluído |
| 27 | [**F461**](#f461) | Manutenção | Gravador da partida guiada para qualquer roteiro | — | ✅ Concluído |
| 28 | [**F469**](#f469) | Feature | Partida guiada "Ganhe a eleição" | — | ✅ Concluído |
| 29 | [**F479**](#f479) | Feature | Partida guiada "Governe o país" | — | ✅ Concluído |
| 30 | [**F470**](#f470) | Feature | Partida guiada da gestora | [F461](#f461), [F468](#f468), [F448](#f448) | ⏳ Pendente |
| 31 | [**F481**](#f481) | Melhoria | Acertos do playtest no lobby, na votação e no gráfico | — | ✅ Concluído |
| 32 | [**F56**](#f56) | Feature | Novidades no app | — | ✅ Concluído |
| 33 | [**F452**](#f452) | Feature | Expansão Vida e profissão, em qualquer tipo de partida | — | ✅ Concluído |
| 34 | [**F456**](#f456) | Feature | Opções e futuros | — | ⏳ Pendente |
| 35 | [**F482**](#f482) | Feature | Opções e futuros no Como jogar | [F456](#f456) | ⏳ Pendente |
| 36 | [**F480**](#f480) | Docs | Demonstração regravada para a 5.2 | — | ⏳ Pendente |

### 5.3 — Jogo pela internet e servidor (M27)

> **Objetivo:** Amigos de longe entram na sala por um link de convite, o servidor roda sem tela e com CORS certo, o app conta o que há de novo, e o README e a docs mostram o jogo pela internet.
>
> **Serve:** N2, N14
>
> **Progresso:** 0/5 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | — | 🔍 Em avaliação |
| 2 | [**F6**](#f6) | Feature | Link de convite pela internet no lobby | [F5](#f5) | ⏳ Pendente |
| 3 | [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | [F6](#f6) | ⏳ Pendente |
| 4 | [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | — | ⏳ Pendente |
| 5 | [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | — | ⏳ Pendente |

### Sem versão

> Os itens ⏳ e 🔍 que ainda não entraram em nenhuma versão, do que mais destrava trabalho para o que menos ("Destrava" é quantos itens em aberto esperam por aquele). É daqui que sai a próxima versão; os 💤 ficam só no kanban.

| ID | Tipo | Resumo | Serve | Depende de | Destrava | Status |
| --- | --- | --- | --- | --- | --- | --- |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | N41 | — | 1 | 🔍 Em avaliação |
| [**F284**](#f284) | Feature | Ministério para o partido da base | N34 | — | 0 | ⏳ Pendente |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | — | 0 | 🔍 Em avaliação |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | 0 | 🔍 Em avaliação |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | 0 | 🔍 Em avaliação |
| [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar | N23, N41 | [F447](#f447) | 0 | 🔍 Em avaliação |
| [**F454**](#f454) | Feature | Expansão Empresas: criar uma empresa que produz de verdade | N23, N41 | [F455](#f455) | 0 | 🔍 Em avaliação |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F470**](#f470) | Feature | Partida guiada da gestora | M30 · 5.2 · 30º | 0 | Médio | Bom | ⏳ |
| [**F456**](#f456) | Feature | Opções e futuros | M30 · 5.2 · 34º | 1 | Alto | Médio | ⏳ |
| [**F480**](#f480) | Docs | Demonstração regravada para a 5.2 | M30 · 5.2 · 36º | 0 | Baixo | Bom | ⏳ |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.3 · 1º | 2 | — | — | 🔍 |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.3 · 4º | 0 | Baixo | Bom | ⏳ |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.3 · 5º | 0 | Baixo | Bom | ⏳ |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | — | 1 | — | — | 🔍 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | 0 | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | 0 | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | 0 | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | 0 | — | — | 🔍 |
| [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar | — | 0 | — | — | 🔍 |

---

## ⏳ Pendente

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F6** | Feature | Link de convite pela internet no lobby | N2 | — | M27 · 5.3 | [F5](#f5) | Médio | Médio | Alto | Bom |
| **F60** | Feature | Modo servidor dedicado (--headless) | — | — | M27 · 5.3 | — | Baixo | Baixo | Baixo | Bom |
| **F81** | Manutenção | CORS restrito à mesma origem | — | — | M27 · 5.3 | [F6](#f6) | Baixo | Médio | Baixo | Médio |
| **F284** | Feature | Ministério para o partido da base | N34 | — | — | — | Alto | Médio | Médio | Médio |
| **F395** | Docs | README e docs revisados depois do jogo pela internet | N25 | — | M27 · 5.3 | — | Baixo | Baixo | Médio | Bom |
| **F456** | Feature | Opções e futuros | N43, N41 | — | M30 · 5.2 | — | Alto | Alto | Alto | Médio |
| **F470** | Feature | Partida guiada da gestora | N25, N23 | D28 | M30 · 5.2 | [F461](#f461), [F468](#f468), [F448](#f448) | Médio | Baixo | Alto | Bom |
| **F480** | Docs | Demonstração regravada para a 5.2 | N25 | — | M30 · 5.2 | — | Baixo | Baixo | Médio | Bom |
| **F482** | Feature | Opções e futuros no Como jogar | N43, N41, N25 | D27 | M30 · 5.2 | [F456](#f456) | Médio | Baixo | Alto | Bom |

<a id="f6"></a>
**F6 — Link de convite pela internet no lobby.** Origem: #77. Implementa o provider escolhido na F5 como subclasse de `TunnelProvider` (`start`/`stop`/`get_public_url`, a mesma interface do `lan_provider`), selecionável em `[server] provider` do TOML. O link copiável que o lobby já mostra para LAN passa a mostrar a URL pública quando o túnel está ativo. Abrir para a internet exige fechar antes a tomada do host: hoje ser host é ter o nickname do `config.toml`, e com o host desconectado qualquer jogador assume esse nickname por `/api/user/claim` e passa a poder parar a partida e apagar partidas salvas. O app gera um segredo a cada abertura e abre o navegador do host com ele; o servidor reconhece como host só a sessão que apresentou o segredo, e `/api/user/claim` recusa o nickname do host. O endereço de origem não distingue o host, porque num túnel o tráfego de fora costuma chegar ao servidor pela própria máquina. Gatilho: F5 concluída.
**Aceite:** um amigo fora da rede local entra na partida só abrindo o link, sem instalar nada; com o host desconectado, nenhum outro jogador consegue virar host.

<a id="f60"></a>
**F60 — Modo servidor dedicado (`--headless`).** O mesmo executável, sem o navegador: para rodar numa VPS ou num PC ligado direto, sem ninguém jogando nele. `--headless` na linha de comando, ou `[server] headless = true` no `config.toml`, pula o `webbrowser.open` do `main.py`, que hoje roda sempre que o app é o executável, e imprime no terminal os endereços para entrar (o da rede local e, com a F6, o do túnel). O administrador é quem entra com o apelido de `[host] nickname`, que é como o host é definido hoje (`routes/simulation.py`). Como a recuperação de login é por apelido, num servidor exposto à internet qualquer um que digite esse apelido viraria o host; por isso, no modo servidor, o `config.toml` ganha `[host] pin`, e o login com o apelido do host só passa com ele. Serve a quem quer deixar uma sala aberta para os amigos entrarem quando quiserem, sem depender de o host estar com o computador ligado jogando.

<a id="f81"></a>
**F81 — CORS restrito à mesma origem.** O backend libera CORS para qualquer origem com credenciais (`allow_origins=["*"]` e `allow_credentials=True` no FastAPI, `cors_allowed_origins="*"` no Socket.IO). Não é necessário: o front é servido pelo próprio backend e, no `pnpm dev`, chega pelo proxy do Vite. Hoje o que protege o jogador de um site malicioso aberto durante a partida é o cookie `client_id` com `SameSite=Lax`, que o navegador não manda em requisição de outro site; o CORS liberado só deixa outro site ler as rotas que não pedem identidade. (1) Sai o `CORSMiddleware` de `main.py`. (2) O Socket.IO fica com `cors_allowed_origins` na mesma origem, mais `http://localhost:5173` quando o modo debug estiver ligado: o proxy do Vite troca o `Host` (`changeOrigin: true`) mas mantém o `Origin` do Vite, e o Socket.IO recusaria a conexão em dev sem essa exceção. (3) Teste manual antes de fechar: jogo pelo `localhost`, por outro computador da LAN pelo IP e pelo `pnpm dev`. Gatilho: junto com o link de convite pela internet, quando o servidor passa a ficar exposto fora da LAN.

<a id="f284"></a>
**F284 — Ministério para o partido da base.** Serve N34.

**Como é hoje.** Só o presidente propõe medidas (`_ensure_president` em `government_book.py`). O partido que entra na base entrega as cadeiras e recebe a emenda, com o setor que escolheu e cerca de 1 ponto de apoio por mês nos grupos dele (`deals.py`, `MONTHLY_SUPPORT`), e não ganha capital político por estar na base (`capital.py`): quem governa é só o presidente. Saiu do desenho da presidência e da base que valem a pena (F274) por ser grande o bastante para pedir desenho próprio.

**O que o jogador passa a poder fazer.** O acordo de base pode incluir um ministério, de uma lista fixa de 4 pastas. O líder do partido aliado vira o ministro e propõe as medidas da pasta, com os mesmos passos e limites de hoje, passando pelo Congresso. Em troca, o presidente perde a caneta daquela pasta e uma parte dos pontos de presidência do mês passa do partido dele para o do ministro. Estar na base deixa de ser só receber emenda e passa a ser também governar, com risco: o presidente demite quando quiser, e o ministro que favorece o próprio setor derruba a aprovação do governo.

As pastas e o que cada uma propõe:

- Infraestrutura: obras (`PUBLIC_WORKS`), com o valor e o endereço de setor ou segmento;
- Desenvolvimento Social: auxílio (`WELFARE_SPENDING`) e o nome do programa;
- Gestão: custeio (`OPERATING_COST`) e reajuste dos servidores (`SERVANT_RAISE`);
- Previdência: reajuste das aposentadorias (`RETIREE_RAISE`).

Impostos, medidas por setor e SELIC seguem só com o presidente.

**Plano.**

1. **Pasta no acordo.** Enum novo `Ministry` em `backend/core/enum/__init__.py`, com as 4 pastas e, em cada uma, os `MeasureKind` acima. `Deal` (`deals.py`) ganha `ministry: Ministry | None`; `propose_deal` recebe a pasta opcional e a grava em `DEAL_PROPOSED`. O aliado aceita ou recusa o acordo inteiro, com a pasta. Só partido de jogador recebe ministério: `propose_deal` recusa pasta para a bancada do computador (422), que segue aceitando o acordo pelas bandeiras, sem pasta. O ministério acaba junto com o acordo (rompimento, corte ou fim do mandato).
2. **Quem propõe.** `_ensure_president` vira uma checagem por tipo de medida (`_ensure_proposer`): numa pasta cedida só o ministro propõe, e o presidente leva 403 enquanto ela estiver cedida; nas demais medidas segue só o presidente. O ministro é o líder do partido aliado (`ally_leader`). `propose`, `repropose`, `withdraw` e `preview` valem para ele nas medidas da pasta, com `_draft`, os limites, a fila e a votação do Congresso iguais aos de hoje; o autor fica gravado em `proposer_id`.
3. **Capital político.** O `APPROVAL_MEASURED` passa a gravar os partidos que tinham ministério no mês, e `GovernedMonth` (`state.py`) guarda essa lista. Em `capital.py` (`party_capital`), cada ministério leva 15% dos pontos de presidência do mês (`MINISTRY_SHARE = Decimal("0.15")`, calibrável), tirados do partido do presidente e somados ao do ministro. Exemplo, com aprovação 60 e dois ministérios: o presidente soma 42 por mês (60 menos 18), ou 2.016 em 48 meses contra 2.880 sem ministério, e cada partido ministro soma 9 por mês, ou 432 em 48 meses, além das cadeiras. O total dos pontos do mês é o mesmo com e sem ministério (42 + 9 + 9 = 60). No impeachment o aliado perde metade do que o ministério rendeu a ele naquele mandato, na mesma regra que hoje tira metade da presidência.
4. **Freios.**
   - Uma pasta por partido e no máximo duas cedidas no governo: `propose_deal` (ou `deal_blocker`) recusa a terceira e a segunda pasta do mesmo partido.
   - O presidente demite o ministro a qualquer momento (`dismiss_minister`): a pasta volta a ele, o acordo de base continua, e o partido do presidente soma 4 pontos de rejeição nos grupos do aliado (`DISMISSAL_REJECTION = BREAK_REJECTION / 2`, metade dos 8 de romper o acordo, nos mesmos grupos que a quebra atinge). O ministro também pode entregar o cargo sem sair da base (`resign_ministry`), sem essa rejeição. Eventos novos `MINISTER_DISMISSED` e `MINISTER_RESIGNED`.
   - O favorecimento conta o ministro. A obra com endereço cobra aprovação pela maior fatia entre a carteira do presidente e a do ministro que a propôs: 6 pontos de aprovação vezes a fatia (`FAVORITISM_POINTS` em `sector_boost.py`). A carteira do presidente é congelada e a fatia dele fica gravada na medida (`stake`); a do ministro não é, então a fatia dele é lida de novo da carteira a cada fechamento de mês (`_close_month`), e `favoritism_factor` (`approval.py`) passa a receber essas fatias. Exemplo: ministro com 50% em Energia aponta obra para Energia, e o governo perde 3 pontos de aprovação por mês enquanto a fatia continuar. A carteira do ministro é pública enquanto ele estiver no cargo, no painel do governo, como a do presidente (`governance.py`, `_portfolio`).
   - Não há veto do presidente sobre a medida do ministro: o freio é orientar a bancada contra (`guide`) e demitir.
5. **Telas.** O `deal-proposal-dialog` ganha a escolha da pasta (ou nenhuma); o `base-card` mostra o ministro de cada pasta, com demitir para o presidente e entregar o cargo para o ministro; o `new-measure-dialog` e o painel de medidas mostram ao ministro as medidas da pasta e tiram do presidente as da pasta cedida; o `negotiate-dialog` e o `break-deal-dialog` avisam da pasta. Mudou DTO e rota: `pnpm openapi`.
6. **Partidas salvas.** `ministry` e a lista de partidos com ministério são campos novos nos eventos: o evento antigo, sem eles, é lido como acordo sem pasta, e a partida salva não muda.
7. `docs/docs/como-usar/governo.md` descreve as 4 pastas, a divisão dos pontos com o exemplo de aprovação 60, os freios e o favorecimento do ministro.

**Testes.** `tests/test_deals_book.py` e `tests/test_deals.py`: acordo com pasta aceito e gravado; pasta recusada para o computador; segunda pasta do mesmo partido e terceira pasta do governo recusadas; demissão devolve a pasta, mantém o acordo e soma 4 pontos de rejeição; entrega do cargo sem rejeição. `tests/test_government_book.py`: o ministro propõe na pasta e o presidente leva 403 nela; o ministro leva 403 em imposto, medida por setor e SELIC; a medida do ministro passa pelo Congresso. `tests/test_political_capital.py`: aprovação 60 com dois ministérios soma 42 ao presidente e 9 a cada ministro, e o total é o do mês sem ministério; impeachment tira metade do que o ministério rendeu ao aliado. Aprovação: o favorecimento do ministro com 50% no setor da obra cobra 3 pontos e acompanha a fatia a cada fechamento.

**Para observar no playtest (limite conhecido).** O favorecimento custa pouco ao ministro: dos 3 pontos, só 0,45 de capital cai nele (15%) e 2,55 caem no presidente. A demissão logo depois de o ministro aprovar o que o presidente queria. A Previdência tem um botão só e pode ser fundida com Desenvolvimento Social. A fatia de 15% é um valor de partida: abaixo de 10% o ministério não compensa o aliado, e acima de 25% a presidência deixa de valer a pena com dois aliados.

**Aceite:** o acordo de base com ministério grava a pasta; o ministro propõe as medidas da pasta e o presidente não, enquanto ela estiver cedida; a terceira pasta cedida e a segunda do mesmo partido são recusadas; o computador aceita o acordo sem pasta; com aprovação 60 e dois ministérios, o presidente soma 42 por mês e cada ministro 9, e o total dos pontos do mês é o mesmo com e sem ministério; a demissão devolve a pasta ao presidente, mantém o acordo e soma 4 pontos de rejeição nos grupos do aliado; a obra do ministro com 50% no setor tira 3 pontos de aprovação por mês enquanto a fatia continuar; `docs/docs/como-usar/governo.md` atualizada.

<a id="f395"></a>
**F395 — README e docs revisados depois do jogo pela internet.** Serve N25. Uma revisão geral do que apresenta o jogo, feita por último na versão, para mostrar o jogo pela internet e o servidor dedicado que a versão traz. A versão de Ensino já reescreve o README, regrava a demonstração e reorganiza a docs, mas sai antes do convite pela internet existir. Esta passada confere o README, a página inicial da docs, o Como usar (lobby, convite, servidor) e o Como jogar contra o jogo da versão, e atualiza o que ficou para trás: textos, capturas e a demonstração, se o lobby mudou o bastante para ela parecer antiga. Fica no fim da versão, depois de todos os outros itens.

<a id="f456"></a>
**F456 — Opções e futuros.** Serve N43 e N41. Ideia do playtest de 23/12: os dois instrumentos que faltam para operar como numa corretora completa.

**A ideia.**
- **Opção:** paga-se um valor pequeno pelo direito de comprar (call) ou vender (put) uma ação a um preço combinado até uma data. Serve de seguro: com a ação a R$ 100, uma put de R$ 95 que custa R$ 2 limita a perda a R$ 7 por ação, por mais que ela caia.
- **Futuro:** um contrato que trava hoje o preço de uma data adiante, com o ganho ou a perda acertado todo dia na conta. Serve para se proteger da bolsa ou do dólar, ou para apostar com pouco dinheiro.

O alvo e proteção, a margem e a venda a descoberto continuam no jogo base.

**Formato.** Uma chave nas regras da sala, ao lado da margem e da venda a descoberto, desligada por padrão. Operam os jogadores e as gestoras do tipo Multimercado. Bots e estratégias automáticas ficam fora.

**Opções.**
- **Quais ações:** toda ação e ETF com 63 pregões (3 meses) de preço. Cota de gestora, FII, BDR e cripto ficam fora.
- **Séries:** vencimento na terceira sexta-feira do mês, nos 3 meses à frente, com 5 preços: o de hoje, ±5% e ±10%. São 15 calls e 15 puts por ação, calculadas quando alguém abre a tela; a série que tem posição aberta continua negociável até vencer.
- **Preço:** Black-Scholes, com a oscilação da ação nos últimos 63 pregões e o CDI do dia. O outro lado é sempre o formador de mercado, com a diferença dele entre compra e venda. Só ordem a mercado.
- **Vencimento:** automático, em dinheiro. A call de R$ 40 com a ação a R$ 45 paga R$ 5 por ação; sem ganho, a opção vence valendo zero. O aviso mostra a conta. A opção só se exerce no vencimento, e antes dele se vende ao formador.
- **Venda coberta:** a call vendida por quem tem as ações, que ficam presas até ela fechar.
- **Venda descoberta:** prende em dinheiro o preço da opção mais 20% do valor da ação. Com a ação a R$ 40 e a opção a R$ 1,78, são R$ 9,78 por ação, ou R$ 978 em 100. A garantia é refeita todo pregão, e quando falta dinheiro o jogo fecha a posição, no prazo da chamada de margem.
- **Provento, desdobramento e grupamento:** ajustam o preço combinado e a quantidade, como na B3, para que o evento não dê ganho nem perda a ninguém.

**Futuros.** Os minicontratos da B3: o da bolsa vale R$ 0,20 por ponto do Ibovespa, e o do dólar, US$ 10 mil. O preço é o do dia corrigido pelos juros até o vencimento, a garantia é de 15% do valor do contrato, e o ganho ou a perda do dia entra e sai do caixa todo pregão. Sem dinheiro para o acerto, o jogo fecha a posição.

**Gestora Multimercado.** A garantia e o que ela pagou por opções compradas contam no limite de 70% do patrimônio preso em operações, com as outras travas da alavancagem (os gestores com 10% das cotas, sem fusão em votação). As posições entram no patrimônio por cota, na carteira que o cotista vê e na liquidação da quebra. A gestora que deixa de ser Multimercado mantém o que está aberto e não abre mais nada.

**Imposto.** 15% sobre o ganho, 20% no day trade, sem a isenção mensal de R$ 20 mil das ações. O prejuízo compensa com o de ações, e vice-versa.

**Telas (decidido em 25/12/2026).**
- **Opções:** uma aba na página da ação, que começa pelo objetivo do jogador: proteger as ações, ganhar com a alta, ganhar com a queda ou receber agora. Depois vêm a data e o preço combinado, com um gráfico do resultado no vencimento. A boleta mostra o custo, a perda máxima, o preço em que empata e a chance. A venda descoberta pede confirmação.
- **Futuros:** uma página no menu Mercado, com os quatro contratos em lista, a boleta ao lado e o acerto de cada dia em gráfico.
- **Carteira:** uma aba com as posições abertas e as encerradas, com a conta de cada vencimento.
- As telas só aparecem com a regra ligada na sala.

**Ensino.** O tutorial do Como jogar é a F482. Aqui entram as telas, as dicas e a docs.

<a id="f470"></a>
**F470 — Partida guiada da gestora.** Serve N25 e N23; condicionado por D28. O jogador funda uma gestora e a conduz até uma emissão que vende, no formato da "Primeira partida".

**O roteiro:**
1. **Fundar** com capital próprio.
2. **Escolher as taxas** e a parte distribuída, lendo qual público a escolha atrai.
3. **Montar a carteira** da gestora: uma ação e uma aplicação de renda fixa.
4. **Abrir a oferta pública:** escolher quantas cotas vender, ao patrimônio por cota do dia, e ver a parte que os investidores compram e a gestora entrar na bolsa. É o que libera a emissão.
5. **O primeiro ano,** com os meses correndo depois do play: ler o desempenho contra o CDI e o rendimento pago.
6. **Emitir cotas:** ver quanto dinheiro os investidores têm livre, escolher o tamanho e acompanhar a venda.
7. **O fecho, com os dois lados:** mais dinheiro na gestora rendendo taxa, e uma parte menor dela na mão do fundador.

A assembleia fica fora: é o caso raro, e pediria concorrentes simulados.

**Vem depois** do balanceamento da gestora e do redesenho das telas dela: a gravação guarda os preços e o que as telas leem, e as duas coisas mudam nesta versão.

**Aceite:** quem nunca fundou uma gestora termina seguindo só o destaque, em até 8 minutos, e o fecho mostra a taxa ganha e a diluição com os números da própria partida.

<a id="f480"></a>
**F480 — Demonstração regravada para a 5.2.** Serve N25. As imagens da docs e do README saem da gravação da demonstração, e as telas que a 5.2 mudou ainda aparecem na forma antiga. O caso já visto é o da aba Congresso (`government-congress.png`, em Como usar o Governo e em Congresso e impeachment), que mostra o cartão Medidas a caminho de antes. Fica no fim da versão, depois de todos os outros itens e antes do release, para gravar uma vez só.

**O que fazer.**
1. Rodar `pnpm demo` inteiro. O roteiro do Congresso já foi ajustado para o cartão novo, mas ainda não rodou: é o primeiro lugar a olhar se a gravação parar.
2. Comparar as imagens novas com as telas do app, com atenção a eleição, Governo, gestora e Como jogar, e conferir se a legenda de cada uma na docs ainda descreve o que ela mostra.
3. Publicar com `pnpm demo publish`.

**Aceite:** nenhuma imagem da docs nem do README mostra uma tela que a 5.2 trocou.

<a id="f482"></a>
**F482 — Opções e futuros no Como jogar.** Serve N43, N41 e N25; condicionado por D27. Quem nunca operou esses instrumentos precisa ver a conta antes de abrir a boleta. São quatro cenas animadas, numa trilha nova da Renda variável, "Opções e futuros", logo depois de "Operar alavancado".

**Vale para as quatro.** O roteiro é o da cena "Médias móveis": a conta montada na frente do jogador, o que fazer com ela, o caso que dá certo, o caso que dá errado e os dois lados juntos no fim. Todo termo é explicado antes de ser usado, com a palavra comum primeiro e o nome do mercado depois. A figura nasce do conceito, e os números são os mesmos no texto e na cena.

**1. "Opções: call e put".** Paga-se um valor pequeno, o **prêmio**, pelo direito de comprar (**call**) ou de vender (**put**) uma ação a um preço combinado até uma data. A cena segue uma call até o vencimento em dois finais: a ação acima do preço combinado, e a opção paga a diferença; a ação abaixo, e ela vence valendo zero. A lição é que quem compra perde no máximo o prêmio.

**2. "Proteger as ações com uma put".** 100 ações a R$ 40,00 e uma put de R$ 38,00 para daqui a dois meses, a R$ 1,00 por ação: o seguro custa R$ 100.
- **A ação cai a R$ 30,00:** sem a put, perda de R$ 1.000. Com ela, R$ 200 da queda até R$ 38,00 mais os R$ 100 do seguro: perda de R$ 300.
- **A ação sobe a R$ 46,00:** sem a put, ganho de R$ 600. Com ela, R$ 500.
- **Fecho:** a queda para de doer a partir de R$ 38,00, a alta continua sua, e os R$ 100 do seguro saem do bolso mesmo quando nada acontece.

**3. "Vender opções: coberta e descoberta".** Quem vende recebe o prêmio e assume a obrigação. Uma call de R$ 42,00 vendida por R$ 1,00, com a ação a R$ 40,00.
- **Coberta (tem as 100 ações):** a R$ 41,00, a call vence sem valor e os R$ 100 ficam. A R$ 48,00, as ações ganham R$ 800, a call devolve R$ 600 e sobram R$ 300 contando o prêmio: o ganho para em R$ 42,00.
- **Descoberta (não tem as ações):** a R$ 48,00, a perda é de R$ 500; a R$ 60,00, de R$ 1.700. A perda cresce junto com a ação, e por isso a corretora prende uma garantia.

**4. "Futuro: o acerto de cada dia".** Um minicontrato da bolsa com o índice em 130.000 pontos vale R$ 26.000 e prende R$ 3.900 de garantia. Cada ponto vale R$ 0,20. Em três dias, +1.000, −1.500 e −800 pontos: entram R$ 200, saem R$ 300 e saem R$ 160. O caixa termina R$ 260 menor, sem nada ter sido vendido. O fecho mostra os dois usos: apostar com pouco dinheiro, e proteger a carteira vendendo o contrato.

**Ordem.** A cena 2 sai primeiro, em duas versões para escolher. A escolhida vira o molde das outras três.

**Ligações.** Os ⓘ da aba Opções, da página Futuros e da boleta abrem o tópico do conceito que explicam, e o "Saiba mais" leva à docs de opções e futuros.

**Aceite:** os números de cada cena têm teste, e cada resultado em reais que o texto cita aparece na figura.

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F5** | Spike | Spike: provider de túnel pela internet | N2 | — | M27 · 5.3 | — | Escolhe o provider da F6 |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | — | — | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | — | — | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | — | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |
| **F453** | Feature | Expansão Banco: fundar um banco, captar e emprestar | N23, N41 | D29 | — | [F447](#f447) | Escolher as decisões do mês, quem pega emprestado, como o banco começa e como os bancões do jogo entram no ranking |
| **F454** | Feature | Expansão Empresas: criar uma empresa que produz de verdade | N23, N41 | — | — | [F455](#f455) | Achar a menor versão que já é divertida: setores, decisões por trimestre e o que faz uma empresa vender mais que a outra |
| **F455** | Feature | Crédito privado: debêntures das empresas da bolsa | N41 | D29 | — | — | Escolher de onde sai a nota de risco, como funciona o calote e como tratá-lo no backtest e com empresas reais |

<a id="f5"></a>
**F5 — Spike: provider de túnel pela internet.** Origem: #77. Candidatos da issue: LocalTunnel, Playit, zrok (sugestão para entrar na comparação: Cloudflare Quick Tunnel, que não exige conta). Falta medir, para cada um: (1) **quanto o `.exe` cresce** — critério eliminatório da issue; (2) se exige conta ou cadastro (fere N1); (3) se baixa binário em runtime ou vai empacotado; (4) se passa o WebSocket do Socket.IO; se não passar, se ao menos o polling atravessa (o SSE saiu na D13, então o polling é o único fallback). O cliente oficial do LocalTunnel é Node, o que provavelmente o elimina. Sai daqui com um provider escolhido para a F6.

<a id="f347"></a>
**F347 — Bot treinado por neuroevolução (NEAT e EvoX).** Serve N8 e N4; segue a D8 e a D16. Uma estratégia nova cuja decisão é uma rede neural evoluída. A cada pregão a rede recebe o que um trader olharia: os indicadores técnicos que o app já calcula (MACD, IFR, médias móveis, Bollinger, estocástico), o preço, o caixa, as posições e o CDI, e devolve as ordens. Os indicadores entram como entradas prontas, então a rede começa sabendo o que um trader sabe e a evolução descobre como combiná-los. A nota de cada rede é o resultado dela num backtest: o patrimônio final ou a nota geral da partida (D10). Essa nota não tem derivada útil: mudar um peso um pouco quase nunca muda a ordem que a rede dá, então o patrimônio fica igual e o ajuste por gradiente (Adam) não tem inclinação para seguir. Sobra a busca sem gradiente, que só precisa da nota: o NEAT, que evolui a estrutura e os pesos da rede, e os algoritmos do EvoX (CMA-ES, PSO), que ajustam os pesos de uma rede de forma fixa e rodam na GPU em JAX. Cada nota é um backtest inteiro, então a rodada de treino depende do backtest rápido (F202). A rede treinada vira um arquivo de pesos carregado por uma classe de estratégia do app, como as prontas (D16).

<a id="f396"></a>
**F396 — Bot que opera vendido e com saída programada.** Serve N8 e N43. Hoje nenhum bot usa a venda a descoberto, o stop ou a OCO, e a ordem limitada só aparece no bot das cotas de gestora; o bot alavancado usa só o empréstimo. A interface de pedidos da estratégia (`backend/features/strategy/intents.py` e o `context.py`) só tem compra e venda, com limite opcional, cancelamento, renda fixa e empréstimo.

**O que o bot faz (decidido em 16/12/2026).** Num sinal de alta, compra; num sinal de baixa, vende a descoberto. A entrada é uma ordem limitada, então o bot aparece no livro de ofertas e as linhas dele aparecem no gráfico. Toda entrada sai com uma OCO: alvo e proteção acima e abaixo na compra, recompra no alvo e na proteção na venda a descoberto. Não compra com margem. Os bots atuais continuam como estão, sem recalibrar.

**O que muda no motor.** A estratégia ganha os pedidos de venda a descoberto, de recompra e de OCO, que passam pelo mesmo `Broker` das ordens do jogador, com a mesma garantia e os mesmos limites.

**Calibração.** Só este bot, pelo `optimize_presets <chave> --recalibrate`; as distâncias do alvo e da proteção entram na busca.

**Em aberto:** qual sinal decide a alta e a baixa (um dos indicadores que o app já calcula, ou a combinação de dois), e quanto do patrimônio cada entrada arrisca.

<a id="f397"></a>
**F397 — Calibração dos bots no tamanho da partida.** Serve N8 e N10. Os presets dos bots são buscados e medidos em 30 futuros de 5 anos, cerca de 4 h para todas as estratégias. A busca escolhe os parâmetros que vão melhor em 5 anos, então uma partida mais longa põe o bot num horizonte que ninguém mediu: mais quedas no caminho e mais tempo para os juros compostos pesarem a favor de quem segura. O script já aceita `--years`.

**O plano.** Medir quanto leva uma rodada de 10 anos. Se o tempo dobrar para perto de 8 h, uma rodada de otimização vem antes, no molde das que levaram o futuro de 5 anos a 17,3 s. Depois, comparar os presets e os níveis buscados em 5 e em 10 anos.

**Em aberto:** se o nível dos bots passa a ser medido em 10 anos, nos dois horizontes, ou no horizonte escolhido na sala; e se a mudança justifica recalibrar todas as estratégias.

<a id="f453"></a>
**F453 — Expansão Banco: fundar um banco, captar e emprestar.** Serve N23 e N41. Depende do dinheiro dos investidores com limite (F447), porque um banco que capta de um bolso infinito repete o ciclo da gestora. Ideia do playtest de 23/12, inspirada na expansão de bancos do Capitalism Lab.

**A ideia.** O jogador funda um banco, capta emitindo CDB, LCI e LCA, empresta a uma taxa maior e vive da diferença. Os amigos compram os títulos dele e pegam crédito com ele. O jogo já tem a renda fixa, o crédito, a SELIC e o calote de que isso precisa.

**As peças.**
- **Emissão com volume:** o CDB do banco do jogador tem um valor total, visível na oferta, e esgota. Os CDBs de hoje não têm limite.
- **Capital mínimo:** o banco precisa de dinheiro próprio para emprestar. No índice de Basileia real, o mínimo é de 10,5%, ou seja, R$ 10,50 próprios para cada R$ 100 emprestados.
- **Risco:** calote de quem pegou emprestado, corrida para sacar e falência, com o FGC cobrindo parte dos títulos.
- **Fontes na docs:** a regra de capital e a do FGC entram com a norma e a data-base.

**Os bancões, em aberto.** Hoje o emissor do CDB é um nome sorteado numa lista fixa de dez bancos (`ISSUERS`, `backend/features/fixed_income/factory/cdb_factory.py`). Proposta: esses nomes viram bancos do jogo com um tamanho que segue a economia, sem simular o balanço deles. Eles emitem sempre e sem esgotar, e servem de régua para o ranking de bancos e para a conquista de virar o maior banco.

**Também em aberto.**
- O que o banco decide por mês (taxa da captação, taxa e rigor do crédito) sem virar planilha.
- Quem pega emprestado além dos jogadores: os bots, as empresas ou um público genérico.
- Como o banco começa: capital do próprio jogador, sócios ou cotas.
- O nome dos bancões, se seguem com os nomes reais ou ganham nomes do jogo.

<a id="f454"></a>
**F454 — Expansão Empresas: criar uma empresa que produz de verdade.** Serve N23 e N41. Depende do crédito privado (F455), que entrega a debênture, a nota de risco e o calote de que a empresa do jogador precisa para captar com dívida. Ideia do playtest de 23/12, inspirada no Capitalism Lab: o jogador abre uma empresa com produção, preço e funcionários, e ela pode chegar à bolsa.

**O que precisa ser investigado.** Produção, estoque, preço, concorrência e funcionários são sistemas que o jogo ainda não tem, então o tamanho da obra é o maior entre as expansões cogitadas. A pergunta do card é qual a menor versão que já é divertida.

**Ponto de partida proposto.**
- Uma empresa por jogador, em três ou quatro setores.
- Poucas decisões por trimestre: preço, investimento, contratação e dividendo.
- Um cenário que cresce com a empresa, para o resultado aparecer na tela.
- Abertura de capital pelo caminho que a gestora já usa: oferta, livro de ordens, acionistas e assembleia.
- **Captar com dívida ou com sócios:** a empresa do jogador emite debênture, e paga juro até o vencimento, ou vende ações, e divide o lucro e o controle. Os amigos, os bots e as gestoras compram a dívida dela, e o jogador que se endivida demais dá calote.
- Expansão opcional, como as outras.

**Em aberto.**
- **O que faz uma empresa vender mais que a outra**, com um ou com vários jogadores no mesmo setor.
- **A economia por setor** (o petróleo, a safra e o dólar mudando o lucro de cada um): só entra se deixar esta expansão melhor.
- **O equilíbrio com investir:** a empresa não pode render sempre mais que a bolsa, nem sempre menos.

**Aceite:** a pergunta fecha com um protótipo jogável de um setor, ou com o descarte e o motivo.

<a id="f455"></a>
**F455 — Crédito privado: debêntures das empresas da bolsa.** Serve N41. Ideia do playtest de 23/12: a renda fixa do jogo tem só bancos e o Tesouro, e falta emprestar para uma empresa.

**A ideia.** Uma empresa da bolsa emite uma debênture, que é um título de dívida: quem compra empresta para ela e recebe juro até o vencimento. Paga mais que um CDB porque tem mais risco: a debênture não tem FGC, e a empresa pode não pagar. Exemplo: um CDB a 100% do CDI e uma debênture a CDI + 3% ao ano, com a chance de calote subindo numa recessão.

**Papéis.** Quem emite é a empresa da bolsa. A empresa de um jogador passa a emitir na expansão Empresas (F454), com este mesmo título. Quem compra é o jogador, o bot ou a gestora, que é um fundo de investimento e só investe.

**Em aberto.**
- **De onde sai o risco de cada empresa:** uma nota simples (de AAA a B) a partir do setor, da dívida e da oscilação da ação, com o que a base tem.
- **O calote:** quanto o credor recupera, em quanto tempo, e o que acontece com a ação da empresa.
- **Empresas reais:** o jogo usa nomes reais da bolsa, e um calote inventado de uma delas precisa ficar claro como ficção da partida.
- **O volume da emissão**, limitado ou não.
- **Vender antes do vencimento:** a marcação a mercado do Tesouro serve de base.
- **Debênture incentivada**, isenta de IR, na primeira entrega ou depois.
- **Backtest:** com o histórico real, o calote sorteado criaria perda que não houve.

---

## 💤 Sem prioridade

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F176** | Feature | Cadeiras do Congresso por região | N34 | D19 | — | — | Médio | Médio | Médio | Médio |

<a id="f176"></a>
**F176 — Cadeiras do Congresso por região.** Serve N34; upgrade do mapa por região (F164). Na Câmara real nenhum estado tem menos de 8 nem mais de 70 deputados, e o Norte e o Centro-Oeste valem mais em cadeiras do que em eleitores: o Norte tem 65 de 513 cadeiras (12,7%) com 8,1% do eleitorado, e o Sudeste 179 (34,9%) com 42,6%. As 101 cadeiras se repartem na proporção das 513: Sudeste 35, Nordeste 30, Sul 15, Norte 13, Centro-Oeste 8. Cada região reparte as dela pelo D'Hondt de `house.distribute` com o voto da região; a barreira continua nacional. Ganhar o Norte passa a valer mais no Congresso do que na urna, uma decisão de campanha real. Fica depois do mapa porque mexe no modelo das cadeiras.

---

## ✅ Concluído

| ID | Tipo | Resumo | Serve | D# | Marco |
| --- | --- | --- | --- | --- | --- |
| **F56** | Feature | Novidades no app | N14 | — | M30 · 5.2 |
| **F445** | Feature | Gestora que compra com margem e vende a descoberto | N43, N33 | D29 | M30 · 5.2 |
| **F446** | Melhoria | Cota de gestora que oscila todo dia | N23 | — | M30 · 5.2 |
| **F447** | Melhoria | Dinheiro dos investidores com limite na emissão de cotas | N23 | — | M30 · 5.2 |
| **F448** | Melhoria | Taxa e distribuição que pesam na escolha do cotista | N23 | — | M30 · 5.2 |
| **F449** | Melhoria | Bots compram cota de gestora pelas regras de escolha de ações | N8, N23 | — | M30 · 5.2 |
| **F450** | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | N4 | — | M30 · 5.2 |
| **F451** | Melhoria | Resultado da eleição e jornal sem disputar a tela | N15, N31 | — | M30 · 5.2 |
| **F452** | Feature | Expansão Vida e profissão, em qualquer tipo de partida | N23, N41 | D23 | M30 · 5.2 |
| **F457** | Correção | Correções da 5.1.0 | — | — | M30 · 5.2 |
| **F458** | Melhoria | Cenas dos Fundamentos mais claras | N25 | D17, D28 | M30 · 5.2 |
| **F459** | Melhoria | Tutoriais de ordens num grupo só, com stop, alvo e proteção | N25, N43 | D17, D27, D28 | M30 · 5.2 |
| **F460** | Melhoria | Partida guiada que aponta sempre o próximo passo | N25 | D28 | M30 · 5.2 |
| **F461** | Manutenção | Gravador da partida guiada para qualquer roteiro | N25 | D28 | M30 · 5.2 |
| **F462** | Melhoria | Conquistas: topo da tela, termos explicados e comando de teste | N15, N25 | — | M30 · 5.2 |
| **F463** | Melhoria | Busca da docs numa janela centralizada | N25 | D21 | M30 · 5.2 |
| **F464** | Docs | Contribuição começa por Issue ou Discussion | N25 | — | M30 · 5.2 |
| **F465** | Melhoria | Catálogo de padrões de vela maior e à mão | N25, N43 | — | M30 · 5.2 |
| **F466** | Melhoria | Medidas a caminho redesenhado, com voto mais curto | N34, N15 | D29 | M30 · 5.2 |
| **F467** | Melhoria | Tela da estatal revista, com o resultado por ano | N34, N15 | — | M30 · 5.2 |
| **F468** | Melhoria | Telas da gestora pelo caminho de quem compra e de quem administra | N23, N15 | — | M30 · 5.2 |
| **F469** | Feature | Partida guiada "Ganhe a eleição" | N25, N34 | D28 | M30 · 5.2 |
| **F471** | Melhoria | Tutoriais de operar alavancado refeitos | N25, N43 | D17, D27, D28 | M30 · 5.2 |
| **F472** | Melhoria | Tutoriais de indicadores e padrão de vela com compra, venda e o erro na cena | N25 | D17, D27, D28 | M30 · 5.2 |
| **F473** | Melhoria | Cena piloto do roteiro novo: Médias móveis | N25 | D17, D27, D28 | M30 · 5.2 |
| **F474** | Melhoria | Ajustes nos tutoriais que já ensinam bem: renda fixa, crédito, gestora, CLT e Auxílio | N25 | D17, D27, D28 | M30 · 5.2 |
| **F475** | Melhoria | Tutoriais de imposto, marcação a mercado, amortização e juro real refeitos | N25 | D17, D27, D28 | M30 · 5.2 |
| **F476** | Melhoria | Tutoriais da cota da gestora refeitos: ágio, taxas, rendimento e fusão | N25 | D17, D27, D28 | M30 · 5.2 |
| **F477** | Melhoria | Tutoriais de Análise refeitos: retornos, Sharpe, giro e nota | N25 | D17, D27, D28 | M30 · 5.2 |
| **F478** | Melhoria | Tutorial da carreira do Recém-formado, da formatura ao doutorado | N25 | D17, D27, D28 | M30 · 5.2 |
| **F479** | Feature | Partida guiada "Governe o país" | N25, N34 | D28 | M30 · 5.2 |
| **F481** | Melhoria | Acertos do playtest no lobby, na votação e no gráfico | N15 | — | M30 · 5.2 |

<a id="f56"></a>
**F56 — Novidades no app.** Serve N14. Como as notas de patch de um jogo: o `CHANGELOG.md` da F51 vai junto no executável, o backend o serve com a versão, e o lobby mostra as novidades da versão atual.

**Decidido em 25/12/2026** (desenho com 2 variantes, escolhida a faixa de aviso):

- Na primeira abertura depois de atualizar, uma faixa sob o convite diz "O que há de novo na X" com o começo do resumo, "Ver novidades" e fechar. Ela some quando a pessoa abre ou fecha, e o navegador guarda a última versão vista.
- O histórico fica num cartão "Novidades" em Fora da partida, com o número da versão.
- A janela é uma leitura de cima para baixo: o resumo da versão em lista, uma frase por item; o aviso sobre as partidas salvas, em verde quando continuam valendo e em amarelo quando a versão quebra algo; as listas de Novidades, Correções, Desempenho e Quebras fechadas, com a contagem; e, embaixo, as versões anteriores para abrir.

<a id="f445"></a>
**F445 — Gestora que compra com margem e vende a descoberto.** Serve N43 e N33; condicionado por D29. Depende do dinheiro dos investidores com limite (F447), porque alavancar sobre um caixa que cresce sem limite só amplia o ciclo das emissões. Pedido do uso: operando a gestora, fez falta apostar na queda e comprar com dinheiro da corretora. Hoje as duas operações são só da conta pessoal, e na boleta da gestora o campo some sem explicação; a gestora só se endivida pelo empréstimo comum, em nome dela.

**O que já existe.** O livro das operações alavancadas (`LeverageDesk`, `backend/features/variable_income/leverage.py`) é por conta, e o patrimônio da gestora já soma posição vendida, garantia e empréstimo da margem (`_equity_term`, `simulation_engine.py`): a cota refletiria a operação sem conta nova.

**O que muda.**
- **Tipo da gestora:** escolhido na fundação, ele limita quanto do patrimônio pode ficar preso em garantia: conservadora até 20%, ações até 40% e multimercado até 70%. A operação abre com 50% de garantia, então 70% sustentam uma posição de até 1,4 vez o patrimônio. Trocar o tipo depois passa pela assembleia.
- **Dinheiro próprio em jogo:** para alavancar, o gestor e os co-gestores precisam ter juntos **10% das cotas**, em qualquer tipo, porque a taxa de performance premia a alta e a perda é dividida com os cotistas. Cada emissão dilui o fundador, então crescer e alavancar pede comprar cotas junto. Abaixo dos 10%, a operação aberta continua e nenhuma nova abre.
- **Quem opera:** o gestor principal e o co-gestor.
- **Recusas:** `_ensure_can_leverage` (`simulation.py`) deixa passar a gestora dentro do limite, e a boleta (`canLeverage`, `order-ticket.tsx`) mostra o campo e o quanto do limite está em uso.
- **Custo, chamada de margem e corte:** o custo diário e a chamada percorrem `_participants()`, que tem só pessoas e bots. Sem incluir as gestoras, a operação delas não pagaria aluguel nem juro e nunca seria cortada. É a parte obrigatória do card.
- **Quem recebe o aviso:** a chamada de margem da gestora vai para quem a administra.
- **Documentação:** as páginas de estratégias, da carteira e do catálogo de estratégias dizem que a gestora não alavanca. A página da gestora ganha os limites com a fonte e a data-base: o art. 73 do [Anexo Normativo I da Resolução CVM 175](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/100/resol175consolid_Anexo01.pdf), que limita a garantia do fundo a 20%, 40% ou 70% do patrimônio conforme o tipo.

- **Alvo e proteção na ordem de entrada** entram junto: `_ensure_can_attach_exit` (`simulation.py`) passa a aceitar a conta da gestora.
- **O que o cotista vê** antes de comprar a cota: o tipo, o limite e quanto dele está em uso.
- **As gestoras de uma partida salva** ficam conservadoras.

**Quebra da gestora.** Uma alta forte contra a venda a descoberto pode custar mais do que a gestora tem, e hoje o jogo não tem fechamento de gestora. Com o patrimônio em zero ou menos depois do corte forçado:
- as ordens são canceladas, as posições encerradas, e a cota sai do mercado a zero;
- o cotista perde o que pôs e nada além, como no fundo de responsabilidade limitada, e a perda entra na apuração de IR dele como uma venda a zero;
- a corretora absorve o que a gestora ainda devia (empréstimo, margem e taxa a pagar);
- o jornal noticia, e a página da gestora fica só para consulta, como a da incorporada.

**Fora do card:** o Fundo Soberano, que é dinheiro público, e a estratégia automática da gestora.

**Aceite:** a operação da gestora paga aluguel e juro, recebe a chamada e é cortada como a pessoal; a que passa do limite do tipo ou tem menos de 10% com quem administra é recusada com o motivo; uma alta que zera o patrimônio fecha a gestora sem deixar dívida para cotista nem gestor.

<a id="f446"></a>
**F446 — Cota de gestora que oscila todo dia.** Serve N23. Do playtest de 23/12: o preço da cota é uma linha reta, e uma compra forte deixa 20% de ágio por meses. Medido em duas partidas, o fechamento repete o do dia anterior, com volume zero, em 98% a 99% dos pregões.

**Causa.** No dia sem negócio, a estatal fundada fecha na própria referência (`idle_close` do `close_candle`, `backend/features/market_maker/candle.py`), e a cota repete o último negócio, porque o `on_close` de `backend/features/funds/fund_book.py` não passa o `idle_close`. O patrimônio anda por baixo do preço parado, e daí vêm o ágio e o deságio que nunca se desfazem. A escada do formador também é centrada no patrimônio puro (`_refresh_orders`).

**O que muda.**
- **Referência própria da cota:** patrimônio por cota × (1 + prêmio do desempenho, o `performance_premium` de `backend/core/fund_reference.py`) × um ruído que volta ao justo. O ruído reaproveita `next_deviation` e `seeded_noise` da estatal (`backend/features/state_companies/reference.py`) sem a parte da bolsa, que já está no patrimônio da gestora, e sobe para um lugar comum aos dois. Semeado por gestora e dia, ele se refaz igual na partida retomada, sem coluna nova.
- **O dia sem negócio fecha na referência**, passada como `idle_close`: o ágio de uma compra isolada some no pregão seguinte sem negócio.
- **A escada do formador** passa a ser centrada na referência. Durante a oferta e a sobra da emissão, o preço fixo e o `bid_ceiling` ficam como estão.
- **Ponto de partida da calibragem:** o ruído da estatal, 1,2% por pregão com metade do desvio sumindo em 30 pregões, que mantém o preço quase sempre a até 11% da referência.
- **Dois nomes na tela:** "Mercado" é a contraparte das ações e "Formador de mercado" é quem negocia a cota e a estatal. Hoje os dois se chamam "Mercado" (`backend/features/variable_income/entities/order.py`), e as telas alternam os termos: `quotas-tab.tsx`, `assembly-scoreboard.tsx`, `state-company-holders-card.tsx`, `statement-types.ts`, `privatization-offer-card.tsx`, `government-metrics.ts` e `order-book.ts`.
- **Ágio e deságio sem cor de bom ou ruim:** deságio pode ser só o patrimônio que cresceu, e ágio é preço mais caro para quem compra.
- **Estatal:** a queixa de que ela também varia pouco é medida antes, na mesma partida de teste. O card só mexe nela se a medida confirmar.

**Aceite:** numa partida de teste de dois anos, a cota fecha diferente do dia anterior em pelo menos 95% dos pregões, e o ágio de uma compra forte isolada some no pregão seguinte sem negócio.

<a id="f447"></a>
**F447 — Dinheiro dos investidores com limite na emissão de cotas.** Serve N23. Depende da cota que oscila todo dia (F446), porque a média dos fechamentos só dilui uma compra manipulada quando o preço volta à referência. Do playtest de 23/12: dá para ganhar a partida em poucos anos repetindo a emissão de cotas.

**Como o ciclo funciona.** Quem administra funda a gestora, aplica em renda fixa, compra as cotas que sobraram para criar ágio, emite de novo e repete. Cada regra funciona como foi escrita; juntas, elas criam dinheiro:
- O formador compra a sobra da emissão com caixa sintético, sem limite (`_maker_buys_leftover` em `backend/features/funds/fund_book.py`, `subscribe_maker` em `backend/core/maker_account.py`).
- O quanto ele compra vem do maior entre o desempenho e o ágio (`maker_attractiveness`), e o ágio vem do último negócio, de qualquer tamanho e idade.
- Cada emissão pode dobrar as cotas (`ISSUANCE_LIMIT`), sem intervalo entre elas, e as taxas incidem sobre todas as cotas.

**Medido em duas partidas:** uma gestora foi de R$ 40 mil a R$ 1,7 bilhão em seis anos, com 20 emissões, R$ 1,485 bilhão vindo do formador e 99,9% das cotas nas mãos dele. Na outra, cerca de R$ 22 mil em cotas compradas pelo fundador seguraram um ágio de 19,5% por quatro meses, e a emissão seguinte vendeu R$ 999 mil ao formador.

**Decidido.**
- **Um bolso finito, comum a todas as gestoras.** É o dinheiro dos investidores de fora da sala, e ele paga o dinheiro novo que entra numa gestora: a sobra da emissão e a parte do formador na oferta de abertura (`_open_offer`), porque sem ela fundar gestoras em série repetiria o ciclo. Bolso vazio é emissão que não vende. O modelo é o [Realistic Money Supply](https://www.capitalismlab.com/banking-dlc/realistic-money-supply/) do Capitalism Lab.
- **O tamanho acompanha o que a sala aportou:** R$ 2 para cada R$ 1 de caixa inicial e de aporte mensal, de pessoas e bots. Quatro jogadores com R$ 10 mil e R$ 500 por mês dão R$ 80 mil no começo e cerca de R$ 320 mil em 5 anos. Contar só o caixa inicial deixaria o bolso parado enquanto a sala cresce. O aportado é a mesma conta do "Retorno sobre o aportado".
- **Cresce com o PIB nominal:** a cada mês, o que já entrou no bolso cresce 1/12 da soma do PIB em 4 trimestres com o IPCA em 12 meses, entre 0% e 15% ao ano. Com PIB de 2% e IPCA de 5%, são 7% ao ano. O máximo impede uma disparada da economia de encher o bolso.
- **O livro diário fica fora do bolso.** O formador continua comprando e vendendo cota no livro como hoje, sem limite, para nenhum cotista ficar preso. A venda dele no livro também não devolve dinheiro ao bolso: se devolvesse, comprar e vender em círculo o encheria de graça. O que volta ao bolso é o rendimento que as gestoras pagam ao formador.
- **Duas emissões que fecham no mesmo dia** dividem o bolso na proporção do que cada uma venderia sem o limite.
- **Aparece na tela:** quanto há no bolso e quanto está livre, antes de emitir.
- **Regra do lobby, ligada por padrão.** Desligada, o formador compra sem limite, como hoje. A partida salva antes da regra continua com ela desligada: as regras moram num JSON, e o campo ausente assume o padrão do DTO, então a migration grava "desligada" nas partidas que já existem.
- **O ágio que conta na emissão é a média simples dos fechamentos dos últimos 20 pregões**, com o bolso ligado ou desligado: um dia manipulado pesa 1/20. A média ponderada por quantidade (`ranking_price`) não serve aqui, porque numa cota quase sem negócio a compra do fundador é a janela inteira.

**O que isso revê:** o ágio da emissão pelo fechamento anterior ao anúncio e a compra da sobra sem limite, escolhidos quando a emissão ganhou compradores automáticos.

**A medir na implementação.** O 2 é ponto de partida, e o risco é travar a gestora honesta: a medição compara 2 e 3 e fica com o menor que passa no aceite. A venda aos poucos no livro continua sem limite; a medição diz quanto dinheiro o fundador tira por ali.

**Aceite:** a receita repetida na partida de teste, com o antes e o depois de duas medidas: a parte do patrimônio da gestora que veio do formador e o que o fundador recebeu em taxas. Uma gestora que só investe bem, sem o ciclo, ainda vende as primeiras emissões.

<a id="f448"></a>
**F448 — Taxa e distribuição que pesam na escolha do cotista.** Serve N23. Depende do dinheiro dos investidores com limite (F447): com dinheiro infinito, ninguém precisa escolher entre duas gestoras. Do playtest de 23/12: cobrar menos ou distribuir mais não dá vantagem nenhuma sobre a gestora concorrente.

**Hoje.** Quem compra cota sozinho (o formador na sobra da emissão e os bots da estratégia "Cotas de gestoras", `backend/features/strategy/fund_quotas.py`) olha só o desempenho contra o CDI e o ágio. A taxa entra de lado, porque reduz o rendimento: 1 ponto a mais por ano tira cerca de meio ponto na janela de 126 pregões. A distribuição é neutra, porque o desempenho soma o que foi distribuído.

**A ideia: dois públicos, cada um com a sua parte do dinheiro dos investidores.**
- **Renda:** prefere a gestora que distribui bem e com regularidade, como quem compra fundo imobiliário.
- **Crescimento:** prefere taxa baixa e lucro reinvestido, como quem compra um ETF.

Duas gestoras passam a conviver ganhando públicos diferentes, e a taxa e a distribuição viram escolha de estratégia. A tela da gestora diz qual público ela atrai e o que a afasta do outro.

**Decidido.**
- **O desempenho abre a porta.** Gestora que perde do CDI na janela de 126 pregões não recebe nada, por mais barata que seja e mesmo com ágio. A que ganha tem a atratividade de hoje (`maker_attractiveness`) multiplicada por um fator de 0,5 a 1,5, um por público:
  - **Crescimento:** 1,5 menos a média de três frações: a taxa de administração sobre o teto da sala, a de performance sobre o teto e a parte do lucro distribuída. Tudo em zero dá 1,5; tudo no máximo dá 0,5.
  - **Renda:** 0,5 mais o rendimento dos últimos 12 meses dividido pelo CDI do período, até o máximo de 1,5, vezes a fração dos meses que pagaram. Um mês de venda grande não passa por distribuição regular. Com menos de 12 meses, valem os que existem, a partir do 3º; antes disso o fator é 1.
- **Quanto cada público compra:** a parte dele no dinheiro × a sobra × a atratividade já multiplicada, sobre o prêmio máximo de 20%. Os dois satisfeitos compram a sobra inteira.
- **A divisão entre os públicos muda com a SELIC,** em linha reta: 65% de renda com a SELIC a 2% ou menos, 35% a 14% ou mais. Com juro baixo, quem vivia da renda fixa procura cota que distribui; foi o que aconteceu com os fundos imobiliários quando a SELIC caiu a 2%. A página da docs traz a fonte e a data-base.
- **Os bots da estratégia "Cotas de gestoras"** ganham o parâmetro "Público": Dona Cota segue a renda, Cotista segue o crescimento, e Caçador de Ágio continua olhando só desempenho e ágio, que é também o padrão de quem já usa a estratégia.
- **Distribuição sustentável já está garantida:** o rendimento sai só do lucro realizado do mês (`settle_month`, `backend/features/funds/distribution.py`), então a gestora não consegue distribuir o próprio caixa.

**Na tela da gestora:** qual público ela atrai mais, a frase do que afasta o outro ("a taxa de 2% ao ano, no teto da sala, afasta quem busca crescimento") e a divisão de hoje entre os dois. As fórmulas ficam na docs.

**Aceite:** na partida de teste, duas gestoras com o mesmo desempenho e taxas diferentes captam valores claramente diferentes do público de crescimento, e o mesmo vale para a distribuição no público de renda.

<a id="f449"></a>
**F449 — Bots compram cota de gestora pelas regras de escolha de ações.** Serve N8 e N23. Depende da cota que oscila todo dia (F446): com o preço parado, a cota ganharia sempre a regra da menor oscilação. Do playtest de 23/12: uma gestora que paga bons dividendos deveria atrair quem segue a regra do maior dividendo.

**Hoje.** As regras que escolhem ativos sozinhas (maior dividendo, maior alta, menor oscilação, mais negociadas e uma por setor) olham só ações: `_measure`, em `backend/features/strategy/asset_ranking.py`, pula o que não é `AssetClass.STOCK`. A cota é `AssetClass.FUND`, então só os bots da estratégia "Cotas de gestoras" a compram. A estatal fundada na partida já entra, porque nasce como ação.

**O que muda.**
- As regras passam a medir também a cota listada, e a distribuição da gestora conta como provento no `trailing_per_share` (`backend/features/variable_income/dividends.py`), que hoje não a enxerga.
- A estratégia automática de uma gestora continua sem comprar cota de outra gestora.

**Decidido.**
- **Opção na regra, já ligada:** "incluir cotas de gestoras", para bots e jogadores. Sem a expansão das gestoras, a opção não aparece.
- **Liquidez mínima:** a cota entra na lista depois de 60 pregões negociada e só se a posição que a regra quer comprar couber em 5 pregões do volume médio dela. O corte vale para a cota; a escolha entre ações não muda.
- **Dividendo:** contam os rendimentos dos últimos 12 meses, e a cota com menos de 12 meses fica fora só da regra do maior dividendo. Distribuição inflada pelo próprio caixa não existe no jogo: o rendimento sai do lucro realizado do mês (`settle_month`). O que resta é o ano com uma venda grande, igual ao dividendo extraordinário de uma ação.
- **O backtest,** que roda sem gestoras, dá o mesmo resultado de hoje.

**Aceite:** numa partida de teste, a gestora que paga mais do que as ações da lista é comprada por um bot da regra do maior dividendo, e a que quase não negocia não é; a opção desligada e o backtest dão a mesma lista de hoje.

<a id="f450"></a>
**F450 — Tesouro Selic na renda fixa automática e no rebalanceamento.** Serve N4. Do playtest de 23/12: não dá para mandar a estratégia aplicar todo o caixa no Tesouro Selic. O título já existe no jogo (`backend/features/fixed_income/treasury.py`, três anos, SELIC + 0,10 ponto), e nenhuma regra justifica a ausência dele.

**Mecanismo.**
- **Renda fixa automática** (`backend/features/strategy/fixed_income.py`): a opção `selic` entra em `INDEXERS`, ligada a `RateIndexType.SELIC`, e nas opções do parâmetro "Indexador", com a frase e a dica no molde das outras. O texto do parâmetro e a descrição da estratégia passam a citar a SELIC.
- **Liquidez diária:** o Tesouro não marca `daily_liquidity`, então `selic` entra em `NO_DAILY_LIQUIDITY` e o `validate` recusa a combinação, como já faz com o IPCA+ e o prefixado.
- **Rebalanceamento por meta** (`backend/features/strategy/rebalance.py`): `TargetKind` ganha `TREASURY_SELIC`, que entra em `_TREASURY_INDEX`, em `_KIND_OPTIONS` e em `KIND_NAMES` (`base_strategy.py`).
- **Taxa comparada:** conferir que `_net_rate` e `_rate_text` leem o título pós-fixado na SELIC, com um ramo próprio para o texto "SELIC + 0,10%".
- O formulário do front monta as opções a partir do que o backend manda; `pnpm openapi` regenera os tipos.
- **Documentação:** o catálogo de estratégias cita a opção nova.

**Aceite:** um teste em que a estratégia, com o indexador na SELIC, aplica o caixa de cada pregão no Tesouro Selic, e outro em que o rebalanceamento mantém o alvo dele.

<a id="f451"></a>
**F451 — Resultado da eleição e jornal sem disputar a tela.** Serve N15 e N31. Do playtest de 23/12/2026: o diálogo do resultado é pequeno e centralizado, e o jornal da eleição sai por baixo dele, então ninguém lê.

**Hoje.** No mesmo instante aparecem três avisos da mesma notícia: o toast (`government-notifications.tsx`), a janela "Edição extra" do jornal (`frontend/features/news/components/news-window.tsx`, que some em 8 segundos) e o diálogo com a partida pausada (`round-result-dialog.tsx`). No 1º turno, o diálogo tem cerca de 1.400 px de conteúdo para 575 px visíveis em 1366×768. O impeachment tem o mesmo conflito, com o `ImpeachmentDialog`, que ainda some quando a página recarrega.

**Decidido em 24/12/2026: o resultado é a edição extra.** Escolhida entre duas variantes desenhadas com a impeccable (a outra mostrava o resultado e abria o jornal ao fechar). É uma peça só para notícia grande com a partida pausada, em três estados: 1º turno, 2º turno e impeachment aprovado.

- **Forma:** diálogo de 1.040 px em papel de jornal, com o cabeçalho "Diário do Pregão", o selo "Edição extra" e a data; abaixo, a manchete do dia e uma frase de apoio. O 1º turno diz se já elegeu ou quem vai ao 2º e quando; o 2º, quem venceu e por quanto.
- **Coluna da esquerda, votos válidos no país:** uma linha por partido, com candidato, selo "2º turno" ou "Eleito", barra e percentual, e uma marca contínua em "50% dos votos válidos elege". No 2º turno entram também a fatia do eleitorado todo e as doações entre os turnos. Uma frase conta como foi o partido do jogador: percentual, votos, se ficou fora do 2º turno, melhor e pior estado.
- **Coluna da direita, quem venceu em cada estado:** o mapa, a contagem de estados e "Vence quem tem mais votos no país, e não em mais estados."
- **Faixa de baixo:** à esquerda, a agenda. Até o 2º turno: a data, o apoio (com "Escolher" para quem pode, e quais eliminados ainda podem declarar) e o prazo da doação. Com vencedor: a posse, o vice e as promessas. À direita, o Congresso eleito resumido, com o plenário, as cadeiras e a mudança de cada partido e quem ficou abaixo de 5%; "Votos e cadeiras" abre a tabela completa.
- **Impeachment na mesma peça:** como a casa votou, com a marca dos votos que derrubam; a causa; o plenário; e quem governa agora: o vice, o partido do computador com mais cadeiras ou o governo neutro. Quem deixa ou assume o governo lê o texto na segunda pessoa. Abre pela pausa da partida, como os turnos, e sobrevive ao recarregar. Pedido e rejeição de impeachment e a abertura da campanha ficam como estão.
- **Rodapé:** "Continuar a partida" fecha e volta a correr na última velocidade; "Fechar" só fecha, e a partida segue pausada. Numa sala, o play de um jogador não fecha o diálogo dos outros: cada um fecha o seu, e uma linha avisa que a partida voltou a correr.
- **Sem repetição:** o toast do turno sai, e nenhuma janela do jornal abre por cima do diálogo. As outras manchetes do dia vão para o cartão do canto, e a do resultado fica no histórico do jornal.
- **Detalhes:** o foco começa no diálogo, então Enter não aciona nada; carregando, o mapa é uma silhueta; se o mapa falhar, o placar continua e há "Tentar de novo". Em 1366×768 nada rola com até sete partidos.

**No design system** nascem o tamanho largo e a aparência de papel do `DialogContent`, como variantes do componente.

**No servidor,** o painel do governo passa a dizer, no último impeachment, qual partido assume sem vice e quando acaba o mandato, e a frase de apoio do 1º turno sem vencedor passa a trazer a data do 2º.

<a id="f452"></a>
**F452 — Expansão Vida e profissão, em qualquer tipo de partida.** Serve N23 e N41; condicionado por D23. Do playtest de 23/12: jogar com profissão exige a meta de viver de renda, e a meta acaba a partida cedo demais.

**Hoje.** A profissão só existe no tipo "Viver de renda" (`uses_professions`, `backend/core/dto/simulation.py`), e o orçamento de vida só é montado nele (`LifeBudget`, em `backend/core/life_budget.py`, criado em `backend/features/simulation/simulation.py`). As outras partidas têm um aporte mensal fixo.

**Decidido.**
- **Tudo da vida mora na expansão:** salário, despesas, imprevistos, profissões e a vitória "Viver de renda", que passa a exigi-la, como a vitória política exige Governo & Política.
- **Liga em qualquer tipo de partida**, inclusive sem meta. Ligada, o salário menos a despesa toma o lugar do aporte mensal; desligada, fica o aporte fixo.
- **Mesmo salário para todos** continua como opção, dentro da expansão.
- **Valores padrão iguais aos do "Viver de renda":** salário de R$ 8.000 e despesa de R$ 5.000 em todo tipo de partida.
- **Quem fica sem dinheiro continua jogando**, como hoje: o jogo vende a renda fixa para pagar a conta, e o que falta vira saldo negativo no cheque especial. Vale igual nas partidas sem meta; ninguém é eliminado.
- **O salário conta no patrimônio.** O critério Patrimônio, a corrida à meta, a vitória política e a aquisição hostil usam o patrimônio inteiro, e a equipe vale a média dos membros, como hoje. A profissão é uma classe já calibrada, e quem quer igualdade usa "mesmo salário para todos". A nota, o retorno e o Sharpe já descontam o salário e a despesa.
- **A meta da corrida fica acima do capital de quem começa mais rico** (o Herdeiro), a mesma regra que já vale para o "Viver de renda".
- **13º salário:** quem o recebe na vida real (CLT, Servidor e Aposentado, e as profissões que seguem a regra do CLT) ganha um salário a mais em dezembro, proporcional aos meses do ano na profissão, num lançamento próprio do extrato. São 8,3% a mais por ano, e por isso ele entra junto com a medição do equilíbrio entre as profissões (D23).
- **A vida financeira** (o mês a mês, a reserva de emergência e o histórico) aparece em toda partida com a expansão: na Meta do "Viver de renda" e numa página própria nas demais.

**Onde mexe.** A regra nova é uma chave do JSON das regras; as partidas, os presets e as últimas regras "Viver de renda" já gravados são convertidos para a expansão ligada. Validação no molde de `validate_government`; `Expansion` (`backend/core/professions.py`); `EXPANSION_NAMES` (`backend/features/strategy/registry.py`); `frontend/shared/lib/expansions.ts`; o cartão das regras no lobby; e a barra lateral. O orçamento de vida deixa de pressupor uma meta, e as cerca de 40 leituras de `uses_professions` passam a olhar a expansão.

<a id="f457"></a>
**F457 — Correções da 5.1.0.** O lote de consertos da versão: dois defeitos vistos numa partida com a expansão Governo e os achados do playtest de 23/12/2026.

**Governo e Economia**

1. **Próxima reunião do Copom no passado.** Sintoma: com a Selic nas mãos do governo e presidente do computador, o cartão "Selic no Copom" mostra "Próxima reunião 14 fev · Hoje" em 01/07/2013. Causa: até o primeiro presidente de jogador tomar posse, `selic_by_government()` é falso e nenhuma reunião acontece, então `next_selic_meeting` devolve a primeira do mandato, já passada. Conserto: em `selic-card.tsx`, o indicador "Próxima reunião" aparece só com `by_government`; o texto do cartão já diz que quem decide até lá é o Banco Central.
2. **Parcelas do IPCA que não somam o total.** Sintoma: em "De onde vem o IPCA" as parcelas somam 6,31% e o total mostra 6,19%. Causa, pela leitura do código: `IpcaBreakdown` (`effects-card.tsx`) soma ao IPCA da história os pontos em vigor hoje, e o IPCA da partida é o acumulado de 12 meses, em que cada mês leva só a sua fração dos pontos que havia nele. Decidido em 23/12/2026: separar as duas leituras. As parcelas seguem sendo a pressão de hoje, iguais às da tabela acima; a tela mostra o IPCA atual e, à parte, quanto ele seria com essa pressão valendo o ano inteiro, com título e legenda dizendo isso.
3. **Dois ⓘ no "Placar previsto"** do cartão Medidas a caminho. Causa: o `MetricLabel` já desenha um, e `queue-card.tsx` acrescenta outro ao lado. Fica um só, com os dois textos juntos.
4. **Pontilhado e ⓘ explicando a mesma coisa.** Nas telas Economia, Tesouro e Governo, termos como "juro real" têm o sublinhado pontilhado (com o cartão que traz "Na partida agora", "Como jogar" e "Saiba mais") e, ao lado, um ⓘ com quase o mesmo texto. Regra: o termo que tem `ConceptTerm` perde o ⓘ, e o que só o ⓘ dizia (o exemplo de como ler) passa para o cartão, em `concepts.ts`. O ⓘ continua onde não há conceito. Conferir `economy-chart.tsx`, `risk-thermometer.tsx`, `debt-card.tsx`, `dollar-card.tsx`, `growth-card.tsx`, `unemployment-card.tsx` e `effects-card.tsx`.

**Lobby**

5. **Iniciar travado sem dizer por quê.** Sintoma: em equipes com Aquisição hostil, o botão fica apagado e nada explica. Causa: `canStart` (`lobby-match/index.tsx`) junta sete condições, e três não têm aviso: gestoras preparadas em conflito com a expansão Governo desligada (o `RoomPreparationSummary` só aparece com ela ligada), backtest rodando e formulário inválido. Qual delas travou o caso visto não foi provado. Conserto: uma função devolve a lista de motivos, o botão trava quando a lista tem algo, e os motivos aparecem escritos embaixo dele. Condição nova sem motivo deixa de ser possível. Vale também para "Continuar" uma partida salva. Texto na tela, e não só dica no mouse: botão desligado não recebe foco, e quem está travado precisa ver sem procurar.
6. **"Não há preço real: a partida repete o último valor" com futuro gerado.** Causa: `checkCoverage` (`features/lobby/lib/coverage.ts`) compara só o `real_end` com a data final e ignora o `generated_end`, que já vem no mesmo DTO. Conserto: avisar só quando nem o dado real nem o gerado chegam à data final, e citar a data em que o último deles acaba. A mesma afirmação está em `docs/docs/referencia/regras-da-partida.md` e `docs/docs/como-usar/central-de-dados.md`.
7. **Tipo de jogo das expansões fora do padrão.** Política e Aquisição hostil mostram avisos diferentes no mesmo lugar ("Quem vence já está definido" e "Como se vence"): os dois passam a usar o mesmo aviso, com o mesmo título, "Como se vence", e a cor e o ícone da expansão (`rules-sheet/index.tsx`, `goal-fields.tsx`, `takeover-fields.tsx`). A bolinha marcada é verde só na Aquisição hostil: `RadioGroupItem` ganha a variante `government`, na cor da expansão. A frase "Em equipes o time já está definido…" sai, porque repete o selo "Só em Todos contra todos" do próprio cartão (`game-type-fields.tsx`).
8. **Ordem dos cartões do lobby** (`offline-tools.tsx`), do que mais se usa para começar ao que é manutenção: Simulações salvas, Tutoriais, Testar estratégias, Comparar simulações, Correlação entre ativos, Central de dados.

**Conquistas, boleta e ajuda**

9. **"No lobby" numa conquista de partida** (visto em "Bola de neve"). Causa: a tela lê "sem nome de partida" como "no lobby", mas a conquista antiga cuja partida foi excluída antes da 5.1 também ficou sem nome, porque a migração não tinha de onde tirá-lo. Conserto: o backend diz se a conquista é do desafio da vela. Ela mostra "no desafio da vela", e as outras sem nome, "partida excluída".
10. **Recusas da boleta que começam em minúscula e mostram o nome do campo** ("limit_price é obrigatório para ordem limitada"), em `backend/routes/operation.py`: viram frases com maiúscula e o nome que a tela usa ("Informe o preço limite").
11. **"Saiba mais" de "Onde pôr o dinheiro" dá 404.** O tópico aponta para `intro`, e a introdução da docs mora na raiz. Conserto no `topics.ts`, com um teste que confere cada endereço de docs dos tópicos e dos conceitos contra as páginas que existem, lendo o `slug`.
12. **"Comprar com margem": no primeiro passo o cursor clica no canto da boleta.** Causa: o tutorial procura a chave pelo id (`margin-buy-script.ts`), e o `Switch` do Base UI põe o id num checkbox invisível, fixo no canto (0, 0), e não na chave que se vê. Conserto: em `stage/targets.ts`, a busca por id que cai num campo escondido de chave ou de caixa de seleção devolve o controle visível dele. Conferir pela tela, porque o teste do roteiro só confere que o alvo existe.

**Aceite:** a data da próxima reunião nunca é anterior à data do jogo; todo total apresentado como soma das parcelas é igual à soma delas; não existe estado do lobby com o Iniciar travado e nenhum motivo na tela; com futuro gerado até a data final, o aviso de cobertura não aparece; o teste dos endereços da docs passa.

<a id="f458"></a>
**F458 — Cenas dos Fundamentos mais claras.** Serve N25; condicionado por D17 e D28. Do playtest de 23/12/2026, com os tópicos vistos um a um. O texto dos tópicos está bom; o que falha é a cena.

**Custo:** os itens 1 a 4 são ajuste de cena pronta e vão para o Sonnet. O item 5 muda a cena inteira, e o 6 muda metade dela: também começam no Sonnet, com o roteiro abaixo, e sobem para o Opus só se a primeira versão não ensinar.

1. **Risco e retorno** (`topics/risk-return.tsx`): em "Quanto cada um rendeu no ano", as barras do A aparecem sem número e as do B depois, e parecem um gráfico só. A e B passam a crescer juntos, ano a ano, lado a lado, cada um com a sua cor da primeira cena e o rendimento escrito em cima da barra.
2. **Previsão da meta** (`topics/goal-forecast.tsx`): os 12 aportes de R$ 10.000 são blocos soltos na diagonal e parecem um quadriculado. Viram colunas que crescem do chão, cada mês com o que já havia embaixo e o aporte novo em cima. A explicação não muda.
3. **Link entre tópicos.** "O tópico Correlação mostra quais andam juntas" cita um tópico do próprio Como jogar sem levar até ele. O texto de passo e o do "Bom e ruim" (`step-list.tsx`, `topic-verdict.tsx`) aceitam a marca de um tópico pelo id, desenhada com o sublinhado pontilhado que a tela já usa em conceito, e o clique abre o tópico. O id é tipado, então link quebrado não compila.
4. **Inflação, rótulos:** "Seu saldo" vira "Investido a 5% ao ano", e sai "eixo a partir de R$ 9.800".
5. **Inflação e poder de compra** (novo nome de "Inflação e retorno real", `topics/real-return.tsx`). A cena fica mais longa e responde o que acontece com R$ 10.000 em três lugares: parado, a 5% e a 8% ao ano, com inflação de 6%. O prazo passa de 1 para 10 anos: em um ano a diferença é de poucos quadradinhos (94, 99 e 102 de 100) e quase não se vê; em dez, a mesma compra de 100 vira 56 com o dinheiro parado, 91 a 5% e 121 a 8%. Conclusão: parado perde muito, abaixo da inflação perde devagar, e só acima dela se compra mais. "Retorno real" continua no texto, como o nome dessa conta.
6. **Liquidez e prazo** (`topics/liquidity.tsx`). O 4º passo, do cheque especial, não se entende. Novo roteiro:
   - os dois CDBs andam lado a lado, e o de 2 anos rende mais, com a diferença em reais;
   - o caixa aparece desde o começo, em R$ 0, com a frase "Todo o dinheiro está aplicado";
   - chega a conta de R$ 3.000. Primeiro só o de liquidez diária: ele resgata e paga;
   - depois só o de 2 anos: o resgate está trancado, o caixa vai a −R$ 3.000 e entra o cheque especial;
   - resultado: o juro da dívida ao lado do que o prazo rendeu a mais, e a dívida come o ganho.
   
   O empréstimo entra como uma barra no resultado, e não como uma segunda história: contar as duas dobraria a cena para chegar à mesma lição. Os números saem de `concept-examples.ts`, com as taxas do jogo, e o texto diz por quanto tempo a dívida dura.

   **Decidido em 24/12/2026:** o empréstimo curto custa menos que o ganho do prazo (R$ 124 em 6 meses, contra R$ 351 de ganho e R$ 487 de cheque especial em 2 meses). Por isso ele aparece como terceira barra, e a conclusão muda: "O cheque especial come todo o ganho do prazo. Se a conta apertar, um empréstimo curto sai mais barato".

**Aceite:** cada número da cena e do texto vem de `concept-examples.ts` e está coberto pelo teste; nenhum passo depende de um valor que a cena não mostra.

<a id="f459"></a>
**F459 — Tutoriais de ordens num grupo só, com stop, alvo e proteção.** Serve N25 e N43; condicionado por D17, D27 e D28. Do playtest de 23/12/2026.

**O grupo.** "Comprar e vender" e "Sair da operação" viram um grupo só, **Operações**, porque mercado, limitada, stop e alvo são a mesma família. Ordem de leitura:
1. Ordem a mercado e limitada (a diferença)
2. Comprar a mercado (novo nome de "Comprar uma ação", que já mostra a ordem a mercado)
3. Comprar com ordem limitada
4. Preço médio
5. IR na venda
6. Stop loss (hoje "Ordem com gatilho")
7. Stop a mercado ou limitada (novo)
8. Alvo e proteção

Preço médio e IR vêm antes do stop porque o alvo e a proteção em % são contados sobre o preço médio, e o ganho do alvo paga IR. "Operar alavancado" segue como o grupo seguinte.

**1. "Ordem a mercado e limitada" refeita** (`topics/order-types.tsx`). A cena de hoje não mostra por que a compra levou 200 ações da oferta seguinte, e os cartões de baixo passam batidos: o foco apaga o resto e segura o olho nas barras. Tudo passa a acontecer em cima do livro, com as falas curtas que surgem na cena (o `Figure.Reveal enter="pop"` do "Risco e retorno"), sem cartões embaixo. Roteiro:
- **A mercado:** pedido de 400. "200 a R$ 12,35: acabou esta oferta." "Faltam 200: vem da próxima, a R$ 12,37." O preço médio, R$ 12,36, se forma na frente do jogador.
- **Limitada a R$ 12,30:** entra na fila das compras. Quem oferece mais que R$ 12,30 é atendido antes; no mesmo preço, quem chegou antes.
- **Pode nunca executar:** os pregões passam, os preços mudam, entram compras melhores na frente e a ordem continua esperando.
- **Quando executa:** as compras da frente são atendidas, a do jogador vira a melhor, chega uma venda que aceita R$ 12,30 e a ordem executa a R$ 12,30.
- **Conclusão, com as duas lado a lado:** a mercado executa na hora, mas pode pagar mais; a limitada garante o preço, mas pode nunca executar.

**2. "De onde vêm as ofertas" deixa de ser um tópico** (decidido em 24/12/2026, com a cena montada das duas formas). A abertura coube num passo só: o livro, a diferença de R$ 0,02 entre a melhor venda e a melhor compra, e o custo de comprar e vender na hora. Ela abre "Ordem a mercado e limitada", e os dois ⓘ do livro de ofertas (`order-book-card.tsx`, `order-book-spread.tsx`) passam a abrir esse tópico.

**3. "Stop loss"** (`topics/stop-order.tsx`). A cena está boa; falta responder "por que não uma venda limitada a R$ 18,00?". Passo novo, com a ação a R$ 20,00: a **limitada** a R$ 18,00 quer dizer "R$ 18,00 ou mais", encontra comprador a R$ 20,00 e **vende na hora**; o **stop** a R$ 18,00 fica guardado e só vende se o preço cair até lá. O texto dá os nomes: stop loss é a saída que limita a perda; stop gain é a saída que realiza o ganho, e no jogo ela se chama **alvo**.

**4. "Stop a mercado ou limitada"** (tópico novo). O gatilho é o mesmo; muda a ordem que nasce dele. Cena com a ação abrindo em queda, já abaixo do gatilho: a stop a mercado vende na hora, por menos que o gatilho; a stop limitada só aceita o preço escolhido e pode ficar sem vender enquanto a ação cai. Conclusão: uma garante a saída, a outra garante o preço.

**5. "Alvo e proteção"** (`topics/target-and-stop.tsx`). A cena mostra como o par funciona, mas não o que se ganha e o que se perde com ele, e em nenhum lugar diz que é a **OCO** ("uma cancela a outra"), o nome que aparece em Suas ordens. O começo continua: os dois preços sobre o preço médio e o par armado, agora com o resultado combinado antes de executar, **+R$ 200 no alvo ou perto de −R$ 100 na proteção**. Depois vem "E se?", quatro finais num quadro de dois por dois, um de cada vez, cada um com o preço que continua andando depois da venda e a comparação com quem não tinha a ordem:

| | Ajudou | Atrapalhou |
| --- | --- | --- |
| **Proteção a R$ 19,00** | A ação segue até R$ 17,00: perdeu R$ 100 em vez de R$ 300 | A ação toca R$ 19,00 e volta a R$ 21,00: vendeu à toa, com a proteção perto demais |
| **Alvo a R$ 22,00** | A ação bate R$ 22,00 e volta a R$ 20,50: guardou R$ 200 em vez de R$ 50 | A ação segue até R$ 25,00: ganhou R$ 200 e deixou R$ 300 na mesa |

O "Bom e ruim" passa a falar dos dois lados: hoje o ruim só cita a proteção perto demais, e o alvo perto demais também custa. No fim, os quatro finais ficam juntos na tela, porque a comparação é a lição. O tópico passa a durar cerca do dobro de hoje (22 s).

**Decidido em 24/12/2026, a partir dos desenhos:**
- **Ordem a mercado e limitada:** o livro em linhas, como o da tela do ativo, com um quadradinho para cada 100 ações e o bilhete da ordem ao lado, com quatro lugares para encher. O fecho compara as duas ordens com o preço subindo e com o preço caindo.
- **Stop a mercado ou limitada:** um gráfico só e dois bilhetes, com o ponto da venda ligado ao bilhete que vendeu. Três dias: calmo (as duas vendem perto do gatilho), abre em queda e segue caindo, abre em queda e volta. A tabela no fim junta as perdas.
- **Alvo e proteção:** um gráfico só com os quatro caminhos e um placar embaixo, no lugar dos quatro quadros. O placar diz em palavras o que a ação fez, o que você ganhou ou perdeu com o par, e o que aconteceu por causa dele: "evitou perder mais R$ 200", "deixou de ganhar R$ 100", "garantiu R$ 150 a mais", "deixou de ganhar mais R$ 300".
- **Preço da venda do stop:** a stop a mercado vende na melhor compra do pregão, perto do preço típico, e não no gatilho. A vela do disparo em "Stop loss" muda para que a venda perto de R$ 18,00 seja a que o motor faria.

**Custo:** o desenho da cena 1, o do tópico novo e o dos quatro finais pela impeccable, com duas variantes; a implementação, a lista, os textos e os passos novos vão para o Sonnet.

**Aceite:** o grupo Operações aparece na ordem acima; a fila, a prioridade e o preço de execução de cada cena batem com `order_book.py` e `matching_engine.py`; nenhum ⓘ abre um tópico que não existe.

<a id="f460"></a>
**F460 — Partida guiada que aponta sempre o próximo passo.** Serve N25; condicionado por D28. Do playtest de 23/12/2026, na partida guiada "Primeira partida".

**Decidido em 23/12/2026:** a partida guiada continua gravada. Ela toca os quadros de uma partida real no navegador de cada um, então qualquer jogador da sala abre a sua sem ser host, e o servidor não participa. O motor de verdade comporta uma partida por servidor, e o custo de mudar isso não se paga num tutorial de roteiro fixo.

1. **O destaque nunca some no meio do caminho.** Hoje o cartão verde de objetivo cumprido apaga o destaque, e o painel continua dizendo "Ocultar o destaque" (`guided-highlight-layer.tsx`). Enquanto o cartão verde está aberto, o destaque aponta para o play, com "Aperte o play para seguir".
2. **O destaque fica ligado até o jogador desligar.** Hoje ele é guardado por objetivo (`guided-highlight.ts`) e desliga a cada etapa. Vira uma escolha só, ligada desde o começo.
3. **Um alvo por ação.** Com a quantidade vazia, o destaque pede "Confirme a compra" num botão desligado. O campo Quantidade (`order-ticket-fields.tsx`) ganha um alvo: primeiro "Digite 10 na quantidade" e, com o 10 lá, "Confirme a compra". O mesmo vale para o valor do CDB.
4. **Contraste.** O balão é escuro em cima da barra lateral escura, e o contorno tem quase a cor dela. O `Highlight` do design system ganha a variante para fundo escuro (balão claro, contorno claro), e a dica "Fora deste tutorial" usa o mesmo balão. Conferir nos dois temas.
5. **Sugerir a velocidade.** No objetivo de virar o mês, depois do primeiro play, o destaque aponta para a velocidade (`speed-pips.tsx`): "Quer ir mais rápido? Aumente aqui". É sugestão: o objetivo se cumpre sem isso.
6. **Recusas com maiúscula.** "este tutorial pede 10 PETR4" e as irmãs em `first-match.ts` viram frases completas.
7. **Barra de rolagem no meio da tela.** É a do conteúdo, que termina onde começa o painel dos objetivos (`main-layout.tsx`). Ela fica fina e encostada numa borda do painel, para se ler como o fim do conteúdo.

**Aceite:** do início ao fim da partida guiada, com o destaque ligado, há sempre um alvo aceso, e ele é um controle que o jogador pode usar naquele momento.

<a id="f461"></a>
**F461 — Gravador da partida guiada para qualquer roteiro.** Serve N25; condicionado por D28. O roteiro já mora em dados, mas criar outro exige mexer em código: o gravador (`scripts/guided/__main__.py`) tem as ações, as regras da partida e as rotas da "Primeira partida" escritas dentro dele, e os tipos de tela e de gesto (`script-types.ts`, `guided-engine.ts`) só conhecem ordem, CDB, virar o mês e abrir uma tela.

**O que muda.**
- Cada roteiro ganha a sua receita de gravação: a partida de onde partir, as ações por pregão e as rotas que as telas leem. O gravador recebe o nome do roteiro.
- O gesto do objetivo vira dado: a rota chamada, o corpo esperado e a recusa. Gesto novo não pede caso novo no motor.
- **Passagem rápida do tempo:** o trecho longo da gravação guarda quadros leves (a data, a carteira e o que a receita apontar), com as telas inteiras de tempos em tempos e no fim. O jogador aperta o play e vê os meses correrem. A primeira partida ocupa 1,4 MB para um mês porque cada pregão guarda todas as telas, uns 50 KB; o quadro leve fica em uns 3 KB.
- Os quadros carregam sob demanda, um arquivo por roteiro.

**Decidido em 24/12/2026:**
- **O tempo sempre passa à vista.** A data corre na tela depois do play, sem pular de uma vez e sem tela de passagem. Um trecho de até seis meses mostra um quadro por pregão, em uns 15 segundos; um mandato inteiro, um quadro por semana, em uns 25.
- **O nome que o jogador digita** (partido, gestora) é o que o tutorial pede; outro nome recebe a recusa com a explicação.
- **O motivo da pausa vem da gravação,** e o tempo para nele: é ele que abre o resultado da eleição.

**Aceite:** a "Primeira partida" regravada pelo gravador novo joga igual à de hoje; um roteiro de teste com outra rota e outro gesto grava e joga sem mudança no motor.

<a id="f462"></a>
**F462 — Conquistas: topo da tela, termos explicados e comando de teste.** Serve N15 e N25. Do playtest de 23/12/2026.

1. **Topo da tela** (`achievements-list.tsx`). A busca é transparente, e ela, "Esconder desbloqueadas" e "84 de 84" parecem soltos.
   - O fundo se resolve no design system: o `InputGroup` (`ui/input-group.tsx`) passa a ter o fundo do `Input`. Isso acerta junto as buscas do jornal, da Central de dados e da lista de ações.
   - Os três itens viram uma barra só, alinhada à largura das seções: a busca à esquerda, a chave e a contagem à direita. Se ainda parecer solto na tela, vai para a impeccable.
2. **Termo do jogo explicado na descrição.** "Vença uma partida jogando de Auxílio do começo ao fim" não diz o que é Auxílio. O termo ganha o sublinhado pontilhado e, ao passar o mouse, um cartão curto com o que é e "Como jogar". Só entram os termos que o jogo inventou ou usa de um jeito próprio: as profissões (Auxílio, CLT, Aposentado, Locador, Empreendedor, Exportador, Bancário), a aquisição hostil, a taxa de performance, a isenção de IR e a operação com margem. Pontilhado em toda palavra vira ruído. O catálogo marca o termo na descrição, e o cartão reaproveita o `hover-card.tsx`. O `ConceptTerm` de hoje exige os números da partida, que o lobby não tem, então "Na partida agora" passa a ser opcional.
3. **Comando `reset_achievements`** no console do modo debug (`debug_console/commands.py`): apaga as conquistas e o progresso do próprio jogador, com confirmação, e limpa o que o avaliador guarda em memória. Aceita o código de uma conquista só, para testar o aviso dela de novo.

**Aceite:** depois do comando, a mesma conquista sai de novo na mesma partida; as buscas têm o mesmo fundo nos dois temas.

<a id="f463"></a>
**F463 — Busca da docs numa janela centralizada.** Serve N25; condicionado por D21. Do playtest de 23/12/2026: a busca abre uma lista pequena presa no canto direito. O desenho aprovado do visual novo da docs já tinha a janela no centro, e ela não chegou à implementação.

**O que muda.** O campo da barra de cima e o Ctrl+K abrem uma janela no centro, como a paleta de comandos do VS Code: véu atrás, campo no alto, resultados agrupados por página com o trecho encontrado, setas e Enter para navegar, Esc para fechar, e "Ver todos os resultados" no fim.

**Mecanismo.** O índice continua o do `@easyops-cn/docusaurus-search-local`, por versão da docs. Troca-se só a apresentação: um componente do tema (`swizzle` da `SearchBar`) consulta o mesmo índice e desenha a janela. Primeiro passo: confirmar que o plugin deixa consultar o índice de fora do componente dele. Se não deixar, a saída é centralizar a lista por CSS, com o véu.

**Aceite:** a janela abre no centro em 1920 e em 1366, funciona só pelo teclado, nos dois temas, e busca na versão da docs que está aberta.

<a id="f464"></a>
**F464 — Contribuição começa por Issue ou Discussion.** Do playtest de 23/12/2026: quem é de fora encontra dois caminhos simples, a Issue para reportar um bug e a Discussion para ideias, sugestões e dúvidas.

**O que muda.**
- `docs/docs/desenvolvimento/contribuindo.md` abre com os dois links, diz o que ajuda num reporte de bug e guarda as convenções do código (checagem e commits).
- `README.md` e a página de introdução ao desenvolvimento apontam para os mesmos dois lugares.
- `.github/`: modelo de Issue de bug (versão, o que fez, o que viu, o log) e a tela de escolha apontando ideias para as Discussions.

O tom é leve: reporte de bug e sugestão são sempre bem-vindos.

**Aceite:** quem lê o README ou a página de contribuição, ou abre uma Issue nova, encontra os mesmos dois caminhos.

<a id="f465"></a>
**F465 — Catálogo de padrões de vela maior e à mão.** Serve N25 e N43. Do playtest de 23/12/2026.

**Acesso.** O catálogo está a dois cliques, dentro da lista de padrões. Ele ganha um botão próprio no painel da camada Padrões de vela, na tela da ação, e um item fixo no grupo "Padrões de vela" do Como jogar.

**Mais padrões: de 11 para cerca de 32.**
- *Uma vela:* doji libélula, doji lápide, marubozu de alta e de baixa, pião.
- *Duas velas:* harami de alta e de baixa, linha de perfuração, nuvem negra, pinça de fundo e de topo, chute de alta e de baixa.
- *Três velas:* três por dentro de alta e de baixa, três por fora de alta e de baixa, bebê abandonado de alta e de baixa.
- *Cinco velas:* três métodos de alta e de baixa.

Antes de escrever os textos, a detecção roda na base inteira de ações: o padrão que quase não aparece sai da lista, e o que aparece o tempo todo (pião e marubozu são os candidatos) fica no catálogo, mas fora da camada do gráfico por padrão, para não cobrir as velas. Cada pregão continua com um padrão só, e o mais específico ganha: cinco velas, depois três, duas e uma.

**Um lugar por informação.** Um padrão novo passa a pedir só o código em `candle_patterns.py`, a regra em `patterns.py` e a ficha (nome, texto e desenho) em `PATTERN_INFO`. A ordem do catálogo, hoje uma lista à mão, sai da ficha. O `tsc` acusa a ficha que faltar, um teste acusa o código sem regra, e a lista da docs é conferida por teste. Desafio da vela, catálogo e gráfico já leem dessas fontes.

**Desempenho.** A detecção é vetorizada e, durante a partida, só relê os últimos pregões de quem está com a camada aberta. O alcance da releitura cresce com os padrões de cinco velas. Medir antes e depois: a carga do histórico inteiro de uma ação e a atualização por pregão.

**Aceite:** a atualização por pregão com os padrões novos fica no mesmo patamar de hoje, medida; o teste confere que a atualização incremental dá o mesmo resultado da leitura inteira; nenhum padrão existe em um lugar e falta em outro.

<a id="f466"></a>
**F466 — Medidas a caminho redesenhado, com voto mais curto.** Serve N34 e N15; condicionado por D29. Do playtest de 23/12/2026: o cartão (`queue-card.tsx`) incomoda sem que dê para apontar um motivo único, e votar exige abrir "Ver a votação" e decidir lá dentro.

**Hoje.** Votar custa três cliques por medida, e a linha não diz como o partido vai votar. A janela mostra o voto automático como se já fosse escolha, e quem concorda com ele não tem como confirmar: a pendência fica. São sete colunas, com a mesma data repetida em cada linha, e "Placar previsto" mostra três coisas diferentes. O cartão fica abaixo do Congresso, a mais de 600 px do topo.

**Decidido em 24/12/2026: a pauta.** Escolhida entre duas variantes desenhadas com a impeccable (a outra punha cada medida num cartão, com a chance dentro do botão).

- **Lugar e cabeçalho:** o cartão sobe para cima do Congresso. "A casa vota em 31 mar, daqui a 19 dias", com a regra da casa na dica ⓘ, e o selo "Falta orientar 2 de 3" ou "Tudo orientado", só para quem orienta.
- **Uma linha por medida:** o título, o selo "cumpre a promessa" e o efeito em reais por ano, com o % do PIB ao lado, e em pontos de inflação; a chance de passar em duas barras, "com Sim 88 em 100" e "com Não 34 em 100", com a do voto atual em destaque; e os botões Sim e Não.
- **A linha inteira abre a votação completa,** com uma seta ao lado do título e o fundo que muda ao passar o mouse; pelo teclado, o foco vai no título. Sim, Não, "Retirar" e "Propor de novo" fazem só a ação deles. Não há botão "Detalhes".
- **Nada vem marcado para o líder.** Embaixo dos botões, "Sem você, o PRL vota Não". Clicar em qualquer opção, mesmo igual à automática, conta como orientação e tira a pendência; dá para trocar até o dia da votação. A janela da votação segue a mesma regra.
- **Propor já vale como Sim:** a medida do presidente nasce com o Sim do partido dele marcado, sem pendência, e ele pode trocar até o dia.
- **Com acordo em vigor,** o Não abre a confirmação numa faixa sob a linha, com o que se perde, e as ações "Voltar para Sim" e "Orientar Não e romper". O voto só muda depois da confirmação.
- **Quem não orienta** vê o voto do próprio partido, só leitura, e quem decidiu ("O PRL vota Sim, orientado por Bia"; na federação, o partido que decide por ela), com uma barra só. Sem partido, só a chance de passar.
- **Embaixo:** "Se tudo passar, somado ao que já foi aprovado…" numa frase, e "Já votadas" em separado, com a espera das aprovadas e o placar das rejeitadas.

**No servidor,** o painel do governo passa a trazer o valor em reais por ano de cada medida e o nome de quem orientou.

<a id="f467"></a>
**F467 — Tela da estatal revista, com o resultado por ano.** Serve N34 e N15. Do playtest de 23/12/2026.

**Hoje.** O gráfico de barras e a rota trazem todos os meses desde a fundação: em 26 anos são 312, ilegíveis e cada vez mais pesados. O preço aparece em quatro lugares, e a política em três. Os dividendos somam desde a fundação, um número que só cresce e não se compara com um juro anual. "Política de dividendos" parece um conjunto de botões e é só leitura. "Por quê" repete a mesma frase em cada linha e erra quando o governo segura o preço: com 20% segurados, a política Normal paga 35% do lucro, e a tela diz 50%. A estatal vendida ainda mostra uma política "agora".

**Decidido em 24/12/2026: a página única.** Escolhida entre duas variantes desenhadas com a impeccable (a outra separava "Preço e ordens" e "A empresa" em abas).

- **Três indicadores no topo:** valor justo, com a distância do preço ("a ação está 4,3% abaixo dele"); dividendos em 12 meses, com o % do preço; e β. Saem o preço, que está no cabeçalho, e a política, que tem bloco próprio.
- **"Lucro e dividendo por mês", um ano por vez.** O seletor abre no ano do último mês fechado; com cinco anos ou mais, os antigos vão para "Anteriores". Em cima, os totais de lucro e de dividendo por ação no ano e os do ano anterior ao lado; no primeiro ano, no ano em andamento e no da venda, uma frase diz isso no lugar da comparação.
- **Uma barra por mês:** a altura é o lucro, a parte de baixo é o dividendo e a de cima, o resto do lucro; o prejuízo desce do zero em vermelho. Embaixo de cada barra, o lucro e o dividendo do mês em números, e uma faixa com a política de cada trecho do ano e a fração do lucro paga de fato ("Normal · 35%, preço segurado"). A tabela "Mês a mês" sai. O gráfico de barras nasce como componente comum, para a gestora usar igual.
- **"Preço e valor justo, desde a fundação"** fica num cartão só dele, em linha.
- **Política de dividendos em três linhas,** cada uma com a barrinha do quanto paga do lucro, a que está em vigor em destaque e o efeito na empresa. O presidente vê "Mudar", que abre o diálogo Comandar por cima da página; dada a ordem, um aviso diz o que muda e quando ("A partir de 01 out: Reinvestir. Setembro ainda paga 50% do lucro."). Os outros leem "Quem escolhe é o presidente."
- **Vendida:** sem valor justo, e o bloco da política diz que o governo não decide mais o dividendo dela.
- **A que já existia na bolsa:** dividendos em 12 meses e o bloco da política, com quanto cada uma paga dos dividendos da história (0,5×, 1× e 1,6×) e "Mudar" para o presidente, sem barras.
- **Sem mês fechado:** a tela diz quando sai o primeiro lucro. Trocar de ano mostra o esqueleto só no cartão, e o erro de um ano tem "Tentar de novo" sem derrubar o resto.

**No servidor,** a rota dos meses recebe o ano e devolve só ele, com os totais do ano anterior e os anos que existem; cada ano visto fica no cache. A história de preço e valor justo tem busca própria. O aviso de cada pregão leva o que muda no dia, sem os meses, e o fechamento do mês pede a releitura. O detalhe passa a dizer se quem olha pode mandar na estatal e qual ordem vale no mês seguinte, e cada mês leva o controle de preço e a fração paga.

<a id="f468"></a>
**F468 — Telas da gestora pelo caminho de quem compra e de quem administra.** Serve N23 e N15. Do playtest de 23/12/2026: para saber se uma gestora dá lucro é preciso cruzar várias telas, e quem está na tela de compra não vê o que decide a compra.

**O que está ruim.**
- O gráfico em destaque é o da cota e do patrimônio, e patrimônio cresce também quando entra dinheiro novo: não responde se ela lucra. O lucro mensal só aparece em tabela.
- O retorno contra o CDI é um número sem história, no Relatório, longe de onde se compra a cota.
- Visão geral, Relatório e Rendimentos repetem composição e rendimentos, e o Relatório é uma foto de um mês.

**Decidido em 24/12/2026,** entre duas variantes iteradas com a impeccable: cada bloco responde a uma pergunta, com a resposta curta na compra e o detalhe na gestora.

**Na compra da cota,** um quadro antes do gráfico, com quatro perguntas:
- **Dá lucro?** Em quantos dos 12 últimos meses houve lucro, quanto foi pago por cota e as barras do lucro por cota.
- **Ganha do CDI?** Quanto rendeu em 12 meses, a diferença em pontos e a linha de R$ 100 na gestora contra R$ 100 no CDI.
- **Onde o dinheiro está?** A rosca das classes, com o patrimônio e a data dele.
- **Quanto custa?** As duas taxas, o que elas levaram por cota em 12 meses e o preço contra o patrimônio.
- O link "Mês a mês na gestora" leva ao detalhe.

**Na página da gestora,** o gestor passa de 8 abas para 6 e o cotista de 6 para 5:
- **Resultado** junta Visão geral, Rendimentos e o desempenho do Relatório: lucro por cota mês a mês com troca de ano, retorno contra o CDI em 12 meses e desde a abertura, preço contra o patrimônio, próximo rendimento, taxas e públicos.
- **Carteira** vale para todos, com a composição de cada mês fechado; quem administra ganha o "Hoje", com a operação.
- Suas ações, Cotas, Assembleia e Configurações continuam, cada uma com o público que já tem.

**Regras.**
- O lucro aparece por cota, para a barra crescer quando a gestora ganha mais e não quando entra cotista; o total em reais fica na dica.
- O retorno conta o patrimônio por cota mais os rendimentos pagos, partindo de R$ 100.
- As barras são o componente da estatal, e a rosca é uma só, a mesma da carteira do jogador, inclusive com uma classe só (volta inteira).
- O patrimônio total sai do topo e fica junto da rosca.

**O servidor entrega de novo:** a série mensal do retorno e do CDI; os meses de um ano com lucro, pago e parte por cota, o total do ano anterior e a lista de anos; as taxas cobradas em 12 meses por cota.

**Aceito:** na compra não se troca de ano, e o quadro não existe na tela da estatal.

<a id="f469"></a>
**F469 — Partida guiada "Ganhe a eleição".** Serve N25 e N34; condicionado por D28. O presidente é o fluxo que mais pede partida guiada: passa por várias telas, leva meses de jogo e só existe para quem vence a eleição. Ele vira duas partidas, com o formato e a tela da "Primeira partida": esta termina na posse, e "Governe o país" já começa presidente. Cada uma cabe em 5 a 8 minutos, e quem já sabe se eleger pula para a segunda.

**De onde parte:** poucos meses antes da eleição, com caixa para a campanha.

**O roteiro:**
1. **Entrar na disputa:** fundar o partido e escolher a promessa de **aumentar o auxílio**. A dica diz quem ela agrada e que ela será cobrada.
2. **Fazer campanha:** um evento no grupo que mais ganha com o auxílio, e ler na pesquisa o que mudou nele.
3. **1º turno:** o jogador aperta o play e as semanas correm até a votação; ler no resultado quem passou e o que falta para a maioria.
4. **2º turno:** ler na pesquisa em que grupos há mais indecisos, contribuir com o que resta e vencer. A contribuição é uma só, vale para todos os grupos e ganha primeiro os indecisos.
5. **O fecho, na posse:** quanto a campanha custou, com quantos votos venceu e a promessa que agora é cobrada, com o convite para "Governe o país".

**A vitória é garantida pela gravação.** O resultado fica guardado com as respostas, então quem joga sempre vence. A receita confere que houve 2º turno e vitória, e recusa gravar a partida em que isso não aconteceu.

**Vem depois** do gravador para qualquer roteiro e do novo resultado da eleição: a gravação guarda o que as telas leem, e mudar a tela depois obriga a regravar.

**Aceite:** quem nunca abriu a tela de eleição termina seguindo só o destaque, em até 8 minutos.

<a id="f471"></a>
**F471 — Tutoriais de operar alavancado refeitos.** Serve N25 e N43; condicionado por D17, D27 e D28. Do playtest de 23/12/2026: quem assiste ao grupo inteiro sai sem saber quanto perde quando o preço anda, nem por que a margem e a venda a descoberto são mais perigosas que um empréstimo.

**A lição que liga o grupo:** alavancar multiplica o ganho e a perda pelo mesmo número. Todos os tópicos usam a mesma conta e as mesmas cores (o seu dinheiro, o emprestado, a perda). Ordem: Alavancagem → Comprar com margem → Vender a descoberto → Corte de perdas forçado → Empréstimo, margem ou descoberto (novo).

**1. "Alavancagem"** (`topics/leverage.tsx`). Hoje a cena começa em 100% sem mostrar a conta, a queda de 10% aparece sem a ação, e o ganho não aparece. Roteiro:
- **A conta primeiro:** o seu dinheiro é R$ 10.000. Pega R$ 5.000: 5 ÷ 10 = **50%**. Pega R$ 10.000: 10 ÷ 10 = **100%**.
- **Compra a ação** com os R$ 20.000 e aparece o gráfico dela. Ela sobe 10%: +R$ 2.000, ou **+20%** do seu dinheiro.
- **Volta e cai 10%:** os R$ 20.000 viram R$ 18.000. A dívida continua em R$ 10.000, então o seu dinheiro cai a **R$ 8.000 (−20%)**, e a mesma conta agora dá 10 ÷ 8 = **125%**, sem ter pegado nada a mais.
- **O perigo:** com 50% de alavancagem, a ação precisa cair 67% para zerar o seu dinheiro; com 100%, 50%; com 200%, 33%. Quanto mais alavancado, menor a queda que leva tudo, e depois dela vender não paga a dívida.

O "ruim" de hoje, "passar de 100%: você passa a dever mais do que tem", confunde: com R$ 18.000 em ações e R$ 10.000 de dívida, vender ainda paga tudo. O texto novo compara a dívida com **o seu dinheiro**, e não com tudo o que você tem, e diz a queda que zera.

**2. "Comprar com margem" e "Vender a descoberto".** Continuam passo a passo na boleta. O último passo, o do gráfico, passa a mostrar o preço andando e a perda ou o ganho em reais e em % da sua parte:

| O preço anda contra você | Comprado com margem (cai) | Vendido a descoberto (sobe) |
| --- | --- | --- |
| 10% | −20% da sua parte | −20% |
| Chamada de margem | na queda de 28,6%: −57% | na alta de 15,4%: −31% |
| 50% | −100% | −100% |
| 100% | −200%, e o preço não cai mais que isso | −200%, e pode continuar subindo |

As contas partem de metade própria e metade emprestada na margem, e da garantia de 50% na venda a descoberto, sem juros nem aluguel.

**3. Proventos na venda a descoberto,** no diálogo de confirmação e no tutorial. A regra do motor (`SHORT_DIVIDEND_PAID`): quem está vendido **paga** o provento do próprio caixa. Por isso "você não receberá os proventos" não serve, porque esconde um custo. O texto fica direto: "**Você paga os proventos**: as ações são de outra pessoa, e o que a empresa pagar enquanto a venda estiver aberta sai do seu caixa". Sai "esse valor vai para o dono das ações", que contradiz a docs (quem emprestou já recebe o provento dele normalmente).
- O diálogo fica mais curto (`leverage-confirm-dialog.tsx`, `leverage-text.ts`): as duas linhas de garantia viram uma, com a divisão embaixo, e a linha dos proventos some quando o ativo não pagou nada em 12 meses. O risco e a chamada de margem continuam em destaque.
- O tutorial usa o mesmo diálogo, então muda junto.

**4. "Corte de perdas forçado" refeito do zero** (`topics/forced-loss-cut.tsx`). A cena de hoje empilha gráfico, barra da operação, seis etiquetas e os números de baixo, e no quarto passo tudo aparece junto. Roteiro, uma ideia por passo e uma fala de cada vez na cena, sem cartões embaixo:
- a operação é um bloco só: a sua parte em cima da dívida;
- o preço cai, a dívida não muda e só a sua parte encolhe;
- a sua parte chega a 30%: chamada de margem, com o prazo "até a abertura do próximo pregão" e as duas saídas, reduzir a operação ou fechá-la;
- ninguém agiu: a venda acontece na abertura, a dívida é paga primeiro, e o que resta é seu: **R$ 700 dos R$ 2.000**;
- na venda a descoberto é o espelho: o corte vem com a alta, e a recompra é que acontece à força.

**5. "Empréstimo, margem ou descoberto"** (tópico novo, curto). Os três lado a lado, com a mesma ação andando contra o jogador:
- **Empréstimo:** tem parcela todo mês e juro, mas o preço da ação não obriga a vender. Dá para esperar a volta, enquanto houver caixa para a parcela.
- **Margem:** juro a cada pregão e venda forçada na chamada.
- **Descoberto:** aluguel e proventos a pagar, recompra forçada na chamada, que chega com uma alta menor, e perda sem teto.

Conclusão: a multiplicação é a mesma nos três; o que muda é quem decide a hora de sair.

**Decidido em 24/12/2026, a partir dos desenhos:**
- **Alavancagem:** o bloco e o gráfico. Um bloco com o seu dinheiro em cima do emprestado, ao lado do gráfico da ação; a conta da alavancagem se forma junto dele, e o fecho mostra a queda que zera em cada tamanho de dívida.
- **Corte de perdas forçado:** o espaço que encolhe. A distância entre o preço e a dívida é a sua parte, e ela diminui até a venda forçada; a venda a descoberto é a mesma figura de cabeça para baixo, com a recompra na alta.
- **Empréstimo, margem ou descoberto:** três pistas, uma para cada forma, com o mesmo preço andando contra você e o que sobra do seu dinheiro em cada uma. Juro, aluguel e parcela ficam fora do que sobra, e a cena diz isso.

**Custo:** as cenas 1, 4 e 5 são desenhadas pela impeccable, com duas variantes. Os passos e textos de 2 e 3 vão para o Sonnet.

**Aceite:** todo número das cenas sai de `concept-examples.ts`, coberto por teste, e a chamada de margem bate com `leverage.py`; nenhum passo mostra mais de uma fala nova por vez; nenhum texto diz que o provento vai para quem emprestou as ações.

<a id="f472"></a>
**F472 — Tutoriais de indicadores e padrão de vela com compra, venda e o erro na cena.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 23/12/2026, com o grupo inteiro visto um a um. A queixa é a mesma em todos: o texto ao lado ensina mais do que a cena, e quem só assiste não vê quando comprar, quando vender nem quando o indicador engana.

**O molde.** Todas as cenas seguem o roteiro e as regras aprovados na cena piloto, "Médias móveis" (F473): a conta, quando compra e quando vende, o caso que dá certo, o que dá errado e o fecho com os dois resultados. O gráfico do preço é de velas quando a conta usa abertura, máxima ou mínima.

**O que os exemplos de hoje dão a quem segue a regra** (`indicator-examples.ts`, `concept-examples.ts`), no fechamento do dia do sinal:

| Indicador | Compra → venda | Resultado | O que isso diz da cena |
| --- | --- | --- | --- |
| Bollinger | R$ 29,40 (dia 21) → R$ 30,10 (dia 42) | +2,4% | a cena mostra a compra do dia 29, o nono dia seguido de sinal |
| IFR | R$ 25,50 (dia 27) → R$ 30,90 (dia 43) | +21% | ganhou, e deixou os 24,6% seguintes na mesa |
| Estocástico | R$ 29,40 (dia 21) → R$ 28,10 (dia 38) | −4,4% | a cena mostra como acerto a compra do dia 30 |
| MACD | R$ 26,20 (dia 34) → R$ 38,10 (dia 61) | +45% | falta o caso ruim, de lado |
| OBV | R$ 26,20 (dia 34) → R$ 37,30 (dia 60) | +42% | serve de caso bom |
| OBV, de lado no fim | 3 operações do dia 61 ao 70 | −2,4%, −2,9% e −1,9% | serve de caso ruim |
| Resumo técnico | Compra forte a R$ 27,50 (dia 37), ação a R$ 38,50 no dia 55 | +40% | serve de caso bom |
| Resumo técnico | Venda a R$ 25,60 (dia 32), ação a R$ 38,50 no dia 55 | ficou fora de +50% | serve de caso ruim |

O desenho pode trocar os preços do exemplo onde faltar o caso bom ou o ruim.

**1. "Bandas de Bollinger"** (`bollinger-bands.tsx`).
- **Erro no texto:** "uns 95% dos fechamentos ficam dentro da faixa" é a conta do sino (a distribuição normal), que preço de ação não segue. O número está escrito no texto e vale para qualquer jogador, com qualquer base de ações, então ele sai: "na maior parte do tempo o preço fica dentro da faixa", como a docs já diz. Nenhum número medido na base de uma instalação entra no lugar.
- A cena monta a faixa: a média de 20, o quanto o preço costuma se afastar dela e o dobro disso para cada lado. A agitação cresce e a faixa abre junto.
- O caso ruim é o preço andando colado na banda, na queda e na alta.

**2. "IFR"** (`rsi.tsx`). A conta que falta: de tudo o que o preço andou nos últimos pregões, quanto foi para cima. No dia 30, a média das altas é R$ 0,098 e a das baixas, R$ 0,344: 0,098 ÷ (0,098 + 0,344) = **22%**. Duas barras, altas em verde e baixas em vermelho, viram essa fração. A média é a de Wilder, que pesa mais os dias recentes e guarda um resto dos antigos: a média simples dos 14 dias daria 4, então o texto não diz "média simples". Um trecho curto mostra o preço oscilando de lado, com passos pequenos e grandes: nos dois o IFR fica perto de 50, porque conta a proporção, e não o tamanho.

**3. "Estocástico"** (`stochastic.tsx`).
- Abre sem símbolo: "de 0 a 100, em que altura da faixa dos últimos 14 pregões o preço fechou". O nome **%K** entra depois da conta, e o **%D** é apresentado como o que é, a média móvel de 3 dias do %K.
- O gráfico do preço passa a ser de **velas** (`Figure.Candles`), porque a conta usa a máxima e a mínima, que a linha de fechamento não tem. A faixa dos 14 pregões vira uma caixa sobre as velas, com 0 no chão e 100 no teto, e o fechamento marcado dentro dela.

**4. "MACD"** (`macd.tsx`).
- "Acima do sinal" se lê como "acima de zero". O sinal é outra linha, a média de 9 dias da própria linha do MACD; no dia 34 a linha está em −1,47 e o sinal em −1,50. A cena ganha as **barras** (linha menos sinal) que o painel do jogo já tem: nelas a regra é a intuitiva, acima de zero é compra e abaixo é venda.
- A ideia vem antes da conta: a linha mostra a velocidade do preço, e as barras, se ele está acelerando ou freando. Por isso dá compra com a linha ainda negativa: a queda está perdendo força.
- No dia 34 não há cruzamento: é o primeiro dia em que o sinal existe. O exemplo passa a ter pregões suficientes antes, para a compra nascer de um cruzamento que se vê.

**5. "IFR ou estocástico?"** (tópico novo, curto, depois dos dois). É a dúvida que sobra de quem lê os dois em sequência: ambos vão de 0 a 100 e falam em sobrecomprado. O IFR mede **força** (quanto do caminho foi para cima); o estocástico mede **posição** (onde o preço fechou dentro da faixa). A cena usa os dias 66 a 68, de lado: o estocástico vai de 14 a 52 e volta a 14, e o IFR quase não sai do lugar (58, 62 e 57). Conclusão: o estocástico avisa antes e dá mais alarme falso; o IFR é mais calmo. Os dois leem o mesmo preço, então os dois concordando não são duas provas.

**6. "ATR"** (`atr.tsx`). A ideia passa (baixo oscila pouco, alto oscila muito), mas a cena usa a linha do fechamento para uma conta de máxima e mínima.
- Velas no lugar da linha, com a amplitude de três ou quatro dias medida por uma régua da mínima à máxima, e a média delas virando o ATR.
- O que ele orienta, dito com todas as letras: a **distância da proteção**. Apertada, a oscilação normal do dia vende à toa; a 2 ATR, aguenta o vai e vem. O ATR não diz compra nem venda.
- O quarto passo hoje não acende nada. Ele passa a mostrar a falha: dias calmos, ATR baixo, uma notícia ruim, e a ação abre muito abaixo da proteção. A venda sai no preço da abertura, por menos que o preço escolhido.

**7. "OBV"** (`obv.tsx`), refeito do zero: é a cena que não se entendeu. Ela fala de volume e não o desenha. **Decidido em 24/12/2026, a partir dos desenhos:** o saldo em degraus.
- As velas em cima e, embaixo, alinhados no mesmo dia, os degraus: a barra de volume do dia **é** o degrau, verde para cima quando o preço subiu, vermelha para baixo quando caiu. Cada uma começa onde a anterior parou, e o topo da última é o saldo.
- A conta, em cinco pregões: −9, +12, +12, −9 e +12 milhões dão **+18 milhões**.
- O que ele conta: o preço diz para onde foi; o OBV, se teve gente comprando junto. O número em si não importa, só se o saldo sobe ou desce.
- Compra com o saldo acima do de 5 pregões atrás, venda abaixo. O gráfico começa no pregão 29 da série do exemplo, renumerado a partir de 1.
- **O caso bom:** compra no dia 6 a R$ 26,20 e venda no dia 32 a R$ 37,30: **+42,4%**, e R$ 1.000 viram R$ 1.424.
- **O caso ruim, de lado:** três compras e três vendas, −2,4%, −2,9% e −1,9%, que somadas dão **−6,9%**, e R$ 1.000 viram R$ 931. Um dia de 40 milhões, no dia 35, segura o saldo em cima por 5 pregões sozinho.
- A câmera abre em 6 dias, afasta para os 42, aproxima do trecho de lado e volta ao gráfico inteiro no fecho, com os dois resultados.

**8. "Resumo técnico"** (`technical-summary.tsx`). A votação e a régua da nota estão boas e continuam. Falta o caso em que ele erra, e o exemplo já o tem: no dia 27 dá Compra a R$ 25,50, e o preço ainda cai a R$ 24,30; no dia 32 dá **Venda** a R$ 25,60, no começo da alta que vai a R$ 38,50. O motivo cabe numa frase: a maioria dos votos vem de médias, que chegam atrasadas. O gráfico do preço, hoje espremido em cima, cresce para o espaço vazio de baixo, porque é nele que o erro se vê; nada de cartões ali.

**9. "Como ler um padrão de vela"** (`reading-candles.tsx`). O quarto passo diz que a forma não é promessa e, em vez de mostrar uma falha, transforma o martelo em enforcado diante do jogador. São duas lições, e viram dois passos:
- **Pode falhar:** outro martelo, depois de outra queda, e o preço continua caindo nos 5 pregões. O placar "acertou X de Y vezes" entra aqui.
- **O que veio antes muda o nome:** dois gráficos lado a lado, com a mesma vela no fim. Depois da queda é o **martelo**, que sugere alta; depois da alta é o **enforcado**, que sugere baixa. A vela é a mesma, e o que muda é a tendência antes dela.
- "Os 11 que o jogo reconhece" sai do texto e da cena: a contagem vem da lista do catálogo.

**Custo:** com o molde aprovado, Bollinger, IFR, estocástico, MACD, ATR, Resumo técnico e padrão de vela vão para o Sonnet, com desenho próprio só na parte da conta. O OBV já tem o desenho escolhido e é portado dele. O tópico Volume entra aqui só se perder sentido ao lado do OBV novo.

**Aceite:** com o texto lateral coberto, dá para dizer de cada cena quando comprar, quando vender e quando não confiar; cada resultado em % sai do primeiro sinal e está coberto por teste; a leitura da cena bate com a do Resumo técnico; nenhum texto traz número medido numa base de ações, e toda cena que cita volume, máxima ou mínima os desenha.

<a id="f473"></a>
**F473 — Cena piloto do roteiro novo dos tutoriais: "Médias móveis".** Serve N25; condicionado por D17, D27 e D28. Do playtest de 23/12/2026. As cenas dos indicadores repetem o mesmo molde (`indicator-price.tsx`: a linha do fechamento em cima, a linha do indicador embaixo e o texto ao lado), e a crítica a uma vale para todas: é o molde que não ensina. O roteiro novo é provado numa cena só, pronta no app e aprovada num playtest, antes de qualquer outra ser refeita.

**Por que esta cena:** ela tem as cinco partes do roteiro, e a mesma série de preços do exemplo já traz o caso bom e o ruim.

**O roteiro:**
1. **A conta**, montada na cena, com cada termo explicado antes de ser usado.
2. **Quando se lê compra e quando se lê venda**, marcado no preço no momento em que o sinal nasce.
3. **Quando dá certo:** compra no sinal, vende no sinal, e o resultado aparece.
4. **Quando dá errado:** a mesma regra, seguida à risca, em outro mercado, também com o resultado.
5. **O fecho com os dois resultados**, porque a troca é a lição.

**Regras da cena:** tudo o que o texto ao lado diz aparece nela; todo dia citado é apontado na hora, com uma linha até o eixo e o número do dia nele; falas curtas sobre a cena, sem cartões embaixo; o resultado conta do **primeiro** sinal. O gráfico do preço é de **velas** quando a conta usa abertura, máxima ou mínima, e de linha só quando ela usa apenas o fechamento, como aqui.

**Vale para toda cena do Como jogar:**
- O desenho nasce do conceito. O estilo de duas ou três barras paradas com cartões de número em cima ou embaixo está banido: ele encaixa qualquer conceito no mesmo molde e não ensina nenhum. Coluna continua valendo quando ela é o próprio conceito, como as parcelas da Tabela Price e o "Retorno sobre o aportado", as duas referências do que funciona.
- O número de passos segue a explicação. Uma cena mais longa e clara vale mais do que uma curta que junta duas ideias.
- A cena ensina o conceito da vida real. Regra que existe só para equilibrar o jogo fica na docs.

**A cena** (`moving-averages.tsx`), com a série de 70 pregões a partir do 20º, renumerada de 1 a 51:
- A de 3 é a curta e a de 5 é a longa: o que decide é o número de dias.
- A curta passa para cima da longa: compra. Passa para baixo: venda.
- **Certo:** compra a R$ 25,60 (dia 13), vende a R$ 37,40 (dia 39): **+46,1%**, e R$ 1.000 viram R$ 1.461.
- **Errado:** de lado, do dia 42 ao 51, são 5 compras e 5 vendas: **−10,8%** somadas, e R$ 1.000 viram R$ 892. A cena de hoje chama de sinal que funciona uma compra a R$ 31,00 com venda a R$ 28,00, que perde 9,7%.
- Uma frase sobre a terceira média: é opcional, costuma ser bem longa e serve de filtro (só comprar com o preço acima dela). Evita comprar no meio de uma queda, mas não resolve o preço de lado: nesta série, não barra nenhuma das 5 compras ruins.

**Decidido em 24/12/2026, com o desenho da cena:**
- **O fecho é o de dois quadros:** a mesma regra em dois mercados, um ao lado do outro, tocando ao mesmo tempo, com R$ 1.000 em cada um. Cada quadro mostra o dinheiro correndo, o número de compras e, no fim, o resultado: R$ 1.461 (+46,1%) contra R$ 892 (−10,8%).
- **A conta:** os fechamentos descem do gráfico para a coluna do próprio dia e viram soma ÷ 3 e soma ÷ 5; o resultado sobe e vira o ponto da média. No dia seguinte a janela da soma anda uma coluna.
- **O gráfico aproxima e abre:** de perto na conta, no cruzamento da venda e no trecho de lado; inteiro para mostrar o resultado.
- **Verde e vermelho são só do resultado.** Compra é a seta para cima num círculo cheio, venda é a seta para baixo num círculo vazado.
- **Quando não confiar:** as médias se cruzando todo dia, por centavos, são o sinal de preço de lado.
- São 5 passos, em 68 segundos.
- **Um tópico só:** a cena, com a conta e a leitura, fica com o nome "Médias móveis", e o tópico curto que só dizia o que elas são sai. A escolha do número de dias (3, 10 ou 20) fica fora.

**Custo:** o desenho está pronto e vira cena no app. Aprovada, a parte comum (marca de compra e venda, resultado, dia no eixo) vira peça de `figure/`, e as outras cenas a reaproveitam. Se for reprovada, o roteiro é corrigido aqui, e os cards das outras cenas mudam junto.

**Aceite:** o estilo foi aprovado num playtest da cena no app; com o texto ao lado coberto, dá para dizer quando comprar, quando vender e quando não confiar; os resultados estão cobertos por teste.

<a id="f474"></a>
**F474 — Ajustes nos tutoriais que já ensinam bem: renda fixa, crédito, gestora, CLT e Auxílio.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. A animação destes tópicos foi aprovada: o card conserta o pedaço apontado e mantém o resto da cena como está. Não espera a cena piloto.

1. **"Aplicar em renda fixa", o título do exemplo** (`topics/apply-fixed-income.tsx`). A cena aplica na oferta rara do mês (`STAGE_FI_RARE_OFFER`, 110% do CDI com teto de R$ 20.000 por jogador), que é exceção. Passa a usar um CDB comum, das ofertas sempre disponíveis, e a frase do teto sai do passo 1.
2. **O mesmo tópico, voltar do passo 5 ao 4.** O passo 4 reaparece já resgatado. A cena clica em "Resgatar tudo" na boleta de verdade, e a boleta guarda esse estado quando se volta. Cada resgate remonta a sua boleta ao entrar no passo, para a cena ser sempre a mesma, venha o jogador de onde vier.
3. **O mesmo tópico, os focos.** No fim aparecem "Seu CDB R$ 5.575,81" em cima e "R$ 5.475,04 no caixa" embaixo, e o realce vai para o número maior: o alvo é o primeiro negrito do cartão, e não o valor do caixa. A cena ganha uma fala curta por foco, na ordem da conta: quanto valia, o imposto que sai (R$ 100,77) e quanto caiu no caixa. Só a peça de que a fala trata fica acesa.
4. **"Emissão de cotas"** (`topics/fund-issuance.tsx`). São emitidas 500 cotas e o jogador também tem 500. A emissão muda de tamanho, e a parte dele continua sendo 10% das que existem, para um número não se passar pelo outro.
5. **"Pegar crédito"** (`topics/take-loan.tsx`). O diálogo "Revisar e assinar" passa da área da animação. Ele cabe inteiro no palco, com os botões à vista, em 1920 e em 1366×768.
6. **"Juro do empréstimo e Tabela Price"** (`topics/loan-rate.tsx`). O passo 2, do piso "renda fixa mais cara do dia mais 0,5 ponto", sai: é regra de equilíbrio do jogo e mora na docs. Do passo 1 a cena vai direto à Tabela Price, que passa a dizer **amortização** com todas as letras: a parte da parcela que abate a dívida. Na 1ª parcela de R$ 2.402, R$ 586 são juro e R$ 1.816 amortizam; na última, R$ 28 são juro e o resto amortiza.
7. **"Retorno sobre o aportado"**: só o texto do "Ruim"; a cena não muda. "Comparar com o retorno anual" não é um mau resultado. Entra o erro de leitura que custa caro: olhar a porcentagem sem o tempo. +10% em um ano é bom; os mesmos +10% em dez anos perdem para o CDI.
8. **"O regime CLT"** (`topics/clt-regime.tsx`): a cena é uma das melhores do Como jogar e não muda. O passo 4 fala em "40% de multa a seu favor" e não diz quem paga a quem. Passa a dizer: a multa é da **empresa**, que demitiu sem justa causa, e vai para **você**; aqui, 40% de R$ 42.548 = **R$ 17.019**. Quem sai do emprego por conta própria não a recebe: trocar de profissão no jogo devolve o FGTS sem ela.
9. **"O Auxílio e o Pé-de-Meia"** (`topics/welfare.tsx`): o visual fica, e os passos 1 e 2 mostram a conta.
   - **"Conta" vira "despesa do mês"**, no texto e no rótulo da coluna, que hoje se lê como uma conta de luz. A coluna começa em R$ 2.400, e a tarifa social tira 15% à vista: R$ 2.040. A dica diz que, na vida real, a tarifa social é o desconto na conta de luz.
   - **A sobra aparece antes do depósito:** entram R$ 3.800, saem R$ 2.040, sobram **R$ 1.760**; o governo põe 20% disso no cofre, **R$ 352**.
   - **O rendimento da renda fixa conta na sobra, até o teto.** Com mais R$ 300 de rendimento, a sobra vai a R$ 2.060, e 20% dariam R$ 412: o depósito para em **R$ 380**, 10% da renda. O teto entra na cena como a linha que o depósito não passa.

**Custo:** ajuste de cena pronta, para o Sonnet. O item 3 pede conferir a cena rodando, passo a passo, para a frente e para trás.

**Aceite:** ir e voltar por todos os passos de "Aplicar em renda fixa" mostra sempre a mesma cena; os números novos saem dos dados do exemplo e estão cobertos por teste.

<a id="f475"></a>
**F475 — Tutoriais de imposto, marcação a mercado, amortização e juro real com o dinheiro andando na cena.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. As cenas de IR e IOF e de quitar antes são duas ou mais barras com cartões, o estilo banido na cena piloto (F473): o conceito foi encaixado no molde, e a cena não ensina.

**1. "IR e IOF da renda fixa"** (`topics/fixed-income-tax.tsx`), refeita: um investimento só, em reais, com o tempo andando. **Decidido em 24/12/2026, a partir dos desenhos:** o rendimento que cresce. O investimento é o mesmo CDB de 100% do CDI de "Aplicar em renda fixa", com o CDI a 10% ao ano, então os números são os dele, e não os de um CDB de 110%.
- R$ 5.000 aplicados, e o rendimento cresce dia a dia sobre eles. Cada imposto é uma cor dentro do rendimento.
- **Só o IOF primeiro.** No 10º dia rendeu R$ 15,15, e o IOF leva 66%, **R$ 10,00**. O ponto anda pelos outros dias, e a mordida encolhe de 96% no 1º dia a zero no 30º.
- **Depois o IR, no mesmo resgate.** Ele incide junto, sobre o que o IOF deixou: 22,5% de R$ 5,15 = **R$ 1,16**. Sobram **R$ 3,99**. A conta em cima da figura diz a porcentagem e sobre qual valor: "IOF: 66% de 15,15", "IR: 22,5% de 5,15".
- **Depois do 30º dia só há IR.** A câmera afasta para dois anos, e a alíquota desce com o prazo: 22,5%, 20%, 17,5% e 15%. A mesma conta acompanha cada degrau (90, 270, 540 e 800 dias), com o que rendeu, a porcentagem, o que o IR leva e o que fica.
- **Em um ano** rendeu R$ 520,84, e o IR leva 17,5% disso, **R$ 91,15**.
- Fecho: o imposto sai só do que rendeu, nunca dos R$ 5.000.

**2. "Marcação a mercado"** (`topics/mark-to-market.tsx`): a cena está boa e fica. Entram dois complementos.
- **O porquê, na cena:** o seu título promete 11,80% ao ano, e o Tesouro vende hoje um de 13,52%. Lado a lado, ninguém paga o preço cheio pelo que rende menos, e o seu só sai com desconto: R$ 23.879,32 em vez de R$ 24.998,48.
- **O ganho,** que falta: a taxa cai para 10%, e agora é o seu que rende mais do que o novo. Ele vale **R$ 26.245,87**, R$ 1.247,39 acima da curva.
- Uma frase liga à vida real: o preço é esta conta; o que o mercado disputa todo dia é a taxa.

**3. "Quitar antes e custo da dívida"** (`topics/prepay.tsx`), refeita no visual da cena da Tabela Price, que é o que explica bem. **Decidido em 24/12/2026, a partir dos desenhos:** as duas linhas da dívida.
- **A mesma dívida da Tabela Price:** R$ 50.000 em 24 vezes a 15% ao ano, parcela de R$ 2.402.
- As 24 colunas ficam pequenas em cima, cada uma dividida em juro e **amortização**, a parte que abate a dívida. Embaixo, duas linhas: a soma das parcelas que faltam e o saldo. O vão entre elas é o juro que ainda vai correr, maior no começo: quanto antes se quita, mais se poupa.
- Passam 12 meses. Faltam 12 parcelas que somam R$ 28.824, e **quitar é amortizar de uma vez** o que falta, o saldo de R$ 26.744. A parte de juro some da cena: **R$ 2.080** que não chegam a correr.
- **Vale a pena?** Três barras comparam o juro que a dívida cobra com o que os R$ 26.744 renderiam aplicados, já sem o imposto. A 10% ao ano rendem R$ 1.376, e quitar deixa **R$ 704** a mais; a 18%, rendem R$ 2.507, e esperar deixa **R$ 427** a mais.
- O custo médio de vários empréstimos sai da cena e fica na dica do número.

**4. "Juro real e inflação"** (`topics/real-rate.tsx`), refeita com **linhas** no lugar das notas. **Decidido em 24/12/2026, a partir dos desenhos:** o vão entre as linhas. Roteiro:
- Selic a 10% e IPCA a 4%, duas linhas no mesmo gráfico. O **juro real** é o vão pintado entre elas, medido ao lado: 10 − 4 = 6%.
- A Selic sobe para 13%: meses depois, o IPCA desce a 3,1%, e o vão abre para 9,9%.
- **O custo:** o gráfico do PIB entra embaixo só nessa hora. A linha pontilhada é o caminho que ele faria com a Selic parada; a cheia cresce 1,2 ponto a menos no ano.
- **O espelho,** a partir do mesmo ponto: a Selic cai para 7%, o IPCA sobe a 4,9%, o vão fecha em 2,1%, e o PIB cresce 1,2 ponto a mais.
- Fecho com os dois casos lado a lado: Selic alta segura os preços e freia o país; Selic baixa faz o inverso.

**Custo:** 1, 3 e 4 têm o desenho escolhido e são portadas dele. O item 2 vai direto para a implementação.

**Aceite:** com o texto lateral coberto, dá para dizer quanto o IOF e o IR levaram de cada resgate, por que o título caiu e por que subiu, quanto se poupa ao quitar e o que a Selic faz com os preços e com o PIB; a parcela e o saldo são os mesmos nos dois tópicos do empréstimo; todo número está coberto por teste.

<a id="f476"></a>
**F476 — Tutoriais da cota da gestora refeitos: ágio, taxas, rendimento e fusão.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. Os roteiros têm o assunto certo, e a cena não o mostra: três delas tentam contar tudo de uma vez.

**1. "Ágio e P/VP"** (novo nome; `topics/fund-premium.tsx`). Hoje são três colunas com cartões, os rótulos de baixo se sobrepõem, e um trecho hachurado de "−R$ 1.000" não diz de onde saiu. A cena passa a seguir **uma cota**:
- **O que tem dentro:** a cota de R$ 100 aberta em R$ 60 de ações, R$ 37 de renda fixa e R$ 3 de caixa. Esse é o patrimônio por cota, o **valor justo**.
- **O preço é outra coisa:** no mercado, a cota é negociada entre jogadores, e o preço pode ser maior ou menor. Um gráfico com as duas linhas, o patrimônio e o preço, andando no tempo.
- **Ágio e deságio** são o vão entre elas: a R$ 110, ágio de 10%; a R$ 90, deságio de 10%.
- **P/VP** é só a divisão do preço pelo patrimônio: 110 ÷ 100 = 1,10; 90 ÷ 100 = 0,90.
- **O que isso custa:** quem paga R$ 110 e vê o preço voltar ao valor justo perde R$ 10 por cota, sem a gestora ter perdido nada.
- **Decidido em 24/12/2026, a partir dos desenhos:** a cota se abre, encolhe para a esquerda, e o topo dela vira a linha do patrimônio. O preço anda em volta, e o vão pintado entre as duas é o ágio ou o deságio, com a compra a R$ 110 e a compra a R$ 90 na mesma linha do tempo.
- O **preço de ranking** sai do tópico: é regra do jogo. Fica na dica do número e na docs, que já o explicam.

**2. As taxas viram dois tópicos** (`topics/fund-fees.tsx`). Hoje a de administração só aparece num cartão, e quem assiste sai achando que há uma taxa só.
- **"Taxa de administração":** 1,5% ao ano, cobrada todo mês, ganhe ou perca a gestora. Doze gotas de R$ 12,50 saem dos R$ 10.000, e no fim do ano a conta mostra quanto foi, no ano bom e no ruim. O caso de faltar caixa (a taxa a pagar) fica aqui.
- **Decidido em 24/12/2026, a partir dos desenhos:** doze gotas. Dois tanques lado a lado, o ano bom (+12% antes da taxa) e o ruim (−12%), e uma gota sai de cada um todo mês. O ano bom paga R$ 158,71 e termina em R$ 11.033,23; o ruim paga R$ 139,85 e termina em R$ 8.668,97. Sem caixa, a parte que falta dos R$ 12,50 vira taxa a pagar, e o próximo dinheiro a quita primeiro. No fecho, a gestora precisa render cerca de 1,5 ponto acima do CDI só para empatar com ele.
- **"Taxa de performance e marca d'água":** fica com o tanque, que explica bem. Só a parte acima da linha do CDI paga 20%; caiu e voltou, não paga de novo; só o que passa da marca paga.

**3. "Rendimento da gestora"** (`topics/fund-income.tsx`), refeita, com quantos passos a explicação pedir:
- **O lucro por cota:** a gestora lucrou R$ 20.000 e tem 10.000 cotas: R$ 2 por cota. A cota vai de R$ 100 a **R$ 102**.
- **A distribuição sai da cota:** ela paga 95% do lucro, R$ 1,90. O dinheiro anda da cota para o seu caixa: a cota fica em **R$ 100,10**, e o caixa ganha R$ 1,90. A soma continua R$ 102: mudou de bolso, e não de tamanho.
- **O preço no mercado** tende a cair o mesmo tanto no pregão seguinte, e pode desviar, porque ágio e deságio continuam valendo.
- **O ano inteiro:** os rendimentos somam R$ 6 por cota, e a cota subiu R$ 8.
- **Decidido em 24/12/2026, a partir dos desenhos:** a fatia de R$ 1,90 se solta da cota e anda até o caixa, o preço no mercado cai ao lado, e um gráfico empilha os rendimentos do ano sobre a cota.
- **Conclusão:** o retorno total é a soma dos dois, R$ 14 sobre R$ 100, **14%**. Olhar só o rendimento, ou só a cota, conta metade.

**4. "Controle e fusão" vira dois tópicos** (`topics/fund-control.tsx`). **"Controle da gestora"** fica com a cena do controle, como está; **"Fusão de gestoras"** é novo, com a cena refeita, e a dica de cada assunto aponta para o seu. Dois montes de R$ 50 virando um de R$ 100 parecem dizer que o valor das cotas se soma, e não é isso.
- **As duas gestoras na cena,** com nome e cota de valores diferentes: a que some tem 1.000 cotas de R$ 40; a que fica, 800 cotas de R$ 125. O patrimônio é que se soma: R$ 40.000 + R$ 100.000 = R$ 140.000. A cota da que fica continua em R$ 125.
- **As suas 100 cotas** da que some valem 100 × R$ 40 = R$ 4.000. A partir daí são dois caminhos, lado a lado:
  - **se você não votou contra,** vira cota da que fica: R$ 4.000 ÷ R$ 125 = **32 cotas**. O valor é o mesmo.
  - **se você votou contra,** as cotas são liquidadas pelo valor justo: **R$ 4.000 no caixa**, e você sai.
- **Decidido em 24/12/2026, a partir dos desenhos:** uma pilha de patrimônio sobe em cima da outra; depois as suas 100 cotas chegam a uma bifurcação, com 32 cotas de um lado e R$ 4.000 do outro.
- Sem caixa para pagar quem sai, não há fusão: 300 cotas pedem R$ 12.000, e as duas gestoras têm R$ 9.000.

**5. "Emissão de cotas"** (`topics/fund-issuance.tsx`), só as frases. O formador de mercado compra porque a gestora rendeu acima do CDI, e o ágio aumenta a quantidade: as duas legendas da cena que dão o ágio como motivo passam a dizer isso. As 136 cotas compradas continuam.

**Custo:** as quatro são desenhadas pela impeccable, com duas variantes. Os dois tópicos novos, o da taxa e o da fusão, entram na trilha, e a dica de cada assunto aponta para o seu.

**Aceite:** com o texto lateral coberto, dá para dizer por que se paga mais do que a cota vale, quanto cada taxa levou, de onde sai o rendimento e o que acontece com quem votou a favor e contra na fusão; nenhum rótulo se sobrepõe; o preço de ranking não aparece em tópico nenhum; todo número está coberto por teste.

<a id="f477"></a>
**F477 — Tutoriais de Análise refeitos: retornos, Sharpe, giro e nota.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. Quatro destes tópicos usam colunas paradas com cartões, o estilo banido na cena piloto (F473). "Retorno sobre o aportado", da mesma trilha, é a referência do que funciona, e a cena dele não muda.

**1. "Retorno anual e acumulado"** (`topics/portfolio-returns.tsx`), refeito para responder a pergunta que o relatório deixa: por que ele mostra dois retornos?
- Dois jogadores com as mesmas ações, que sobem 20% no ano, e os mesmos R$ 20.000 do bolso. Um põe tudo no começo; o outro põe R$ 2.000 no começo e R$ 18.000 perto do fim, quando a alta já tinha passado (faltava ir de +18% a +20%).
- O primeiro termina com R$ 24.000 (**+20%** sobre o aportado); o segundo, com R$ 20.705 (**+3,5%**).
- **Decidido em 24/12/2026, a partir dos desenhos:** três andares no mesmo tempo. Em cima, o preço da cota; embaixo, o dinheiro de cada jogador. No dia do aporte, uma linha corta os três: o segundo jogador dá um salto e a cota segue igual. Os dois retornos ficam juntos na tela.
- A linha da **cota** é a mesma para os dois, de 1,00 a 1,20: aporte não a move. O **acumulado** é ela, e mede a escolha dos investimentos; o "sobre o aportado" mede o bolso.
- **Anual** é o mesmo número no ritmo de um ano: +2% em 3 meses, repetidos por quatro trimestres, dão 8,2%.

**2. "Índices de Sharpe e Sortino"** (`topics/sharpe-sortino.tsx`), refeito com linhas. Duas carteiras com o mesmo retorno de 18% e CDI de 10%, uma calma e outra agitada.
- **Decidido em 24/12/2026, a partir dos desenhos:** lado a lado, uma coluna por carteira, com a linha em cima, um risquinho para o quanto andou em cada dia embaixo e a conta escrita. No Sortino, os dias de alta apagam.
- As duas chegam ao mesmo lugar, 8 pontos acima do CDI. A pergunta é quanto cada uma balançou no caminho.
- **Sharpe** divide o ganho pelo balanço: 8 ÷ 16 = 0,50 na agitada, 8 ÷ 8 = 1,00 na calma. O mesmo retorno, com metade do susto.
- **Sortino** apaga da linha os dias de alta e conta só as quedas: 8 ÷ 10 = 0,80 na agitada. Subir muito num dia não é risco.
- Como ler: abaixo de 0 perdeu para o CDI; perto de 1 é bom; acima de 2 é raro.

**3. "Giro da carteira"** (`topics/portfolio-turnover.tsx`). Os anéis de "1ª, 2ª e 3ª volta" saem, porque não dizem o que é uma volta. A cena parte da negociação:
- **Decidido em 24/12/2026, a partir dos desenhos:** o preço que se divide. A mesma linha de preço se abre em dois futuros, com a linha do empate entre eles.
- Você tem R$ 100 mil. Compra R$ 100 mil, vende por R$ 110 mil e recompra R$ 108,5 mil. **Tudo soma R$ 318,5 mil.** Dividido pelo patrimônio médio, perto de R$ 106 mil, o giro é **3,0**. O número da cena sai da conta feita, e não de um R$ 300 mil arredondado.
- **Vale para a carteira toda:** as mesmas três ordens em ações diferentes dão o mesmo giro.
- **Uma troca com motivo, e os dois finais.** Você vende a R$ 110 porque acha que vai cair, e paga R$ 1.500 de IR.
  - **Caiu:** recompra a R$ 99 e fica com 1.095 ações no lugar de 1.000.
  - **Não caiu:** recompra a R$ 115 e fica com 943.
  - O empate é R$ 108,50: a ação precisa cair 1,4% só para pagar o IR.
- **Correção na conta de hoje:** a cena compara R$ 121.000 parados com R$ 119.350 girados, e o parado ainda deve o IR dele. Vendendo os dois, sobram R$ 117.850 e R$ 117.722,50: girar à toa custa R$ 127,50, e não R$ 1.650. O IR foi adiantado, e o que decide a troca é acertar a queda.
- A régua (segura, moderado, ativo, muito ativo) continua no fim.

**4. "A nota da partida"** (`topics/score.tsx`), refeita. A nota se monta na frente do jogador, a partir de uma partida: a linha do patrimônio anda, e cada um dos quatro eixos (retorno, risco, consistência e eficiência) acende no pedaço dela que ele lê, com os seus pontos. No fim a soma, 122 + 59 + 75 + 54 = 310, e o que uma queda grande faz: com 33% de queda, o risco vai de 59 a 36 e o total, a 284. **Decidido em 24/12/2026, a partir dos desenhos:** quatro barras, uma por eixo, cada uma com a marca de 100, que é o bom.

**5. "De onde veio o retorno"** (`topics/return-sources.tsx`). Não foi criticado pelo nome, e usa as mesmas colunas paradas. Vira uma conta que anda: dos R$ 100.000 aportados, cada origem soma o seu pedaço (proventos, renda fixa, valorização), o imposto e o juro tiram o deles, e a carteira chega a R$ 112.480. **Decidido em 24/12/2026, a partir dos desenhos:** cada origem é um degrau que começa onde o anterior parou, e o imposto desce um, na ordem do relatório.

**6. "Setores da carteira" sai** (`topics/sector-spread.tsx`): repete a Diversificação e explica pior. O número efetivo de setores fica na dica, que já traz o exemplo (70% num setor e 10% em outros três dão ~1,9), e as dicas dele e do lucro por setor passam a abrir "Diversificação".

**Custo:** 1 a 5 são desenhadas pela impeccable, com duas variantes. O item 6 vai para o Sonnet.

**Aceite:** com o texto lateral coberto, dá para dizer por que os dois retornos diferem, qual das duas carteiras correu menos risco, quanto deu o giro e quando a troca compensa, e o que derrubou a nota; o giro e as métricas batem com as fórmulas do relatório; todo número está coberto por teste.

<a id="f478"></a>
**F478 — A carreira do Recém-formado, da formatura ao doutorado.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. O tópico "O primeiro emprego" (`topics/first-job.tsx`) tem um nome que não diz do que trata e para no mestrado, sem o doutorado, que é o degrau mais alto. O jogador vê o começo da carreira e não vê aonde ela chega.

**O nome** passa a ser "A carreira do Recém-formado", com o Recém-formado também no resumo do tópico.

**O roteiro,** com a mesma sala do exemplo de hoje (salário de referência de R$ 4.000, valores de hoje), uma fase de cada vez:
1. **Formatura:** R$ 0 no caixa e salário de **R$ 3.400**, que sobe sozinho até R$ 5.200 em 10 anos. Quem não estuda mais para neste degrau.
2. **Casa dos pais:** a despesa de R$ 2.400 sai por **R$ 1.440** nos 3 primeiros anos.
3. **Especialização (1 ano):** trabalha junto e paga R$ 400 por mês. O salário passa a caminhar até **R$ 6.400**.
4. **Mestrado (2 anos):** a bolsa de **R$ 1.400** entra no lugar do salário, e faltam R$ 1.000 por mês: **R$ 24.000** da reserva. Depois, o salário caminha até **R$ 8.800**.
5. **Doutorado (4 anos):** a bolsa sobe para **R$ 2.000**, e faltam R$ 400 por mês: mais **R$ 19.200**. Depois, o salário caminha até **R$ 12.000**, o máximo da profissão.
6. **O fecho, com a troca:** até onde vale subir depende do tempo de partida. Somando tudo o que entrou, o mestrado passa a especialização no 13º ano, e o doutorado só passa o mestrado perto do **19º ano**. Em 15 anos, quem parou no mestrado recebeu cerca de R$ 1,01 milhão, contra R$ 879 mil de quem fez o doutorado; em 25 anos, R$ 2,07 milhões contra R$ 2,30 milhões.

**Decidido em 24/12/2026: a escada e a reserva.** Escolhida entre duas variantes desenhadas com a impeccable (a outra seguia a linha do salário num gráfico, com a câmera em cada fase). A cena tem 84 s, com os passos em 0, 9,6, 18,4, 30, 43,4 e 56,8 s:
- **Em cima, quatro degraus** (Formatura, Especialização, Mestrado e Doutorado), cada um com a sua figura e a duração. A altura do degrau é o salário, e um boneco de capelo sobe a escada. Os degraus que ainda não vieram ficam no contorno tracejado. Durante o mestrado e o doutorado, o degrau tem a altura da entrada e mostra a bolsa, em roxo; depois, ele cresce até o salário a que leva, escrito como "até R$ 8.800".
- **Embaixo, o mês:** a empresa ou a bolsa de um lado, a reserva num tanque no meio e a despesa do outro, com a casa dos pais nos 3 primeiros anos e os R$ 400 da especialização. O tanque enche em verde quando sobra e esvazia em vermelho com a bolsa, com a conta ao lado: R$ 1.000 × 24 meses = R$ 24.000 e R$ 400 × 48 meses = R$ 19.200. A reserva chega a R$ 75.210 no 3º ano, R$ 51.210 no 5º e R$ 32.010 no 9º.
- **O fecho:** a escada encolhe e quatro tanques, um por carreira, enchem juntos com tudo o que entrou. Eles param no 13º ano (o mestrado passa a especialização), nos 15 anos, no 19º ano (o doutorado passa o mestrado) e nos 25 anos, com "na frente" em cima do maior.
- **Embaixo da figura do fecho:** "Em valores de hoje, já sem a mensalidade e sem contar rendimento".

"Conta" vira "despesa do mês" no texto e nos números. Uma fala por vez, em cima da figura, sem cartões embaixo; com movimento reduzido, cada passo abre no quadro final.

**Dados:** `FIRST_JOB` e `firstJobPay` (`frontend/features/tutorial/lib/concept-examples.ts`) ganham o doutorado, pela regra de `backend/core/graduate.py`: 48 meses, bolsa de 50% e múltiplo final de 3,0.

**Aceite:** com o texto lateral coberto, dá para dizer quais são as fases, quanto dura e quanto custa cada uma, a que salário cada uma leva e quando o doutorado não compensa; todo número está coberto por teste.

<a id="f479"></a>
**F479 — Partida guiada "Governe o país".** Serve N25 e N34; condicionado por D28. A segunda metade do tutorial do presidente: o jogador já começa eleito, com a promessa de aumentar o auxílio, e governa até o fim do mandato.

**O roteiro:**
1. **Propor a medida:** aumentar o auxílio, lendo antes o efeito no orçamento e na inflação.
2. **Contar os votos** em Medidas a caminho: faltam votos para passar.
3. **Negociar:** oferecer uma emenda a uma bancada e ver a previsão virar.
4. **Ver a votação** e o prazo até a medida valer.
5. **Ler o efeito,** com alguns meses correndo depois do play: a aprovação sobe em quem recebe, e o gasto aparece no orçamento e na inflação.
6. **O resto do mandato, em passagem rápida:** os anos correm sozinhos, com paradas só no que ensina. A campanha e a eleição seguinte caem dentro dele, e o jogador concorre à reeleição com o que fez no governo.
7. **O fecho, no fim do mandato:** a promessa cumprida, o que ela valeu na aprovação e o que custou à economia. A troca é a lição.

**Vem depois** do gravador para qualquer roteiro e do redesenho de "Medidas a caminho", pelo mesmo motivo da partida da eleição.

**Aceite:** quem nunca foi presidente termina seguindo só o destaque, em até 8 minutos, e o fecho mostra o ganho e o custo da medida com os números da própria partida.

<a id="f481"></a>
**F481 — Acertos do playtest no lobby, na votação e no gráfico.** Serve N15. Do playtest de 24/12/2026: quatro peças que incomodaram no uso, com a forma de cada uma escolhida entre duas variantes desenhadas.

- **Cartões do lobby:** Tutoriais, Testar estratégias, Padrões de vela e Simulações salvas saem com alturas diferentes. Passam a ter a mesma altura, três por linha, com uma linha de texto em cada um e o selo ("9 salvas", "Backtest", "desatualizadas") ao lado do título.
- **Alvos do Rebalanceamento:** o "i" ao lado do seletor do tipo de alvo fica atrás dele e sai da tela.
- **Chance de passar no Congresso:** as duas barras com "97 em 100" se leem como o placar da votação. Fica um número só, em porcentagem, contando com o voto marcado agora ("62%", "mais de 99%"). A frase embaixo aparece quando trocar o voto muda a chance em 10 pontos ou mais ("Votando Não, cai para 18%"). O diálogo da votação e os outros lugares que dizem "em 100" falam em porcentagem também.
- **Padrões de vela no gráfico:** as duas chaves e o livrinho quebram para a linha de baixo quando falta largura. Viram um botão "Padrões de vela" no estilo do Indicadores, que abre um painel com "Mostrar no gráfico", "Velas de indecisão" e "Catálogo de padrões", o mesmo que a tela cheia já usa. Os dois "i" saem, e a explicação de cada chave é a linha embaixo dela.

---

## 🚫 Descartado

> Nenhum item neste status.
