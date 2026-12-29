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
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397), [F504](#f504), [F510](#f510), [F514](#f514) | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | — | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F499](#f499), [F500](#f500), [F503](#f503), [F511](#f511), [F530](#f530), [F534](#f534), [F539](#f539), [F540](#f540), [F544](#f544), [F545](#f545), [F546](#f546), [F547](#f547), [F554](#f554) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F454](#f454), [F500](#f500), [F501](#f501), [F502](#f502), [F503](#f503), [F504](#f504), [F505](#f505), [F507](#f507), [F508](#f508), [F509](#f509), [F510](#f510), [F511](#f511), [F513](#f513), [F514](#f514), [F515](#f515), [F516](#f516), [F517](#f517), [F544](#f544), [F545](#f545), [F546](#f546), [F549](#f549), [F550](#f550), [F551](#f551), [F552](#f552), [F553](#f553), [F554](#f554) | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | — | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | — | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | — | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F284](#f284), [F528](#f528), [F529](#f529), [F548](#f548) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F454](#f454), [F455](#f455), [F499](#f499), [F500](#f500), [F501](#f501), [F502](#f502), [F504](#f504), [F505](#f505), [F506](#f506), [F507](#f507), [F508](#f508), [F509](#f509), [F512](#f512), [F513](#f513), [F515](#f515), [F516](#f516), [F517](#f517), [F518](#f518), [F519](#f519), [F536](#f536), [F547](#f547), [F548](#f548), [F549](#f549), [F550](#f550), [F551](#f551), [F552](#f552), [F553](#f553), [F555](#f555) | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F396](#f396), [F526](#f526), [F535](#f535), [F543](#f543) | — | — | — |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M34 · 5.6 | — | Médio | Médio | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M34 · 5.6 | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.6 | — | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.6 | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.6 | — | — | — | 🔍 |
| [**F511**](#f511) | Feature | Mapa da empresa que cresce com ela | M35 · 5.7 | — | — | — | 🔍 |
| [**F512**](#f512) | Feature | Procura de fora que varia para a exportadora | — | — | — | — | 🔍 |
| [**F544**](#f544) | Melhoria | Ofertas públicas de gestora, banco e empresa | M33 · 5.5 | — | Médio | Excelente | ⏳ |
| [**F545**](#f545) | Melhoria | Meus negócios na barra lateral e cards de fundar | M33 · 5.5 | — | Alto | Bom | ⏳ |
| [**F546**](#f546) | Melhoria | Preparação do lobby com gestora, banco e empresa | M33 · 5.5 | — | Médio | Bom | ⏳ |
| [**F547**](#f547) | Melhoria | Renda fixa numa lista só, com as debêntures | M33 · 5.5 | — | Médio | Bom | ⏳ |
| [**F548**](#f548) | Feature | Impostos do presidente que chegam à empresa e ao banco do jogador | M34 · 5.6 | — | Médio | Bom | ⏳ |
| [**F549**](#f549) | Feature | Setor novo: fazenda | M35 · 5.7 | — | — | — | 🔍 |
| [**F550**](#f550) | Feature | Crédito do banco para a construtora e a fazenda | M35 · 5.7 | — | — | — | 🔍 |
| [**F551**](#f551) | Feature | Setor novo: tecnologia | M35 · 5.7 | — | — | — | 🔍 |
| [**F552**](#f552) | Feature | Setor novo: hardware | M35 · 5.7 | — | — | — | 🔍 |
| [**F553**](#f553) | Feature | Setor novo: energia | M35 · 5.7 | — | — | — | 🔍 |
| [**F554**](#f554) | Melhoria | Página da empresa no molde do banco, e a nota de risco com um selo só | M33 · 5.5 | — | Médio | Bom | ⏳ |

<details>
<summary><strong>Concluído / decidido / descartado (77 itens — clique pra expandir)</strong></summary>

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
| **D19** | — | O eleitorado são grupos, cada um com apoio e rejeição por partido | — | [F176](#f176), [F529](#f529) | — | — | ✅ |
| **D20** | — | A economia da partida é a história mais o desvio que o governo causa | — | — | — | — | ✅ |
| **D21** | — | O jogo ensina a jogar, a docs explica o modelo | — | — | — | — | ✅ |
| **D22** | — | O k do impacto de preço fica sem teto, avisa acima de 0,10, e o impacto vale só do pregão seguinte | — | — | — | — | ✅ |
| **D23** | — | A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia | — | — | — | — | ✅ |
| **D24** | — | Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos | — | — | — | — | ✅ |
| **D25** | — | Uma versão maior junta todas as quebras e remove a retrocompatibilidade | — | — | — | — | ✅ |
| **D26** | — | O gerador sempre gera um futuro plausível | — | — | — | — | ✅ |
| **D27** | — | A dica lê o número, o Como jogar ensina o conceito | — | — | — | — | ✅ |
| **D28** | — | O ensino tem quatro camadas, e o que se ensina decide a camada | — | — | — | — | ✅ |
| **D29** | — | Cada conceito real é explicado com a fonte e a data-base | — | [F455](#f455), [F499](#f499), [F504](#f504), [F506](#f506), [F518](#f518), [F519](#f519) | — | — | ✅ |
| **D30** | — | A rota declara a permissão, e o papel é um conjunto de permissões | — | — | — | — | ✅ |
| **D31** | — | Gestora, banco e empresa são a mesma entidade de jogador, com regras próprias por cima | — | [F454](#f454), [F500](#f500), [F501](#f501), [F502](#f502), [F503](#f503), [F504](#f504), [F505](#f505), [F507](#f507), [F508](#f508), [F509](#f509), [F510](#f510), [F511](#f511), [F513](#f513), [F514](#f514), [F515](#f515), [F516](#f516), [F517](#f517), [F523](#f523), [F542](#f542), [F544](#f544), [F545](#f545), [F546](#f546), [F549](#f549), [F550](#f550), [F551](#f551), [F552](#f552), [F553](#f553), [F554](#f554) | — | — | ✅ |
| **D32** | — | A nota de risco da empresa da bolsa sai do preço da ação, e o calote avisa antes | — | [F455](#f455), [F499](#f499), [F506](#f506), [F508](#f508), [F513](#f513), [F515](#f515), [F518](#f518), [F519](#f519) | — | — | ✅ |
| [**F454**](#f454) | Feature | Expansão Empresas: fundar e operar uma empresa | M33 · 5.5 | — | — | — | ✅ |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | M33 · 5.5 | — | — | — | ✅ |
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
| [**F510**](#f510) | Feature | Bots que fundam empresas | M33 · 5.5 | — | — | — | ✅ |
| [**F513**](#f513) | Feature | Investidores de fora compram a dívida da empresa | M33 · 5.5 | — | — | — | ✅ |
| [**F514**](#f514) | Melhoria | Bot empresário recalibrado | M33 · 5.5 | — | — | — | ✅ |
| [**F515**](#f515) | Melhoria | Acabamento da dívida das empresas | M33 · 5.5 | — | — | — | ✅ |
| [**F516**](#f516) | Manutenção | Tipos da API de debêntures e empresas | M33 · 5.5 | — | — | — | ✅ |
| [**F517**](#f517) | Feature | Conta da empresa: produção, mercado e estoque | M33 · 5.5 | — | — | — | ✅ |
| [**F518**](#f518) | Feature | Nota de risco e preço do dia da debênture | M33 · 5.5 | — | — | — | ✅ |
| [**F519**](#f519) | Docs | Debêntures na documentação | M33 · 5.5 | — | — | — | ✅ |
| [**F520**](#f520) | Correção | Fim da partida gravado inteiro ou não gravado | M33 · 5.5 | — | — | — | ✅ |
| [**F521**](#f521) | Correção | Consertos pequenos da varredura do backend | M33 · 5.5 | — | — | — | ✅ |
| [**F522**](#f522) | Correção | Falha no meio de uma operação não deixa rastro | M33 · 5.5 | — | — | — | ✅ |
| [**F523**](#f523) | Manutenção | Gestora, banco e empresa sem código repetido | M33 · 5.5 | — | — | — | ✅ |
| [**F524**](#f524) | Manutenção | Manutenções pequenas da varredura do backend | M33 · 5.5 | — | — | — | ✅ |
| [**F525**](#f525) | Manutenção | yfinance atualizado, sem a trava do curl-cffi | — | — | — | — | 🚫 |
| [**F526**](#f526) | Correção | Ordem limitada devolve a reserva quando falha | M33 · 5.5 | — | — | — | ✅ |
| [**F527**](#f527) | Correção | Conquistas de operação contam transferência e fusão | M33 · 5.5 | — | — | — | ✅ |
| [**F528**](#f528) | Correção | Ações do governo na estatal acompanham o desdobramento | M33 · 5.5 | — | — | — | ✅ |
| [**F529**](#f529) | Correção | Pesquisa eleitoral com um número só | M33 · 5.5 | — | — | — | ✅ |
| [**F530**](#f530) | Correção | Botões e telas que respondem com a partida rápida | M33 · 5.5 | — | — | — | ✅ |
| [**F531**](#f531) | Correção | Consertos pequenos da varredura do frontend | M33 · 5.5 | — | — | — | ✅ |
| [**F532**](#f532) | Performance | Barra lateral sem a carteira inteira | M33 · 5.5 | — | — | — | ✅ |
| [**F533**](#f533) | Manutenção | Manutenções pequenas da varredura do frontend | M33 · 5.5 | — | — | — | ✅ |
| [**F534**](#f534) | Correção | Cotações que acompanham o pregão sem recarregar | M33 · 5.5 | — | — | — | ✅ |
| [**F535**](#f535) | Correção | Preço combinado da opção parado na escolha | M33 · 5.5 | — | — | — | ✅ |
| [**F536**](#f536) | Correção | Alíquota do imposto lida do servidor | M33 · 5.5 | — | — | — | ✅ |
| [**F537**](#f537) | Performance | Carteira montada só para a tela que a mostra | M33 · 5.5 | — | — | — | ✅ |
| [**F538**](#f538) | Manutenção | Números de regra no texto vindos da regra | M33 · 5.5 | — | — | — | ✅ |
| [**F539**](#f539) | Manutenção | Peças comuns das boletas de ação, opção e futuro | M33 · 5.5 | — | — | — | ✅ |
| [**F540**](#f540) | Manutenção | Campo de valor único na renda fixa, no Tesouro e na debênture | M33 · 5.5 | — | — | — | ✅ |
| [**F541**](#f541) | Manutenção | Edição do bot num lugar só | M33 · 5.5 | — | — | — | ✅ |
| [**F542**](#f542) | Manutenção | Ações de banco e de empresa na mesma base | M33 · 5.5 | — | — | — | ✅ |
| [**F543**](#f543) | Correção | Ordens que travam o livro ou falham no meio | M33 · 5.5 | — | — | — | ✅ |
| [**F555**](#f555) | Manutenção | Comandos de nota e de calote no console do modo debug | M33 · 5.5 | — | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.5 — Expansão Empresas e crédito privado (M33)

> **Objetivo:** Dá para emprestar para uma empresa da bolsa comprando a debênture dela, que paga mais que um CDB e pode levar calote; e criar a própria empresa, que produz de verdade, captar com dívida ou com sócios e levá-la à bolsa.
>
> **Serve:** N23, N41
>
> **Progresso:** 45/50 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F516**](#f516) | Manutenção | Tipos da API de debêntures e empresas | — | ✅ Concluído |
| 2 | [**F505**](#f505) | Manutenção | Base da 5.5: tabelas e migration | — | ✅ Concluído |
| 3 | [**F517**](#f517) | Feature | Conta da empresa: produção, mercado e estoque | — | ✅ Concluído |
| 4 | [**F518**](#f518) | Feature | Nota de risco e preço do dia da debênture | — | ✅ Concluído |
| 5 | [**F519**](#f519) | Docs | Debêntures na documentação | — | ✅ Concluído |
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
| 18 | [**F514**](#f514) | Melhoria | Bot empresário recalibrado | — | ✅ Concluído |
| 19 | [**F510**](#f510) | Feature | Bots que fundam empresas | — | ✅ Concluído |
| 20 | [**F513**](#f513) | Feature | Investidores de fora compram a dívida da empresa | — | ✅ Concluído |
| 21 | [**F515**](#f515) | Melhoria | Acabamento da dívida das empresas | — | ✅ Concluído |
| 22 | [**F520**](#f520) | Correção | Fim da partida gravado inteiro ou não gravado | — | ✅ Concluído |
| 23 | [**F521**](#f521) | Correção | Consertos pequenos da varredura do backend | — | ✅ Concluído |
| 24 | [**F523**](#f523) | Manutenção | Gestora, banco e empresa sem código repetido | — | ✅ Concluído |
| 25 | [**F522**](#f522) | Correção | Falha no meio de uma operação não deixa rastro | — | ✅ Concluído |
| 26 | [**F526**](#f526) | Correção | Ordem limitada devolve a reserva quando falha | — | ✅ Concluído |
| 27 | [**F527**](#f527) | Correção | Conquistas de operação contam transferência e fusão | — | ✅ Concluído |
| 28 | [**F524**](#f524) | Manutenção | Manutenções pequenas da varredura do backend | — | ✅ Concluído |
| 29 | [**F528**](#f528) | Correção | Ações do governo na estatal acompanham o desdobramento | — | ✅ Concluído |
| 30 | [**F529**](#f529) | Correção | Pesquisa eleitoral com um número só | — | ✅ Concluído |
| 31 | [**F530**](#f530) | Correção | Botões e telas que respondem com a partida rápida | — | ✅ Concluído |
| 32 | [**F531**](#f531) | Correção | Consertos pequenos da varredura do frontend | — | ✅ Concluído |
| 33 | [**F532**](#f532) | Performance | Barra lateral sem a carteira inteira | — | ✅ Concluído |
| 34 | [**F533**](#f533) | Manutenção | Manutenções pequenas da varredura do frontend | — | ✅ Concluído |
| 35 | [**F534**](#f534) | Correção | Cotações que acompanham o pregão sem recarregar | — | ✅ Concluído |
| 36 | [**F535**](#f535) | Correção | Preço combinado da opção parado na escolha | — | ✅ Concluído |
| 37 | [**F536**](#f536) | Correção | Alíquota do imposto lida do servidor | — | ✅ Concluído |
| 38 | [**F537**](#f537) | Performance | Carteira montada só para a tela que a mostra | — | ✅ Concluído |
| 39 | [**F538**](#f538) | Manutenção | Números de regra no texto vindos da regra | — | ✅ Concluído |
| 40 | [**F539**](#f539) | Manutenção | Peças comuns das boletas de ação, opção e futuro | — | ✅ Concluído |
| 41 | [**F540**](#f540) | Manutenção | Campo de valor único na renda fixa, no Tesouro e na debênture | — | ✅ Concluído |
| 42 | [**F541**](#f541) | Manutenção | Edição do bot num lugar só | — | ✅ Concluído |
| 43 | [**F542**](#f542) | Manutenção | Ações de banco e de empresa na mesma base | — | ✅ Concluído |
| 44 | [**F543**](#f543) | Correção | Ordens que travam o livro ou falham no meio | — | ✅ Concluído |
| 45 | [**F544**](#f544) | Melhoria | Ofertas públicas de gestora, banco e empresa | — | ⏳ Pendente |
| 46 | [**F545**](#f545) | Melhoria | Meus negócios na barra lateral e cards de fundar | — | ⏳ Pendente |
| 47 | [**F546**](#f546) | Melhoria | Preparação do lobby com gestora, banco e empresa | — | ⏳ Pendente |
| 48 | [**F547**](#f547) | Melhoria | Renda fixa numa lista só, com as debêntures | — | ⏳ Pendente |
| 49 | [**F554**](#f554) | Melhoria | Página da empresa no molde do banco, e a nota de risco com um selo só | — | ⏳ Pendente |
| 50 | [**F555**](#f555) | Manutenção | Comandos de nota e de calote no console do modo debug | — | ✅ Concluído |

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
| 2 | [**F511**](#f511) | Feature | Mapa da empresa que cresce com ela | [F454](#f454) | 🔍 Em avaliação |
| 3 | [**F550**](#f550) | Feature | Crédito do banco para a construtora e a fazenda | [F549](#f549) | 🔍 Em avaliação |
| 4 | [**F551**](#f551) | Feature | Setor novo: tecnologia | — | 🔍 Em avaliação |
| 5 | [**F552**](#f552) | Feature | Setor novo: hardware | — | 🔍 Em avaliação |
| 6 | [**F553**](#f553) | Feature | Setor novo: energia | — | 🔍 Em avaliação |

### Sem versão

> Os itens ⏳ e 🔍 que ainda não entraram em nenhuma versão, do que mais destrava trabalho para o que menos ("Destrava" é quantos itens em aberto esperam por aquele). É daqui que sai a próxima versão; os 💤 ficam só no kanban.

| ID | Tipo | Resumo | Serve | Depende de | Destrava | Status |
| --- | --- | --- | --- | --- | --- | --- |
| [**F512**](#f512) | Feature | Procura de fora que varia para a exportadora | N41 | [F454](#f454) | 0 | 🔍 Em avaliação |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F544**](#f544) | Melhoria | Ofertas públicas de gestora, banco e empresa | M33 · 5.5 · 45º | 0 | Médio | Excelente | ⏳ |
| [**F545**](#f545) | Melhoria | Meus negócios na barra lateral e cards de fundar | M33 · 5.5 · 46º | 0 | Alto | Bom | ⏳ |
| [**F546**](#f546) | Melhoria | Preparação do lobby com gestora, banco e empresa | M33 · 5.5 · 47º | 0 | Médio | Bom | ⏳ |
| [**F547**](#f547) | Melhoria | Renda fixa numa lista só, com as debêntures | M33 · 5.5 · 48º | 0 | Médio | Bom | ⏳ |
| [**F554**](#f554) | Melhoria | Página da empresa no molde do banco, e a nota de risco com um selo só | M33 · 5.5 · 49º | 0 | Médio | Bom | ⏳ |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.6 · 1º | 0 | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.6 · 2º | 0 | — | — | 🔍 |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.6 · 3º | 0 | — | — | 🔍 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M34 · 5.6 · 4º | 0 | Alto | Médio | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M34 · 5.6 · 5º | 0 | Médio | Médio | ⏳ |
| [**F548**](#f548) | Feature | Impostos do presidente que chegam à empresa e ao banco do jogador | M34 · 5.6 · 6º | 0 | Médio | Bom | ⏳ |
| [**F549**](#f549) | Feature | Setor novo: fazenda | M35 · 5.7 · 1º | 1 | — | — | 🔍 |
| [**F511**](#f511) | Feature | Mapa da empresa que cresce com ela | M35 · 5.7 · 2º | 0 | — | — | 🔍 |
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
| **F544** | Melhoria | Ofertas públicas de gestora, banco e empresa | N23, N15 | D31 | M33 · 5.5 | — | Médio | Baixo | Alto | Excelente |
| **F545** | Melhoria | Meus negócios na barra lateral e cards de fundar | N23, N15 | D31 | M33 · 5.5 | — | Alto | Médio | Alto | Bom |
| **F546** | Melhoria | Preparação do lobby com gestora, banco e empresa | N23, N15 | D31 | M33 · 5.5 | — | Médio | Médio | Médio | Bom |
| **F547** | Melhoria | Renda fixa numa lista só, com as debêntures | N15, N41 | — | M33 · 5.5 | — | Médio | Médio | Alto | Bom |
| **F548** | Feature | Impostos do presidente que chegam à empresa e ao banco do jogador | N34, N41 | — | M34 · 5.6 | — | Médio | Médio | Alto | Bom |
| **F554** | Melhoria | Página da empresa no molde do banco, e a nota de risco com um selo só | N15, N23 | D31 | M33 · 5.5 | — | Médio | Médio | Alto | Bom |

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

<a id="f544"></a>
**F544 — Ofertas públicas de gestora, banco e empresa.** Serve N23 e N15; segue a D31.

**Como é hoje.** Os três tipos abrem o capital e emitem pela mesma parte comum (`backend/features/ventures/`), mas a página Ofertas públicas lista só gestoras (`get_fund_offers`, `offers_panel.py`) e aparece só com a expansão Gestoras. A oferta de um banco ou de uma empresa sai no jornal e na página do emissor. O contador da barra lateral soma só as ofertas abertas a todos e deixa de fora a preferência, que tem prazo.

**O que muda.**
- **Uma página para os três:** preferência do jogador, abertas a todos e encerradas, com gestora, banco e empresa juntos e um filtro por tipo. A consulta passa a ler os três livros, e o DTO da oferta troca `fund_id` pelo tipo e pelo id do emissor. O que é só da gestora (as taxas) fica opcional.
- **Lugar:** item "Ofertas públicas" no grupo Mercado, visível com qualquer uma das três expansões ligada.
- **Tipo à vista:** cada oferta leva a cor da expansão e o ícone dela (gestora, banco, empresa). A cor vem sempre com o ícone, porque os três tons são escuros e próximos.
- **Contador:** soma as abertas e as preferências que o jogador ainda pode usar.
- **Fora:** a debênture, que é dívida e mora na Renda fixa.

**Aceite:** com as três expansões ligadas, a oferta de abertura e a emissão de cada tipo aparecem na página; só com Empresas ligada, a página existe e lista as empresas; a preferência de um acionista de banco conta no número da barra lateral.

<a id="f545"></a>
**F545 — Meus negócios na barra lateral e cards de fundar.** Serve N23 e N15; segue a D31.

**Como é hoje.** Gestoras, Banco e Empresas são três grupos na barra lateral, cada um com a sua lista e o seu botão de fundar. Para chegar ao próprio negócio, o jogador abre a lista e clica nele toda vez.

**O que muda.**
- **Grupo "Meus negócios":** uma linha por negócio que o jogador comanda, com o nome e o ícone do tipo, que abre direto a página dele. Entra a gestora em que ele é co-gestor. O negócio em que ele só tem cotas ou ações fica de fora: a assembleia chega pelas pendências, e a emissão, pelas Ofertas públicas. O ponto de pendência passa a ficar na linha do negócio. O jogador pode gerir várias gestoras; banco e empresa são um de cada.
- **"Fundar negócio":** último item do grupo, com um card por tipo, no espírito de uma escolha de classe. Todos respondem às mesmas perguntas: como ganha dinheiro, quanto custa abrir, o que se decide no dia a dia e como quebra. Os cards ficam lado a lado, sem carrossel. O tipo que o jogador já tem mostra "Abrir"; o bloqueado depois de uma quebra mostra a data em que libera; o de expansão desligada não aparece. O item some quando não há mais o que fundar.
- **"Negócios da sala":** item no grupo Mercado que junta as três listas e o ranking, com uma aba por tipo.
- **Sem trava entre tipos:** o mesmo jogador pode ter gestora, banco e empresa. Banco e empresa já pedem metade do caixa inicial cada um.
- A barra lateral aparece em toda página e lê um resumo leve feito para ela: id, tipo, nome e papel do jogador.

**Desenho decidido em 29/12/2026:** três cards inteiros lado a lado, com as mesmas quatro perguntas alinhadas e o botão no pé; Negócios da sala com uma aba por tipo, cada uma com as colunas do tipo.

**Aceite:** aceitar um convite de co-gestor, vencer uma assembleia, perder o comando e quebrar mudam as linhas do grupo na hora; em 1366×768 nada passa da borda com seis negócios.

<a id="f546"></a>
**F546 — Preparação do lobby com gestora, banco e empresa.** Serve N23 e N15; segue a D31.

**Como é hoje.** A Minha preparação tem uma aba só para a gestora, e o perfil guarda o nome, a sigla e o tipo de risco dela. A gestora fundada no lobby nasce com taxa zero: a taxa nova só vale no mês seguinte, e subir a taxa com a gestora na bolsa pede assembleia. Banco e empresa não têm preparação nem ficam no perfil.

**O que muda.**
- **Uma aba "Meus negócios"** no lugar da aba Gestora, com os cards dos três tipos em cima e o formulário do escolhido embaixo. Cada tipo fica salvo no perfil por conta própria: trocar de card, ou de partida, traz de volta o que foi digitado.
- **"Fundar no 1º dia"** é uma escolha de cada card, e dá para ligar mais de um.
- **O que o perfil guarda:** na gestora, nome, sigla, tipo de risco e as duas taxas; no banco, nome, sigla e capital; na empresa, nome, sigla, setor e capital. O capital é uma parte do caixa inicial da sala, porque o caixa muda de sala para sala.
- **O que a sala ajusta:** a taxa acima do teto da sala entra no teto, e o capital abaixo do mínimo entra no mínimo; o formulário mostra o valor que vai valer. A soma dos capitais acima do caixa inicial impede ligar o segundo, com a conta à vista.
- **Aquisição hostil:** a carteira inteira entra na gestora no 1º dia, e banco e empresa ficam indisponíveis no lobby, com o motivo.
- `RoomFundPreparation` vira a preparação dos três tipos, e `simulation_loader.py` funda cada um no 1º dia. A sigla repetida na sala é recusada entre os três.
- Dentro da partida, o formulário de fundar abre com o que está no perfil.

**Desenho decidido em 29/12/2026:** cards dos três tipos em cima, formulário do escolhido embaixo com a chave "Fundar no 1º dia", e no fim a barra "Seu caixa no 1º dia", que mostra quanto vai para cada negócio e quanto fica com o jogador.

**Aceite:** salvar os três, sair e abrir outra sala traz os três preenchidos; a gestora fundada no lobby cobra a taxa escolhida desde o 1º mês; uma sala com teto menor funda no teto e avisa antes.

<a id="f547"></a>
**F547 — Renda fixa numa lista só, com as debêntures.** Serve N15 e N41.

**Como é hoje.** As debêntures ficam numa aba com uma tabela fora do padrão da dos bancos: sem ordenação e sem filtro, com a taxa equivalente dentro da coluna Taxa, com rolagem horizontal e com a linha que não abre nada (só o botão Investir, num diálogo). Quem quer comparar um CDB com uma debênture troca de aba. O selo "Incentivada" não diz o que é. E o filtro "Na carteira" procura só entre as ofertas do mês: o título que saiu do catálogo não aparece nele.

**O que muda.**
- **Uma tabela só,** com CDB, LCI, LCA e debênture nas mesmas colunas e a mesma ordenação. O servidor entrega a debênture no formato da oferta de renda fixa.
- **Coluna de proteção:** "FGC" no título de banco e a nota de risco na debênture, que não tem FGC. O aviso de calote continua à vista quando há debênture na lista.
- **Filtros numa coluna lateral,** como na Renda variável: busca, na carteira, tipo (com debênture), indexador, proteção, liquidez diária e isentos de IR.
- **A linha inteira abre a página do título,** e uma seta no fim dela toma o lugar do botão Investir. A debênture ganha página própria, com a compra que hoje mora no diálogo.
- **"Na carteira" lista o que o jogador tem,** inclusive o que saiu do catálogo, com o valor de hoje. As debêntures da carteira entram no mesmo filtro.
- **"Incentivada" ganha dica ⓘ:** é a dívida de empresa de energia, saneamento ou transporte, que financia infraestrutura; quem compra não paga imposto de renda, e por isso ela paga uma taxa menor.

**Desenho decidido em 29/12/2026:** coluna de filtros à esquerda e lista corrida ordenável, com a taxa equivalente em coluna própria; a página do título traz a ficha, o risco e o que o jogador tem, com a compra ao lado.

**Aceite:** comprar um CDB, virar o mês e ligar "Na carteira" mostra o CDB; o mesmo com o título ainda no catálogo; em 1366×768 a tabela não tem rolagem horizontal; clicar em qualquer linha abre o título.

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

<a id="f554"></a>
**F554 — Página da empresa no molde do banco, e a nota de risco com um selo só.** Serve N15 e N23; segue a D31.

**Como é hoje.** As abas da empresa (Visão geral, Operação, Resultado, Contratos, Ações, Dívida) não seguem as do banco e da gestora, e o visitante vê uma página sem abas. O card "Dívida ou sócios" aparece em duas abas. A nota de risco sai como texto na aba Dívida, na página do visitante, no diálogo de emissão e em partes do Crédito, enquanto as outras telas usam o selo colorido `CreditGradeMark`.

**O que muda.**
- **Abas:** Suas ações, Resultado, Contratos, Captação, Acionistas e Assembleia. O visitante vê as que são públicas, como no banco. O endereço `?tab=` das pendências acompanha os nomes novos.
- **"Dívida ou sócios"** fica só na Captação, junto da dívida, da abertura de capital e da emissão.
- **Nota de risco:** todo lugar que mostra uma nota usa o `CreditGradeMark`.

**Desenho decidido em 29/12/2026:** seis abas, com cabeçalho, quatro números e abas no formato do banco. Suas ações traz "Para decidir agora", o plano do mês seguinte e as fábricas; ao lado, "Como dono" (aportar, abrir o capital, emitir) e o setor hoje.

**Aceite:** nenhum card se repete entre as abas; as pendências de assembleia e de contrato abrem a aba certa; em 1366×768 nada passa da borda.

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | M34 · 5.6 | — | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | M34 · 5.6 | — | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | M34 · 5.6 | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |
| **F511** | Feature | Mapa da empresa que cresce com ela | N23, N15 | D31 | M35 · 5.7 | [F454](#f454) | Escolher o estilo do desenho entre os dois protótipos: blocos quadrados em perspectiva ou hexágonos |
| **F512** | Feature | Procura de fora que varia para a exportadora | N41 | — | — | [F454](#f454) | Decidir se a onda é da economia inteira ou só do setor |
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

<a id="f511"></a>
**F511 — Mapa da empresa que cresce com ela.** Serve N23 e N15; segue a D31.

Um mapa da empresa que mostra o tamanho dela sem ler número: a fazenda ganha campos, a indústria vira parque industrial, o varejo vira rede de lojas, e a empresa em crise mostra a fábrica parada.

**Decidido em 29/12/2026.** O mapa cresce sozinho, como uma cidade: o jogador abre uma fábrica ou amplia a fazenda pela tela de hoje, e a construção aparece no lugar que o mapa escolhe. Nenhuma regra do jogo muda, e a posição não precisa ser gravada, porque sai do estado da empresa. O mapa se arrasta, tem zoom pela roda do mouse e pelos botões de mais e menos, e abre em tela cheia para a foto.

**Fica para depois:** um mapa global, com as empresas de todos os jogadores.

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

| ID | Tipo | Resumo | Serve | D# | Marco |
| --- | --- | --- | --- | --- | --- |
| **F454** | Feature | Expansão Empresas: fundar e operar uma empresa | N23, N41 | D31 | M33 · 5.5 |
| **F455** | Feature | Crédito privado: debêntures das empresas da bolsa | N41 | D29, D32 | M33 · 5.5 |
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
| **F510** | Feature | Bots que fundam empresas | N8, N23 | D31 | M33 · 5.5 |
| **F513** | Feature | Investidores de fora compram a dívida da empresa | N23, N41 | D31, D32 | M33 · 5.5 |
| **F514** | Melhoria | Bot empresário recalibrado | N8, N23 | D31 | M33 · 5.5 |
| **F515** | Melhoria | Acabamento da dívida das empresas | N23, N41 | D31, D32 | M33 · 5.5 |
| **F516** | Manutenção | Tipos da API de debêntures e empresas | N23, N41 | D31 | M33 · 5.5 |
| **F517** | Feature | Conta da empresa: produção, mercado e estoque | N23, N41 | D31 | M33 · 5.5 |
| **F518** | Feature | Nota de risco e preço do dia da debênture | N41 | D29, D32 | M33 · 5.5 |
| **F519** | Docs | Debêntures na documentação | N41 | D29, D32 | M33 · 5.5 |
| **F520** | Correção | Fim da partida gravado inteiro ou não gravado | — | — | M33 · 5.5 |
| **F521** | Correção | Consertos pequenos da varredura do backend | — | — | M33 · 5.5 |
| **F522** | Correção | Falha no meio de uma operação não deixa rastro | — | — | M33 · 5.5 |
| **F523** | Manutenção | Gestora, banco e empresa sem código repetido | — | D31 | M33 · 5.5 |
| **F524** | Manutenção | Manutenções pequenas da varredura do backend | — | — | M33 · 5.5 |
| **F526** | Correção | Ordem limitada devolve a reserva quando falha | N43 | — | M33 · 5.5 |
| **F527** | Correção | Conquistas de operação contam transferência e fusão | — | — | M33 · 5.5 |
| **F528** | Correção | Ações do governo na estatal acompanham o desdobramento | N34 | — | M33 · 5.5 |
| **F529** | Correção | Pesquisa eleitoral com um número só | N34 | D19 | M33 · 5.5 |
| **F530** | Correção | Botões e telas que respondem com a partida rápida | N15 | — | M33 · 5.5 |
| **F531** | Correção | Consertos pequenos da varredura do frontend | — | — | M33 · 5.5 |
| **F532** | Performance | Barra lateral sem a carteira inteira | — | — | M33 · 5.5 |
| **F533** | Manutenção | Manutenções pequenas da varredura do frontend | — | — | M33 · 5.5 |
| **F534** | Correção | Cotações que acompanham o pregão sem recarregar | N15 | — | M33 · 5.5 |
| **F535** | Correção | Preço combinado da opção parado na escolha | N43 | — | M33 · 5.5 |
| **F536** | Correção | Alíquota do imposto lida do servidor | N41 | — | M33 · 5.5 |
| **F537** | Performance | Carteira montada só para a tela que a mostra | — | — | M33 · 5.5 |
| **F538** | Manutenção | Números de regra no texto vindos da regra | — | — | M33 · 5.5 |
| **F539** | Manutenção | Peças comuns das boletas de ação, opção e futuro | N15 | — | M33 · 5.5 |
| **F540** | Manutenção | Campo de valor único na renda fixa, no Tesouro e na debênture | N15 | — | M33 · 5.5 |
| **F541** | Manutenção | Edição do bot num lugar só | — | — | M33 · 5.5 |
| **F542** | Manutenção | Ações de banco e de empresa na mesma base | — | D31 | M33 · 5.5 |
| **F543** | Correção | Ordens que travam o livro ou falham no meio | N43 | — | M33 · 5.5 |
| **F555** | Manutenção | Comandos de nota e de calote no console do modo debug | N41 | — | M33 · 5.5 |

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

Os três estilos do bot foram ajustados com a primeira tabela de preços dos setores. Com a atual, em `backend/features/companies/rules.py`, `test_three_bot_styles_run_ten_years_in_the_same_sector` falha: na economia sintética, um dos bots quebra antes dos 10 anos.

**Decidido.** A expansão ainda é um protótipo, e as regras vão mudar quando for jogada. Este card só deixa o bot funcionando: decisões coerentes com os preços atuais e o teste verde. O equilíbrio fino entre os três estilos espera as regras assentarem.

**Plano.** Um ajuste simples no bot ou nos parâmetros da economia sintética, que devem acompanhar os pontos neutros atuais dos setores. A tabela dos setores fica como está. Em `docs/docs/como-funciona/empresas.md`, a seção "Como os estilos se saem" sai até haver medida nova.

**Aceite:** o bot toca a empresa por 10 anos sem decisão absurda (preço abaixo do custo, fábrica parada sem motivo, dívida que ele não paga) e `pnpm run check` verde.

**Frente:** nuvem. Branch `web/company-manager-tuning`, a partir da `expansao-empresas`, PR para a `expansao-empresas`.

<a id="f515"></a>
**F515 — Acabamento da dívida das empresas.** Serve N23 e N41.

A dívida da empresa já emite, rende, vence e quebra com o pagamento aos credores. Faltam as pontas que dependiam dela.

- **Conquista "Bom pagador".** Ligar as debêntures da empresa ao registro que as conquistas leem (`debentures` do `CompanyRecord`, com `OwnDebenture`): sai quando a empresa paga uma debênture inteira no vencimento.
- **Recompra de ações.** O caixa que a recompra pode gastar (`buyback_room`, em `backend/features/companies/book.py`) passa a descontar também a debênture que vence até o próximo fechamento, com o juro dela.
- **Aviso do vencimento.** A empresa paga no pregão do vencimento, com o caixa que tem. No primeiro pregão do mês, isso vem antes de entrar o faturamento do mês que fechou. A aba Dívida mostra a data, o valor a pagar e quanto falta no caixa.
- **Docs das debêntures.** `docs/docs/como-funciona/debentures.md` e `docs/docs/como-usar/debentures.md` ganham a dívida da empresa de jogador: o juro que se soma até o vencimento, a revenda, o teto de 2 vezes o patrimônio e o pagamento aos credores no dia da quebra.
- **Peças comuns.** `cash-field.tsx` e o seletor de ticker, hoje em `frontend/features/banks/` e usados também por empresas, sobem para o ancestral comum. Vai num commit próprio.

**Aceite:** a conquista sai no pagamento e não sai na quebra; a recompra nunca deixa a empresa sem caixa para a debênture do mês; `pnpm run check` e `pnpm --dir docs build` verdes.

**Frente:** nuvem. Branch `web/company-debt-finish`, a partir da `expansao-empresas`, PR para a `expansao-empresas`.

<a id="f516"></a>
**F516 — Tipos da API de debêntures e empresas.** Serve N23 e N41.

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

<a id="f517"></a>
**F517 — Conta da empresa: produção, mercado e estoque.** Serve N23 e N41.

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

<a id="f518"></a>
**F518 — Nota de risco e preço do dia da debênture.** Serve N41.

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

<a id="f519"></a>
**F519 — Debêntures na documentação.** Serve N41.

Duas páginas, no molde das de bancos: `docs/docs/como-funciona/debentures.md` (o conceito, com fonte e data-base) e `docs/docs/como-usar/debentures.md` (comprar, vender e o que fazer num calote).

**O conceito cobre:** o que é emprestar para uma empresa e por que paga mais que um CDB; a diferença entre a comum e a incentivada; a nota de risco e a leitura dela com um exemplo; por que o preço cai quando a nota piora; o calote, a recuperação judicial e o que o credor recebe; a falta de FGC.

**Fontes a conferir e citar com link e data-base:** Lei 6.404/1976 (debêntures), Lei 12.431/2011 (incentivadas e a isenção para pessoa física), Lei 11.101/2005 (recuperação judicial e falência), a tabela regressiva do IR e a regra do IOF para debênture, o regulamento do FGC, e uma fonte para a taxa média de recuperação de crédito.

**O que é do jogo, dito como simplificação:** a nota sai do preço da ação, porque o jogo não tem o balanço das empresas; o calote de uma empresa real é ficção da partida; a recuperação sai em 12 meses.

As regras e os números vêm de "Nota de risco e preço do dia da debênture".

**Aceite:** `pnpm --dir docs build` passa; toda regra real tem fonte com link e data-base; os exemplos batem com as contas.

**Frente:** nuvem. Branch `web/debenture-docs`, a partir de `expansao-empresas`, com PR para a `expansao-empresas`. Sem migration, sem `models.py` e sem mexer neste roadmap.

<a id="f520"></a>
**F520 — Fim da partida gravado inteiro ou não gravado.** Achado na varredura de dívida técnica do backend.

**Sintoma.** `Simulation.end_match` avalia as conquistas do fim sem a trava do motor e sem unidade de trabalho. Fora de uma unidade, o `savepoint` de `_unlock_achievements` não faz nada e cada gravação se confirma sozinha: uma falha no meio deixa parte das conquistas gravada, sem o aviso a quem ganhou. Não foi reproduzido em partida; vem da leitura do código.

**Conserto.** `end_match` ganha `@synchronized` e roda dentro de `unit_of_work()`: a avaliação se desfaz inteira quando falha, e os avisos saem no commit.

**Aceite:** um teste faz a gravação falhar no segundo jogador e confere que o banco não guarda nada do primeiro.

<a id="f521"></a>
**F521 — Consertos pequenos da varredura do backend.** Lote de defeitos achados lendo o código, cada um com o seu teste:

1. **Ordem incompleta de estratégia.** Em `strategy/runner.py`, compra sem ativo ou quantidade, cancelamento sem ordem e aplicação sem título ou valor levantam `ValueError`, que `_execute` não trata: o erro sobe até o pregão e encerra a partida de todos. Passa a ser uma ordem "Recusada" com a causa, como as outras recusas.
2. **Gerador de futuro com preço velho.** `get_real_fingerprint` compara só a contagem e a última data dos pregões, e a correção de preço troca o valor sem mudar nenhuma das duas. A soma dos preços e do volume entra na comparação, como já é com os indicadores e os eventos. A classe e o setor do ativo entram também, porque o gerador os usa.
3. **Tela Vida lida no meio do pregão.** `get_life_status` ganha `@synchronized`, como as outras leituras da partida.
4. **Fundar gestora em várias gravações.** `FundBook.found` passa a usar uma `unit_of_work()`, como já fazem o banco e a empresa: a falha no meio não deixa o ticker ocupado.
5. **Erro ao iniciar sem explicação.** O `main.py` só trata dois tipos de erro na subida. Qualquer outro passa a ir para o log com a mensagem no terminal, e o executável espera o Enter antes de fechar a janela.

<a id="f522"></a>
**F522 — Falha no meio de uma operação não deixa rastro.** Quatro pontos do backend com a mesma causa: a operação falha no meio, e o banco e a memória param em lugares diferentes. Achado na varredura de dívida técnica, lendo o código; nenhum foi reproduzido em partida.

1. **`savepoint()` desfaz só o banco.** Os callbacks de `on_rollback` registrados dentro dele só rodam quando a unidade inteira cai (`core/decorators/transactional_method.py`). O bloco passa a guardar em que ponto da lista entrou: a exceção roda e retira os callbacks registrados depois dele, e descarta os avisos de `after_commit` do mesmo trecho.
2. **Conquista dada como salva.** `AchievementEvaluator._evaluate` e `unlock` põem o código no conjunto em memória, e a gravação pode ser desfeita depois: a conquista não é testada de novo naquela partida. O conjunto passa a se registrar em `on_rollback`. A falha de um jogador também cancela a avaliação dos outros naquele pregão: cada jogador ganha o próprio `savepoint`.
3. **Governo grava antes de aplicar.** `GovernmentBook._emit` insere o evento e só depois chama `apply`. Se o `apply` falhar fora do pregão, o evento fica no banco, e a partida refaz os eventos ao abrir: ela pode não abrir mais. As duas etapas passam a rodar na mesma `unit_of_work()`, para a falha do `apply` desfazer a gravação.
4. **Importação em gravações separadas.** `upsert_dataframe` confirma a moeda antes dos preços. Se a gravação dos preços falha, a importação seguinte acha a moeda certa, não sobrescreve e mistura duas moedas no histórico. A parte que grava passa a uma `unit_of_work()`, com as buscas na internet feitas antes dela.

Vem primeiro o 1, que o 2 usa. **Como conferir:** um teste por ponto, com a falha provocada no meio, comparando o banco e a memória com o estado de antes.

<a id="f523"></a>
**F523 — Gestora, banco e empresa sem código repetido.** Condicionado por D31. A base comum mora em `features/ventures/`, e sobrou regra copiada fora dela: cada mudança precisa ser feita duas ou três vezes, e as cópias podem divergir caladas.

**O que se junta:**
- **Imposto sobre o lucro:** `company_tax` (`companies/month.py`) e `month_tax` (`banks/balance.py`) são a mesma conta, com o prejuízo de meses anteriores abatendo parte do lucro. Vira uma função em `ventures/` que recebe a alíquota; 34% e 45% continuam nos parâmetros de cada tipo.
- **Quem opera e quem pode fundar:** `_owned_bank` e `_owned_company`, `_managed_bank` e `_managed_company`, `_bot_can_found` e `_bot_can_found_company`, em `simulation.py`. Cada par vira um método só, que recebe o livro e lê as palavras do tipo (`rules.words`), como a base comum já faz.
- **Emissão de cotas:** `_issuance` de `funds/fund_details.py` e de `ventures/share_views.py` só diferem na estimativa. Fica a da base, com a estimativa como parâmetro.
- **Manchetes:** as de oferta, emissão, recompra e assembleia de `funds/headlines.py` passam para `ventures/share_headlines.py`. Fusão, taxa e tipo de risco, que só a gestora tem, ficam onde estão.
- **Prazo fixo no texto:** a manchete da oferta automática diz "por 5 pregões" escrito à mão. Passa a ler `OFFER_SESSIONS`, e o mesmo vale para as descrições das rotas de gestora, banco e empresa que repetem o prazo.

**O que não muda por fora:** nenhum valor, texto ou contrato da API. **Como conferir:** os testes de gestora, banco e empresa passam sem mudar o que esperam, e o `docs/openapi.json` sai igual. Um commit por item da lista.

<a id="f524"></a>
**F524 — Manutenções pequenas da varredura do backend.** Três ajustes que não mudam nada para o jogador:

- **Dependências sem uso:** `matplotlib` e `pyyaml` saem do grupo dev e da exceção do deptry no `pyproject.toml`; nenhum arquivo do repositório as importa. No `SimuladorFinanceiro.spec`, sai a linha do `beautifulsoup4`, que não exclui nada (o módulo se chama `bs4`). A do `matplotlib` sai depois de conferir que nenhuma outra dependência o traz.
- **Limpeza do jogador em cada dono:** `Simulation.clear_user_cache` apaga quatro dicionários internos de outros objetos (caixa, aportes, ações e renda fixa). Cada dono ganha o seu `forget(client_id)`, como o crédito e os derivativos já têm.
- **Testes sem memória compartilhada:** a fixture `team_room` não isola `_client_user_cache`, `_parties`, `_saved_parties` e `_activities` do `UserManager`, e o que um teste grava ali vale para o seguinte. As quatro entram na fixture, e as gravações diretas dos testes passam pelo `monkeypatch`.

**Como conferir:** `pnpm run check` inteiro, e o executável montado e aberto uma vez depois de mexer no `.spec`.

<a id="f526"></a>
**F526 — Ordem limitada devolve a reserva quando falha.** Serve N43. `MatchingEngine.submit` reserva o caixa ou as ações da ordem limitada e só depois a leva ao livro. Se a segunda etapa falhar, a reserva fica presa e a ordem não existe para ser cancelada. A saída em par (`_place_pair`) já devolve a reserva nesse caso. A recompra das gestoras (`ventures/buyback.py`) tem a mesma falta. Nenhuma falha real foi vista; o defeito vem da leitura do código.

**Conserto:** a ordem limitada e a recompra passam a tirar a ordem do livro e devolver o que ainda está reservado quando a etapa seguinte falha. O que já executou antes da falha continua valendo, e a devolução cobre só o restante. `_execute_trade` promete na docstring executar os dois lados ou nenhum, e hoje executa um e depois o outro: a conferência dos dois lados passa a vir antes da primeira mudança.

**Como conferir:** testes com a falha provocada antes de qualquer execução, depois de uma execução parcial e no segundo lado do negócio; em todos, a soma de caixa livre e reservado fecha com a de antes.

<a id="f527"></a>
**F527 — Conquistas de operação contam transferência e fusão.** Os ganhos de venda a descoberto e de compra com margem (`short_cycle_gains` e `margin_buy_gains`, em `achievements/metrics.py`) refazem a posição do jogador e pulam a transferência de ações para a gestora e a fusão. A partir daí o preço médio e a quantidade ficam diferentes dos reais, e o ganho medido também. O cálculo do IR (`variable_income/income_tax.py`) trata os dois casos.

**Conserto:** as duas funções passam a tratar `TRANSFER_IN`, `TRANSFER_OUT`, `MERGE_IN` e `MERGE_OUT` com a regra do IR: a entrada traz a quantidade e o custo, a saída leva os dois, e nenhuma realiza ganho. O caso padrão dá lugar a um `assert_never`, para o tipo de evento novo ser acusado pelo pyright.

**Como conferir:** um teste compra com margem, transfere parte para a gestora e vende o resto; o ganho da conquista fica igual ao do IR.

<a id="f528"></a>
**F528 — Ações do governo na estatal importada acompanham o desdobramento.** Serve N34. A quantidade de ações da estatal marcada na base é a atual, e a partida usa esse número em qualquer data. O preço e o provento de cada dia estão na escala daquele dia. Antes de um desdobramento, a conta multiplica o provento antigo pela quantidade de hoje, e a receita do Tesouro sai maior que a real. O valor da fatia do governo e o da privatização têm a mesma falta. Na tela, o provento de 12 meses por ação soma valores de antes e de depois do desdobramento sem ajuste, enquanto a carteira ajusta.

**Conserto (decidido):** a quantidade de ações passa a ser a do dia, para a tela e para o dinheiro.
- Uma função em `state_companies/book.py` dá as ações da empresa numa data: a quantidade da base dividida pela razão de cada desdobramento com data ex depois dela. A empresa fundada na partida não desdobra e segue com o número fixo. O desdobramento de um futuro gerado, se existir, multiplica em vez de dividir.
- `government_shares` recebe a data. Usam a do dia ex: `_imported_dividend`. Usam a do dia da partida: `expected_imported_dividend`, a oferta de privatização, o painel e a página da estatal.
- `expected_imported_dividend` leva os proventos dos 12 meses anteriores à unidade do dia antes de tirar a média.
- O provento de 12 meses por ação na página é o que o jogador recebe, igual ao da carteira: leva a bolsa, o setor e a ordem do governo. A receita do Tesouro segue só com o fator da ordem.
- A reserva da oferta de privatização é convertida pelo desdobramento que cai entre o pedido e o fechamento, com a fração arredondada para baixo.

**Como conferir:** uma estatal de teste com um desdobramento de 1 para 2 no meio do período. O valor da fatia do governo não salta no dia do desdobramento, a receita de antes dele usa metade das ações, e o provento por ação da página é igual ao da carteira. As partidas com estatal que desdobrou mudam de receita: medir a diferença no orçamento antes de fechar.

**Medido (28/12/2026), com o governo dono de 50% do Banco do Brasil, que desdobrou 1 para 2 em 16/04/2024:** o dividendo ao Tesouro passa de R$ 10,8 bi para R$ 5,4 bi em 2023, de R$ 6,8 bi para R$ 6,2 bi em 2024, e fica igual em 2025. Com 51% da Petrobras, que não desdobrou, tudo fica igual.

<a id="f529"></a>
**F529 — Pesquisa eleitoral com um número só.** Serve N34; condicionado por D19. O painel da eleição sorteia o erro do país por grupo de eleitor (`publish`, em `government/poll_panel.py`), e o mapa sorteia outro para cada estado (`place_vote`), com a região como a média dos estados. A linha do tempo do mapa tira o líder nacional da soma das regiões. Numa disputa apertada, o painel pode dar um líder e o mapa, outro, na mesma pesquisa. O efeito vem da leitura do código e não foi visto em partida.

**Conserto (decidido):** o número do país manda, e os estados se ajustam para somar nele.
- Os estados são sorteados como hoje. Por partido, a diferença entre o número do país e a média dos estados, pesada pelo eleitorado, é repartida entre eles na proporção da margem de cada um. O partido que ficaria abaixo de zero num estado fica em zero, e a falta vai para os outros estados.
- A pesquisa de todos os estados passa a sair de uma chamada só, porque o ajuste depende do conjunto. A região segue como a média dos estados dela.
- `_poll_leaders` (`map_timeline.py`) lê o líder do número publicado do país, sem refazer a soma.
- A pesquisa do segundo turno usa o mesmo caminho.

**Aceite:** em toda pesquisa, a média dos estados pesada pelo eleitorado dá o número do país com diferença menor que 0,01 ponto, e nenhum partido fica negativo. O teste conta também quantos estados passam da margem anunciada depois do ajuste. A margem do estado não muda e não há teto: alguns números ficam fora dela, como na vida real, e os textos dizem que a faixa acerta cerca de 95 vezes em 100.

**Medido (28/12/2026), em 1.000 pesquisas com 2, 3, 5 e 9 partidos:** o líder do mapa diferia do líder do painel em 14,2% delas e agora coincide em todas. Dos 128.250 números de estado, 4,3% ficam fora da margem; o pior passou 11,2 pontos dela, no Piauí (margem de ±11). O número do país é idêntico ao de antes.

<a id="f530"></a>
**F530 — Botões e telas que respondem com a partida rápida.** Com a partida a 10×, ou com a rede de um convidado mais lenta que um pregão, o botão da ordem ficava em "Conferindo a ordem…" e algumas telas nunca terminavam de carregar. A causa comum é uma espera que recomeça a cada pregão.

**O que foi feito:**
- **Espera da digitação:** `useSettledValue` compara o pedido pelo conteúdo, e todas as telas o usam. O lint recusa o `useDebounce` direto.
- **Primeira leitura:** `applyRealtimeDelta` guarda numa fila os avisos que chegam durante a leitura e os aplica sobre a resposta, sem cancelá-la.
- **Reprodução do mapa:** o segundo de cada ponto segue contando enquanto os pregões passam.
- **Regra escrita** em `docs/docs/desenvolvimento/convencoes-frontend.md`, seção "A tela responde com a partida rápida".

**Medido** no app, em 5 a 6 s por linha, com o botão conferido a cada 50 ms (o tempo em que dá para clicar):

| Tela | Situação | Antes | Depois |
|---|---|---|---|
| Boleta de ação | 10×, rede local | 51% | 91% |
| Boleta de ação | 10×, 200 ms de atraso | 18% | 88% |
| Abrir uma ação | 10×, 200 ms de atraso | 0% | 89% |

**O que sobra** está nos cards das cotações de crédito, resgate e empresa e do preço combinado das opções.

<a id="f531"></a>
**F531 — Consertos pequenos da varredura do frontend.** Lote de defeitos achados na varredura de dívida técnica do frontend:

- **Ponto do menu:** 15 dos 25 tipos de pendência apareciam na lista e não acendiam item nenhum do menu. O ponto passa a sair do destino do botão da pendência (`menuDotSeverity`), então toda pendência acende o item da página aonde ela leva, inclusive as da conta de uma gestora.
- **Título do mapa:** ao voltar no tempo, o título mostra a data do momento escolhido.
- **Participação estatal:** quando a leitura falha, o campo oferece tentar de novo no lugar de dizer "Sem participação estatal".
- **Partido no lobby:** quando o fundador sai da sala, a escolha do jogador cai junto e deixa de ser reenviada.

<a id="f532"></a>
**F532 — Barra lateral sem a carteira inteira.** A barra lateral, montada em toda página, assinava a carteira inteira só para acender o ponto do Crédito. O ponto passou a sair das pendências, e o campo `credit_alert` saiu da API.

**Medido** em 10 s a 10×, com uma ação em carteira, no servidor de desenvolvimento do front: de 90 renders e 1.193 ms de trabalho do navegador para 1 render e 17 ms.

<a id="f533"></a>
**F533 — Manutenções pequenas da varredura do frontend.** Duas regras que viviam em mais de um lugar:

- **Envio da ordem:** `canSubmit` e `blockedReason` (`order-ticket-reading.ts`) repetiam a mesma lista de cerca de 13 condições. O botão agora acende quando não há motivo de bloqueio, e a lista é uma só.
- **Recriação do gráfico:** a chave que decide quando o gráfico nasce de novo é calculada uma vez, em `stock-chart/index.tsx`, e os três efeitos de `useStockChartInstance` a recebem.

<a id="f534"></a>
**F534 — Cotações que acompanham o pregão sem recarregar.** Dois sintomas da mesma falta. Com 200 ms de atraso na rede a 10×, a simulação do empréstimo não termina nunca: em 5 s de medida, o botão "Revisar e assinar" não acendeu uma vez. E nas prévias de empresa acontece o contrário: o número envelhece com a tela aberta.

**Causa.** Estas consultas levam o dia da partida na chave, e cada pregão descarta a leitura e começa outra: `useLoanQuote` (leva também o `dataUpdatedAt` dos bancos), `usePayrollQuote`, `usePrepaymentPreview`, `useFixedIncomeRedemption`, `useTreasurySaleQuote` e `useCompanyPlanPreview`. Estas não têm aviso nenhum: `useDebentureSalePreview` e as de oferta, emissão, subscrição e recompra de empresa. `useStrategySignal` e `useStrategyView` também levam o dia e só leem quando a tela pede: conferir e tratar igual se travarem.

**Conserto:** o molde das prévias de banco e de contrato futuro. A rota responde e registra o pedido; a cada pregão o servidor recalcula para quem ainda assina e entrega só a ele, com o pedido e a prévia ou o motivo da recusa (`refused`). A chave no front leva só o que o jogador digitou. As quatro de empresa seguem as irmãs de banco (`useBankOfferPreview`). O `useBanks` sai do `useLoanQuote`: a mudança num banco marca a cotação para recalcular no servidor.

**Aceite:** a 10× com 200 ms de atraso, os botões de crédito, resgate, venda do Tesouro e da debênture e plano da empresa ficam clicáveis em pelo menos 85% do tempo (a boleta de ação, já consertada, fica em 88%).

<a id="f535"></a>
**F535 — Preço combinado da opção parado na escolha.** Serve N43. Na aba de opções a 10×, o botão de enviar fica clicável em 40% do tempo, e em 16% com 200 ms de atraso na rede.

**Causa.** Quem não escolhe um preço combinado recebe o mais próximo do padrão (5% de distância), e `resolveOptionChoice` refaz essa conta a cada pregão. Quando o preço da ação anda, a ordem na tela vira outra sozinha, e a conferência recomeça. Mesmo com a escolha feita à mão, a tabela acompanha o preço da ação: o preço escolhido pode sair dela, e a tela troca para o vizinho.

**Conserto:**
- O padrão é resolvido uma vez, quando a aba abre ou o jogador troca de objetivo ou de prazo, e entra no rascunho como escolha.
- O pedido da tabela leva o preço combinado que está na tela, e o servidor o mantém na lista enquanto a aba está aberta, mesmo fora das distâncias do dia. A conferência da ordem (`derivatives/desk.py`), que hoje só aceita os preços do dia, passa a aceitar também esse.
- O prazo que vence com a aba aberta passa para o seguinte, com o preço mantido.

**Aceite:** a 10× com 200 ms de atraso, o botão fica clicável em pelo menos 85% do tempo, e o preço combinado na tela só muda por ação do jogador.

<a id="f536"></a>
**F536 — Alíquota do imposto lida do servidor.** A tela escreve à mão alíquotas que o governo da partida pode mudar. O valor em reais vem certo do servidor; o percentual e o texto ao lado, não. No day trade o servidor cobra 20% e a boleta diz 15%.

**Onde está escrito à mão:** `shared/lib/income-tax.ts` (`INCOME_TAX_RATE`, usado em `order-tax-estimate.tsx`, com "R$ 20 mil" fixo na dica), a tabela de regras de `income-tax-card.tsx`, o "22,5% →" de `offer-row.tsx` e `debenture-offers-card.tsx`, e os textos de `offer-metrics.ts`, `achievements/lib/terms.ts` e `statistics/lib/metrics.ts`.

**Conserto:** a prévia da ordem (`OrderPreviewDTO`) ganha a alíquota que usou, e a oferta de renda fixa e de debênture, a alíquota inicial (a do vencimento já vem). A carteira já traz os limites de isenção. A tela mostra o que recebe, `INCOME_TAX_RATE` sai, e os textos de conquista e de estatística dizem a regra sem o número.

**Como conferir:** teste do servidor para day trade, operação comum e alíquota mudada por medida do governo, e uma partida com a medida aprovada mostrando o percentual novo na boleta, na oferta e na carteira.

<a id="f537"></a>
**F537 — Carteira montada só para a tela que a mostra.** O `NewsPresenterProvider`, montado em toda página, assina a carteira inteira só para saber quais ativos o jogador tem. O servidor só monta a carteira de quem a assina, então essa assinatura faz ele montá-la para todos os jogadores, a cada pregão, em qualquer página.

**Conserto:** o provider passa a ler uma lista leve com os códigos em carteira, que só muda quando o jogador compra ou vende, com rota e aviso próprios.

**Como medir:** perfil da partida com 4 jogadores fora da tela da Carteira, a 100×, comparando o tempo por pregão e as chamadas a `get_portfolio` antes e depois. A medida de hoje sai no começo do card.

**Aceite:** nenhuma chamada a `get_portfolio` no pregão quando ninguém está com uma tela que mostra a carteira.

<a id="f538"></a>
**F538 — Números de regra no texto vindos da regra.** Se uma regra mudar no backend, o texto da tela continua com o número velho, sem erro nenhum.

- **Votos do impeachment:** 51, 68 e 101 escritos em oito telas do governo e em `government-metrics.ts`. `SEAT_TOTAL` e `IMPEACHMENT_VOTES` já existem no front, e os textos passam a usá-los.
- **Prazo de 5 pregões** das ofertas e assembleias, em cerca de 15 textos de gestora, banco e empresa: vem de `offer_sessions`, que `shares.rules` já traz; as telas de gestora passam a receber o mesmo campo.
- **Efeito do comício** (4× e 6×) em `campaign.ts`: vem do servidor, junto do painel da campanha.
- **63 pregões** da nota, em três telas de estatísticas: vem de `min_score_days`.

O Como jogar fica de fora: ele ensina o conceito com exemplos próprios. **Como conferir:** mudar cada número no backend de teste e ver o texto acompanhar.

<a id="f539"></a>
**F539 — Peças comuns das boletas de ação, opção e futuro.** `order-ticket.tsx`, `option-ticket.tsx` e `future-ticket.tsx` repetem três peças: a cor do botão conforme a conta e o lado, os avisos da conferência ("Conferindo a ordem…", "Atualize a prévia antes de enviar.", "Não deu para conferir a ordem") e a leitura da conta ativa.

**O que muda por dentro:** um hook `useTicketAccount` com a conta, a trava e a cor do botão, e um componente com o estado da prévia. Os corpos das três boletas seguem separados: cada uma pede dados diferentes.

**O que não muda por fora:** nenhum texto, cor ou ordem dos campos. **Como conferir:** os testes das três boletas passam sem mudar o que esperam, e a tela de cada uma, na conta pessoal e na de gestora, fica igual à de antes.

<a id="f540"></a>
**F540 — Campo de valor único na renda fixa, no Tesouro e na debênture.** O bloco "Quanto investir" (campo grande, atalhos de valor e mensagem de erro) já é igual na tela e está escrito três vezes: `investment-ticket.tsx`, `treasury/buy-dialog.tsx` e `debenture-buy-dialog.tsx`. As vendas e resgates repetem o mesmo.

**O que muda por dentro:** um componente `AmountField` em `shared/components`, usado nas seis boletas, e uma moldura comum para os dois diálogos de compra, do Tesouro e da debênture, que só diferem no texto do meio. `displayGain`, `timeToMaturity` e `StockGradeSection` sobem para `shared`, o que desfaz a importação em círculo entre renda fixa, Tesouro e debênture.

**O que não muda por fora:** a renda fixa segue como página e as outras duas como diálogo, cada uma com as suas informações. **Como conferir:** as seis boletas lado a lado com as de antes, na conta pessoal e na de gestora.

<a id="f541"></a>
**F541 — Edição do bot num lugar só.** O diálogo do bot no lobby (`shared/components/bot-dialog.tsx`) e o editor de participante do backtest (`participant-editor.tsx`) são o mesmo formulário com outro caminho dos campos. `backtest/lib/form.ts` repete regras de `shared/lib/bot-form.ts`, e os grupos de estratégia aparecem de novo em `strategies-tab.tsx` e `strategy-list.tsx`.

**O que muda por dentro:** um hook `useBotDraft` com a troca de estratégia e a volta aos valores padrão, o botão de restaurar dentro do `StrategyParamsForm`, e os grupos em `shared/lib/strategy-groups.ts`.

**O que não muda por fora:** as duas telas ficam como estão. **Como conferir:** criar, editar e restaurar um bot no lobby e no backtest, e os testes dos dois formulários.

<a id="f542"></a>
**F542 — Ações de banco e de empresa na mesma base.** Condicionado por D31. As telas de abrir o capital, emitir, recomprar e votar existem duas vezes: `banks/components/shares` e `companies/components/shares`, com as contas em `bank-share*.ts` e `company-share*.ts`, cerca de 1.960 linhas somadas. `premiumMath` e `holderRole` são idênticos, e `conveneBlockReason` só troca uma palavra. É o lado da tela do card "Gestora, banco e empresa sem código repetido".

**O que muda por dentro:** as peças vão para `features/ventures`, com as palavras de cada tipo como parâmetro. O que é só do banco (o índice de Basileia e o texto do aporte) entra como peça passada pela página dele. `useContributeToCompany` passa a renovar também a renda variável, como o do banco.

**O que não muda por fora:** nenhum texto ou ordem das telas. **Como conferir:** os testes das contas, juntos num arquivo que roda para os dois tipos, e as telas de banco e empresa antes e depois de abrir o capital.

<a id="f543"></a>
**F543 — Ordens que travam o livro ou falham no meio.** Serve N43. Quatro defeitos nas ordens de renda variável e um no modo debug, achados na leitura do código. Quatro foram reproduzidos em 28/12/2026: o 1, o 2 e o 5 numa partida de teste, e o 3 no motor de ordens com a falha provocada. O 4 vem da leitura.

1. **A ordem do livro que não consegue entregar derruba a partida.** `_match_against_book` pega a melhor ordem do livro, e `broker.execute_trade` confere os dois lados. Se quem recusa é a ordem que estava no livro, a exceção sobe para quem chegou, e a ordem recusada continua no topo: toda ordem seguinte bate nela. Quando quem chega é a liquidez do dia (`on_tick` → `market_liquidity.refresh`), ninguém captura a exceção, o pregão falha e o `simulation_loop` encerra a partida com "error". Caso reproduzido: uma compra limitada com margem pendente, o caixa do jogador fica negativo e o preço cai até a ordem. O dia não é gravado, e a retomada segue sem as ordens abertas.
   **Conserto:** a recusa da ordem do livro passa a ser separada da recusa de quem chegou. A ordem que não pode mais executar sai com `_cancel_refused` e o motivo, como já acontece com a da gestora (`fund_refusal`), e o consumo segue para a próxima.
2. **A venda alavancada falha depois de vender.** Na venda a mercado que passa das ações que o jogador tem, `_validate_market_order` confere a garantia com o caixa de agora. `_settle_sale` vende primeiro as ações próprias e quita a compra com margem; com prejuízo, a quitação tira caixa, e `open_short` recusa com a posição já virada. Caso reproduzido: 100 ações compradas com margem e venda de 200. O jogador ficou vendido em 100 sem garantia, sem o evento da venda, e a ordem consta com nada executado.
   **Conserto:** a conferência usa o caixa que sobra depois de quitar a margem, passado em `free_cash` ao `desk.plan`, como a compra já faz com o `after_cover`.
3. **O par de saída que não consegue crescer esquece o que vendeu.** Se o alvo executa uma parte dentro de `_grow_pair` e a etapa seguinte falha, o alvo e a proteção voltam ao tamanho de antes. Caso reproduzido: o alvo vendeu 4 e voltou ao livro com 10, em vez de 6. As ações de fora do par ficam presas nele.
   **Conserto:** a volta desconta das duas pernas o que o alvo executou durante a tentativa.
4. **O stop que executa só uma parte não diz por quê.** Em `_fire_stop_market`, o motivo da recusa só vai no aviso quando nada executou. Com execução parcial, a sobra é encerrada em silêncio.
   **Conserto:** a sobra também gera o aviso de ordem cancelada, com a quantidade e o motivo. Dois testes de `test_order_failure.py` exigem hoje que não haja aviso, e mudam junto.
5. **`give_stock` do modo debug não considera quem está vendido a descoberto.** `receive_position` usa `update_buy`, que supõe posição comprada. Com 100 vendidas, receber 100 divide por zero (o comando dá erro, e a posição fica na memória com tamanho zero e custo sobrando); receber 40 ou 150 é aceito e deixa o preço médio errado, até negativo. Nos três casos a garantia da venda continua presa.
   **Conserto:** o comando recusa, com mensagem, o ativo em que o jogador está vendido a descoberto.

Vem primeiro o 1, o único que encerra a partida.

**Aceite:** um teste por ponto. No 1, o pregão termina, a ordem recusada sai do livro com o motivo e a seguinte executa. No 2, a venda recusada deixa caixa, posição e garantia como estavam. No 3, o par volta com a quantidade de antes menos a vendida. No 4, o aviso traz a quantidade e o motivo. No 5, a recusa não muda a posição.

<a id="f555"></a>
**F555 — Comandos de nota e de calote no console do modo debug.** Serve N41.

**Como é hoje.** O calote de uma debênture é um sorteio mensal entre as empresas com a pior nota, e quem quer conferir a tela depende da sorte.

**O que muda.** O console do modo debug ganha um comando que põe uma empresa da bolsa na nota escolhida e outro que dispara o calote dela no pregão seguinte, pelo mesmo caminho do sorteio: manchete, acordo com os credores e aviso na Renda fixa.

**Aceite:** com uma debênture na carteira, os dois comandos levam a partida ao calote e à escolha entre vender na hora e esperar o acordo.

---

## 🚫 Descartado

| ID | Tipo | Resumo | Serve |
| --- | --- | --- | --- |
| **F525** | Manutenção | yfinance atualizado, sem a trava do curl-cffi | — |

<a id="f525"></a>
**F525 — Descartado.** 🚫 Testado em 28/12/2026 e não funcionou: do curl-cffi 0.17 em diante (0.17.1 e as betas 0.17.2b1 e 0.18.0b1) as requisições ao Yahoo estouram o tempo, e o yfinance novo exige essa versão. O yfinance 1.7.0 com o curl-cffi 0.16 segue importando tudo, e a trava do pyproject.toml guarda as versões testadas.
