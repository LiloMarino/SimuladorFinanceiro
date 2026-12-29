<!-- ARQUIVO GERADO POR scripts/roadmap.py (skill feature-roadmap) -- NÃO EDITAR À MÃO. -->

> ⚠️ **Este arquivo é gerado automaticamente — não edite manualmente.** Toda mudança (inserir/atualizar/concluir/descartar/remover um item, cadastrar ou atualizar uma necessidade/decisão/marco, o cabeçalho) passa por `scripts/roadmap.py` (ver `SKILL.md`); uma edição direta aqui é sobrescrita sem aviso na próxima regeneração.

# Roadmap do Simulador Financeiro

> Kanban do projeto, segue a metodologia da skill `feature-roadmap`. Companion: [DECISIONS.md](DECISIONS.md) — lá está o "porquê" (necessidades `N#` e decisões `D#`); aqui fica só o "o quê construir, em que ordem e em que estado está".
>
> **Regra de sincronização:** os dois documentos usam os mesmos IDs (`N#`, `D#`) e devem sempre concordar sobre a decisão vigente de cada item.
>
> **Arquivo morto:** [DECISIONS_ARCHIVE.md](DECISIONS_ARCHIVE.md) — itens encerrados saem dos dois documentos pra lá, inteiros. Consulta por ID.
>
> **Última mudança (2026-12-29):** Incluídos na 5.5 os negócios do jogador num menu só, as ofertas públicas dos três tipos, a renda fixa numa lista só e a página da empresa no molde do banco; decididos os impostos do presidente sobre os negócios (5.6) e o mapa da empresa que cresce sozinho (5.7).

## Glossário

> Descrição completa de cada `N#`/`D#` em `DECISIONS.md`; `F#` é espelho do kanban abaixo. "Condiciona" é derivado dos cards: as `F#` que citam aquele `N#`/`D#`.

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N2** | — | Jogar com amigos pela internet sem que cada um instale uma VPN | — | — | — | — | — |
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F347](#f347) | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397) | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | — | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F511](#f511) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F511](#f511), [F549](#f549), [F550](#f550), [F551](#f551), [F552](#f552), [F553](#f553) | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | — | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | — | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | — | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F284](#f284), [F548](#f548) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F512](#f512), [F548](#f548), [F549](#f549), [F550](#f550), [F551](#f551), [F552](#f552), [F553](#f553) | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F396](#f396) | — | — | — |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M34 · 5.6 | — | Médio | Médio | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M34 · 5.6 | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.6 | — | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.6 | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.6 | — | — | — | 🔍 |
| [**F511**](#f511) | Feature | Mapa da empresa que cresce com ela | M35 · 5.7 | — | Alto | Médio | ⏳ |
| [**F512**](#f512) | Feature | Procura de fora que varia para a exportadora | — | — | — | — | 🔍 |
| [**F548**](#f548) | Feature | Impostos do presidente que chegam à empresa e ao banco do jogador | M34 · 5.6 | — | Médio | Bom | ⏳ |
| [**F549**](#f549) | Feature | Setor novo: fazenda | M35 · 5.7 | — | — | — | 🔍 |
| [**F550**](#f550) | Feature | Crédito do banco para a construtora e a fazenda | M35 · 5.7 | — | — | — | 🔍 |
| [**F551**](#f551) | Feature | Setor novo: tecnologia | M35 · 5.7 | — | — | — | 🔍 |
| [**F552**](#f552) | Feature | Setor novo: hardware | M35 · 5.7 | — | — | — | 🔍 |
| [**F553**](#f553) | Feature | Setor novo: energia | M35 · 5.7 | — | — | — | 🔍 |

<details>
<summary><strong>Concluído / decidido / descartado (31 itens — clique pra expandir)</strong></summary>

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
| **D27** | — | A dica lê o número, o Como jogar ensina o conceito | — | — | — | — | ✅ |
| **D28** | — | O ensino tem quatro camadas, e o que se ensina decide a camada | — | — | — | — | ✅ |
| **D29** | — | Cada conceito real é explicado com a fonte e a data-base | — | — | — | — | ✅ |
| **D30** | — | A rota declara a permissão, e o papel é um conjunto de permissões | — | — | — | — | ✅ |
| **D31** | — | Gestora, banco e empresa são a mesma entidade de jogador, com regras próprias por cima | — | [F511](#f511), [F549](#f549), [F550](#f550), [F551](#f551), [F552](#f552), [F553](#f553) | — | — | ✅ |
| **D32** | — | A nota de risco da empresa da bolsa sai do preço da ação, e o calote avisa antes | — | — | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.6 — Bots e governo com ministérios (M34)

> **Objetivo:** Os bots têm o nível medido no tamanho da partida, um deles opera vendido com saída programada, e a rede neural treinada diz se vale virar oponente; no governo, o partido aliado ganha uma pasta e propõe as medidas dela, e o voto de cada região vale no Congresso o que vale na Câmara real.
>
> **Serve:** N8, N4, N10, N43, N34
>
> **Progresso:** 0/6 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | 🔍 Em avaliação |
| 2 | [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | 🔍 Em avaliação |
| 3 | [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | 🔍 Em avaliação |
| 4 | [**F284**](#f284) | Feature | Ministério para o partido da base | — | ⏳ Pendente |
| 5 | [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | ⏳ Pendente |
| 6 | [**F548**](#f548) | Feature | Impostos do presidente que chegam à empresa e ao banco do jogador | — | ⏳ Pendente |

### 5.7 — Setores novos e crédito entre jogadores (M35)

> **Objetivo:** A empresa do jogador pode ser fazenda, tecnologia, hardware ou energia, cada uma com um jeito próprio de ganhar e de perder dinheiro, e a construtora e a fazenda tomam crédito no banco de outro jogador, que financia isso com LCI e LCA.
>
> **Serve:** N23, N41
>
> **Progresso:** 0/6 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F549**](#f549) | Feature | Setor novo: fazenda | — | 🔍 Em avaliação |
| 2 | [**F511**](#f511) | Feature | Mapa da empresa que cresce com ela | — | ⏳ Pendente |
| 3 | [**F550**](#f550) | Feature | Crédito do banco para a construtora e a fazenda | [F549](#f549) | 🔍 Em avaliação |
| 4 | [**F551**](#f551) | Feature | Setor novo: tecnologia | — | 🔍 Em avaliação |
| 5 | [**F552**](#f552) | Feature | Setor novo: hardware | — | 🔍 Em avaliação |
| 6 | [**F553**](#f553) | Feature | Setor novo: energia | — | 🔍 Em avaliação |

### Sem versão

> Os itens ⏳ e 🔍 que ainda não entraram em nenhuma versão, do que mais destrava trabalho para o que menos ("Destrava" é quantos itens em aberto esperam por aquele). É daqui que sai a próxima versão; os 💤 ficam só no kanban.

| ID | Tipo | Resumo | Serve | Depende de | Destrava | Status |
| --- | --- | --- | --- | --- | --- | --- |
| [**F512**](#f512) | Feature | Procura de fora que varia para a exportadora | N41 | — | 0 | 🔍 Em avaliação |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.6 · 1º | 0 | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.6 · 2º | 0 | — | — | 🔍 |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.6 · 3º | 0 | — | — | 🔍 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M34 · 5.6 · 4º | 0 | Alto | Médio | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M34 · 5.6 · 5º | 0 | Médio | Médio | ⏳ |
| [**F548**](#f548) | Feature | Impostos do presidente que chegam à empresa e ao banco do jogador | M34 · 5.6 · 6º | 0 | Médio | Bom | ⏳ |
| [**F549**](#f549) | Feature | Setor novo: fazenda | M35 · 5.7 · 1º | 1 | — | — | 🔍 |
| [**F511**](#f511) | Feature | Mapa da empresa que cresce com ela | M35 · 5.7 · 2º | 0 | Alto | Médio | ⏳ |
| [**F551**](#f551) | Feature | Setor novo: tecnologia | M35 · 5.7 · 4º | 0 | — | — | 🔍 |
| [**F552**](#f552) | Feature | Setor novo: hardware | M35 · 5.7 · 5º | 0 | — | — | 🔍 |
| [**F553**](#f553) | Feature | Setor novo: energia | M35 · 5.7 · 6º | 0 | — | — | 🔍 |
| [**F512**](#f512) | Feature | Procura de fora que varia para a exportadora | — | 0 | — | — | 🔍 |

---

## ⏳ Pendente

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F176** | Feature | Cadeiras do Congresso por região | N34 | D19 | M34 · 5.6 | — | Médio | Médio | Médio | Médio |
| **F284** | Feature | Ministério para o partido da base | N34 | — | M34 · 5.6 | — | Alto | Médio | Médio | Médio |
| **F511** | Feature | Mapa da empresa que cresce com ela | N23, N15 | D31 | M35 · 5.7 | — | Alto | Baixo | Médio | Médio |
| **F548** | Feature | Impostos do presidente que chegam à empresa e ao banco do jogador | N34, N41 | — | M34 · 5.6 | — | Médio | Médio | Alto | Bom |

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

<a id="f511"></a>
**F511 — Mapa da empresa que cresce com ela.** Serve N23 e N15; segue a D31.

Um mapa da empresa que mostra o tamanho dela sem ler número: a fazenda ganha campos, a indústria vira parque industrial, o varejo vira rede de lojas, e a empresa em crise mostra a fábrica parada.

**Decidido em 29/12/2026.** O mapa cresce sozinho, como uma cidade: o jogador abre uma fábrica ou amplia a fazenda pela tela de hoje, e a construção aparece no lugar que o mapa escolhe. Nenhuma regra do jogo muda, e a posição não precisa ser gravada, porque sai do estado da empresa. O mapa se arrasta, tem zoom pela roda do mouse e pelos botões de mais e menos, e abre em tela cheia para a foto.

**O desenho.** O terreno é em quadras, como uma cidade vista de cima em perspectiva: cada fábrica, loja ou campo ocupa uma quadra, com ruas entre elas, e as formas retas dos prédios encaixam no lote. A cena é um SVG montado no front a partir do painel da empresa (setor, fábricas prontas, obras em andamento e as paradas), na ordem de abertura, então a mesma empresa desenha sempre o mesmo mapa. A obra aparece como canteiro até a data de entrega, e a fábrica parada fica cinza e sem fumaça.

**Fica para depois:** um mapa global, com as empresas de todos os jogadores.

<a id="f548"></a>
**F548 — Impostos do presidente que chegam à empresa e ao banco do jogador.** Serve N34 e N41.

**Como é hoje.** O presidente já muda o imposto de renda das empresas e cria imposto ou isenção por setor, mas o negócio do jogador não sente: a empresa paga 34% do lucro e o banco 45%, os dois fixos (`TAX_RATE` em `companies/rules.py` e `banks/rules.py`). O governo só chega neles pela economia: Selic, inflação, PIB, desemprego e dólar.

**Decidido em 29/12/2026.**
- **Empresa:** paga a alíquota que o presidente fixou, 34% no início.
- **Banco:** paga a mesma alíquota mais a CSLL dos bancos, 11 pontos no início (os 45% de hoje). A CSLL é a contribuição sobre o lucro que toda empresa paga e que é maior nos bancos.
- **CSLL dos bancos** vira medida do presidente, de 0 a 20 pontos, com a votação e os limites das outras medidas.
- **Imposto e isenção por setor** valem também para a empresa do jogador daquele setor.
- Sem a expansão de governo, os dois seguem em 34% e 45%.

**Aceite:** com a alíquota das empresas em 25%, a empresa paga 25% do lucro e o banco 36%; com a CSLL dos bancos em zero, os dois pagam o mesmo; a partida sem governo dá o mesmo resultado de antes.

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | M34 · 5.6 | — | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | M34 · 5.6 | — | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | M34 · 5.6 | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |
| **F512** | Feature | Procura de fora que varia para a exportadora | N41 | — | — | — | Decidir se a onda é da economia inteira ou só do setor |
| **F549** | Feature | Setor novo: fazenda | N23, N41 | D31 | M35 · 5.7 | — | Quantas safras por ano; de onde vem o clima (sorteio igual para todos ou por empresa); se há estoque de grão para vender depois |
| **F550** | Feature | Crédito do banco para a construtora e a fazenda | N23, N41 | D31 | M35 · 5.7 | [F549](#f549) | Se o pedido é uma proposta entre jogadores, como os contratos, ou uma linha automática do banco; a garantia; o que acontece no calote; se o banco do computador também empresta |
| **F551** | Feature | Setor novo: tecnologia | N23, N41 | D31 | M35 · 5.7 | — | O que faz o papel da fábrica (equipe, servidores) e como os clientes se acumulam e vão embora |
| **F552** | Feature | Setor novo: hardware | N23, N41 | D31 | M35 · 5.7 | — | Em quanto tempo o estoque perde valor; se a indústria de outro jogador pode fornecer parte das peças |
| **F553** | Feature | Setor novo: energia | N23, N41 | D31 | M35 · 5.7 | — | Quem reajusta o preço regulado (regra anual pela inflação ou medida do presidente) e o tamanho da obra em caixa e em meses |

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

<a id="f512"></a>
**F512 — Procura de fora que varia para a exportadora.** Serve N41.

Nos futuros gerados pelo jogo, o dólar só acompanha a inflação, e a exportadora fica sem ano ruim: é o único dos quatro setores que nunca passa aperto. No histórico importado o dólar é o real e isso não acontece.

**A ideia.** A procura de fora sobe e desce em ondas de alguns anos, como a procura dos outros setores acompanha o desemprego, os juros e o PIB. A exportadora vende menos quando o mundo compra menos, mesmo com o dólar alto.

**A conferir antes:** se a onda entra no gerador de futuros, junto do resto da economia, ou se é só do setor, e o que o histórico importado usa no lugar dela.

<a id="f549"></a>
**F549 — Setor novo: fazenda.** Serve N23 e N41; segue a D31.

**A ideia.** Uma empresa do agronegócio, com um ritmo que nenhum dos quatro setores tem: planta, espera e colhe, com a receita concentrada em poucos meses. O preço da safra acompanha o dólar, e o clima pode quebrar a colheita. O caixa tem de atravessar os meses sem venda, e é daí que vem a procura por crédito rural.

**A diferença para a exportadora:** ela vende um volume fixo todo mês em dólar; a fazenda vende pouco tempo por ano e carrega o risco do clima.

<a id="f550"></a>
**F550 — Crédito do banco para a construtora e a fazenda.** Serve N23 e N41; segue a D31.

**Como é hoje.** O banco do jogador já emite LCI até o valor do crédito imobiliário que concedeu e LCA até o do crédito rural (`BACKING_LINE` em `banks/rules.py`), mas esse crédito vai só para o público do computador. Nenhuma empresa de jogador toma dinheiro ali.

**A ideia.** A construtora pede crédito imobiliário e a fazenda pede crédito rural ao banco de outro jogador. O empréstimo entra na carteira do banco e abre espaço para ele emitir LCI ou LCA, que os outros jogadores compram na Renda fixa. Um jogador constrói, outro empresta e um terceiro financia os dois, que é o caminho do dinheiro na vida real.

<a id="f551"></a>
**F551 — Setor novo: tecnologia.** Serve N23 e N41; segue a D31.

**A ideia.** Uma empresa que quase não tem fábrica nem estoque: o gasto é com equipe, e o produto pronto se vende para muita gente quase sem custo a mais. Ela perde dinheiro no começo, enquanto junta clientes, e depois cresce com a margem alta. A decisão é quanto gastar em crescer e por quanto tempo o caixa aguenta, e por isso é o setor que mais depende de sócios e de abrir o capital.

**O obstáculo:** as regras de hoje giram em torno de fábrica, matéria-prima e estoque (`SectorRule` em `companies/rules.py`). A tecnologia pede outra forma de produzir.

<a id="f552"></a>
**F552 — Setor novo: hardware.** Serve N23 e N41; segue a D31.

**A ideia.** Uma fábrica de eletrônicos com peça importada. O dólar alto encarece cada unidade, o contrário da exportadora, então os dois setores reagem em sentidos opostos à mesma notícia. O produto envelhece rápido: o estoque parado perde valor, e produzir demais custa caro.

**A diferença para a indústria:** a de hoje acompanha o PIB e fornece para os outros setores; o hardware depende do câmbio e vende para o consumidor.

<a id="f553"></a>
**F553 — Setor novo: energia.** Serve N23 e N41; segue a D31.

**A ideia.** Uma usina cara e demorada para construir, com venda estável depois de pronta e preço regulado. É o setor de quem aceita ganhar pouco e sempre, e o que mais depende de dívida longa: a empresa de energia pode emitir debênture incentivada, isenta de imposto para quem compra, como já acontece com as empresas da bolsa. O preço regulado conversa com o presidente, que controla os impostos e as obras.

---

## 💤 Sem prioridade

> Nenhum item neste status.

---

## ✅ Concluído

> Nenhum item neste status.

---

## 🚫 Descartado

> Nenhum item neste status.
