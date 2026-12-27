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
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397), [F504](#f504), [F510](#f510), [F514](#f514) | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | — | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F492](#f492), [F494](#f494), [F499](#f499), [F500](#f500), [F503](#f503), [F511](#f511) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F454](#f454), [F492](#f492), [F495](#f495), [F496](#f496), [F500](#f500), [F501](#f501), [F502](#f502), [F503](#f503), [F504](#f504), [F505](#f505), [F507](#f507), [F508](#f508), [F509](#f509), [F510](#f510), [F511](#f511), [F513](#f513), [F514](#f514), [F515](#f515) | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F493](#f493) | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | — | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | — | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F284](#f284) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F454](#f454), [F455](#f455), [F493](#f493), [F495](#f495), [F496](#f496), [F497](#f497), [F498](#f498), [F499](#f499), [F500](#f500), [F501](#f501), [F502](#f502), [F504](#f504), [F505](#f505), [F506](#f506), [F507](#f507), [F508](#f508), [F509](#f509), [F512](#f512), [F513](#f513), [F515](#f515) | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F396](#f396) | — | — | — |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M34 · 5.6 | — | Médio | Médio | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M34 · 5.6 | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.6 | — | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.6 | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.6 | — | — | — | 🔍 |
| [**F492**](#f492) | Melhoria | Tela Banco redesenhada | — | — | — | — | 🔍 |
| [**F493**](#f493) | Feature | O Banco no Como jogar | — | — | — | — | 🔍 |
| [**F494**](#f494) | Correção | Período das votações anteriores num formato só | — | — | Baixo | Alto | ⏳ |
| [**F510**](#f510) | Feature | Bots que fundam empresas | M33 · 5.5 | — | Médio | Alto | ⏳ |
| [**F511**](#f511) | Feature | Cenário que cresce com a empresa | — | — | — | — | 🔍 |
| [**F512**](#f512) | Feature | Procura de fora que varia para a exportadora | — | — | — | — | 🔍 |
| [**F513**](#f513) | Feature | Investidores de fora compram a dívida da empresa | M33 · 5.5 | — | Médio | Alto | ⏳ |
| [**F514**](#f514) | Melhoria | Bot empresário recalibrado | M33 · 5.5 | — | Médio | Alto | ⏳ |
| [**F515**](#f515) | Melhoria | Acabamento da dívida das empresas | M33 · 5.5 | — | Médio | Médio | ⏳ |

<details>
<summary><strong>Concluído / decidido / descartado (48 itens — clique pra expandir)</strong></summary>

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
| **D18** | — | Uma migration por versão; caminho antigo só cai numa major | — | [F505](#f505) | — | — | ✅ |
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
| **D29** | — | Cada conceito real é explicado com a fonte e a data-base | — | [F455](#f455), [F497](#f497), [F498](#f498), [F499](#f499), [F504](#f504), [F506](#f506) | — | — | ✅ |
| **D30** | — | A rota declara a permissão, e o papel é um conjunto de permissões | — | — | — | — | ✅ |
| **D31** | — | Gestora, banco e empresa são a mesma entidade de jogador, com regras próprias por cima | — | [F454](#f454), [F495](#f495), [F496](#f496), [F500](#f500), [F501](#f501), [F502](#f502), [F503](#f503), [F504](#f504), [F505](#f505), [F507](#f507), [F508](#f508), [F509](#f509), [F510](#f510), [F511](#f511), [F513](#f513), [F514](#f514), [F515](#f515) | — | — | ✅ |
| **D32** | — | A nota de risco da empresa da bolsa sai do preço da ação, e o calote avisa antes | — | [F455](#f455), [F497](#f497), [F498](#f498), [F499](#f499), [F506](#f506), [F508](#f508), [F513](#f513), [F515](#f515) | — | — | ✅ |
| [**F454**](#f454) | Feature | Expansão Empresas: fundar e operar uma empresa | M33 · 5.5 | — | — | — | ✅ |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | M33 · 5.5 | — | — | — | ✅ |
| [**F495**](#f495) | Manutenção | Tipos da API de debêntures e empresas | M33 · 5.5 | — | — | — | ✅ |
| [**F496**](#f496) | Feature | Conta da empresa: produção, mercado e estoque | M33 · 5.5 | — | — | — | ✅ |
| [**F497**](#f497) | Feature | Nota de risco e preço do dia da debênture | M33 · 5.5 | — | — | — | ✅ |
| [**F498**](#f498) | Docs | Debêntures na documentação | M33 · 5.5 | — | — | — | ✅ |
| [**F499**](#f499) | Feature | Telas das debêntures e a nota na página da ação | M33 · 5.5 | — | — | — | ✅ |
| [**F500**](#f500) | Feature | Telas da empresa e a expansão no lobby | M33 · 5.5 | — | — | — | ✅ |
| [**F501**](#f501) | Feature | Telas dos contratos entre empresas | M33 · 5.5 | — | — | — | ✅ |
| [**F502**](#f502) | Feature | Ações, dívida e quebra na tela da empresa | M33 · 5.5 | — | — | — | ✅ |
| [**F503**](#f503) | Feature | Ranking por setor e conquistas das empresas | M33 · 5.5 | — | — | — | ✅ |
| [**F504**](#f504) | Feature | Decisão do bot empresário e docs das empresas | M33 · 5.5 | — | — | — | ✅ |
| [**F505**](#f505) | Manutenção | Base da 5.5: tabelas e migration | M33 · 5.5 | — | — | — | ✅ |
| [**F506**](#f506) | Feature | Calote da debênture e bots na compra | M33 · 5.5 | — | — | — | ✅ |
| [**F507**](#f507) | Feature | Contratos de fornecimento entre empresas | M33 · 5.5 | — | — | — | ✅ |
| [**F508**](#f508) | Feature | Empresa emite debênture e pode quebrar devendo | M33 · 5.5 | — | — | — | ✅ |
| [**F509**](#f509) | Feature | Ações da empresa na bolsa e assembleia | M33 · 5.5 | — | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.5 — Expansão Empresas e crédito privado (M33)

> **Objetivo:** Dá para emprestar para uma empresa da bolsa comprando a debênture dela, que paga mais que um CDB e pode levar calote; e criar a própria empresa, que produz de verdade, captar com dívida ou com sócios e levá-la à bolsa.
>
> **Serve:** N23, N41
>
> **Progresso:** 17/21 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F495**](#f495) | Manutenção | Tipos da API de debêntures e empresas | — | ✅ Concluído |
| 2 | [**F505**](#f505) | Manutenção | Base da 5.5: tabelas e migration | — | ✅ Concluído |
| 3 | [**F496**](#f496) | Feature | Conta da empresa: produção, mercado e estoque | — | ✅ Concluído |
| 4 | [**F497**](#f497) | Feature | Nota de risco e preço do dia da debênture | — | ✅ Concluído |
| 5 | [**F498**](#f498) | Docs | Debêntures na documentação | — | ✅ Concluído |
| 6 | [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | — | ✅ Concluído |
| 7 | [**F499**](#f499) | Feature | Telas das debêntures e a nota na página da ação | — | ✅ Concluído |
| 8 | [**F506**](#f506) | Feature | Calote da debênture e bots na compra | — | ✅ Concluído |
| 9 | [**F454**](#f454) | Feature | Expansão Empresas: fundar e operar uma empresa | — | ✅ Concluído |
| 10 | [**F500**](#f500) | Feature | Telas da empresa e a expansão no lobby | — | ✅ Concluído |
| 11 | [**F507**](#f507) | Feature | Contratos de fornecimento entre empresas | — | ✅ Concluído |
| 12 | [**F501**](#f501) | Feature | Telas dos contratos entre empresas | — | ✅ Concluído |
| 13 | [**F509**](#f509) | Feature | Ações da empresa na bolsa e assembleia | — | ✅ Concluído |
| 14 | [**F508**](#f508) | Feature | Empresa emite debênture e pode quebrar devendo | — | ✅ Concluído |
| 15 | [**F502**](#f502) | Feature | Ações, dívida e quebra na tela da empresa | — | ✅ Concluído |
| 16 | [**F503**](#f503) | Feature | Ranking por setor e conquistas das empresas | — | ✅ Concluído |
| 17 | [**F504**](#f504) | Feature | Decisão do bot empresário e docs das empresas | — | ✅ Concluído |
| 18 | [**F514**](#f514) | Melhoria | Bot empresário recalibrado | [F504](#f504) | ⏳ Pendente |
| 19 | [**F510**](#f510) | Feature | Bots que fundam empresas | [F508](#f508), [F509](#f509), [F504](#f504), [F514](#f514) | ⏳ Pendente |
| 20 | [**F513**](#f513) | Feature | Investidores de fora compram a dívida da empresa | [F508](#f508) | ⏳ Pendente |
| 21 | [**F515**](#f515) | Melhoria | Acabamento da dívida das empresas | [F508](#f508) | ⏳ Pendente |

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

### Sem versão

> Os itens ⏳ e 🔍 que ainda não entraram em nenhuma versão, do que mais destrava trabalho para o que menos ("Destrava" é quantos itens em aberto esperam por aquele). É daqui que sai a próxima versão; os 💤 ficam só no kanban.

| ID | Tipo | Resumo | Serve | Depende de | Destrava | Status |
| --- | --- | --- | --- | --- | --- | --- |
| [**F492**](#f492) | Melhoria | Tela Banco redesenhada | N15, N23 | — | 0 | 🔍 Em avaliação |
| [**F493**](#f493) | Feature | O Banco no Como jogar | N25, N41 | — | 0 | 🔍 Em avaliação |
| [**F494**](#f494) | Correção | Período das votações anteriores num formato só | N15 | — | 0 | ⏳ Pendente |
| [**F511**](#f511) | Feature | Cenário que cresce com a empresa | N23, N15 | [F454](#f454) | 0 | 🔍 Em avaliação |
| [**F512**](#f512) | Feature | Procura de fora que varia para a exportadora | N41 | [F454](#f454) | 0 | 🔍 Em avaliação |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F514**](#f514) | Melhoria | Bot empresário recalibrado | M33 · 5.5 · 18º | 1 | Médio | Alto | ⏳ |
| [**F513**](#f513) | Feature | Investidores de fora compram a dívida da empresa | M33 · 5.5 · 20º | 0 | Médio | Alto | ⏳ |
| [**F515**](#f515) | Melhoria | Acabamento da dívida das empresas | M33 · 5.5 · 21º | 0 | Médio | Médio | ⏳ |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.6 · 1º | 0 | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.6 · 2º | 0 | — | — | 🔍 |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.6 · 3º | 0 | — | — | 🔍 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M34 · 5.6 · 4º | 0 | Alto | Médio | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M34 · 5.6 · 5º | 0 | Médio | Médio | ⏳ |
| [**F492**](#f492) | Melhoria | Tela Banco redesenhada | — | 0 | — | — | 🔍 |
| [**F493**](#f493) | Feature | O Banco no Como jogar | — | 0 | — | — | 🔍 |
| [**F494**](#f494) | Correção | Período das votações anteriores num formato só | — | 0 | Baixo | Alto | ⏳ |
| [**F511**](#f511) | Feature | Cenário que cresce com a empresa | — | 0 | — | — | 🔍 |
| [**F512**](#f512) | Feature | Procura de fora que varia para a exportadora | — | 0 | — | — | 🔍 |

---

## ⏳ Pendente

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F176** | Feature | Cadeiras do Congresso por região | N34 | D19 | M34 · 5.6 | — | Médio | Médio | Médio | Médio |
| **F284** | Feature | Ministério para o partido da base | N34 | — | M34 · 5.6 | — | Alto | Médio | Médio | Médio |
| **F494** | Correção | Período das votações anteriores num formato só | N15 | — | — | — | Baixo | Baixo | Baixo | Alto |
| **F510** | Feature | Bots que fundam empresas | N8, N23 | D31 | M33 · 5.5 | [F508](#f508), [F509](#f509), [F504](#f504), [F514](#f514) | Médio | Baixo | Alto | Alto |
| **F513** | Feature | Investidores de fora compram a dívida da empresa | N23, N41 | D31, D32 | M33 · 5.5 | [F508](#f508) | Médio | Médio | Alto | Alto |
| **F514** | Melhoria | Bot empresário recalibrado | N8, N23 | D31 | M33 · 5.5 | [F504](#f504) | Médio | Baixo | Alto | Alto |
| **F515** | Melhoria | Acabamento da dívida das empresas | N23, N41 | D31, D32 | M33 · 5.5 | [F508](#f508) | Médio | Baixo | Médio | Médio |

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

<a id="f494"></a>
**F494 — Período das votações anteriores num formato só.** Serve N15. A tabela "Votações anteriores", da gestora e do banco, escreve o começo por extenso e o fim em números: "22 mar a 28/03/2018".

**Como.** Em `frontend/features/ventures/components/assembly-history-card.tsx`, o começo usa `displayDayMonth` ("22 mar") e o fim, `displayIsoDate` ("28/03/2018"). O período passa a "22/03 a 28/03/2018", e leva o ano nas duas pontas quando a votação atravessa a virada: "28/12/2017 a 03/01/2018". A gestora e o banco usam o mesmo cartão, então a correção vale para os dois.

**Aceite:** teste do cartão com um período dentro do ano e outro que atravessa a virada.

<a id="f510"></a>
**F510 — Bots que fundam empresas.** Serve N8 e N23.

**Decidido.** Regra do lobby "Bots fundam empresas", de 0 a 3. Fundam bots que já estão na sala, com parte do caixa, em setores diferentes entre si; o resto segue na estratégia deles. Com menos bots que o número, o lobby avisa. O bot emite dívida, abre o capital depois de um ano com lucro, e um jogador sem empresa pode tomar o comando em assembleia. Ele aceita e propõe contratos de fornecimento.

**Plano.** O sorteio e a reserva de caixa no molde dos bancos de bots (`banks/bots.py` e `_run_bot_bankers` em `simulation.py`), com o que for igual subindo para `ventures/`; a decisão vem de `companies/manager.py` e passa pelas mesmas operações do dono jogador.

**Aceite:** com a regra em 0, nenhum bot funda empresa; numa partida de 10 anos, a empresa do bot opera, capta e sobrevive ou quebra sem erro; o tempo do pregão não piora de forma perceptível, com a medida no commit.

A debênture paga o que captou e todo o juro no vencimento: `debt_due`, em `companies/manager.py`, recebe a soma dos dois.

**Frente:** nuvem. Branch `web/company-bots`, em cima de `web/company-manager-tuning`, PR para a `expansao-empresas`.

<a id="f513"></a>
**F513 — Investidores de fora compram a dívida da empresa.** Serve N23 e N41.

**Decidido.** A debênture da empresa de jogador também se vende aos investidores de fora da sala, com o mesmo bolso que já compra ações de empresa, cotas de gestora e ações de banco. Numa sala pequena, a emissão deixa de depender só dos amigos e dos bots.

- **A nota decide quanto vendem.** Empresa com nota boa vende quase toda a emissão a eles, e com nota ruim, quase nada. Em CCC a empresa já não emite.
- **Eles esperam a vez.** A sala compra primeiro: os investidores levam, ao longo do mês em que a emissão fica aberta, uma parte do que sobrou.
- **O bolso é um só.** O que vai para a dívida deixa de ir para ações e cotas no mês, e o que a empresa paga no vencimento, ou o que a quebra devolve, volta para ele.
- Na quebra, eles entram no rateio como qualquer credor.

**Plano.** O dinheiro sai de `InvestorPool` e entra em `backend/features/companies/debt.py`, que já guarda a parte da dívida que está fora das carteiras da sala: é nela que a compra deles se soma. A curva por nota é uma função pura ao lado das regras da dívida, com os números numa tabela só.

**Tela.** A aba Dívida mostra quanto a emissão já vendeu, separado em sala e investidores de fora.

**Aceite:** uma empresa AA vende mais que uma BB com o mesmo bolso; a compra não passa do volume à venda nem do bolso; a soma do dinheiro fecha na venda, no vencimento e na quebra; fechar e abrir a partida no meio da emissão dá o mesmo resultado; numa sala de dois jogadores sem bots, uma empresa de nota boa consegue captar.

**Frente:** nuvem. Branch `web/debt-investors`, a partir da `expansao-empresas`, PR para a `expansao-empresas`.

<a id="f514"></a>
**F514 — Bot empresário recalibrado.** Serve N8 e N23.

Os três estilos do bot foram ajustados com a primeira tabela de preços dos setores. A tabela atual, em `backend/features/companies/rules.py`, tem unidade mais barata, fábrica que produz mais, folha maior e pontos neutros novos, e um estilo passou a vencer quase sempre em alguns setores.

**Medido com os três estilos juntos, 60 futuros de conferência na economia do jogo:**

| Setor | Retorno no ano normal | Quem termina na frente: preço, qualidade, cauteloso |
| --- | --- | --- |
| Varejo | 19% a 23% | 28%, 32%, 40% |
| Construtora | 19% a 26% | 5%, 60%, 35% |
| Exportadora | 6% a 23% | 98%, 2%, 0% |
| Indústria | 15% a 21% | 72%, 22%, 7% |

O retorno está na meta, e nesses futuros os bots quase não quebram. O problema é o equilíbrio na exportadora e na indústria. Na economia sintética, a indústria também quebra em cerca de um quarto das recessões, e é isso que derruba `test_three_bot_styles_run_ten_years_in_the_same_sector`, o único teste vermelho da branch.

**Plano.** Mexer nos estilos e no `SECTOR_QUALITY` de `backend/features/companies/manager.py`, e deixar a tabela dos setores como está. Os parâmetros da economia sintética acompanham os pontos neutros atuais. Atualizar em `docs/docs/como-funciona/empresas.md` a tabela dos três estilos, a de como eles se saem e o gasto de partida com qualidade.

A economia do jogo lê o histórico do banco de dados. Sem ele, o ajuste sai na sintética, e a conferência na do jogo fica para a revisão do PR.

**Aceite:** nenhum estilo termina na frente em mais de 60% dos futuros de conferência em nenhum setor; retorno de 15% a 25% em ano normal; a maioria das recessões atravessada sem quebrar; `pnpm run check` verde.

**Frente:** nuvem. Branch `web/company-manager-tuning`, a partir da `expansao-empresas`, PR para a `expansao-empresas`.

<a id="f515"></a>
**F515 — Acabamento da dívida das empresas.** Serve N23 e N41.

A dívida da empresa já emite, rende, vence e quebra com o pagamento aos credores. Faltam as pontas que dependiam dela.

- **Conquista "Bom pagador".** Ligar as debêntures da empresa ao registro que as conquistas leem (`debentures` do `CompanyRecord`, com `OwnDebenture`): sai quando a empresa paga uma debênture inteira no vencimento.
- **Recompra de ações.** O caixa que a recompra pode gastar (`buyback_room`, em `backend/features/companies/book.py`) passa a descontar também a debênture que vence até o próximo fechamento, com o juro dela.
- **Aviso do vencimento.** A empresa paga no pregão do vencimento, com o caixa que tem. No primeiro pregão do mês, isso vem antes de entrar o faturamento do mês que fechou. A aba Dívida mostra a data, o valor a pagar e quanto falta no caixa.
- **Docs das debêntures.** `docs/docs/como-funciona/debentures.md` e `docs/docs/como-usar/debentures.md` ganham a dívida da empresa de jogador: o juro que se soma até o vencimento, a revenda, o teto de 2 vezes o patrimônio e o pagamento aos credores no dia da quebra.
- **Contrato entre dois amigos.** Repetir em `scripts/calibrate_companies.py` a medida do ganho somado de uma indústria e um varejo combinados, com a regra atual do comprador sem caixa. A meta é até 1 vez a margem do fornecedor do computador.
- **Peças comuns.** `cash-field.tsx` e o seletor de ticker, hoje em `frontend/features/banks/` e usados também por empresas, sobem para o ancestral comum. Vai num commit próprio.

**Aceite:** a conquista sai no pagamento e não sai na quebra; a recompra nunca deixa a empresa sem caixa para a debênture do mês; `pnpm run check` e `pnpm --dir docs build` verdes.

**Frente:** nuvem. Branch `web/company-debt-finish`, a partir da `expansao-empresas`, PR para a `expansao-empresas`.

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | M34 · 5.6 | — | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | M34 · 5.6 | — | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | M34 · 5.6 | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |
| **F492** | Melhoria | Tela Banco redesenhada | N15, N23 | — | — | — | Escolher entre as variantes de desenho |
| **F493** | Feature | O Banco no Como jogar | N25, N41 | D27, D28 | — | — | Aprovar a lista de cenas e se elas esperam a tela redesenhada |
| **F511** | Feature | Cenário que cresce com a empresa | N23, N15 | D31 | — | [F454](#f454) | Escolher o estilo do desenho e quantos estágios cada setor tem |
| **F512** | Feature | Procura de fora que varia para a exportadora | N41 | — | — | [F454](#f454) | Decidir se a onda é da economia inteira ou só do setor |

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

<a id="f492"></a>
**F492 — Tela Banco redesenhada.** Serve N15 e N23. A Expansão Banco saiu com as telas montadas com os componentes que o jogo já tinha, sem uma passada de desenho. São a lista e o ranking de bancos, a fundação e as cinco abas do banco: Visão geral, Crédito, Captação, Resultado e Ações.

**Como.** Uma sessão de desenho com a impeccable, em HTML local: a crítica da tela de hoje e duas variantes com o "Hoje" ao lado, em 1920 e sem passar da borda em 1366×768. O estado de cada foto vem do app de teste: banco saudável, Basileia perto de 10,5%, corrida para sacar e banco na bolsa visto por quem não é dono. A variante escolhida vira a implementação em `frontend/features/banks/components/`, com o mesmo dado que a API já entrega.

**O que a tela precisa responder de relance:** quanto o banco lucra, quanta folga de Basileia resta, o que está travando o crédito (capital, caixa ou procura) e o que fazer a respeito.

<a id="f493"></a>
**F493 — O Banco no Como jogar.** Serve N25 e N41; condicionado por D27 e D28. Quem abre um banco pela primeira vez decide taxa, nota de crédito e retirada de lucro sem ter visto a conta por trás. O Como jogar tem trilhas de gestoras e de crédito, e nenhuma de banco.

**Como.** Uma área nova, "Bancos", em `frontend/features/tutorial/lib/topics.ts`, com cenas animadas no molde das de opções e futuros: a conta montada na frente do jogador, o caso que dá certo, o caso que dá errado e os dois lados juntos no fim. Os números de cada cena saem de um arquivo de exemplos com teste, como `derivative-examples.ts`.

**Cenas propostas:**
- **De onde vem o lucro do banco:** capta a uma taxa, empresta a outra, e o calote e o custo saem da diferença.
- **Basileia:** quanto do crédito é dinheiro do dono, e o que acontece abaixo de 10,5% e de 8%.
- **Notas boas e notas ruins:** o juro maior da nota ruim na bonança e o calote dela na recessão.
- **Corrida para sacar e FGC:** um banco com crédito demais e caixa de menos, e quem recebe o quê quando ele quebra.

**Ligações.** Os ⓘ das telas do Banco abrem o tópico do conceito que explicam, e o "Saiba mais" leva à docs de bancos.

**Aceite:** os números de cada cena têm teste, e cada resultado em reais que o texto cita aparece na figura.

<a id="f511"></a>
**F511 — Cenário que cresce com a empresa.** Serve N23 e N15.

Um desenho da empresa que muda com o tamanho dela, para o resultado aparecer na tela sem ler número: a loja vira rede, o galpão vira parque industrial, e a empresa em crise mostra a fábrica parada.

**Por que fica para depois.** Pede desenho antes do código, e o que ele mostra (fábricas, estoque, crise) só se fecha com a expansão jogada.

<a id="f512"></a>
**F512 — Procura de fora que varia para a exportadora.** Serve N41.

Nos futuros gerados pelo jogo, o dólar só acompanha a inflação, e a exportadora fica sem ano ruim: é o único dos quatro setores que nunca passa aperto. No histórico importado o dólar é o real e isso não acontece.

**A ideia.** A procura de fora sobe e desce em ondas de alguns anos, como a procura dos outros setores acompanha o desemprego, os juros e o PIB. A exportadora vende menos quando o mundo compra menos, mesmo com o dólar alto.

**A conferir antes:** se a onda entra no gerador de futuros, junto do resto da economia, ou se é só do setor, e o que o histórico importado usa no lugar dela.

---

## 💤 Sem prioridade

> Nenhum item neste status.

---

## ✅ Concluído

| ID | Tipo | Resumo | Serve | D# | Marco |
| --- | --- | --- | --- | --- | --- |
| **F454** | Feature | Expansão Empresas: fundar e operar uma empresa | N23, N41 | D31 | M33 · 5.5 |
| **F455** | Feature | Crédito privado: debêntures das empresas da bolsa | N41 | D29, D32 | M33 · 5.5 |
| **F495** | Manutenção | Tipos da API de debêntures e empresas | N23, N41 | D31 | M33 · 5.5 |
| **F496** | Feature | Conta da empresa: produção, mercado e estoque | N23, N41 | D31 | M33 · 5.5 |
| **F497** | Feature | Nota de risco e preço do dia da debênture | N41 | D29, D32 | M33 · 5.5 |
| **F498** | Docs | Debêntures na documentação | N41 | D29, D32 | M33 · 5.5 |
| **F499** | Feature | Telas das debêntures e a nota na página da ação | N41, N15 | D29, D32 | M33 · 5.5 |
| **F500** | Feature | Telas da empresa e a expansão no lobby | N23, N41, N15 | D31 | M33 · 5.5 |
| **F501** | Feature | Telas dos contratos entre empresas | N23, N41 | D31 | M33 · 5.5 |
| **F502** | Feature | Ações, dívida e quebra na tela da empresa | N23, N41 | D31 | M33 · 5.5 |
| **F503** | Feature | Ranking por setor e conquistas das empresas | N23, N15 | D31 | M33 · 5.5 |
| **F504** | Feature | Decisão do bot empresário e docs das empresas | N8, N23, N41 | D29, D31 | M33 · 5.5 |
| **F505** | Manutenção | Base da 5.5: tabelas e migration | N23, N41 | D18, D31 | M33 · 5.5 |
| **F506** | Feature | Calote da debênture e bots na compra | N41 | D29, D32 | M33 · 5.5 |
| **F507** | Feature | Contratos de fornecimento entre empresas | N23, N41 | D31 | M33 · 5.5 |
| **F508** | Feature | Empresa emite debênture e pode quebrar devendo | N23, N41 | D31, D32 | M33 · 5.5 |
| **F509** | Feature | Ações da empresa na bolsa e assembleia | N23, N41 | D31 | M33 · 5.5 |

<a id="f454"></a>
**F454 — Expansão Empresas: fundar e operar uma empresa que produz de verdade.** Serve N23 e N41.

O jogador abre uma empresa que compra material, produz, guarda em estoque e vende. O lucro é a conta real do mês. Ideia do playtest de 23/12, inspirada no Capitalism Lab.

**Decidido.**
- **Fundação:** uma empresa por jogador, em um de quatro setores, com capital mínimo de metade do caixa inicial da sala e aporte a qualquer hora. Quem tem gestora ou banco também pode ter empresa.
- **Quatro decisões:** o preço, quanto produzir, o gasto em qualidade e as fábricas, que levam 6 meses para ficar prontas. A equipe vem com a fábrica, e fechar fábrica paga rescisão. A mudança vale a partir do mês seguinte, e o dono escolhe quanto do lucro retirar.
- **Mercado disputado:** cada setor tem um tamanho finito, e a fatia depende do preço e da qualidade perto das outras empresas da sala e dos concorrentes do computador.
- **Setores:** varejo sente o desemprego; construtora, a SELIC; exportadora, o dólar; indústria, o PIB, e vende para o varejo e a construtora.
- **Quebra:** a empresa sem caixa para pagar as contas quebra no fechamento, e a tela avisa quando o caixa cobre menos de 3 meses.
- **Cor da expansão:** oliva (`#4d6b0f`), sempre com o ícone e o nome, porque se aproxima da ferrugem do Governo para quem confunde vermelho com verde.

**Plano.** A empresa é o terceiro tipo da parte comum (`VentureRules` em `ventures/rules.py`), no molde de `banks/book.py`; as contas vêm de `features/companies/`; as rotas e os avisos já declarados são preenchidos; `tests/ventures/contract.py` ganha a empresa.

**Aceite:** os testes da parte comum passam para a empresa; o lucro do mês menos a retirada é a variação do patrimônio; fechar e abrir a partida no meio de uma obra dá o mesmo resultado; com a expansão desligada, nada muda; o tempo do pregão não piora.

<a id="f455"></a>
**F455 — Crédito privado: debêntures das empresas da bolsa.** Serve N41.

Uma empresa da bolsa emite uma debênture, que é um título de dívida: quem compra empresta para ela e recebe juro até o vencimento. Paga mais que um CDB porque tem mais risco: não tem FGC, e a empresa pode não pagar.

**Decidido.**
- Vale em toda partida, sem ligar expansão.
- Umas 3 emissões por mês, com volume que acompanha o dinheiro da sala e esgota. Compram o jogador e a gestora; os bots entram com o calote.
- Comum: CDI mais o adicional da nota, com IR regressivo. Incentivada: IPCA mais uma taxa, isenta, só em energia, saneamento e transporte.
- A nota de cada empresa se refaz na virada do mês, e o título se vende a qualquer dia pelo preço do dia.
- O backtest fica sem debênture, como já fica sem banco.

**Plano.** O título entra em `fixed_income/` pelo contrato `SecurityIssuer` de `fixed_broker.py`, que passa de um emissor único para um registro por emissor; a reserva do volume é atômica, como na emissão do banco; o CDI mais adicional vira uma conta nova em `accrual.py`; as contas vêm de `features/debentures/`; as rotas e os avisos já declarados são preenchidos.

**Aceite:** duas compras simultâneas não passam do volume; a soma do dinheiro fecha em comprar, vender e vencer; nota pior baixa o preço no mesmo mês; a incentivada não paga IR; o resultado de um backtest antigo não muda.

<a id="f495"></a>
**F495 — Tipos da API de debêntures e empresas.** Serve N23 e N41.

As telas e o servidor da 5.5 são feitos ao mesmo tempo, e este card é o contrato entre os dois: enums, DTOs e rotas declaradas, com o `openapi` gerado. As telas nascem dos tipos reais.

**Enums novos** em `backend/core/enum/__init__.py`, só estes:
- `CompanySector`: `RETAIL`, `BUILDER`, `EXPORTER`, `INDUSTRY`.
- `CompanySalesLimit`: `DEMAND`, `CAPACITY`, `CASH` (o que segura a venda do mês).
- `SupplyContractStatus`: `PROPOSED`, `ACTIVE`, `REFUSED`, `FINISHED`, `BROKEN`.
- `DebentureKind`: `COMMON`, `INCENTIVIZED`.

Os enums que já moram no Postgres (`PlayerKind`, `AssetClass`, `FixedIncomeType`, `CashflowEventType`, conquistas) ganham valor em "Base da 5.5: tabelas e migration", e aqui ficam como estão.

**Regra da partida:** `company_enabled: bool = False` e `bot_companies: int` (0 a 3) em `core/dto/simulation.py`, ao lado de `bank_enabled` e `bot_banks`, e em `core/dto/preset.py`.

**DTOs de debênture** em `backend/core/dto/debenture.py`. Taxas em fração ao ano, dinheiro em reais com 2 casas:
- `DebentureIssuerDTO`: `name`, `ticker | None` (empresa da bolsa), `company_id | None` (empresa de jogador).
- `DebentureOfferDTO`: `asset_uuid`, `name`, `issuer`, `kind`, `grade`, `rate_index` (CDI ou IPCA), `spread`, `effective_annual_rate | None`, `maturity_date`, `income_tax_rate_at_maturity`, `volume`, `available`, `min_amount`, `offered_until`.
- `DebentureHoldingDTO`: `asset_uuid`, `name`, `issuer`, `kind`, `grade_at_purchase`, `grade`, `rate_index`, `spread`, `maturity_date`, `invested`, `curve_value` (o que rende se levada ao fim), `market_value` (o preço do dia), `net_sale_value`.
- `DebentureClaimDTO`: `claim_id`, `issuer`, `defaulted_on`, `owed`, `cash_offer | None`, `cash_offer_until | None`, `settles_on`, `min_recovery | None`, `max_recovery | None`, `paid | None`. Os três primeiros nulos ficam vazios no calote de empresa de jogador, que paga o que a liquidação render.
- `DebentureMarketDTO`: `offers`, `holdings`, `claims`.
- `DebentureQuoteDTO`: `amount`, `gross`, `income_tax`, `net`. `DebentureSalePreviewDTO`: `amount`, `curve_value`, `market_value`, `income_tax`, `net`.
- `StockGradeDTO`: `ticker`, `grade`, `volatility`, `drawdown` (0,15 é 15% abaixo do pico de 12 meses), `history: list[{month, grade}]`.
- `DebentureAmountRequest`: `amount`.

**Rotas de debênture** em `backend/routes/debentures.py`, prefixo `/api/debentures`: `GET ""` → `DebentureMarketDTO`; `GET /{asset_uuid}/projection?amount` → `DebentureQuoteDTO`; `POST /{asset_uuid}/buy` 204; `GET /{asset_uuid}/sale-preview?amount` → `DebentureSalePreviewDTO`; `POST /{asset_uuid}/sell` 204; `POST /claims/{claim_id}/sell` 204; `GET /grades/{ticker}` → `StockGradeDTO`.

**DTOs de empresa** em `backend/core/dto/company.py`:
- `CompanyPlanDTO`: `price`, `production` (unidades por mês), `quality_budget` (por mês), `payout` (0 a 1).
- `CompanyFactoryDTO`: `factory_id`, `opened_on`, `ready_on`, `book_value`, `ready`.
- `CompanyBalanceDTO`: `cash`, `stock_units`, `stock_value`, `factories_value`, `debt`, `equity`.
- `CompanyMonthDTO`: `month`, `produced`, `sold`, `stock_units`, `price`, `material_cost_per_unit`, `revenue`, `cost_of_goods`, `quality_cost`, `depreciation`, `interest`, `fines`, `severance`, `tax`, `profit`, `cash_change`, `equity`, `market_share`, `limit`.
- `CompanySummaryDTO`: `company_id`, `name`, `ticker`, `owner_nickname`, `sector`, `founded_on`, `listed`, `broken_on | None`, `market_share`, `grade | None`, `is_mine`.
- `CompanySectorDTO`: `sector`, `driver_value`, `demand_factor`, `market_units`, `average_price`, `material_price`, `factory_cost`, `factory_capacity`, `factory_wages`, `computer_share`.
- `CompanyRoomDTO`: `companies`, `sectors`, `min_capital`, `blocked_until | None`.
- `CompanyPanelDTO` (herda de `CompanySummaryDTO`): `plan`, `next_plan | None` (vale no mês seguinte), `quality` (1 é a média do setor), `balance`, `factories`, `last_month | None`, `months_of_cash | None`, `sector_info`.
- `CompanyHistoryDTO`: `months`.
- `CompanyPlanPreviewDTO`: `sold`, `stock_units`, `revenue`, `profit`, `cash_change`, `limit`.
- `SupplyContractDTO`: `contract_id`, `supplier: CompanyPartyDTO`, `buyer: CompanyPartyDTO` (`company_id`, `name`, `owner_nickname`), `price`, `units_per_month`, `market_price`, `starts_on | None`, `ends_on | None`, `months_left`, `status`, `proposed_by_me`, `break_fine`.
- `CompanyContractsDTO`: `contracts`, `partners: list[CompanyPartyDTO]`, `market_price`, `min_price`, `max_price`.
- `CompanyDebtDTO`: `grade`, `debt`, `limit`, `available`, `spread`, `issuances: list[{asset_uuid, issued_on, maturity_date, spread, volume, sold}]`. `CompanyDebtPreviewDTO`: `grade_after`, `spread`, `monthly_interest`.
- `CompanyRankDTO`: `position`, `company_id | None`, `name`, `share`, `is_mine`. `CompanyRankingDTO`: `sectors: list[{sector, rows}]`.
- `CompanySharesDTO`, `CompanyOfferPreviewDTO`, `CompanyIssuancePreviewDTO`, `CompanyBuybackPreviewDTO`: os mesmos campos dos equivalentes de `core/dto/bank.py`, sem o que é da Basileia.
- Pedidos: `CompanyFoundRequest` (`name`, `ticker`, `sector`, `capital`), `CompanyContributionRequest` (`amount`), `CompanyPlanRequest` (os quatro campos do plano), `SupplyContractRequest` (`partner_id`, `price`, `units_per_month`), `CompanyDebentureRequest` (`volume`, `term_months`, de 24 a 60).

**Rotas de empresa** em `backend/routes/companies.py`, prefixo `/api/companies`: `GET ""` → `CompanyRoomDTO`; `POST ""` → `CompanyPanelDTO`; `GET /ticker-check?ticker`; `GET /ranking` → `CompanyRankingDTO`; `GET /{id}` → `CompanyPanelDTO`; `GET /{id}/months` → `CompanyHistoryDTO`; `POST /{id}/contributions`; `PUT /{id}/plan`; `GET /{id}/plan-preview`; `POST /{id}/factories` e `DELETE /{id}/factories/{factory_id}`; `GET /{id}/contracts`, `POST /{id}/contracts`, `POST /{id}/contracts/{contract_id}/accept`, `/refuse` e `/break`; `GET /{id}/debt`, `GET /{id}/debt/preview` e `POST /{id}/debentures`; e as de ações, iguais às de `routes/banks.py` (oferta, emissão, subscrição, recompra e assembleia).

**Como responde.** Toda rota tem DTO, resumo e permissão como as do banco, e o corpo levanta 501 ("Ainda não disponível nesta versão.") até o servidor de cada parte entrar. As telas testam com dados montados a partir dos tipos gerados.

**Avisos do websocket**, tipados em `realtime/schemas.py` com o mesmo DTO da rota: `debentures_update`, `companies_list_update`, `company_update:{id}`, `company_contracts_update:{id}`, `company_shares_update:{id}`.

**Aceite:** `pnpm openapi` gerado e `tests/test_openapi.py` verde; o teste de permissão das rotas passa; partida salva sem `company_enabled` abre com a expansão desligada; nenhum enum do banco mudou.

**Frente:** nuvem. Branch `web/api-types`, a partir de `expansao-empresas`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f496"></a>
**F496 — Conta da empresa: produção, mercado e estoque.** Serve N23 e N41.

O lucro da empresa é a conta do mês, e não um retorno sorteado. Este card entrega essa conta em funções puras, sem banco de dados, em `backend/features/companies/`: `rules.py` (a tabela dos setores), `market.py` (quem vende quanto), `month.py` (o fechamento) e `supply.py` (o contrato). O molde é `backend/features/banks/day.py`.

**A ordem do mês:** compra o material, do contrato e depois do fornecedor do computador; produz até o plano, a capacidade e o caixa; soma ao estoque pelo custo; vende a parte do mercado que lhe cabe, até onde o estoque alcança; paga os custos; fecha o lucro, o imposto de 34% e a retirada do dono. Prejuízo acumulado abate o imposto dos lucros seguintes, como no banco.

**O custo da unidade** é o material mais os salários da fábrica divididos pelo que ela produziu, então fábrica parada encarece cada unidade. O estoque sai pelo custo médio.

**Exemplo que vira teste.** Compra 1.000 unidades de material a R$ 40; a folha é R$ 25.000; vende 900 a R$ 100. Receita R$ 90.000; custo do que vendeu 900 × 65 = R$ 58.500; qualidade R$ 8.000; desgaste R$ 5.000; juros R$ 3.500. Lucro antes do imposto R$ 15.000, imposto R$ 5.100, **lucro R$ 9.900**. Sobram 100 unidades, R$ 6.500 de estoque, e o caixa sobe R$ 8.400.

**Quem vende quanto.** Cada empresa pesa `qualidade^q × (preço médio ÷ preço)^e`, e os concorrentes do computador entram como um peso fixo ao preço médio. A fatia é o peso sobre a soma. A procura que uma empresa não atende, por falta de estoque, vai para as outras. A qualidade anda um décimo por mês até o nível que o gasto sustenta, então cortar o gasto só aparece meses depois.

**Setores, com os números de partida:**

| | Varejo | Construtora | Exportadora | Indústria |
|---|---|---|---|---|
| Indicador | desemprego | juro real (SELIC menos IPCA) | dólar | PIB de 12 meses |
| Preço médio, em reais | 100 | 1.000 | 20 dólares | 40 |
| Material no preço | 65% | 45% | 40% | 45% |
| Folha no preço, fábrica cheia | 12% | 22% | 20% | 22% |
| Peso do preço (`e`) | 4 | 2 | 6 | 5 |
| Peso da qualidade (`q`) | 0,5 | 1 | 0,3 | 0,4 |

Procura: varejo perde 3% a cada ponto de desemprego acima de 9%; construtora perde 6% a cada ponto de juro real acima de 5%; indústria ganha 4% a cada ponto de PIB acima de 2%; os três ficam entre 40% e 160% do normal. A exportadora vende sempre o mesmo volume, em dólar, e gasta em real. Preços e custos acompanham o IPCA. O tamanho do mercado acompanha o que a sala aportou e o PIB nominal, no molde do mercado do banco.

**Fábrica:** fica pronta em 6 meses, custa por volta de 40% do capital mínimo, desgasta em 10 anos. Fechar devolve metade do valor contábil e paga 3 folhas de rescisão. A primeira fábrica vem com a fundação e já funciona.

**Contrato:** preço e quantidade fixos por 6 meses, entre a indústria e o varejo ou a construtora, com o preço a até 30% do de mercado. Entrega faltando paga multa de 20% do que faltou; romper paga 20% de tudo o que falta entregar. Exemplo: 500 unidades a R$ 40 com 4 meses pela frente dão R$ 16.000 de multa. O fornecedor do computador cobra 8% a mais que o preço médio e nunca falta.

**Calibração** em `scripts/calibrate_companies.py`: 200 futuros de 10 anos por setor, em processos paralelos, com os futuros de ajuste separados dos de conferência.

**Aceite:** o exemplo fecha ao centavo; em todo mês, o lucro menos a retirada é a variação do patrimônio; a empresa bem cuidada rende de 15% a 25% ao ano sobre o capital em economia normal e tem prejuízo na recessão do setor dela; nenhum plano fixo (preço no chão, preço no teto, qualidade zero, só fábrica) vence o cuidadoso em mais da metade dos futuros; dois amigos combinando contrato não ganham mais que comprando do computador além da margem do fornecedor; o resultado da calibração, com o tamanho da amostra, vai no PR.

**Frente:** nuvem. Branch `web/company-engine`, a partir de `web/api-types`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f497"></a>
**F497 — Nota de risco e preço do dia da debênture.** Serve N41.

As contas da debênture em funções puras, sem banco de dados, em `backend/features/debentures/`: `rules.py`, `grade.py`, `price.py` e `default.py`.

**Nota da empresa da bolsa.** O jogo não tem o balanço das empresas reais, então a nota lê o preço da ação, na linha do modelo de Merton: a oscilação anual dos últimos 12 meses mais a queda desde o pico de 12 meses. Até 30, AAA; 40, AA; 55, A; 75, BBB; 100, BB; 125, B; acima, CCC. Exemplo: oscilação de 30% e ação 15% abaixo do pico somam 45, nota A; oscilação de 70% e queda de 60% somam 130, nota CCC. A oscilação sai de `core/volatility.py`, e a nota se refaz na virada do mês. Ação com menos de 6 meses de preço não tem nota nem emite.

**Nota da empresa de jogador**, pelo balanço: quantas vezes o lucro operacional de 12 meses paga os juros. A partir de 8, AAA; 6, AA; 4, A; 2,5, BBB; 1,5, BB; 1, B; abaixo, CCC. Com menos de 12 meses de vida, dívida sobre patrimônio: até 0,25, A; 0,5, BBB; 1, BB; acima, B. Sem dívida, usa a dívida que ela está para emitir.

**Taxas.** Adicional ao ano sobre o CDI: AAA 0,5%, AA 0,9%, A 1,5%, BBB 2,5%, BB 3,5%, B 4,8%, CCC 6%. A incentivada paga IPCA mais a taxa do Tesouro IPCA de prazo parecido mais 60% do adicional da nota. O adicional do CDI se compõe com ele: `(1 + CDI) × (1 + adicional) − 1`.

**Preço do dia:** valor na curva vezes `((1 + taxa da compra) ÷ (1 + taxa de hoje))^(dias úteis ÷ 252)`, a mesma conta de `mark_factor` em `fixed_income/treasury.py`. Exemplo: R$ 10.000 a CDI + 1,5%, com 504 dias úteis pela frente e a nota caindo de A para CCC, valem R$ 9.168,96.

**Calote:** só nota CCC, com chance de 2% ao mês na economia normal e até 5% na recessão, pela mesma força de recessão de `banks/day.py`. O acordo paga de 10% a 70%, com média de 40%. O sorteio recebe a semente da partida, o emissor e o mês, então refazer o mês dá o mesmo resultado.

**Emissões do mês:** 3, entre as ações da partida com nota de AAA a B, sem repetir emissor com título em aberto nos últimos 12 meses; prazo de 2 a 5 anos; volume entre 5% e 15% do que a sala aportou, dividido entre elas. Incentivada só em energia, saneamento e transporte, pelos setores que a base já guarda.

**Calibração** em `scripts/calibrate_debentures.py`, em futuros gerados: quantas empresas ficam em cada nota, quanto tempo entre a primeira queda de nota e o calote, e quanto rende uma carteira de cada nota já com os calotes.

**Aceite:** os exemplos fecham ao centavo; cada limite de nota tem teste dos dois lados; empresa fora de CCC nunca dá calote; em economia normal, a carteira de nota B rende mais que a AAA, e na recessão, menos; o resultado da calibração, com o tamanho da amostra, vai no PR.

**Frente:** nuvem. Branch `web/debenture-engine`, a partir de `web/api-types`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f498"></a>
**F498 — Debêntures na documentação.** Serve N41.

Duas páginas, no molde das de bancos: `docs/docs/como-funciona/debentures.md` (o conceito, com fonte e data-base) e `docs/docs/como-usar/debentures.md` (comprar, vender e o que fazer num calote).

**O conceito cobre:** o que é emprestar para uma empresa e por que paga mais que um CDB; a diferença entre a comum e a incentivada; a nota de risco e a leitura dela com um exemplo; por que o preço cai quando a nota piora; o calote, a recuperação judicial e o que o credor recebe; a falta de FGC.

**Fontes a conferir e citar com link e data-base:** Lei 6.404/1976 (debêntures), Lei 12.431/2011 (incentivadas e a isenção para pessoa física), Lei 11.101/2005 (recuperação judicial e falência), a tabela regressiva do IR e a regra do IOF para debênture, o regulamento do FGC, e uma fonte para a taxa média de recuperação de crédito.

**O que é do jogo, dito como simplificação:** a nota sai do preço da ação, porque o jogo não tem o balanço das empresas; o calote de uma empresa real é ficção da partida; a recuperação sai em 12 meses.

As regras e os números vêm de "Nota de risco e preço do dia da debênture".

**Aceite:** `pnpm --dir docs build` passa; toda regra real tem fonte com link e data-base; os exemplos batem com as contas.

**Frente:** nuvem. Branch `web/debenture-docs`, a partir de `expansao-empresas`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f499"></a>
**F499 — Telas das debêntures e a nota na página da ação.** Serve N41 e N15.

**O que o jogador vê.**
- **Renda fixa:** uma área "Debêntures" com as ofertas (empresa, nota, taxa, prazo, isenta ou não, quanto resta) e o aviso de que não há FGC; a compra com a prévia até o vencimento.
- **Em carteira:** cada título com a nota da compra e a de hoje, quanto rende se levado ao fim e quanto vale se vendido hoje; a venda com a prévia.
- **Calote:** um cartão com quanto a empresa devia e a escolha, com os dois lados em reais: "Receber R$ 2.000 agora" ou "Esperar até 12/03/2021: entre R$ 1.000 e R$ 7.000". Não escolher é esperar, e a tela diz até quando a oferta vale.
- **Página da ação:** a nota da empresa, com a dica ⓘ que explica como se lê ("a ação oscila 30% ao ano e está 15% abaixo do pico: nota A") e o histórico mensal.

**Como.** `frontend/features/debentures/`, no molde de `features/fixed-income` e `features/treasury`. Dado em tempo real pelo aviso `debentures_update`, com `setQueryData`. A nota é um componente só, para as telas da empresa usarem depois. Nota e preço do dia ganham descrição curta e dica, para quem nunca viu os termos.

**Em aberto:** só a disposição na tela. Vale a sugestão de quem implementar, com foto em 1920 e em 1366×768 no PR.

**Aceite:** testes com ofertas, título desvalorizado, calote com e sem oferta à vista e lista vazia; nada passa da borda em 1366×768.

**Frente:** nuvem. Branch `web/debenture-screens`, a partir de `web/api-types`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f500"></a>
**F500 — Telas da empresa e a expansão no lobby.** Serve N23, N41 e N15.

**O que o jogador vê.**
- **Lobby, presets e menu:** a expansão Empresas, com cor oliva `#4d6b0f`, no molde do Banco em `shared/lib/expansions.ts`, `index.css` e nas variantes dos componentes, mais a regra "Bots fundam empresas", de 0 a 3.
- **Lista:** as empresas da sala com setor, dono e fatia, e o botão de fundar.
- **Fundar:** a escolha do setor diz o que mexe com cada um ("Vende menos quando o desemprego sobe"), quanto custa a fábrica e como está o setor hoje.
- **A empresa, em três abas:** Visão geral (lucro do mês, caixa, estoque, fatia do mercado e o que está segurando a venda: procura, fábrica ou caixa); Operação (preço, produção, qualidade e fábricas, cada um com a prévia do servidor antes de salvar, e o aviso de que vale no mês seguinte); Resultado (a conta do mês linha a linha, da receita ao lucro, e o histórico).
- **Avisos:** caixa para menos de 3 meses e fábrica parada.
- Quem não é o dono vê a visão pública, sem as decisões.

**Como.** `frontend/features/companies/`, no molde de `features/banks/`. O lucro e o caixa aparecem juntos com uma dica ⓘ que explica por que são diferentes: o estoque parado e o desgaste da fábrica. Dado em tempo real pelos avisos `companies_list_update` e `company_update:{id}`.

**Em aberto:** a disposição das telas e o ícone da expansão. O PR traz 3 ícones de biblioteca (Lucide, `@lucide/lab` ou Iconify) numa imagem, longe da maleta de Profissão e do cofre do Banco, e já usa o preferido.

**Aceite:** testes de fundar, mudar o plano, abrir e fechar fábrica, visão de quem não é dono e empresa quebrada; foto de cada aba em 1920 e em 1366×768 no PR, sem nada passar da borda.

**Frente:** nuvem. Branch `web/company-screens`, a partir de `web/api-types`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f501"></a>
**F501 — Telas dos contratos entre empresas.** Serve N23 e N41.

A aba Contratos da empresa, para a indústria, o varejo e a construtora. A exportadora não tem a aba.

**O que o jogador vê.**
- Os contratos em vigor: com quem, preço, quantidade, meses que faltam, e quanto ele ganha ou perde hoje perto do preço de mercado.
- As propostas recebidas, com aceitar e recusar, e as enviadas.
- Propor: escolher a empresa da sala, o preço dentro da faixa e a quantidade, com a comparação ao fornecedor do computador ("você economiza R$ 1.600 por mês").
- Romper: o diálogo mostra a multa em reais antes de confirmar.
- Sem empresa compatível na sala, a tela diz que o fornecedor do computador atende e quanto cobra.

**Como.** Em `frontend/features/companies/`, com o aviso `company_contracts_update:{id}`. A proposta recebida também aparece nas pendências, no molde do convite de assembleia.

**Em aberto:** só a disposição. Foto em 1920 e em 1366×768 no PR.

**Aceite:** testes de propor, aceitar, recusar e romper; preço fora da faixa trava o botão com o motivo.

**Frente:** nuvem. Branch `web/company-contracts`, a partir de `web/company-screens`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f502"></a>
**F502 — Ações, dívida e quebra na tela da empresa.** Serve N23 e N41.

**O que o jogador vê.**
- **Aba Ações:** abrir o capital, emitir, recomprar, acionistas e assembleia, com os componentes de `frontend/features/ventures/`, como na aba do banco.
- **Aba Dívida:** a nota da empresa, quanto deve, quanto ainda pode dever e as debêntures em aberto; emitir, com a prévia do juro por mês e da nota depois da emissão.
- **Dívida ou sócios:** quem vai captar vê os dois lados na mesma tela: a dívida custa um juro fixo e vence; os sócios ficam com parte do lucro e do voto.
- **Empresa quebrada:** o que aconteceu, quanto os credores receberam e quando dá para fundar outra.

**Em aberto:** só a disposição. Foto em 1920 e em 1366×768 no PR.

**Aceite:** testes de abrir o capital, emitir dívida no limite e acima dele, e empresa quebrada vista pelo dono e por um credor.

**Frente:** nuvem. Branch `web/company-capital`, a partir de `web/company-screens`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f503"></a>
**F503 — Ranking por setor e conquistas das empresas.** Serve N23 e N15.

**Ranking.** Um por setor, pela fatia do mercado no último mês, com os concorrentes do computador divididos em nomes fictícios. Função pura em `backend/features/companies/ranking.py`, no molde de `banks/ranking.py`, e o quadro na página da lista.

**Conquistas**, no catálogo e no avaliador (`backend/features/achievements/`), com a categoria da expansão:
- fundar a primeira empresa;
- liderar um setor por 12 meses seguidos;
- fechar no lucro um ano com recessão;
- quitar uma debênture da própria empresa no vencimento.

**O que fica para a base.** Os valores do enum das conquistas moram no Postgres e entram em "Base da 5.5: tabelas e migration". O PR deste card lista os identificadores escolhidos, e a parte que depende deles fica num commit separado.

**Em aberto:** nomes e ícones das quatro. O PR usa a sugestão de quem implementar, com ícones de biblioteca que não se repetem no catálogo.

**Aceite:** as fatias de cada setor somam 100%; cada conquista sai no caso exato e não sai logo abaixo dele; a página do catálogo na docs com as contagens novas.

**Frente:** nuvem. Branch `web/company-ranking`, a partir de `web/company-engine`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f504"></a>
**F504 — Decisão do bot empresário e as empresas na documentação.** Serve N8, N23 e N41.

**O bot.** A decisão do mês como função pura, em `backend/features/companies/manager.py`, no molde de `banks/banker.py`: recebe o balanço, o mês fechado e o setor, e devolve o plano, abrir ou fechar fábrica, emitir dívida e abrir o capital. Três estilos: o que briga por preço, o que aposta em qualidade e o cauteloso. Segura caixa quando o setor piora, produz menos quando o estoque sobe e só abre fábrica com a atual cheia. Num contrato de fornecimento, aceita o que sai melhor que o fornecedor do computador.

**Calibração** pelo script da conta da empresa, com os três estilos no mesmo setor e os futuros de conferência separados dos de ajuste.

**Docs:** `docs/docs/como-funciona/empresas.md` (preço, custo, estoque, lucro e caixa, dívida ou sócios, com exemplos em reais, fonte e data-base) e `docs/docs/como-usar/empresas.md` (fundar, operar, contratos, captar, quebrar). A regra que existe só para equilibrar o jogo fica numa seção própria.

**Aceite:** nos futuros de conferência, a empresa do bot rende de 15% a 25% ao ano em economia normal e sobrevive à maioria das recessões, com o tamanho da amostra registrado; nenhum estilo vence os outros dois em mais de 60% dos futuros; `pnpm --dir docs build` passa.

**Frente:** nuvem. Branch `web/company-manager`, a partir de `web/company-engine`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f505"></a>
**F505 — Base da 5.5: tabelas e migration.** Serve N23 e N41.

Reúne num card só o que toca o banco de dados, para as frentes seguintes acrescentarem código e não migration.

**Tabelas:** as debêntures com emissor, tipo, nota na emissão, adicional e volume; os créditos de calote com a oferta à vista e o dia do acerto; a nota mensal de cada empresa da bolsa; as empresas de jogador como subtipo de `ventures`, com o plano e o balanço; os meses fechados; as fábricas; os contratos entre empresas.

**Enums do Postgres:** `player_kind` e classe de ativo da empresa, o tipo de renda fixa da debênture, os lançamentos de caixa das duas partes e as conquistas novas (primeira empresa, líder do setor, ano de recessão sem prejuízo e debênture quitada).

**Aceite:** a migration sobe sobre o banco da 5.4 e sobre um banco vazio, e os dois terminam com o mesmo schema; a partida salva da 5.4 abre igual.

<a id="f506"></a>
**F506 — Calote da debênture, escolha do credor e bots na compra.** Serve N41.

**Decidido.**
- **O calote avisa antes:** só empresa em CCC pode dar calote, com chance mensal que cresce na recessão. A nota cai antes, o título desvaloriza, e o jogador decide vender com perda ou segurar.
- **Depois do calote, o credor escolhe:** 20% do valor na hora, numa oferta que vale 1 mês, ou esperar 12 meses pelo acordo, que paga de 10% a 70%, com média de 40%. Exemplo: R$ 10 mil viram R$ 2 mil hoje ou algo entre R$ 1 mil e R$ 7 mil em um ano. Sem FGC.
- Os bots compram até 20% de cada emissão, só de nota BBB para cima, e vendem quando a nota passa disso. A gestora entra no calote como qualquer credor.

**Plano.** O sorteio na virada do mês, com a semente da partida; o crédito no molde de `banks/estate.py`; a mesa dos bots no molde de `BotDesk`; manchetes de nota rebaixada e de calote no jornal, deixando claro que é um acontecimento da partida; aviso a quem tem o título.

**Aceite:** a oferta à vista paga 20% exatos e some depois do prazo; o acordo sai no dia certo; fechar e abrir a partida no meio da espera dá o mesmo resultado; a soma do dinheiro fecha; o bot não passa de 20%.

<a id="f507"></a>
**F507 — Contratos de fornecimento entre empresas.** Serve N23 e N41.

A indústria de um amigo pode abastecer o varejo ou a construtora de outro, e um passa a depender do outro.

**Decidido.**
- Um propõe preço e quantidade por mês, o outro aceita ou recusa, e o contrato prende os dois por 6 meses. Qualquer lado pode propor.
- Preço fixo: se o mercado sobe de R$ 40 para R$ 46, o comprador ganhou a aposta.
- Quem não entrega paga 20% do que faltou; quem rompe paga 20% de tudo o que falta entregar.
- O preço fica a até 30% do de mercado, para ninguém passar dinheiro ao amigo vendendo quase de graça.
- O fornecedor do computador cobra um pouco mais e nunca falta. Se o fornecedor quebra, o contrato acaba sem multa paga, e o comprador vai para ele no mês seguinte.
- A indústria entrega primeiro os contratos e vende o resto no mercado.

**Plano.** O contrato vive no livro da empresa, com a conta de `companies/supply.py`; a proposta entra nas pendências de quem recebe; as indústrias fecham o mês antes dos compradores, para a entrega do mês já contar.

**Aceite:** a soma do dinheiro entre as duas empresas fecha em entrega, falta, rompimento e quebra; proposta fora da faixa de preço é recusada; fechar e abrir a partida no meio do contrato dá o mesmo resultado.

<a id="f508"></a>
**F508 — Empresa emite debênture e pode quebrar devendo.** Serve N23 e N41.

A outra forma de crescer: dever, em vez de dividir a empresa.

**Decidido.**
- O dono escolhe o volume e o prazo, de 2 a 5 anos; o adicional sobre o CDI sai da nota, que vem do balanço. A dívida vai até 2 vezes o patrimônio, e empresa em CCC não emite.
- Compram os jogadores, os bots e as gestoras. O dono e a gestora que ele administra não compram.
- Sem caixa para o juro ou o vencimento, a empresa quebra: as fábricas e o estoque são liquidados, e o que render vai para os credores na proporção do que cada um tem a receber, sem sorteio.
- O dono perde o capital e fica 6 meses sem fundar outra, como no banco e na gestora.

**Plano.** A empresa entra no registro de emissores da renda fixa; o rateio usa o crédito de calote da debênture; a quebra segue `ventures/bankruptcy.py`.

**Aceite:** com R$ 100 mil devidos e R$ 40 mil de liquidação, quem tem R$ 10 mil recebe R$ 4 mil; a compra pelo dono é recusada; a soma do dinheiro fecha; passar do limite de dívida é recusado com o motivo.

<a id="f509"></a>
**F509 — Ações da empresa na bolsa e assembleia.** Serve N23 e N41.

**Decidido.**
- O dono abre o capital e emite ações novas para crescer sem dívida. O preço disso é dividir o lucro e, talvez, o comando: em assembleia, os votos trocam o controlador.
- De fora da sala compram os mesmos investidores do público das gestoras e dos bancos, com o mesmo dinheiro.
- A ação vale o patrimônio por ação com o prêmio que o banco já usa: duas vezes a distância entre o ROE (o lucro de 12 meses sobre o patrimônio) e a SELIC, até 20% para cima ou para baixo. Patrimônio de R$ 100, ROE de 20% e SELIC de 12% dão R$ 116.

**Plano.** A empresa completa o contrato da parte comum: preço de referência, dividendo pela parcela que o dono distribui e a pauta de trocar o comando. O prêmio de `banks/shares.py` sobe para `ventures/`, com uma definição só.

**Aceite:** os testes da parte comum passam para a empresa listada; o dinheiro de uma emissão entra no caixa no mesmo dia; a troca de comando passa as decisões ao novo dono.

---

## 🚫 Descartado

> Nenhum item neste status.
