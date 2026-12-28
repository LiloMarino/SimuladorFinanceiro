<!-- ARQUIVO GERADO POR scripts/roadmap.py (skill feature-roadmap) -- NÃO EDITAR À MÃO. -->

> ⚠️ **Este arquivo é gerado automaticamente — não edite manualmente.** Toda mudança (inserir/atualizar/concluir/descartar/remover um item, cadastrar ou atualizar uma necessidade/decisão/marco, o cabeçalho) passa por `scripts/roadmap.py` (ver `SKILL.md`); uma edição direta aqui é sobrescrita sem aviso na próxima regeneração.

# Roadmap do Simulador Financeiro

> Kanban do projeto, segue a metodologia da skill `feature-roadmap`. Companion: [DECISIONS.md](DECISIONS.md) — lá está o "porquê" (necessidades `N#` e decisões `D#`); aqui fica só o "o quê construir, em que ordem e em que estado está".
>
> **Regra de sincronização:** os dois documentos usam os mesmos IDs (`N#`, `D#`) e devem sempre concordar sobre a decisão vigente de cada item.
>
> **Arquivo morto:** [DECISIONS_ARCHIVE.md](DECISIONS_ARCHIVE.md) — itens encerrados saem dos dois documentos pra lá, inteiros. Consulta por ID.
>
> **Última mudança (2026-12-27):** Concluída a Expansão Banco e registrado o que ficou de fora dela: o desenho da tela, o capítulo no Como jogar e o período das votações.

## Glossário

> Descrição completa de cada `N#`/`D#` em `DECISIONS.md`; `F#` é espelho do kanban abaixo. "Condiciona" é derivado dos cards: as `F#` que citam aquele `N#`/`D#`.

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N2** | — | Jogar com amigos pela internet sem que cada um instale uma VPN | — | — | — | — | — |
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F347](#f347) | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397), [F490](#f490) | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | — | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F483](#f483), [F488](#f488), [F491](#f491), [F492](#f492), [F494](#f494) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F453](#f453), [F454](#f454), [F485](#f485), [F486](#f486), [F487](#f487), [F488](#f488), [F489](#f489), [F490](#f490), [F492](#f492), [F495](#f495), [F496](#f496), [F497](#f497), [F498](#f498) | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F493](#f493) | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | — | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | — | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F284](#f284) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F453](#f453), [F454](#f454), [F455](#f455), [F486](#f486), [F493](#f493) | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F396](#f396) | — | — | — |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M34 · 5.6 | — | Médio | Médio | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M34 · 5.6 | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.6 | — | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.6 | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.6 | — | — | — | 🔍 |
| [**F454**](#f454) | Feature | Expansão Empresas: criar uma empresa que produz de verdade | M33 · 5.5 | — | — | — | 🔍 |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | M33 · 5.5 | — | — | — | 🔍 |
| [**F495**](#f495) | Correção | Correções do playtest do Banco | M32 · 5.4 | — | Baixo | Alto | ⏳ |
| [**F496**](#f496) | Melhoria | Mercado do banco do tamanho de uma sala de 4 | M32 · 5.4 | — | Baixo | Alto | ⏳ |
| [**F497**](#f497) | Melhoria | Juro médio cobrado e pago, e a conta do lucro parte por parte | M32 · 5.4 | — | Médio | Alto | ⏳ |
| [**F498**](#f498) | Melhoria | Pausar o crédito e a captação do banco | M32 · 5.4 | — | Médio | Alto | ⏳ |

<details>
<summary><strong>Concluído / decidido / descartado (42 itens — clique pra expandir)</strong></summary>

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
| **D17** | — | Os tópicos do tutorial se animam em código, com o motion | — | — | — | — | ✅ |
| **D18** | — | Uma migration por versão; caminho antigo só cai numa major | — | — | — | — | ✅ |
| **D19** | — | O eleitorado são grupos, cada um com apoio e rejeição por partido | — | [F176](#f176) | — | — | ✅ |
| **D20** | — | A economia da partida é a história mais o desvio que o governo causa | — | — | — | — | ✅ |
| **D21** | — | O jogo ensina a jogar, a docs explica o modelo | — | — | — | — | ✅ |
| **D22** | — | O k do impacto de preço fica sem teto, avisa acima de 0,10, e o impacto vale só do pregão seguinte | — | — | — | — | ✅ |
| **D23** | — | A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia | — | — | — | — | ✅ |
| **D24** | — | Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos | — | — | — | — | ✅ |
| **D25** | — | Uma versão maior junta todas as quebras e remove a retrocompatibilidade | — | — | — | — | ✅ |
| **D26** | — | O gerador sempre gera um futuro plausível | — | — | — | — | ✅ |
| **D27** | — | A dica lê o número, o Como jogar ensina o conceito | — | [F493](#f493) | — | — | ✅ |
| **D28** | — | O ensino tem quatro camadas, e o que se ensina decide a camada | — | [F493](#f493) | — | — | ✅ |
| **D29** | — | Cada conceito real é explicado com a fonte e a data-base | — | [F453](#f453), [F455](#f455), [F486](#f486) | — | — | ✅ |
| **D30** | — | A rota declara a permissão, e o papel é um conjunto de permissões | — | — | — | — | ✅ |
| **D31** | — | Gestora, banco e empresa são a mesma entidade de jogador, com regras próprias por cima | — | [F453](#f453), [F454](#f454), [F485](#f485), [F486](#f486), [F489](#f489) | — | — | ✅ |
| [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar ao público | M32 · 5.4 | — | — | — | ✅ |
| [**F483**](#f483) | Melhoria | Ícones das conquistas revisados, com desenho próprio | M32 · 5.4 | — | — | — | ✅ |
| [**F485**](#f485) | Manutenção | Parte comum de gestora, banco e empresa: fundar, abrir capital, assembleia e quebra | M32 · 5.4 | — | — | — | ✅ |
| [**F486**](#f486) | Feature | Quebra de banco, corrida para sacar e FGC | M32 · 5.4 | — | — | — | ✅ |
| [**F487**](#f487) | Feature | Empréstimo do banco de um jogador aos amigos | M32 · 5.4 | — | — | — | ✅ |
| [**F488**](#f488) | Feature | Ranking dos bancos com os bancões e conquistas da expansão | M32 · 5.4 | — | — | — | ✅ |
| [**F489**](#f489) | Feature | Ações do banco na bolsa e assembleia | M32 · 5.4 | — | — | — | ✅ |
| [**F490**](#f490) | Feature | Bots que fundam banco e compram os títulos dos jogadores | M32 · 5.4 | — | — | — | ✅ |
| [**F491**](#f491) | Feature | Conquistas de opções e contratos futuros | M32 · 5.4 | — | — | — | ✅ |
| [**F492**](#f492) | Melhoria | Tela Banco redesenhada | M32 · 5.4 | — | — | — | ✅ |
| [**F493**](#f493) | Feature | O Banco no Como jogar | M32 · 5.4 | — | — | — | ✅ |
| [**F494**](#f494) | Correção | Período das votações anteriores num formato só | M32 · 5.4 | — | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.4 — Expansão Banco (M32)

> **Objetivo:** Dá para fundar um banco, captar com CDB, LCI e LCA, emprestar ao público e aos amigos respeitando a Basileia, abrir o capital dele na bolsa e disputar o ranking com os bancões e com bancos de bots; e cada expansão e cada conquista tem um ícone que se reconhece sem ler o nome.
>
> **Serve:** N23, N41, N15, N8
>
> **Progresso:** 12/16 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F485**](#f485) | Manutenção | Parte comum de gestora, banco e empresa: fundar, abrir capital, assembleia e quebra | — | ✅ Concluído |
| 2 | [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar ao público | — | ✅ Concluído |
| 3 | [**F486**](#f486) | Feature | Quebra de banco, corrida para sacar e FGC | — | ✅ Concluído |
| 4 | [**F487**](#f487) | Feature | Empréstimo do banco de um jogador aos amigos | — | ✅ Concluído |
| 5 | [**F488**](#f488) | Feature | Ranking dos bancos com os bancões e conquistas da expansão | — | ✅ Concluído |
| 6 | [**F491**](#f491) | Feature | Conquistas de opções e contratos futuros | — | ✅ Concluído |
| 7 | [**F489**](#f489) | Feature | Ações do banco na bolsa e assembleia | — | ✅ Concluído |
| 8 | [**F490**](#f490) | Feature | Bots que fundam banco e compram os títulos dos jogadores | — | ✅ Concluído |
| 9 | [**F483**](#f483) | Melhoria | Ícones das conquistas revisados, com desenho próprio | — | ✅ Concluído |
| 10 | [**F492**](#f492) | Melhoria | Tela Banco redesenhada | — | ✅ Concluído |
| 11 | [**F493**](#f493) | Feature | O Banco no Como jogar | — | ✅ Concluído |
| 12 | [**F494**](#f494) | Correção | Período das votações anteriores num formato só | — | ✅ Concluído |
| 13 | [**F495**](#f495) | Correção | Correções do playtest do Banco | — | ⏳ Pendente |
| 14 | [**F496**](#f496) | Melhoria | Mercado do banco do tamanho de uma sala de 4 | — | ⏳ Pendente |
| 15 | [**F497**](#f497) | Melhoria | Juro médio cobrado e pago, e a conta do lucro parte por parte | — | ⏳ Pendente |
| 16 | [**F498**](#f498) | Melhoria | Pausar o crédito e a captação do banco | — | ⏳ Pendente |

### 5.5 — Expansão Empresas e crédito privado (M33)

> **Objetivo:** Dá para emprestar para uma empresa da bolsa comprando a debênture dela, que paga mais que um CDB e pode levar calote; e criar a própria empresa, que produz de verdade, captar com dívida ou com sócios e levá-la à bolsa.
>
> **Serve:** N23, N41
>
> **Progresso:** 0/2 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | — | 🔍 Em avaliação |
| 2 | [**F454**](#f454) | Feature | Expansão Empresas: criar uma empresa que produz de verdade | [F455](#f455), [F485](#f485) | 🔍 Em avaliação |

### 5.6 — Bots e governo com ministérios (M34)

> **Objetivo:** Os bots têm o nível medido no tamanho da partida, um deles opera vendido com saída programada, e a rede neural treinada diz se vale virar oponente; no governo, o partido aliado ganha uma pasta e propõe as medidas dela, e o voto de cada região vale no Congresso o que vale na Câmara real.
>
> **Serve:** N8, N4, N10, N43, N34
>
> **Progresso:** 0/5 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | 🔍 Em avaliação |
| 2 | [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | 🔍 Em avaliação |
| 3 | [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | 🔍 Em avaliação |
| 4 | [**F284**](#f284) | Feature | Ministério para o partido da base | — | ⏳ Pendente |
| 5 | [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | ⏳ Pendente |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F495**](#f495) | Correção | Correções do playtest do Banco | M32 · 5.4 · 13º | 0 | Baixo | Alto | ⏳ |
| [**F496**](#f496) | Melhoria | Mercado do banco do tamanho de uma sala de 4 | M32 · 5.4 · 14º | 0 | Baixo | Alto | ⏳ |
| [**F497**](#f497) | Melhoria | Juro médio cobrado e pago, e a conta do lucro parte por parte | M32 · 5.4 · 15º | 0 | Médio | Alto | ⏳ |
| [**F498**](#f498) | Melhoria | Pausar o crédito e a captação do banco | M32 · 5.4 · 16º | 0 | Médio | Alto | ⏳ |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | M33 · 5.5 · 1º | 1 | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.6 · 1º | 0 | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.6 · 2º | 0 | — | — | 🔍 |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.6 · 3º | 0 | — | — | 🔍 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M34 · 5.6 · 4º | 0 | Alto | Médio | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M34 · 5.6 · 5º | 0 | Médio | Médio | ⏳ |

---

## ⏳ Pendente

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F176** | Feature | Cadeiras do Congresso por região | N34 | D19 | M34 · 5.6 | — | Médio | Médio | Médio | Médio |
| **F284** | Feature | Ministério para o partido da base | N34 | — | M34 · 5.6 | — | Alto | Médio | Médio | Médio |
| **F495** | Correção | Correções do playtest do Banco | N23 | — | M32 · 5.4 | — | Baixo | Baixo | Médio | Alto |
| **F496** | Melhoria | Mercado do banco do tamanho de uma sala de 4 | N23 | — | M32 · 5.4 | — | Baixo | Baixo | Alto | Alto |
| **F497** | Melhoria | Juro médio cobrado e pago, e a conta do lucro parte por parte | N23 | — | M32 · 5.4 | — | Médio | Baixo | Alto | Alto |
| **F498** | Melhoria | Pausar o crédito e a captação do banco | N23 | — | M32 · 5.4 | — | Médio | Baixo | Alto | Alto |

<a id="f176"></a>
**F176 — Cadeiras do Congresso por região.** Serve N34; upgrade do mapa por região (F164). Na Câmara real nenhum estado tem menos de 8 nem mais de 70 deputados, e o Norte e o Centro-Oeste valem mais em cadeiras do que em eleitores: o Norte tem 65 de 513 cadeiras (12,7%) com 8,1% do eleitorado, e o Sudeste 179 (34,9%) com 42,6%. As 101 cadeiras se repartem na proporção das 513: Sudeste 35, Nordeste 30, Sul 15, Norte 13, Centro-Oeste 8. Cada região reparte as dela pelo D'Hondt de `house.distribute` com o voto da região; a barreira continua nacional. Ganhar o Norte passa a valer mais no Congresso do que na urna, uma decisão de campanha real. Fica depois do mapa porque mexe no modelo das cadeiras.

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

<a id="f495"></a>
**F495 — Correções do playtest do Banco.** Lote do playtest de 28/12/2026. (1) O ticker que repete as quatro letras de um ativo da partida segue recusado, e a mensagem diz o motivo: as quatro letras são de uma empresa só. (2) O captado de cada título, na aba Captação, acompanha o pregão. (3) A dica de todo gráfico mostra a cor de cada série ao lado do nome. (4) A tabela do lucro mês a mês sai em reais legíveis, e o texto diz que o calote já foi descontado do lucro. (5) A frase da Basileia diz o que segura o crédito (o caixa, a procura ou o alvo) e o que fazer. (6) O patrimônio se chama dinheiro próprio do banco no Como jogar, na tela e na documentação. (7) A lista da Renda fixa mostra o título sem a Basileia do banco nem o quanto resta; a página do título segue com os dois.

<a id="f496"></a>
**F496 — Mercado do banco do tamanho de uma sala de 4.** Decidido em 28/12/2026: o dinheiro do público e o crédito que ele toma contam no mínimo 4 participantes, cada lugar vazio valendo o caixa inicial da sala; sala com 4 ou mais segue igual, e quem entra depois ocupa um dos lugares. Medido com as funções do pregão: numa sala de 1 jogador, um banco com metade do caixa inicial ficava com a Basileia entre 40% e 50% e não chegava ao alvo de 15%, porque faltava depósito, não procura por crédito; no protótipo mensal, ele virava o 1º do ranking no 4º mês. Com o piso, chega ao alvo no primeiro ano e ao 1º lugar por volta do 27º mês.

<a id="f497"></a>
**F497 — Juro médio cobrado e pago, e a conta do lucro parte por parte.** Decidido em 28/12/2026: a aba Resultado ganha o gráfico do juro médio cobrado do crédito e pago a quem emprestou ao banco, ao ano, com a diferença entre os dois (o spread) na dica, e a conta do lucro do ano escolhido ao lado do ano anterior: juros recebidos, rendimento do caixa, juros pagos, custo de operar, calote e imposto. Sai do que cada mês fechado já guarda, então vale também para os meses passados da partida.

<a id="f498"></a>
**F498 — Pausar o crédito e a captação do banco.** Decidido em 28/12/2026: o dono pausa o crédito novo e a captação nova, cada um com um botão na aba dele. Com o crédito pausado, os empréstimos em aberto seguem até vencer e o caixa e a Basileia sobem, o que abre folga para recomprar ações, para pagar dividendos e para atravessar uma recessão. Com a captação pausada, nenhum título novo sai, e saques e vencimentos seguem. Religar volta com as mesmas taxas e divisões. A recompra sem folga diz que pausar o crédito a abre.

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | M34 · 5.6 | — | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | M34 · 5.6 | — | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | M34 · 5.6 | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |
| **F454** | Feature | Expansão Empresas: criar uma empresa que produz de verdade | N23, N41 | D31 | M33 · 5.5 | [F455](#f455), [F485](#f485) | Achar a menor versão que já é divertida: setores, decisões por trimestre e o que faz uma empresa vender mais que a outra |
| **F455** | Feature | Crédito privado: debêntures das empresas da bolsa | N41 | D29 | M33 · 5.5 | — | Escolher de onde sai a nota de risco, como funciona o calote e como tratá-lo no backtest e com empresas reais |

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

**Cor da expansão, decidida.** Oliva (`#4d6b0f`), no molde das outras em `frontend/shared/lib/expansions.ts` e `frontend/index.css`. Para quem confunde vermelho com verde, ela se aproxima da ferrugem do Governo, então o emblema sai sempre com o ícone e o nome.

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

> Nenhum item neste status.

---

## ✅ Concluído

| ID | Tipo | Resumo | Serve | D# | Marco |
| --- | --- | --- | --- | --- | --- |
| **F453** | Feature | Expansão Banco: fundar um banco, captar e emprestar ao público | N23, N41 | D29, D31 | M32 · 5.4 |
| **F483** | Melhoria | Ícones das conquistas revisados, com desenho próprio | N15 | — | M32 · 5.4 |
| **F485** | Manutenção | Parte comum de gestora, banco e empresa: fundar, abrir capital, assembleia e quebra | N23 | D31 | M32 · 5.4 |
| **F486** | Feature | Quebra de banco, corrida para sacar e FGC | N23, N41 | D29, D31 | M32 · 5.4 |
| **F487** | Feature | Empréstimo do banco de um jogador aos amigos | N23 | — | M32 · 5.4 |
| **F488** | Feature | Ranking dos bancos com os bancões e conquistas da expansão | N23, N15 | — | M32 · 5.4 |
| **F489** | Feature | Ações do banco na bolsa e assembleia | N23 | D31 | M32 · 5.4 |
| **F490** | Feature | Bots que fundam banco e compram os títulos dos jogadores | N8, N23 | — | M32 · 5.4 |
| **F491** | Feature | Conquistas de opções e contratos futuros | N15 | — | M32 · 5.4 |
| **F492** | Melhoria | Tela Banco redesenhada | N15, N23 | — | M32 · 5.4 |
| **F493** | Feature | O Banco no Como jogar | N25, N41 | D27, D28 | M32 · 5.4 |
| **F494** | Correção | Período das votações anteriores num formato só | N15 | — | M32 · 5.4 |

<a id="f453"></a>
**F453 — Expansão Banco: fundar um banco, captar e emprestar ao público.** Serve N23 e N41. Ideia do playtest de 23/12, inspirada na expansão de bancos do Capitalism Lab, com o índice de Basileia, que lá não existe.

**A ideia.** O jogador funda um banco com capital próprio, capta emitindo CDB, LCI e LCA, empresta a uma taxa maior e vive da diferença. São três alavancas: a taxa e o volume da captação, para quem emprestar, e quanto do lucro retirar.

**Decidido.**
- **Fundação:** um banco por jogador, com capital mínimo de metade do caixa inicial da sala e aporte a qualquer hora.
- **Crédito ao público:** duas repartições, cada uma somando 100%. Por nota, com as 7 que o crédito já tem (AAA a CCC, `credit/rules.py`), e por linha: pessoal, imobiliário e rural. A carteira é um saldo por nota e linha, sem empréstimos individuais. O juro é a SELIC mais o spread da nota, ajustado pela linha.
- **Captação:** CDB de liquidez diária, mais barato e sacável a qualquer dia; CDB de prazo, mais caro e preso até o vencimento; LCI até o valor do crédito imobiliário e LCA até o do rural. Cada emissão tem volume e esgota.
- **Mercado finito:** a demanda de crédito e os depósitos do público são proporcionais ao que a sala aportou (5 vezes nos depósitos, 10 vezes no crédito) e crescem com o PIB nominal, no molde do dinheiro dos investidores das gestoras (`funds/investor_pool.py`).
- **Clientes de cada tipo têm limite.** Por nota: AAA 10%, AA 12%, A 18%, BBB 22%, BB 18%, B 12%, CCC 8% da demanda. Por linha: pessoal 40%, imobiliário 40%, rural 20%. Sem esse limite, emprestar só imóvel para CCC rendia 26% ao ano sem quebrar.
- **Basileia:** capital próprio dividido pelo crédito ponderado pelo risco, com mínimo de 10,5%. Abaixo disso, o banco não empresta nem distribui lucro.
- **Contra dinheiro sem fim:** CDB até 130% do CDI, LCI e LCA até 110%; a taxa de título de jogador fica fora do piso do juro do crédito comum (`best_fixed_income_rate`); o banco não compra ações nem títulos de outro banco, e o caixa parado rende a SELIC.
- **Cor da expansão:** grafite azulado (`#334155`), longe do azul do app e das três expansões de hoje, inclusive para quem confunde vermelho com verde.

**Números, já ajustados pelo protótipo** (um banco, sala com R$ 400 mil aportados, 200 futuros de 10 anos). O banco cuidadoso lucra 17% ao ano sobre o capital e não quebra; o que só empresta a notas ruins rende 23% na bonança, perde 10% na recessão e quebra em 26 dos 200. Falta medir vários bancos dividindo o mercado e a sala grande, na calibração dos bots.

| | Pessoal | Imobiliário | Rural |
|---|---|---|---|
| Peso na Basileia | 75% | 30% | 75% |
| Spread, sobre a tabela da nota | 100% | 60% | 80% |
| Calote, sobre a tabela da nota | 100% | 30% | 60% |
| Prazo médio | 24 meses | 120 meses | 12 meses |

Calote por ano em economia normal: AAA 0,3%, AA 0,7%, A 1,3%, BBB 2,5%, BB 4,5%, B 8%, CCC 14%. Numa recessão forte, o calote se multiplica por 1,5 no AAA e sobe nota a nota (1,65, 1,8, 1,95, 2,15, 2,3) até 2,5 no CCC; a força da recessão vem 60% do desemprego e 40% do PIB. Na bonança, cai até 20%. Custo de operar de 1,5% ao ano sobre o crédito e imposto de 45% sobre o lucro.

**Plano.**

1. Protótipo em `scripts/` que roda o balanço do banco em muitos futuros gerados e ajusta os números ao alvo.
2. A expansão ligada no lobby, nos presets, no menu e na docs (`bank_enabled` em `SimulationSettingsDTO`), desligada nas partidas salvas.
3. O banco como entidade de jogador, com a carteira do público e o resultado do mês.
4. Título com emissor, volume e reserva atômica na compra, gravado na emissão: o dinheiro entra no banco e sai dele no resgate.
5. A tela Banco: visão geral com o balanço e a Basileia, crédito, captação e resultado.
6. Página da docs com as normas e a data-base. Ficam ditos como simplificação: sem depósito compulsório, sem agências nem marketing.

**Aceite:** o banco bem cuidado rende de 15% a 25% ao ano sobre o capital em economia normal e atravessa uma recessão; só com notas ruins rende mais na bonança e quebra na recessão forte; pegar empréstimo para comprar título não dá lucro certo; a soma do dinheiro de banco, compradores e público fecha em toda operação; uma emissão disputada por duas compras simultâneas não passa do volume.

<a id="f483"></a>
**F483 — Ícones das conquistas revisados, com desenho próprio onde o Lucide não tem o bicho ou o objeto.** Serve N15.

**Como é hoje.** Cada conquista do catálogo (`backend/features/achievements/catalog.py`, 84 conquistas) aponta um `AchievementIcon`, e o front troca esse nome por um ícone do Lucide em `frontend/shared/lib/achievement-icons.ts`. Quando o Lucide não tem o desenho que o nome pede, a conquista fica com um ícone vizinho que não conta a mesma coisa. Exemplo e primeiro caso: a conquista "Camaleão" (levar o Administrador a sênior em 3 setores) faz pensar num camaleão, mas mostra a paleta de pintor (`Palette`), porque o Lucide não tem camaleão.

**O que muda.** Cada conquista passa a ter um ícone que conta o que o nome diz. Onde o Lucide não tem, entra um ícone próprio em SVG no mesmo estilo de linha do Lucide, para não destoar dos outros.

**Plano.**

1. **O camaleão primeiro, como teste.** Desenhar o camaleão em SVG no padrão do Lucide: `viewBox` 24×24, traço `currentColor` de 2 px, pontas e cantos arredondados, sem preenchimento. Vira um componente com as mesmas props de um `LucideIcon` (tamanho, `strokeWidth`, `className`), e o `CHAMELEON` passa a apontar para ele em `achievement-icons.ts` e no `AchievementIcon` do catálogo. Conferir no aviso de conquista desbloqueada e na lista de conquistas, ao lado dos ícones do Lucide. Se ficar bom, segue para o passo 2; se não ficar, o card volta para avaliação com o motivo.
2. **Revisão do catálogo.** Passar pelas 84 conquistas e listar neste card as que têm ícone que não combina com o nome, com o desenho que cada uma pede: ícone do Lucide melhor, quando existe, ou SVG próprio.
3. **Refazer os da lista**, no molde do camaleão.
4. **Ícones das expansões na mesma passada.** Vida e profissão usa a mão com moedas (`HandCoins`), que conta o salário e não a vida nem o trabalho, e é a mesma da página Vida financeira. Gestoras (`Briefcase`) e Profissão (`BriefcaseBusiness`) são duas maletas quase iguais no menu. Escolher um ícone para cada uma que se reconheça sem ler o nome, já com o da expansão Banco, que entra no menu na mesma versão.

**Aceite:** o camaleão aparece com um ícone de camaleão no estilo dos outros, e cada conquista da lista do passo 2 mostra um ícone que bate com o nome; no menu e no lobby, Vida, Profissão, Gestoras e Banco têm ícones que não se confundem.

<a id="f485"></a>
**F485 — Parte comum de gestora, banco e empresa: fundar, abrir capital, assembleia e quebra.** Serve N23.

**Como é hoje.** A mecânica de abrir capital mora dentro das gestoras (`backend/features/funds/fund_book.py`, 3.538 linhas, e `fund_assembly.py`, 1.128), misturada com o que é só de fundo. O banco e a empresa precisam da mesma mecânica.

**O que muda.** O módulo `backend/features/ventures/` passa a guardar o que vale para toda entidade de jogador: conta própria, fundação, aporte, oferta de abertura, emissão com preferência e sobra, recompra, formador de mercado, vela, preço de ranking, assembleia, troca de comando e quebra. Cada tipo implementa um contrato (`Protocol`) com o patrimônio líquido, o preço de referência, o fechamento do mês, as pautas próprias e o que se liquida na quebra. Na gestora ficam taxas, rendimento, desempenho contra o CDI, tipo de risco, fusão, cogestão e tomada hostil.

**Plano.**

1. Oferta de abertura, emissão, recompra, formador, vela e preço de ranking, com a tabela-base e a migration que leva as partidas salvas.
2. Assembleia, com as pautas registradas por tipo: aumentar taxa é da gestora, trocar o comando é de todas.
3. Fundação, aporte e quebra.
4. Testes de contrato parametrizados por tipo de entidade.

Reaproveita `core/fund_account.py`, `core/maker_account.py`, `market_maker/` e `ranking_price.py`. O jogador não vê diferença.

**Aceite:** os testes de gestora passam sem mudar o que verificam; uma partida salva da 5.3 abre com as gestoras iguais; o tempo do pregão com gestoras não piora.

<a id="f486"></a>
**F486 — Quebra de banco, corrida para sacar e FGC.** Serve N23 e N41.

**Decidido.**
- **Dois degraus da Basileia.** Abaixo de 10,5%, o público e os bots sacam 1% por dia do CDB de liquidez diária. Abaixo de 8%, 5% por dia, e o dono tem 3 meses para recompor o capital, senão o Banco Central liquida o banco. Sem caixa para pagar um saque, o banco quebra na hora. Na medição, com 2% e 10% o banco quebrava em 1 a 3 meses; com 1% e 5%, leva de 2 a 5, e o dono tem tempo de aportar.
- **FGC:** devolve até R$ 250 mil por pessoa em cada banco, 2 meses depois da quebra e sem juros no período. O que passa disso entra no rateio do que sobrou. Exemplo: R$ 400 mil no banco e sobra de 40% dão 250 + 60 = R$ 310 mil. Os títulos do dono não têm cobertura.
- **Quem deve ao banco continua devendo,** e o que for pago vai para o rateio.
- **O dono** perde o capital e fica 6 meses sem fundar outro banco, como na gestora.

**Plano.** O saque diário e o prazo no fechamento do pregão; a liquidação pela parte comum das entidades de jogador; o pagamento do FGC gravado com a data; o aviso na tela de quem tem título do banco e na manchete do jornal; a docs com a Lei 6.024/1974 e o regulamento do FGC.

**Aceite:** os dois degraus disparam nos limites exatos; o exemplo de R$ 400 mil paga R$ 310 mil; fechar e abrir a partida no meio da corrida ou da espera do FGC dá o mesmo resultado.

<a id="f487"></a>
**F487 — Empréstimo do banco de um jogador aos amigos.** Serve N23.

**Como é hoje.** O empréstimo cria o dinheiro sem credor (`receive_loan` em `simulation_engine.py`), e `loans` só guarda quem deve.

**Decidido.**
- A tela de Crédito mostra a oferta de hoje e a de cada banco, lado a lado, e quem pede escolhe.
- O dono define um desconto sobre a taxa da nota, até o piso de SELIC mais 2 pontos.
- O dinheiro sai do banco; parcela, multa e mora voltam para ele. O limite pelo patrimônio e pela nota continua o mesmo, somando todas as dívidas.
- Cada pessoa pega no máximo 25% do capital do banco. O banco não empresta ao dono, à gestora que ele administra nem à equipe dele.
- Parcela vencida há mais de 90 dias vira perda no balanço do banco. A dívida continua, e o que for pago depois volta como resultado.

**Plano.** `loans` ganha o credor, vazio no empréstimo comum; a cotação devolve uma oferta por credor; a cobrança credita o banco; o balanço do banco soma o que tem a receber; a página Crédito compara as ofertas.

**Aceite:** a soma do dinheiro dos dois lados fecha em contratar, pagar, atrasar, amortizar e quitar; o empréstimo ao dono e à gestora dele é recusado; os empréstimos das partidas salvas seguem iguais.

<a id="f488"></a>
**F488 — Ranking dos bancos com os bancões e conquistas da expansão.** Serve N23 e N15.

**Decidido.** O mercado de crédito da sala tem um tamanho que acompanha a economia. Os bancos dos jogadores ficam com a fatia do que emprestaram, e os bancões, com os nomes que já emitem CDB no jogo, dividem o resto em proporções próximas das reais. Eles não têm balanço nem quebram.

**Plano.** A lista de emissores (`ISSUERS`, repetida em `cdb_factory.py`, `lci_factory.py` e `lca_factory.py`) passa a morar num lugar só, com a proporção de cada um e a fonte na docs; o ranking entra na tela Banco; conquistas novas para fundar um banco, passar o primeiro do ranking e atravessar uma recessão sem cair abaixo de 10,5% de Basileia.

**Aceite:** as fatias somam 100%; o banco de jogador que empresta mais que o maior bancão aparece em primeiro e ganha a conquista.

<a id="f489"></a>
**F489 — Ações do banco na bolsa e assembleia.** Serve N23.

**Decidido.**
- O dono abre o capital do banco e emite ações novas para levantar capital, que sobe a Basileia e libera mais crédito. O preço disso é dividir o lucro e, talvez, o comando: em assembleia, os votos trocam o controlador, e o antigo dono fica com as ações dele e segue na partida. Quem já tem um banco não pode assumir outro.
- De fora da sala compram os mesmos investidores do público das gestoras, com o mesmo dinheiro: o que uma gestora leva falta para o banco, e o contrário.
- A ação vale o patrimônio por ação com um prêmio de duas vezes a distância entre o ROE de 12 meses e a SELIC, até 20% para cima ou para baixo. Patrimônio de R$ 100, ROE de 20% e SELIC de 12% dão R$ 116.

**Plano.** O banco implementa o contrato da parte comum: preço de referência, dinheiro dos investidores, dividendo pela parcela do lucro que o dono distribui e pauta de trocar o comando. A tela Banco ganha a aba Ações, com os componentes das cotas de gestora numa pasta comum às duas.

**Aceite:** os testes de contrato da parte comum passam para o banco; o capital de uma emissão sobe o índice de Basileia no mesmo dia; a troca de comando passa os controles ao novo dono.

<a id="f490"></a>
**F490 — Bots que fundam banco e compram os títulos dos jogadores.** Serve N8 e N23.

**Decidido.**
- Regra do lobby "Bots fundam bancos", de 0 a 3. Quem funda são bots que já estão na sala, com parte do caixa, e o resto segue na estratégia deles. Com menos bots que o número, o lobby avisa.
- A política é adaptativa: mira um índice de Basileia acima do mínimo, vai para notas melhores quando o desemprego sobe, reduz o crédito e segura o lucro quando o índice cai, e ajusta a taxa da captação pelo caixa.
- O banco do bot abre o capital depois de um ano com lucro, e um jogador sem banco pode tomar o comando em assembleia.
- Os bots compram CDB, LCI e LCA de banco da sala até o limite do FGC por banco e no máximo 20% de cada emissão, e saem quando o banco fica abaixo da Basileia.

**Plano.** A política como função pura, chamada todo mês pelo mesmo serviço da rota; calibração por script que compara variantes em muitos futuros gerados e separa os de ajuste dos de conferência.

**Aceite:** nos futuros de conferência, o banco do bot rende de 15% a 25% ao ano sobre o capital em economia normal e sobrevive à maioria das recessões, com o tamanho da amostra registrado; com a regra desligada, nenhum bot funda banco.

<a id="f491"></a>
**F491 — Conquistas de opções e futuros.**

**Como é hoje.** Opções e contratos futuros entraram no jogo sem nenhuma conquista ligada a eles.

**Decidido.**
- **Air bag:** ter ações de uma empresa e puts dela, e a put pagar no vencimento porque a ação caiu.
- **Bilhete premiado:** uma opção comprada render 10 vezes o que custou.
- **Pinga-pinga:** 12 calls cobertas vencerem sem ser exercidas.
- **Virou pó** (secreta): uma opção comprada vencer valendo zero.
- **Demônio de Laplace:** fechar 10 contratos futuros seguidos com lucro de pelo menos 2% do valor do contrato em cada um. Um prejuízo, ou um lucro menor que 2%, zera a conta.

**Plano.** As cinco entram no catálogo e no avaliador, lidas dos lançamentos que as opções e os futuros já gravam (`event_derivative`), na mesma atualização do banco de dados das conquistas do Banco. Cada uma com um ícone do Lucide que não se repete, e a página do catálogo na docs com as contagens novas.

**Aceite:** cada conquista sai no caso exato do critério e não sai logo abaixo dele; a sequência do Demônio de Laplace continua certa ao fechar e abrir a partida.

<a id="f492"></a>
**F492 — Tela Banco redesenhada.** Serve N15 e N23. A Expansão Banco saiu com as telas montadas com os componentes que o jogo já tinha, sem uma passada de desenho. São a lista e o ranking de bancos, a fundação e as abas do banco.

**Decidido em 28/12/2026** (duas variantes por tela, desenhadas com a impeccable):
- **Casca:** as abas seguem a ordem da gestora: Suas ações, Resultado, Crédito, Captação, Acionistas e Assembleia. Quatro números ficam fixos no topo: lucro do mês até agora, Basileia, emprestado (com o % em atraso) e caixa livre.
- **Lista:** blocos "Seu banco" e "Outros da sala", como nas gestoras, com o ranking inteiro embaixo.
- **Crédito:** uma tabela só, com − e + por nota e, em cada linha, o juro, o calote, a sobra, o emprestado e quanto ainda cabe. Presets Seguro, Equilibrado e Arriscado, o botão "Só ela" e o aviso "Falta repartir X%". Na lateral, "Quanto arriscar" junta o juro, a Basileia alvo (de 10,5% para cima) e o caixa guardado em sliders coloridos, com o "Salvar crédito" no mesmo cartão.
- **Juro do crédito:** um controle por banco, em pontos acima ou abaixo do mercado, que vale para o público e para os jogadores. Mais barato atrai mais gente e rende menos por empréstimo; mais caro, o contrário.
- **Empréstimo a jogadores e gestoras:** cada um entra na própria nota, como o público. A nota em 0% não empresta. Falta de caixa se resolve com troca de devedor: o público daquela nota quita antes e o jogador fica com o lugar dele. O cartão "Empréstimo aos jogadores" sai.
- **Títulos do banco:** o público compra a emissão aos poucos ao longo do mês, e sobra título para os jogadores.
- **Quem pega emprestado:** uma linha com a melhor oferta já escolhida, que abre em "comparar N"; o valor ganha os atalhos de quantia com Shift e Máx.
- **Resultado:** os gráficos em pilha da gestora (lucro do mês, crédito em atraso, Basileia, emprestado e captado) e, na lateral, "Este mês até agora" e "Parte do lucro paga em dividendos".
- **Captação:** a tabela de títulos e o gráfico "Entrou e saiu por mês", sem o bloco de texto.
- **Suas ações:** o aviso do que decidir, os botões do dono e para onde foi o dinheiro.
- **Selos:** todo selo do app começa com maiúscula, e a regra entra no `DESIGN.md`.

**O que a tela precisa responder de relance:** quanto o banco lucra, quanta folga de Basileia resta, o que está travando o crédito (capital, caixa ou procura) e o que fazer a respeito.

<a id="f493"></a>
**F493 — O Banco no Como jogar.** Serve N25 e N41; condicionado por D27 e D28. Quem abre um banco pela primeira vez decide taxa, nota de crédito e retirada de lucro sem ter visto a conta por trás. O Como jogar tem trilhas de gestoras e de crédito, e nenhuma de banco.

**Como.** Uma área nova, "Bancos", em `frontend/features/tutorial/lib/topics.ts`, com cenas animadas no molde das de opções e futuros: a conta montada na frente do jogador, o caso que dá certo, o caso que dá errado e os dois lados juntos no fim. Os números de cada cena saem de um arquivo de exemplos com teste, como `derivative-examples.ts`.

**Cenas (aprovadas em 28/12/2026):**
- **De onde vem o lucro do banco:** capta a uma taxa, empresta a outra, e o calote e o custo saem da diferença.
- **Basileia:** quanto do crédito é dinheiro do dono, e o que acontece abaixo de 10,5% e de 8%.
- **Notas boas e notas ruins:** o juro maior da nota ruim na bonança e o calote dela na recessão.
- **Corrida para sacar e FGC:** um banco com crédito demais e caixa de menos, e quem recebe o quê quando ele quebra.

**Ligações.** Os ⓘ das telas do Banco abrem o tópico do conceito que explicam, e o "Saiba mais" leva à docs de bancos.

**Aceite:** os números de cada cena têm teste, e cada resultado em reais que o texto cita aparece na figura.

<a id="f494"></a>
**F494 — Período das votações anteriores num formato só.** Serve N15. A tabela "Votações anteriores", da gestora e do banco, escreve o começo por extenso e o fim em números: "22 mar a 28/03/2018".

**Como.** Em `frontend/features/ventures/components/assembly-history-card.tsx`, o começo usa `displayDayMonth` ("22 mar") e o fim, `displayIsoDate` ("28/03/2018"). O período passa a "22/03 a 28/03/2018", e leva o ano nas duas pontas quando a votação atravessa a virada: "28/12/2017 a 03/01/2018". A gestora e o banco usam o mesmo cartão, então a correção vale para os dois.

**Aceite:** teste do cartão com um período dentro do ano e outro que atravessa a virada.

---

## 🚫 Descartado

> Nenhum item neste status.
