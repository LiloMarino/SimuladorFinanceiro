<!-- ARQUIVO GERADO POR scripts/roadmap.py (skill feature-roadmap) -- NÃO EDITAR À MÃO. -->

> ⚠️ **Este arquivo é gerado automaticamente — não edite manualmente.** Toda mudança (inserir/atualizar/concluir/descartar/remover um item, cadastrar ou atualizar uma necessidade/decisão/marco, o cabeçalho) passa por `scripts/roadmap.py` (ver `SKILL.md`); uma edição direta aqui é sobrescrita sem aviso na próxima regeneração.

# Roadmap do Simulador Financeiro

> Kanban do projeto, segue a metodologia da skill `feature-roadmap`. Companion: [DECISIONS.md](DECISIONS.md) — lá está o "porquê" (necessidades `N#` e decisões `D#`); aqui fica só o "o quê construir, em que ordem e em que estado está".
>
> **Regra de sincronização:** os dois documentos usam os mesmos IDs (`N#`, `D#`) e devem sempre concordar sobre a decisão vigente de cada item.
>
> **Arquivo morto:** [DECISIONS_ARCHIVE.md](DECISIONS_ARCHIVE.md) — itens encerrados saem dos dois documentos pra lá, inteiros. Consulta por ID.
>
> **Última mudança (2026-12-06):** 4.4 vira a última versão compatível da série 4; a 4.5 vira a 5.0, com o banco redesenhado, o fim da retrocompatibilidade, a varredura dos recálculos caros e a classificação gravada a cada pregão (D24, D25); 4.6 e 4.7 viram 5.1 e 5.2.

## Glossário

> Descrição completa de cada `N#`/`D#` em `DECISIONS.md`; `F#` é espelho do kanban abaixo. "Condiciona" é derivado dos cards: as `F#` que citam aquele `N#`/`D#`.

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N1** | — | Baixar o executável e jogar, sem instalar nem configurar nada ⭐ | — | — | — | — | — |
| **N2** | — | Jogar com amigos pela internet sem que cada um instale uma VPN | — | [F5](#f5), [F6](#f6) | — | — | — |
| **N3** | — | Confiar que os números do simulador são exatos e reprodutíveis | — | [F346](#f346), [F348](#f348), [F373](#f373), [F374](#f374) | — | — | — |
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F110](#f110), [F197](#f197), [F279](#f279), [F347](#f347), [F355](#f355), [F372](#f372) | — | — | — |
| **N7** | — | Que o simulador cobre os custos de operar do mercado real | — | — | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F279](#f279), [F347](#f347) | — | — | — |
| **N9** | — | Saber num número só quem jogou melhor, pesando retorno e risco — e entender de onde vem esse número | — | — | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F28](#f28), [F202](#f202), [F360](#f360) | — | — | — |
| **N11** | — | Que o cenário econômico simulado seja o histórico real | — | — | — | — | — |
| **N12** | — | Continuar jogando depois do último dia com dado real | — | — | — | — | — |
| **N13** | — | Saber que dados a base tem e mantê-los atualizados, fora da partida | — | — | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | [F56](#f56) | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F37](#f37), [F123](#f123), [F345](#f345), [F351](#f351), [F366](#f366), [F370](#f370), [F374](#f374), [F376](#f376) | — | — | — |
| **N19** | — | Analisar um ativo com as ferramentas de um trader | — | [F34](#f34), [F131](#f131), [F193](#f193), [F353](#f353), [F369](#f369), [F374](#f374) | — | — | — |
| **N20** | — | Reconhecer cada jogador, de relance, pela mesma cor e sigla em todo lugar | — | [F285](#f285) | — | — | — |
| **N21** | — | Jogar "na unha", sem a interface apontar a melhor escolha | — | — | — | — | — |
| **N22** | — | Ter objetivos para buscar além de vencer a partida | — | [F90](#f90), [F123](#f123), [F159](#f159) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F357](#f357), [F372](#f372), [F375](#f375) | — | — | — |
| **N24** | — | Saber onde está a lentidão durante uma partida | — | — | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F132](#f132), [F133](#f133), [F139](#f139), [F140](#f140), [F141](#f141), [F158](#f158), [F193](#f193), [F225](#f225) | — | — | — |
| **N26** | — | Achar a causa de um erro sem vasculhar o log inteiro | — | — | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | [F93](#f93) | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | [F372](#f372) | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F227](#f227), [F284](#f284), [F349](#f349), [F356](#f356), [F362](#f362), [F363](#f363), [F364](#f364), [F365](#f365) | — | — | — |
| **N39** | — | Chegar ao primeiro dia da partida com as próprias escolhas já feitas | — | — | — | — | — |
| **N40** | — | Jogar partidas longas e na velocidade máxima sem a tela travar | — | [F221](#f221), [F352](#f352), [F358](#f358), [F360](#f360), [F361](#f361), [F364](#f364) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F225](#f225), [F227](#f227), [F375](#f375) | — | — | — |
| **N42** | — | Chegar a um estado da partida sem jogar até ele | — | — | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F335](#f335), [F336](#f336), [F348](#f348), [F350](#f350), [F354](#f354), [F367](#f367), [F368](#f368), [F370](#f370), [F371](#f371), [F372](#f372) | — | — | — |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.1 | — | — | — | 🔍 |
| [**F6**](#f6) | Feature | Link de convite pela internet no lobby | M27 · 5.1 | — | Médio | Bom | ⏳ |
| [**F14**](#f14) | Feature | Janela desktop nativa | M27 · 5.1 | — | Baixo | Bom | ⏳ |
| [**F28**](#f28) | Feature | Muitos futuros (Monte Carlo) | M25 · 5.0 | — | Alto | Bom | ⏳ |
| [**F37**](#f37) | Feature | Tema escuro | M28 · 5.2 | — | Médio | Médio | ⏳ |
| [**F56**](#f56) | Feature | Novidades no app | M27 · 5.1 | — | Baixo | Bom | ⏳ |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.1 | — | Baixo | Bom | ⏳ |
| [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | M27 · 5.1 | — | Baixo | Médio | ⏳ |
| [**F90**](#f90) | Feature | Cenários | M25 · 5.0 | — | Alto | Bom | ⏳ |
| [**F93**](#f93) | Feature | Rumores antecipados | M25 · 5.0 | — | Médio | Médio | ⏳ |
| [**F110**](#f110) | Feature | Combinar estratégias | M25 · 5.0 | — | Médio | Bom | ⏳ |
| [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | M28 · 5.2 | — | — | — | 🔍 |
| [**F131**](#f131) | Feature | Catálogo de padrões de vela | M28 · 5.2 | — | — | — | 🔍 |
| [**F132**](#f132) | Feature | Tópicos de "como se joga" do Como jogar | M28 · 5.2 | — | Médio | Bom | ⏳ |
| [**F133**](#f133) | Feature | Tópicos de conceitos do Como jogar | M28 · 5.2 | — | Baixo | Bom | ⏳ |
| [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | M28 · 5.2 | — | Médio | Bom | ⏳ |
| [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | M28 · 5.2 | — | Alto | Bom | ⏳ |
| [**F141**](#f141) | Docs | README com as features de hoje | M28 · 5.2 | — | Baixo | Excelente | ⏳ |
| [**F158**](#f158) | Melhoria | Animações do Como jogar revistas | M28 · 5.2 | — | — | — | 🔍 |
| [**F159**](#f159) | Feature | Rodada de novas conquistas e revisão das existentes | M28 · 5.2 | — | — | — | 🔍 |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | — | Médio | Médio | 💤 |
| [**F193**](#f193) | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | M28 · 5.2 | — | — | — | 🔍 |
| [**F202**](#f202) | Performance | Backtest que corre mais rápido que a partida comum | M25 · 5.0 | — | — | — | 🔍 |
| [**F225**](#f225) | Docs | Conceitos de economia real na docs e nomeados na tela | M28 · 5.2 | — | Alto | Bom | ⏳ |
| [**F227**](#f227) | Feature | Intensidade das ligações e laboratório da economia | M28 · 5.2 | — | Alto | Médio | ⏳ |
| [**F279**](#f279) | Feature | Estratégias automáticas novas e revisão das atuais | M25 · 5.0 | — | — | — | 🔍 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | — | Alto | Médio | ⏳ |
| [**F285**](#f285) | Feature | Modo daltonismo: limitar as cores às que um daltônico distingue | — | — | — | — | 🔍 |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | — | — | — | 🔍 |
| [**F358**](#f358) | Spike | Varredura dos recálculos caros que podem virar cópia derivada | M25 · 5.0 | — | — | — | 🔍 |
| [**F359**](#f359) | Manutenção | Fim da retrocompatibilidade na 5.0 | M25 · 5.0 | — | — | — | 🔍 |
| [**F360**](#f360) | Manutenção | Banco redesenhado para a 5.0, sem migration da 4.4 | M25 · 5.0 | — | — | — | 🔍 |
| [**F361**](#f361) | Performance | Classificação da partida gravada a cada pregão | M25 · 5.0 | — | Médio | Bom | ⏳ |
| [**F365**](#f365) | Manutenção | Enxugar o código do governo | M25 · 5.0 | — | Médio | Médio | ⏳ |
| [**F374**](#f374) | Correção | Correções do playtest: tela cheia, switch, ofertas, faixa do jornal, preço da cota e ⓘ | M24 · 4.4 | — | Baixo | Bom | ⏳ |
| [**F376**](#f376) | Melhoria | Barra de filtros da lista de ações que não quebra linha | M24 · 4.4 | — | Médio | Bom | ⏳ |

<details>
<summary><strong>Concluído / decidido / descartado (55 itens — clique pra expandir)</strong></summary>

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1** | — | Eventos são a fonte da verdade; snapshots são derivados | — | [F159](#f159) | — | — | ✅ |
| **D2** | — | Cálculo financeiro acontece só no backend; o frontend exibe | — | — | — | — | ✅ |
| **D3** | — | Dinheiro e quantidade trafegam como Decimal serializado em string | — | — | — | — | ✅ |
| **D4** | — | Banco de dados embarcado no executável | — | — | — | — | ✅ |
| **D6** | — | A retomada continua no dia seguinte ao último evento | — | — | — | — | ✅ |
| **D7** | — | O simulador lê as séries sem saber a origem | — | [F28](#f28) | — | — | ✅ |
| **D8** | — | Bot, modo automático e backtest são o mesmo mecanismo | — | [F110](#f110), [F202](#f202), [F347](#f347) | — | — | ✅ |
| **D9** | — | De onde nasce uma mudança de schema | — | — | — | — | ✅ |
| **D10** | — | Como a nota geral é calculada | — | — | — | — | ✅ |
| **D11** | — | Sobre qual base o shadcn monta os componentes: Radix ou Base UI | — | — | — | — | ✅ |
| **D12** | — | Como numerar as versões | — | — | — | — | ✅ |
| **D13** | — | Um canal de tempo real só: Socket.IO, com fallback de polling | — | — | — | — | ✅ |
| **D14** | — | Como o futuro é gerado: bootstrap em blocos conjunto, com biomas e encaixe de nível | — | — | — | — | ✅ |
| **D15** | — | Lint com oxlint, formatação com oxfmt e o TypeScript 7 com a API do 6 ao lado | — | — | — | — | ✅ |
| **D16** | — | Estratégias do app no host, personalização pela API | — | [F347](#f347) | — | — | ✅ |
| **D17** | — | Os tópicos do tutorial se animam em código, com o motion | — | — | — | — | ✅ |
| **D18** | — | Uma migration por versão; caminho antigo só cai numa major | — | [F90](#f90), [F93](#f93), [F360](#f360) | — | — | ✅ |
| **D19** | — | O eleitorado são grupos, cada um com apoio e rejeição por partido | — | [F176](#f176) | — | — | ✅ |
| **D20** | — | A economia da partida é a história mais o desvio que o governo causa | — | [F227](#f227) | — | — | ✅ |
| **D21** | — | O jogo ensina a jogar, a docs explica o modelo | — | [F132](#f132), [F133](#f133), [F140](#f140), [F193](#f193), [F225](#f225), [F227](#f227) | — | — | ✅ |
| **D22** | — | O k do impacto de preço fica sem teto, avisa acima de 0,10, e o impacto vale só do pregão seguinte | — | — | — | — | ✅ |
| **D23** | — | A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia | — | — | — | — | ✅ |
| **D24** | — | Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos | — | [F358](#f358), [F360](#f360), [F361](#f361) | — | — | ✅ |
| **D25** | — | Uma versão maior junta todas as quebras e remove a retrocompatibilidade | — | [F359](#f359), [F360](#f360) | — | — | ✅ |
| [**F34**](#f34) | Feature | Gráfico de ações em tela cheia, com ferramentas de trader | M24 · 4.4 | — | — | — | ✅ |
| [**F72**](#f72) | Manutenção | Gráficos padronizados sobre o ChartContainer do shadcn | — | — | — | — | 🚫 |
| [**F167**](#f167) | Feature | Notícias do ativo como marcadores no gráfico de preço | M24 · 4.4 | — | — | — | ✅ |
| [**F197**](#f197) | Melhoria | Rebalanceamento por meta com vários ativos | M24 · 4.4 | — | — | — | ✅ |
| [**F221**](#f221) | Performance | Lista de ações que aguenta muitas ações | M24 · 4.4 | — | — | — | ✅ |
| [**F335**](#f335) | Feature | Venda a descoberto e compra com margem | M24 · 4.4 | — | — | — | ✅ |
| [**F336**](#f336) | Feature | Ordem stop e validade na boleta | M24 · 4.4 | — | — | — | ✅ |
| [**F345**](#f345) | Manutenção | Dívida do frontend: tipos da API, boleta dividida e arquivos no lugar | M24 · 4.4 | — | — | — | ✅ |
| [**F346**](#f346) | Manutenção | Dívida do backend: erros visíveis, dinheiro num lugar só e features sem ciclo | M24 · 4.4 | — | — | — | ✅ |
| [**F348**](#f348) | Feature | Extrato de caixa | M24 · 4.4 | — | — | — | ✅ |
| [**F349**](#f349) | Correção | Fundo Soberano não acha empresa elegível | M24 · 4.4 | — | — | — | ✅ |
| [**F350**](#f350) | Melhoria | Boleta: largura e a seção Avançado revistas | M24 · 4.4 | — | — | — | ✅ |
| [**F351**](#f351) | Correção | Correções do playtest: gráfico, toasts, importação, calendário e console | M24 · 4.4 | — | — | — | ✅ |
| [**F352**](#f352) | Performance | Tela de resultado esperando a lista de partidas | M24 · 4.4 | — | — | — | ✅ |
| [**F353**](#f353) | Melhoria | Tela cheia do gráfico redesenhada | M24 · 4.4 | — | — | — | ✅ |
| [**F354**](#f354) | Melhoria | Emprestar minhas ações: lugar e efeito do controle | M24 · 4.4 | — | — | — | ✅ |
| [**F355**](#f355) | Correção | Rebalanceamento por meta aplica o caixa aos pedaços | M24 · 4.4 | — | — | — | ✅ |
| [**F356**](#f356) | Correção | Primeira eleição acompanha a janela da partida | M24 · 4.4 | — | — | — | ✅ |
| [**F357**](#f357) | Correção | Central de dados atualizada para todos os jogadores | M24 · 4.4 | — | — | — | ✅ |
| [**F362**](#f362) | Correção | Correções das promessas de campanha | M24 · 4.4 | — | — | — | ✅ |
| [**F363**](#f363) | Correção | Estatal não fundada tentada de novo depois de recarregar | M24 · 4.4 | — | — | — | ✅ |
| [**F364**](#f364) | Performance | Aporte do Fundo Soberano consultado no banco a cada pregão | M24 · 4.4 | — | — | — | ✅ |
| [**F366**](#f366) | Correção | Correções do playtest: retrospectivas, link do extrato e notícias no gráfico | M24 · 4.4 | — | — | — | ✅ |
| [**F367**](#f367) | Melhoria | Venda a descoberto e margem: recompra, encerrar e chamada à vista | M24 · 4.4 | — | — | — | ✅ |
| [**F368**](#f368) | Melhoria | Carteira: tabela de Renda variável com o Emprestar | M24 · 4.4 | — | — | — | ✅ |
| [**F369**](#f369) | Melhoria | Tela cheia do gráfico: segunda rodada | M24 · 4.4 | — | — | — | ✅ |
| [**F370**](#f370) | Correção | Correções da conferência: extrato, dica da boleta, posição vendida e profissões | M24 · 4.4 | — | — | — | ✅ |
| [**F371**](#f371) | Correção | Recompra e compra com margem que não usam o dinheiro da garantia | M24 · 4.4 | — | — | — | ✅ |
| [**F372**](#f372) | Correção | Correções da segunda conferência: reserva pendente e gestora | M24 · 4.4 | — | — | — | ✅ |
| [**F373**](#f373) | Correção | Extrato repete ou some linha quando um pregão passa entre as páginas | M24 · 4.4 | — | — | — | ✅ |
| [**F375**](#f375) | Correção | Proventos e taxas da gestora sobre todas as cotas | M24 · 4.4 | — | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 4.4 — Mesa do trader (M24)

> **Objetivo:** O detalhe do ativo vira mesa de operação: a lista de ações aguenta muitas ações, o gráfico abre em tela cheia com as notícias marcadas, o livro de ofertas e o rebalanceamento por meta chegam, e os gráficos seguem um molde só.
>
> **Serve:** N19, N15, N4
>
> **Progresso:** 30/32 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F221**](#f221) | Performance | Lista de ações que aguenta muitas ações | — | ✅ Concluído |
| 2 | [**F34**](#f34) | Feature | Gráfico de ações em tela cheia, com ferramentas de trader | — | ✅ Concluído |
| 3 | [**F197**](#f197) | Melhoria | Rebalanceamento por meta com vários ativos | — | ✅ Concluído |
| 4 | [**F167**](#f167) | Feature | Notícias do ativo como marcadores no gráfico de preço | — | ✅ Concluído |
| 5 | [**F345**](#f345) | Manutenção | Dívida do frontend: tipos da API, boleta dividida e arquivos no lugar | — | ✅ Concluído |
| 6 | [**F346**](#f346) | Manutenção | Dívida do backend: erros visíveis, dinheiro num lugar só e features sem ciclo | — | ✅ Concluído |
| 7 | [**F335**](#f335) | Feature | Venda a descoberto e compra com margem | — | ✅ Concluído |
| 8 | [**F336**](#f336) | Feature | Ordem stop e validade na boleta | — | ✅ Concluído |
| 9 | [**F349**](#f349) | Correção | Fundo Soberano não acha empresa elegível | — | ✅ Concluído |
| 10 | [**F350**](#f350) | Melhoria | Boleta: largura e a seção Avançado revistas | — | ✅ Concluído |
| 11 | [**F351**](#f351) | Correção | Correções do playtest: gráfico, toasts, importação, calendário e console | — | ✅ Concluído |
| 12 | [**F352**](#f352) | Performance | Tela de resultado esperando a lista de partidas | — | ✅ Concluído |
| 13 | [**F353**](#f353) | Melhoria | Tela cheia do gráfico redesenhada | — | ✅ Concluído |
| 14 | [**F354**](#f354) | Melhoria | Emprestar minhas ações: lugar e efeito do controle | — | ✅ Concluído |
| 15 | [**F355**](#f355) | Correção | Rebalanceamento por meta aplica o caixa aos pedaços | — | ✅ Concluído |
| 16 | [**F356**](#f356) | Correção | Primeira eleição acompanha a janela da partida | — | ✅ Concluído |
| 17 | [**F357**](#f357) | Correção | Central de dados atualizada para todos os jogadores | — | ✅ Concluído |
| 18 | [**F348**](#f348) | Feature | Extrato de caixa | — | ✅ Concluído |
| 19 | [**F362**](#f362) | Correção | Correções das promessas de campanha | — | ✅ Concluído |
| 20 | [**F363**](#f363) | Correção | Estatal não fundada tentada de novo depois de recarregar | — | ✅ Concluído |
| 21 | [**F364**](#f364) | Performance | Aporte do Fundo Soberano consultado no banco a cada pregão | — | ✅ Concluído |
| 22 | [**F366**](#f366) | Correção | Correções do playtest: retrospectivas, link do extrato e notícias no gráfico | — | ✅ Concluído |
| 23 | [**F367**](#f367) | Melhoria | Venda a descoberto e margem: recompra, encerrar e chamada à vista | — | ✅ Concluído |
| 24 | [**F370**](#f370) | Correção | Correções da conferência: extrato, dica da boleta, posição vendida e profissões | — | ✅ Concluído |
| 25 | [**F368**](#f368) | Melhoria | Carteira: tabela de Renda variável com o Emprestar | — | ✅ Concluído |
| 26 | [**F369**](#f369) | Melhoria | Tela cheia do gráfico: segunda rodada | — | ✅ Concluído |
| 27 | [**F371**](#f371) | Correção | Recompra e compra com margem que não usam o dinheiro da garantia | — | ✅ Concluído |
| 28 | [**F372**](#f372) | Correção | Correções da segunda conferência: reserva pendente e gestora | — | ✅ Concluído |
| 29 | [**F373**](#f373) | Correção | Extrato repete ou some linha quando um pregão passa entre as páginas | — | ✅ Concluído |
| 30 | [**F374**](#f374) | Correção | Correções do playtest: tela cheia, switch, ofertas, faixa do jornal, preço da cota e ⓘ | — | ⏳ Pendente |
| 31 | [**F375**](#f375) | Correção | Proventos e taxas da gestora sobre todas as cotas | — | ✅ Concluído |
| 32 | [**F376**](#f376) | Melhoria | Barra de filtros da lista de ações que não quebra linha | — | ⏳ Pendente |

### 5.0 — Base nova, futuros, cenários e estratégias (M25)

> **Objetivo:** A versão que quebra a compatibilidade e aproveita a quebra inteira: o banco é redesenhado, a retrocompatibilidade sai, os recálculos caros viram cópias gravadas aos poucos e o backtest corre rápido. Sobre essa base, a partida testa a carteira em muitos futuros e em cenários com objetivo, com bots que combinam estratégias e tomam crédito.
>
> **Serve:** N10, N12, N22, N31, N40
>
> **Progresso:** 0/11 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F358**](#f358) | Spike | Varredura dos recálculos caros que podem virar cópia derivada | — | 🔍 Em avaliação |
| 2 | [**F359**](#f359) | Manutenção | Fim da retrocompatibilidade na 5.0 | — | 🔍 Em avaliação |
| 3 | [**F360**](#f360) | Manutenção | Banco redesenhado para a 5.0, sem migration da 4.4 | [F358](#f358), [F359](#f359) | 🔍 Em avaliação |
| 4 | [**F361**](#f361) | Performance | Classificação da partida gravada a cada pregão | [F360](#f360) | ⏳ Pendente |
| 5 | [**F202**](#f202) | Performance | Backtest que corre mais rápido que a partida comum | — | 🔍 Em avaliação |
| 6 | [**F279**](#f279) | Feature | Estratégias automáticas novas e revisão das atuais | [F202](#f202) | 🔍 Em avaliação |
| 7 | [**F28**](#f28) | Feature | Muitos futuros (Monte Carlo) | — | ⏳ Pendente |
| 8 | [**F90**](#f90) | Feature | Cenários | — | ⏳ Pendente |
| 9 | [**F93**](#f93) | Feature | Rumores antecipados | — | ⏳ Pendente |
| 10 | [**F110**](#f110) | Feature | Combinar estratégias | — | ⏳ Pendente |
| 11 | [**F365**](#f365) | Manutenção | Enxugar o código do governo | — | ⏳ Pendente |

### 5.1 — Jogo pela internet e servidor (M27)

> **Objetivo:** Amigos de longe entram na sala por um link de convite, o servidor roda sem tela e com CORS certo, o jogo abre numa janela própria e o app conta o que há de novo.
>
> **Serve:** N2, N14
>
> **Progresso:** 0/6 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | — | 🔍 Em avaliação |
| 2 | [**F6**](#f6) | Feature | Link de convite pela internet no lobby | [F5](#f5) | ⏳ Pendente |
| 3 | [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | [F6](#f6) | ⏳ Pendente |
| 4 | [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | — | ⏳ Pendente |
| 5 | [**F14**](#f14) | Feature | Janela desktop nativa | — | ⏳ Pendente |
| 6 | [**F56**](#f56) | Feature | Novidades no app | — | ⏳ Pendente |

### 5.2 — Ensino (M28)

> **Objetivo:** O Como jogar ensina o jogo e os conceitos sobre as telas mais recentes, o jogo ganha o tema escuro, e a docs, a demonstração e o README mostram o jogo com tudo que entrou.
>
> **Serve:** N25, N19, N22, N15, N41
>
> **Progresso:** 0/13 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F158**](#f158) | Melhoria | Animações do Como jogar revistas | — | 🔍 Em avaliação |
| 2 | [**F132**](#f132) | Feature | Tópicos de "como se joga" do Como jogar | — | ⏳ Pendente |
| 3 | [**F133**](#f133) | Feature | Tópicos de conceitos do Como jogar | — | ⏳ Pendente |
| 4 | [**F131**](#f131) | Feature | Catálogo de padrões de vela | — | 🔍 Em avaliação |
| 5 | [**F193**](#f193) | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | [F158](#f158) | 🔍 Em avaliação |
| 6 | [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | — | 🔍 Em avaliação |
| 7 | [**F159**](#f159) | Feature | Rodada de novas conquistas e revisão das existentes | [F123](#f123) | 🔍 Em avaliação |
| 8 | [**F227**](#f227) | Feature | Intensidade das ligações e laboratório da economia | — | ⏳ Pendente |
| 9 | [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | — | ⏳ Pendente |
| 10 | [**F225**](#f225) | Docs | Conceitos de economia real na docs e nomeados na tela | [F140](#f140) | ⏳ Pendente |
| 11 | [**F37**](#f37) | Feature | Tema escuro | — | ⏳ Pendente |
| 12 | [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | — | ⏳ Pendente |
| 13 | [**F141**](#f141) | Docs | README com as features de hoje | [F139](#f139) | ⏳ Pendente |

### Sem versão

> Os itens ⏳ e 🔍 que ainda não entraram em nenhuma versão, do que mais destrava trabalho para o que menos ("Destrava" é quantos itens em aberto esperam por aquele). É daqui que sai a próxima versão; os 💤 ficam só no kanban.

| ID | Tipo | Resumo | Serve | Depende de | Destrava | Status |
| --- | --- | --- | --- | --- | --- | --- |
| [**F284**](#f284) | Feature | Ministério para o partido da base | N34 | — | 0 | ⏳ Pendente |
| [**F285**](#f285) | Feature | Modo daltonismo: limitar as cores às que um daltônico distingue | N20 | — | 0 | 🔍 Em avaliação |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | [F202](#f202) | 0 | 🔍 Em avaliação |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F374**](#f374) | Correção | Correções do playtest: tela cheia, switch, ofertas, faixa do jornal, preço da cota e ⓘ | M24 · 4.4 · 30º | 0 | Baixo | Bom | ⏳ |
| [**F376**](#f376) | Melhoria | Barra de filtros da lista de ações que não quebra linha | M24 · 4.4 · 32º | 0 | Médio | Bom | ⏳ |
| [**F358**](#f358) | Spike | Varredura dos recálculos caros que podem virar cópia derivada | M25 · 5.0 · 1º | 2 | — | — | 🔍 |
| [**F359**](#f359) | Manutenção | Fim da retrocompatibilidade na 5.0 | M25 · 5.0 · 2º | 2 | — | — | 🔍 |
| [**F202**](#f202) | Performance | Backtest que corre mais rápido que a partida comum | M25 · 5.0 · 5º | 2 | — | — | 🔍 |
| [**F28**](#f28) | Feature | Muitos futuros (Monte Carlo) | M25 · 5.0 · 7º | 0 | Alto | Bom | ⏳ |
| [**F90**](#f90) | Feature | Cenários | M25 · 5.0 · 8º | 0 | Alto | Bom | ⏳ |
| [**F93**](#f93) | Feature | Rumores antecipados | M25 · 5.0 · 9º | 0 | Médio | Médio | ⏳ |
| [**F110**](#f110) | Feature | Combinar estratégias | M25 · 5.0 · 10º | 0 | Médio | Bom | ⏳ |
| [**F365**](#f365) | Manutenção | Enxugar o código do governo | M25 · 5.0 · 11º | 0 | Médio | Médio | ⏳ |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.1 · 1º | 2 | — | — | 🔍 |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.1 · 4º | 0 | Baixo | Bom | ⏳ |
| [**F14**](#f14) | Feature | Janela desktop nativa | M27 · 5.1 · 5º | 0 | Baixo | Bom | ⏳ |
| [**F56**](#f56) | Feature | Novidades no app | M27 · 5.1 · 6º | 0 | Baixo | Bom | ⏳ |
| [**F158**](#f158) | Melhoria | Animações do Como jogar revistas | M28 · 5.2 · 1º | 1 | — | — | 🔍 |
| [**F132**](#f132) | Feature | Tópicos de "como se joga" do Como jogar | M28 · 5.2 · 2º | 0 | Médio | Bom | ⏳ |
| [**F133**](#f133) | Feature | Tópicos de conceitos do Como jogar | M28 · 5.2 · 3º | 0 | Baixo | Bom | ⏳ |
| [**F131**](#f131) | Feature | Catálogo de padrões de vela | M28 · 5.2 · 4º | 0 | — | — | 🔍 |
| [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | M28 · 5.2 · 6º | 1 | — | — | 🔍 |
| [**F227**](#f227) | Feature | Intensidade das ligações e laboratório da economia | M28 · 5.2 · 8º | 0 | Alto | Médio | ⏳ |
| [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | M28 · 5.2 · 9º | 1 | Alto | Bom | ⏳ |
| [**F37**](#f37) | Feature | Tema escuro | M28 · 5.2 · 11º | 0 | Médio | Médio | ⏳ |
| [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | M28 · 5.2 · 12º | 1 | Médio | Bom | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | 0 | Alto | Médio | ⏳ |
| [**F285**](#f285) | Feature | Modo daltonismo: limitar as cores às que um daltônico distingue | — | 0 | — | — | 🔍 |

---

## ⏳ Pendente

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F6** | Feature | Link de convite pela internet no lobby | N2 | — | M27 · 5.1 | [F5](#f5) | Médio | Médio | Alto | Bom |
| **F14** | Feature | Janela desktop nativa | — | — | M27 · 5.1 | — | Baixo | Baixo | Baixo | Bom |
| **F28** | Feature | Muitos futuros (Monte Carlo) | N10 | D7 | M25 · 5.0 | — | Alto | Alto | Alto | Bom |
| **F37** | Feature | Tema escuro | N15 | — | M28 · 5.2 | — | Médio | Baixo | Médio | Médio |
| **F56** | Feature | Novidades no app | N14 | — | M27 · 5.1 | — | Baixo | Baixo | Médio | Bom |
| **F60** | Feature | Modo servidor dedicado (--headless) | — | — | M27 · 5.1 | — | Baixo | Baixo | Baixo | Bom |
| **F81** | Manutenção | CORS restrito à mesma origem | — | — | M27 · 5.1 | [F6](#f6) | Baixo | Médio | Baixo | Médio |
| **F90** | Feature | Cenários | N22 | D18 | M25 · 5.0 | — | Alto | Médio | Alto | Bom |
| **F93** | Feature | Rumores antecipados | N31 | D18 | M25 · 5.0 | — | Médio | Médio | Médio | Médio |
| **F110** | Feature | Combinar estratégias | N4 | D8 | M25 · 5.0 | — | Médio | Médio | Médio | Bom |
| **F132** | Feature | Tópicos de "como se joga" do Como jogar | N25 | D21 | M28 · 5.2 | — | Médio | Baixo | Alto | Bom |
| **F133** | Feature | Tópicos de conceitos do Como jogar | N25 | D21 | M28 · 5.2 | — | Baixo | Baixo | Médio | Bom |
| **F139** | Docs | Demonstração regravada com o jogo de hoje | N25 | — | M28 · 5.2 | — | Médio | Baixo | Alto | Bom |
| **F140** | Docs | Docs reorganizada por tipo de leitor | N25 | D21 | M28 · 5.2 | — | Alto | Baixo | Alto | Bom |
| **F141** | Docs | README com as features de hoje | N25 | — | M28 · 5.2 | [F139](#f139) | Baixo | Baixo | Alto | Excelente |
| **F225** | Docs | Conceitos de economia real na docs e nomeados na tela | N41, N25 | D21 | M28 · 5.2 | [F140](#f140) | Alto | Baixo | Alto | Bom |
| **F227** | Feature | Intensidade das ligações e laboratório da economia | N41, N34 | D20, D21 | M28 · 5.2 | — | Alto | Médio | Médio | Médio |
| **F284** | Feature | Ministério para o partido da base | N34 | — | — | — | Alto | Médio | Médio | Médio |
| **F361** | Performance | Classificação da partida gravada a cada pregão | N40 | D24 | M25 · 5.0 | [F360](#f360) | Médio | Baixo | Alto | Bom |
| **F365** | Manutenção | Enxugar o código do governo | N34 | — | M25 · 5.0 | — | Médio | Baixo | Baixo | Médio |
| **F374** | Correção | Correções do playtest: tela cheia, switch, ofertas, faixa do jornal, preço da cota e ⓘ | N15, N19, N3 | — | M24 · 4.4 | — | Baixo | Baixo | Médio | Bom |
| **F376** | Melhoria | Barra de filtros da lista de ações que não quebra linha | N15 | — | M24 · 4.4 | — | Médio | Baixo | Alto | Bom |

<a id="f6"></a>
**F6 — Link de convite pela internet no lobby.** Origem: #77. Implementa o provider escolhido na F5 como subclasse de `TunnelProvider` (`start`/`stop`/`get_public_url`, a mesma interface do `lan_provider`), selecionável em `[server] provider` do TOML. O link copiável que o lobby já mostra para LAN passa a mostrar a URL pública quando o túnel está ativo. Abrir para a internet exige fechar antes a tomada do host: hoje ser host é ter o nickname do `config.toml`, e com o host desconectado qualquer jogador assume esse nickname por `/api/user/claim` e passa a poder parar a partida e apagar partidas salvas. O app gera um segredo a cada abertura e abre o navegador do host com ele; o servidor reconhece como host só a sessão que apresentou o segredo, e `/api/user/claim` recusa o nickname do host. O endereço de origem não distingue o host, porque num túnel o tráfego de fora costuma chegar ao servidor pela própria máquina. Gatilho: F5 concluída.
**Aceite:** um amigo fora da rede local entra na partida só abrindo o link, sem instalar nada; com o host desconectado, nenhum outro jogador consegue virar host.

<a id="f14"></a>
**F14 — Janela desktop nativa.** Troca o `webbrowser.open` de `main.py` por uma janela própria via `pywebview`, que usa o WebView do sistema operacional (WebView2 no Windows 10/11, já instalado) e é Python puro — entra no mesmo executável do PyInstaller sem toolchain nova. O uvicorn sobe numa thread e a janela aponta para `localhost`; se o WebView do sistema faltar, cai para o navegador como hoje. Flag no TOML para escolher. Não serve nenhuma necessidade listada (o jogo já funciona no navegador); o ganho é parecer um app desktop. Os convidados do multiplayer continuam entrando pelo navegador.

<a id="f28"></a>
**F28 — Muitos futuros (Monte Carlo).** Serve N10; condicionado por D7. Pede um plano de implementação em Opus antes do Sonnet: a orquestração de 100 partidas, a partida ativa única e a limpeza.

**O que o jogador passa a poder fazer.** Em vez de testar a estratégia num futuro gerado só, testá-la em muitos (ex.: 100, cada um com uma semente) e ver o resultado como distribuição: "perdeu para o CDI em 23 de 100 futuros; no pior, −35%; no do meio, +40% em 5 anos". Monte Carlo é a técnica de repetir a simulação com sorteios diferentes para ver a faixa de resultados possíveis, e não um só; a semente é o número que fixa o sorteio, então a mesma semente gera o mesmo futuro. Lê-se pela fração de futuros ruins e pelo pior caso: poucos futuros perdendo para o CDI é bom; uma estratégia que só ganha no histórico real e perde na maioria dos futuros plausíveis teve sorte, não mérito. É o backtest da F19 repetido sobre gerações do gerador da D14.

**Decisão.** Cada futuro é uma versão descartável na dimensão de versão da D7, um futuro por vez. Para cada semente: gerar o futuro, gravar as séries na versão da partida de backtest daquele futuro, rodar o backtest, guardar só o resultado e a semente e apagar as linhas. O pico fica em cerca de 50 mil linhas (37 ativos × 5 anos) em vez dos 5 milhões de 100 futuros gravados juntos. O motor não muda, e a D7 fica confirmada, sem virar "mesma interface".

**Por quê.** A dimensão de versão já existe: a versão 0 é a série comum e a versão N é a da partida de id N (`backend/core/repository/series_version.py`, com `reading_version` e `seen_by`). O backtest já cria uma partida gravada com id (`start`, com `is_backtest=True`, em `backend/features/backtest/service.py`). O motor chama o repositório direto, em cerca de 12 funções SQL de `backend/core/repository/stock.py`, `economic.py` e `corporate_event.py`, então um provedor em memória criaria uma segunda leitura da mesma série. E o gerador é determinístico pela semente (`SeriesGenerator.generate(seed)`, em `backend/features/import_data/synthetic.py`, devolve um `GeneratedSeries` em memória): o futuro se recria igual e não precisa ficar guardado.

**Plano.**

1. **Geração.** Em `synthetic.py` e `future.py`, onde `_rows` converte a série gerada em linhas para gravar.
2. **Gravação por versão.** Hoje a gravação só escreve na versão 0, por `replace()` em `backend/core/repository/generated_future.py`, e a tabela `GeneratedFuture` tem uma linha só (id = 1). Os futuros de Monte Carlo precisam de um caminho de gravação por versão que não passe por essa linha.
3. **Orquestração.** A rodada mora ao lado do backtest, em `backend/features/backtest/`, com as rotas em `backend/routes/backtest.py`: para cada semente, em fila, gerar, gravar na versão da partida de backtest, rodar o backtest, guardar o resultado e a semente e apagar as linhas e a partida de rascunho.
4. **Limpeza.** O cache de `EconomicRepository` é por (série, versão) e é limpo ao apagar cada versão.
5. **Resultado.** O que a tela mostra: a fração de futuros que perdem para o CDI, o pior caso e o do meio (a mediana: metade dos futuros fica abaixo, metade acima), com a nota de que 100 futuros têm margem de erro de cerca de 8 pontos para cada lado ("23 de 100" significa algo entre 15% e 31%). Mudou DTO e rota: `pnpm openapi`.

**Tempo da rodada.** Com o motor de hoje, 100 futuros de 5 anos em fila passam de 3 horas, o que é tempo demais para quem só quer testar uma estratégia. A feature inclui deixar a partida de backtest mais rápida, nesta ordem: (1) medir para onde vai o tempo de uma partida (`pnpm profile:match`), separando o que é banco do que é cálculo em Python; (2) cortar o que o backtest de Monte Carlo não precisa, como gravar no banco a cada dia o que só o resultado final usa; (3) avaliar reescrever em Cython os laços de cálculo que sobrarem no topo da medição. O Cython compila um trecho de Python para C: num laço de contas, o ganho costuma ser de 10 a 100 vezes; em tempo gasto no banco, o ganho é nenhum, e por isso a medição vem antes. O custo do Cython é o executável passar a depender de um compilador de C na hora de ser montado. O plano fixa a meta de tempo da rodada e, se ela não for alcançada, escolhe entre menos futuros, período menor ou rodar em segundo plano com barra de progresso.

**Pendências para o plano.** (a) Medir quanto dura um backtest de 5 anos (`pnpm profile:match`), porque o gargalo provável é a partida repetida 100 vezes e não as séries: pela F202, 10 anos com 7 bots levam perto de 4 minutos, então 5 anos levam perto de 2 e 100 futuros em fila passam de 3 horas. (b) A leitura cai na "partida ativa" quando não recebe id, o que supõe uma partida por vez, então a rodada é sequencial. (c) Gravar e apagar 5 milhões de linhas ao longo da rodada deixa espaço morto no Postgres (o espaço que o banco só devolve numa limpeza), e a limpeza precisa ser prevista. (d) O desenho do que a tela mostra, como descrito no passo 5.

**Aceite:** a mesma semente reproduz o mesmo resultado; ao fim da rodada não sobra linha das versões descartáveis nem partida de rascunho; a série comum (versão 0) e as partidas salvas ficam intactas; o resultado sai como distribuição, com o tamanho da amostra; a rodada de 100 futuros de 5 anos termina dentro da meta de tempo fixada no plano, com a medição de antes e de depois registrada.

<a id="f37"></a>
**F37 — Tema escuro.** Serve N15. Hoje só existe o tema claro (F26): o `:root` de `frontend/index.css` é a única fonte dos tokens, e o `@custom-variant dark` ficou inerte.

**Plano.**
1. Desenhar o tema escuro no canvas do Claude Design, sobre as mesmas telas da F26.
2. Reescrever os mesmos tokens num bloco `.dark`, com passos próprios das mesmas rampas, sem inverter as cores claras.
3. Validar as oito cores de gráfico contra a superfície escura com o validador de paleta da skill de dataviz.
4. Fazer o `lightweight-charts` ler as cores do token (`getComputedStyle`) em vez de fixá-las, para o gráfico de velas acompanhar.
5. Criar um card "Aparência" nas Configurações, com claro, escuro ou "seguir o sistema". A escolha fica no `localStorage`, por ser preferência deste navegador; o padrão é seguir o sistema (`prefers-color-scheme`).

**Gatilho:** quando o design escuro estiver fechado no canvas.

<a id="f56"></a>
**F56 — Novidades no app.** Serve N14. Como as notas de patch de um jogo: o `CHANGELOG.md` da F51 vai junto no executável, o backend o serve com a versão, e o lobby mostra as novidades da versão atual. Na primeira abertura depois de atualizar, o card ou o selo de novidades fica em destaque até ser aberto (o navegador guarda a última versão vista); aberto, mostra "O que há de novo na versão X" e dá acesso ao histórico inteiro. O lugar exato no lobby, que já está cheio, sai de uma iteração no Claude Design antes de implementar.

<a id="f60"></a>
**F60 — Modo servidor dedicado (`--headless`).** O mesmo executável, sem o navegador: para rodar numa VPS ou num PC ligado direto, sem ninguém jogando nele. `--headless` na linha de comando, ou `[server] headless = true` no `config.toml`, pula o `webbrowser.open` do `main.py`, que hoje roda sempre que o app é o executável, e imprime no terminal os endereços para entrar (o da rede local e, com a F6, o do túnel). O administrador é quem entra com o apelido de `[host] nickname`, que é como o host é definido hoje (`routes/simulation.py`). Como a recuperação de login é por apelido, num servidor exposto à internet qualquer um que digite esse apelido viraria o host; por isso, no modo servidor, o `config.toml` ganha `[host] pin`, e o login com o apelido do host só passa com ele. Serve a quem quer deixar uma sala aberta para os amigos entrarem quando quiserem, sem depender de o host estar com o computador ligado jogando.

<a id="f81"></a>
**F81 — CORS restrito à mesma origem.** O backend libera CORS para qualquer origem com credenciais (`allow_origins=["*"]` e `allow_credentials=True` no FastAPI, `cors_allowed_origins="*"` no Socket.IO). Não é necessário: o front é servido pelo próprio backend e, no `pnpm dev`, chega pelo proxy do Vite. Hoje o que protege o jogador de um site malicioso aberto durante a partida é o cookie `client_id` com `SameSite=Lax`, que o navegador não manda em requisição de outro site; o CORS liberado só deixa outro site ler as rotas que não pedem identidade. (1) Sai o `CORSMiddleware` de `main.py`. (2) O Socket.IO fica com `cors_allowed_origins` na mesma origem, mais `http://localhost:5173` quando o modo debug estiver ligado: o proxy do Vite troca o `Host` (`changeOrigin: true`) mas mantém o `Origin` do Vite, e o Socket.IO recusaria a conexão em dev sem essa exceção. (3) Teste manual antes de fechar: jogo pelo `localhost`, por outro computador da LAN pelo IP e pelo `pnpm dev`. Gatilho: junto com o link de convite pela internet, quando o servidor passa a ficar exposto fora da LAN.

<a id="f90"></a>
**F90 — Cenários.** Serve N22; condicionado por D18.

**O que o jogador passa a poder fazer.** Escolher, na criação da sala, um cenário histórico: uma partida montada com intenção, com texto de abertura, regras fixas e medalhas de bronze, prata e ouro. A partida continua vencida pelo modo de jogo e pelo ranking; as medalhas são um desafio por cima, que cada jogador cumpre ou não, individualmente. Todos os cenários ficam liberados, listados em ordem sugerida de dificuldade, cada um mostrando a melhor medalha que o jogador já conquistou. Não há campanha.

**O que existe.** O preset guarda só regras (`RULE_GROUP_FIELDS` em `backend/core/dto/preset.py`), sem texto de abertura, objetivo nem medalha, e os prontos nascem na migration inicial (`BUILT_IN_PRESETS`). A meta da corrida é avaliada em `backend/features/statistics/goal.py` e o ranking em `ranking.py` (`build_overview`); a queda máxima, a cota e o CDI do dia já saem de `risk.py`. As conquistas são gravadas por jogador na tabela `achievements`.

**Plano.**

1. **Medalhas.** Cada cenário tem três degraus, e cada degrau é uma lista de condições que o jogador precisa cumprir todas. O catálogo é pequeno e combinável: patrimônio final acima de um valor, retorno da cota acima do CDI acumulado no período e perda máxima (a maior queda do patrimônio desde o pico, `max_drawdown`). A perda máxima nunca vem sozinha, porque ficar parado no caixa a cumpriria: o degrau que a usa exige também uma condição de ganho, e a validação do cenário recusa o degrau que não a tem. Exemplo, Crise de 2008 com R$ 100 mil: bronze, terminar acima de R$ 100 mil; prata, terminar acima do CDI; ouro, terminar acima do CDI sem nunca cair mais de 20%. A avaliação é uma função pura, num módulo novo de `backend/features/statistics/`, que recebe o histórico do jogador e as medalhas do cenário e devolve o maior degrau cumprido. Os bots entram no ranking como sempre e não gravam medalha.
2. **Dado do cenário.** Tabela `scenario` por migration (D18), no molde do `preset`: nome, ordem de dificuldade, regras no mesmo formato do `config` do preset, texto de abertura e medalhas em JSON. As três linhas da primeira entrega entram na própria migration, como `BUILT_IN_PRESETS`, e por isso existem em instalação nova. Só há cenários que vêm com o app, sem editor.
3. **Trava.** O cenário escolhido grava `scenario_id` na partida (campo novo de `SimulationSettingsDTO`, nulo por padrão, no JSON de regras e sem migration, por D18). Ao criar a sala, o servidor confere que as regras enviadas são as do cenário: período, caixa inicial, aporte, modo de jogo, vida e imprevistos, impacto de preço, expansões e rumores (F93, sempre desligados) vêm fixos. Ficam livres o nome da sala e as ajudas de tela (modo Especialista); o número de jogadores e de bots não é travado. O lobby mostra os campos fixos desabilitados, com o seletor de cenário junto dos presets.
4. **Abertura.** A partida abre com o texto de abertura e as medalhas à vista.
5. **Fim da partida.** O relatório do ranking (`build_overview`) ganha, por jogador, a medalha obtida, mostrada ao lado da posição. A melhor medalha de cada jogador em cada cenário fica gravada na tabela nova `scenario_medal` (jogador, cenário, degrau, partida e data; chave jogador mais cenário), no molde de `achievements`; a gravação só troca o degrau por um maior.
6. **Lista de cenários.** Uma rota nova devolve os cenários na ordem de dificuldade com a melhor medalha do jogador, e o seletor do lobby a mostra.
7. **Primeira entrega.** Três cenários históricos, só com dados reais: Crise de 2008 (set/2008 a dez/2010, R$ 100 mil), Pandemia (jan/2020 a dez/2021) e Juros nas alturas (2015 a 2016, SELIC a 14,25% ao ano). Os valores das medalhas são calibrados na implementação, simulando em cada período três carteiras simples (100% CDI, 100% Ibovespa e meio a meio): o bronze é alcançável por quem não errou feio, e o ouro pede decisão boa. O caixa inicial, o aporte e o modo de jogo da Pandemia e dos Juros nas alturas saem junto da calibragem.
8. Mudou DTO e rota: `pnpm openapi`; tabelas novas: `pnpm db:revision`. `docs/docs/como-usar/lobby.md` descreve os cenários e as medalhas.

**Testes.** `tests/test_presets.py` ou um `tests/test_scenarios.py` novo: cada condição do catálogo; degrau com perda máxima sem condição de ganho recusado; histórico parado no caixa sem ouro nos três cenários; criação de sala recusada quando uma regra fixa difere do cenário e aceita com outro nome e outras ajudas; medalha gravada que só sobe de degrau; os três cenários presentes em banco novo.

**Fora deste card, como ideias futuras:** cenários criados pelo usuário; "Década perdida", que depende de o preset carregar um futuro gerado com choque (hoje não existe); e "Plano Real", que depende de haver dados de 1994.

**Aceite:** escolher um cenário trava as regras e mostra a abertura e as medalhas; ao fim da partida cada jogador vê a medalha obtida ao lado do ranking; a medalha fica gravada e aparece na lista de cenários; os três cenários existem em instalação nova; ficar 100% no caixa não dá ouro em nenhum deles.

<a id="f93"></a>
**F93 — Rumores antecipados.** Serve N31; condicionado por D18.

**O que o jogador passa a poder fazer.** Ligar, na criação da partida, uma opção de mercado desligada por padrão: o jornal da sala passa a publicar rumores, marcados como Rumor, de 3 a 10 pregões antes de um fato. O simulador já sabe o futuro, porque as séries até a data final estão no banco antes de a partida começar, reais ou geradas, e o rumor usa isso. Ao contrário do noticiário (F92), que conta o que já aconteceu, o rumor pede interpretação: pode se confirmar, ser alarme falso ou ser seguido de um movimento forte no sentido contrário. Rumor de queda seria quase de graça de obedecer (vender, ficar no CDI, recomprar); o alarme falso, o movimento contrário e a antecedência variável dão custo a obedecer sempre.

**O que existe.** As manchetes são da sala (`backend/features/notifications/news.py`, tabela `News`). As regras do jornal moram em `backend/features/newsroom/newsroom.py`: `strong_moves` e `copom_decision`, com os limiares em `companies.py` (variação mínima de 5%, 4 vezes a oscilação normal do ativo) e `macro.py`. As opções da partida estão em `SimulationSettingsDTO` (`backend/core/dto/simulation.py`).

**Plano.**

1. **Opção.** Campo `rumors_enabled: bool = False` em `SimulationSettingsDTO`, guardado no JSON de regras da partida, sem migration (D18), e listado em `RULE_GROUP_FIELDS` para o preset guardá-lo. No lobby é opção do mercado, fora do grupo das ajudas de tela: independe do modo Especialista (`expert_mode` só olha as ajudas) e liga-se com ou sem elas. Nos cenários (F90) a opção fica desligada e travada.
2. **Gerador.** Módulo novo `backend/features/newsroom/rumors.py`, chamado pelo `Newsroom` a cada pregão D com a opção ligada. Ele olha os 3 a 10 pregões seguintes nas séries guardadas e acha os fatos que os critérios de `strong_moves` e de `copom_decision` reconheceriam, olhando para a frente em vez de para trás. Para cada fato, a semente da partida (a mesma `random_seed` dos imprevistos, que o `Newsroom` passa a receber) e a chave do fato sorteiam se há rumor, a antecedência e o desfecho; o rumor sai no pregão D igual ao do fato menos a antecedência. O sorteio é determinístico: a mesma semente e o mesmo fato dão o mesmo rumor.
3. **Dado que falta.** A criação da partida não confere que as séries cobrem até a data final. Sem dado à frente, o fato não existe e não sai rumor; o alarme falso só sai quando a janela inteira de 10 pregões tem dado. O rumor lê a série guardada: com a expansão Governo & Política ligada, o preço da partida se afasta dela pelas ações dos jogadores, e o rumor acerta menos que os 60%. Isso é aceito como ruído a mais, e `docs/docs/como-usar/jornal.md` avisa.
4. **Desfecho.** De cada 100 rumores, 60 se confirmam, 25 são alarme falso e 15 são seguidos de movimento forte no sentido contrário. Os confirmados e os contrários nascem de fatos reais (75 de 100, na razão de 4 para 1), e só cerca de metade dos movimentos grandes ganha rumor, para que a ausência de rumor não garanta calmaria. O alarme falso é sorteado num alvo e numa data em que nenhum critério de movimento forte dispara nos 10 pregões seguintes, à razão de um para cada três rumores de fato real. Os falsos dependem da semente, então partidas do mesmo período com sementes diferentes têm alarmes falsos diferentes.
5. **Formatos.** Três, sorteados, pela regra "ou diz onde, ou diz para onde": setor com direção ("analistas veem risco no varejo", confirmado por movimento forte de um ativo do setor naquela direção), ativo sem direção ("mudanças na diretoria da X", confirmado por movimento forte do ativo) e macro sem direção (reunião do Copom fora do esperado, confirmada por mudança da SELIC). Nunca ativo e direção juntos. O desfecho contrário só cabe no formato com direção, porque só dá para contrariar uma direção dita: sorteia-se o desfecho e depois o formato entre os que cabem nele. As frases têm variações escolhidas por `pick`, de `newsroom/text.py`.
6. **Alcance.** A sala toda recebe o mesmo rumor, no jornal que já existe, sem caixa de entrada privada e sem pagamento. A manchete sai por `publish` com o tipo novo `NewsType.RUMOR` (enum e registro de tipos de manchete, com seção e nível padrão), e o jornal e o cartão de notícia (`frontend/features/news`) mostram a marca Rumor para distinguir do fato.
7. Mudou DTO: `pnpm openapi`. `docs/docs/como-usar/lobby.md` descreve a opção e `docs/docs/como-usar/jornal.md`, o rumor e as três saídas possíveis.

**Testes.** `tests/test_newsroom.py` ou um `tests/test_rumors.py` novo: opção desligada sem rumor; antecedência sempre entre 3 e 10 pregões; em muitas partidas sorteadas, as proporções ficam perto de 60/25/15; nenhum rumor com ativo e direção juntos; série sem dado à frente sem rumor e sem erro; duas sementes sobre o mesmo período dão alarmes falsos diferentes.

**Fora deste card, como ideia futura:** rumor privado sorteado para um ou dois jogadores, que depende de uma caixa de entrada por jogador.

**Aceite:** com a opção desligada nenhum rumor aparece; ligada, os rumores aparecem no jornal marcados como Rumor, de 3 a 10 pregões antes do fato; num teste com muitas partidas sorteadas as proporções ficam perto de 60/25/15; nenhum rumor traz ativo e direção juntos; duas partidas do mesmo período com sementes diferentes têm rumores falsos diferentes.

<a id="f110"></a>
**F110 — Combinar estratégias.** Serve N4; segue a D8. O jogador liga mais de uma estratégia ao mesmo tempo, cada uma com uma fatia do patrimônio (ex.: 30% em 100% no CDI e 70% no cruzamento de médias). O motor guarda, por jogador, a lista de estratégias com a fatia de cada uma e a origem de cada posição; cada estratégia recebe um contexto restrito à fatia dela (caixa e posições que ela comprou) e só opera dentro dele. A página de Estratégias passa de um interruptor para uma lista de fatias que somam 100%, e o log de ordens ganha o filtro por estratégia. Gatilho: F8 concluída e o uso pedir mais de uma estratégia.

<a id="f132"></a>
**F132 — Tópicos de "como se joga" do Como jogar.** Serve N25. Completa o grupo de passo a passo da janela (F126) com os tópicos que faltam: entrar na sala, avançar o tempo, aplicar em renda fixa, ler as estatísticas e pegar crédito. Cada um é animado como "Comprar uma ação": componentes reais do app no palco, com contextos e dados de exemplo, e cursor e destaque que medem o DOM; entra no registro `features/tutorial/lib/topics.ts` com a cena em `features/tutorial/topics/`. Cada tópico pede um roteiro no canvas antes do código (quais passos, quanto dura, o que o cursor toca), e quem precisar de um dado novo no palco o acrescenta em `stage-data.ts`. Cada tela declara o tópico dela para o aviso pelo contexto.

<a id="f133"></a>
**F133 — Tópicos de conceitos do Como jogar.** Serve N25. Completa o grupo de conceitos da janela (F126), ao lado de "Alavancagem": médias móveis, nota de risco, correlação e corte de perdas forçado. Cada um é uma ilustração numérica com um exemplo concreto, no molde de "Alavancagem" (`features/tutorial/topics/leverage.tsx`): números pequenos que mostram a ideia, texto curto e um aviso "Bom e ruim" que diz o que é valor bom e ruim. Entra no registro `features/tutorial/lib/topics.ts`, e a dica da métrica correspondente ganha o "Saiba mais" apontando para ele (campo `topic` do `MetricInfo`). Não pede roteiro animado: pede o desenho da ilustração no canvas.

**Corte de perdas forçado:** a chamada de margem e o corte parcial da venda a descoberto e da compra com margem (F335), nos dois lados. Ex.: comprar 100 ações a R$ 40 com R$ 2.000 emprestados deixa a sua parte em 50%; com a ação a R$ 28,57 ela cai a 30%, chega a chamada e, sem reposição até o pregão seguinte, o jogo vende só o que devolve 50%, com prejuízo. A "sua parte na operação" do card da posição ganha o "Saiba mais" para este tópico.

<a id="f139"></a>
**F139 — Demonstração regravada com o jogo de hoje.** Serve N25; retrabalho da F47 e da F48. A última publicação do branch `demo` é de 2026-10-21, e de lá para cá entraram dezenas de features que a demonstração não mostra: modo automático com estratégias e bots na sala, backtest, crédito, governo e eleição, cripto, indicadores técnicos e dicas de análise técnica, presets e linha do tempo do período no lobby, compra a mercado por valor na boleta, a janela "Como jogar". Plano: (1) **Inventário:** cruzar o `git log` de `frontend/src` desde a última publicação com as cenas de `scripts/demo/script.py` (lobby, ações, renda fixa, tempo, estatísticas, fechamento) e as screenshots de `docs/static/demo/screens/`, listando cena por cena o que mudou na tela e o que não tem imagem. (2) **Cenas que mudaram:** o lobby passa pelo preset e pela linha do tempo; a cena de ações usa a compra por valor e mostra o gráfico com um indicador ligado. (3) **Cenas novas:** uma do modo automático (escolher a estratégia e ver o bot negociar) e screenshots de crédito, governo, análise técnica, backtest e "Como jogar"; o banco-base da demo ganha o que essas telas precisarem (um ativo cripto, os indicadores do governo). (4) **Página das imagens:** cada screenshot nova ganha o nome que a página dos docs vai usar, e a lista de screenshots esperadas fica no próprio roteiro, para a reorganização da docs (F140) pedir imagem acrescentando uma linha. (5) `pnpm demo` e `pnpm demo publish`. Gatilho: agora; destrava o README (F141).

<a id="f140"></a>
**F140 — Docs reorganizada por tipo de leitor.** Serve N25; retrabalho da F48. As páginas cresceram junto com as features e misturam três leituras: o passo a passo de quem joga, a referência campo a campo e a explicação de como o simulador calcula (o lobby tem 3 mil palavras e uma seção "Como funciona internamente"; estatísticas e futuro gerado carregam a metodologia inteira no meio do guia). "Novidades" mora dentro de "Como Usar", o "Desenvolvimento" põe o setup lado a lado com notas internas (async × sync, investigação de lentidão, cotações em lote, ordenação de tabelas), e há features sem página para quem joga (modo automático e backtest só aparecem em `desenvolvimento/estrategias.md`; a janela "Como jogar" não aparece em lugar nenhum); a intro e o README ainda dizem "Estratégias automáticas: em breve". Guia de escrita: o Diátaxis (https://diataxis.fr), que separa tutorial (aprender fazendo), guia prático (resolver uma tarefa), referência (consultar) e explicação (entender o porquê). Plano: (1) **Auditoria** página por página contra o app de hoje: o que está desatualizado, o que falta e de qual dos quatro tipos é cada seção, numa tabela entregue ao usuário com a barra lateral proposta antes de mover arquivo. (2) **Barra lateral nova:** "Primeiros passos" (instalação e uma primeira partida curta, apoiada no tour), "Como usar" com uma página curta por tela dizendo o que dá para fazer nela, "Referência" (os campos do lobby, as regras de imposto, os tipos de ordem) e "Como funciona" (a nota da partida, o futuro gerado, o governo, a correlação), para onde a metodologia sai do meio dos guias. "Novidades" vai para a barra superior, ao lado da API. (3) **Desenvolvimento:** o caminho de quem contribui (setup, estrutura de pastas, convenções, contribuindo, versionamento) separado das notas internas, num subgrupo próprio. (4) **Páginas novas:** modo automático e bots na sala, backtest, e a menção à janela "Como jogar" na primeira partida. (5) **Tom:** caixa-alta, negrito em sequência, avisos em excesso e seções "Próximos passos" saem; cada página abre dizendo para que serve a tela, e toda métrica ganha a definição curta e um exemplo numérico. (6) Os links do README, do app (link de ajuda da sala) e entre páginas são conferidos depois de mover, com o build do Docusaurus, que já falha em link quebrado entre páginas (`onBrokenLinks`); os links de fora (README e app) são conferidos à mão. As imagens que faltarem entram no roteiro da demonstração (F139). Gatilho: agora; a auditoria do passo 1 não depende da regravação.

<a id="f141"></a>
**F141 — README com as features de hoje.** Serve N25; retrabalho da F48. O README lista o que o jogo fazia em 2026-10-21 e termina em "Estratégias automáticas: em breve", que já existe. Plano: (1) "O que ele faz" ganha modo automático com estratégias e bots, crédito, governo e eleição, cripto e análise técnica, cada um com uma frase e a imagem da demonstração regravada (F139); as seções com GIF ficam nas quatro ou cinco mais fortes, e o resto vai para "E também", que deixa de ter item "em breve". (2) O parágrafo de abertura e os tipos de partida conferidos contra o lobby de hoje (presets, período). (3) Os links para os docs apontam para as páginas da reorganização (F140) quando ela tiver mudado os caminhos. (4) A intro dos docs repete a mesma lista, e as duas mudam juntas. Gatilho: F139 publicada.

<a id="f225"></a>
**F225 — Conceitos de economia real na docs e nomeados na tela.** Serve N41 e N25; condicionado por D21. **Para quem:** quem joga e quer entender por que a economia da partida reagiu como reagiu, e quem lê a docs sem jogar. **O que cobre:** uma página por conceito na categoria de explicação que a reorganização da docs cria: juro real e juro real neutro, curva IS, lei de Okun, curva de Phillips, princípio de Taylor e a reação do Banco Central, defasagem da política monetária, meta de inflação e tolerância, credibilidade e expectativas, prêmio de risco, dinâmica da dívida (r − g) e espiral da dívida, primário que estabiliza a dívida e dominância fiscal. Cada página diz o que o conceito mede, um exemplo numérico, o que é valor bom e ruim, a fonte (relatório do Banco Central, artigo ou livro-texto) e como o jogo o implementa, com a fórmula e os coeficientes: é o lugar único dos números do modelo (D21), e a seção de economia interligada de `docs/docs/como-usar/governo.md` passa a apontar para as páginas. Cada página fecha com o que o jogo simplifica em relação à economia real, e uma página própria reúne as simplificações do modelo inteiro: as defasagens comprimidas, os coeficientes fixos em todas as épocas, o Banco Central que reage só à inflação (e não ao hiato do PIB) e o câmbio representado pelo prêmio de risco enquanto o dólar não entra na partida. O conteúdo parte dos conceitos e das explicações do [EconomicStatistics](https://github.com/LiloMarino/EconomicStatistics) (`frontend/shared/concepts/concepts.tsx` e `frontend/features/explainers/`), adaptado ao que o jogo faz, e as fórmulas entram com KaTeX no Docusaurus (`remark-math` e `rehype-katex`). **Na tela:** onde um texto do jogo cita um conceito ("segue o princípio de Taylor"), o nome dele vem com o sublinhado pontilhado do app e o cursor de interrogação, o mesmo `HoverCardTrigger term` de `frontend/shared/components/ui/hover-card.tsx` que o nome do padrão de candle usa no desafio. Passar o mouse ou focar abre um cartão no molde de `pattern-hint.tsx`, com três blocos. Primeiro, o nome e uma frase do que o conceito é, sem fórmula. Depois, "Na partida agora": o conceito aplicado ao estado da partida, como "IPCA 6,2% contra meta de 3,0%: o Copom tende a subir a SELIC na próxima reunião". Por fim, o "Saiba mais" para a página da docs. Os dois primeiros funcionam sem rede, e só o link depende dela. **Mecanismo:** um componente `ConceptTerm` em `frontend/shared/components/` e um catálogo dos conceitos em `frontend/shared/lib/` (chave, nome, frase e caminho da página da docs). Cada tela que cita o conceito passa o trecho da partida que o cartão lê, já resolvido pela tela, e o "Na partida agora" é montado a partir desse trecho. No mesmo bloco de texto, só a primeira menção ao conceito leva o sublinhado. Um teste confere que o caminho de cada conceito do catálogo existe em `docs/docs/`. Os pontos de partida são o painel da Economia (cada parcela leva o nome do conceito), a decisão do Copom, o prêmio de risco do Tesouro e o card da dívida. **Onde mora:** `docs/docs/`, na categoria de explicação. **Gatilho:** depois da reorganização da docs.

<a id="f227"></a>
**F227 — Intensidade das ligações e laboratório da economia.** Serve N41 e N34; condicionado por D20 e D21. Pede um plano de implementação em Opus antes do Sonnet, porque toca o núcleo da economia, as conquistas e o lobby.

**O que o jogador passa a poder fazer.** Ajustar no lobby três regras da partida, para quem quer aprender vendo o mecanismo. Quem não mexe em nada joga a partida padrão, que não muda: sem governo ela segue sendo a história.

**As três regras (as três entram).**

- **Intensidade.** Suave, Real e Exagerada multiplicam o desvio de todas as ligações por 0,5, 1 e 2. O desvio é a diferença entre a economia da partida e a da história (D20). Exemplo: se as medidas do governo deixam a inflação 1 ponto acima da história, a Suave a leva a 0,5 ponto acima, a Real mantém 1 e a Exagerada a leva a 2. Como o multiplicador age sobre "partida menos história", sem governo o desvio é zero e a partida continua sendo a história. A Exagerada serve para ver o efeito com clareza num mandato curto.
- **Laboratório.** Cada ligação liga e desliga, para ver o que cada uma faz sozinha. São seis: curva de Phillips (desemprego abaixo do normal empurra a inflação), reação do Banco Central (o juro sobe quando a inflação sobe), risco fiscal (dívida crescendo encarece o crédito), juro real na inflação (juro bem acima da inflação freia os preços), PIB na bolsa (economia mais fraca derruba as ações) e ciclo fiscal (a arrecadação acompanha o PIB). Com as estatais (F255), que saem antes, entra a sétima, o PIB da estatal, e ela ganha a chave aqui. O laboratório só liga e desliga: cada chave traz uma frase do mecanismo e um "Saiba mais" para a docs, sem coeficiente na tela (D21 deixa os números na docs). O número que o jogador vê é a parcela de cada ligação no painel da Economia, que também mostra quais ligações estão desligadas.
- **Credibilidade inicial.** Credibilidade, de 0 a 100, é a confiança do mercado de que o Banco Central segura a inflação. A partida começa com o Banco Central acreditado (100, o padrão) ou desacreditado. Desacreditado, começa em 40, valor fixo e ajustável na calibragem, e já paga prêmio de risco no primeiro dia (o prêmio é o juro extra que a dívida do governo paga por desconfiança: vale 2 pontos com credibilidade zero e cai na proporção, então 40 de 100 paga 60% de 2 pontos, ou 1,2 ponto). Para recuperar a confiança ele precisa manter o juro real na história ou subir a SELIC: cada reunião do Copom (a reunião em que o Banco Central decide a SELIC) que cumpre isso devolve 3 pontos, e com 8 reuniões por ano são 24 pontos por ano, o que dá no mínimo 2 anos e meio para voltar a 100. A regra vale porque a credibilidade é medida contra a história: um banco desacreditado que só copia a história recupera a confiança devagar. O 40 não vem de um ano real escolhido: 2002 e 2015 aparecem só como exemplo no texto da opção. A opção só aparece em partida com a expansão de governo, porque com Banco Central autônomo a credibilidade é sempre cheia (`AutonomousCentralBank`, em `backend/features/economy/monetary.py`).

**Placar e conquistas.** O placar da partida vale sempre. As conquistas só destravam com intensidade Real e todas as ligações ligadas. O Banco Central desacreditado conta normalmente para as conquistas, porque só dificulta. O motivo: ligação desligada e intensidade Suave facilitam, e a Exagerada dobra também o ganho (bolsa 10% acima da história vira cerca de 21%), o que permitiria farmar conquistas de retorno (repetir a partida fácil até acumular). A partida fora do padrão mostra o aviso "partida de laboratório: não destrava conquistas" no lobby e no painel da Economia. Ideia registrada, sem card: uma conquista própria para quem recuperar a credibilidade de 40 até 100.

**Plano.**

1. **Configuração.** As três regras são configuração da partida, escolhida no lobby; o padrão é Real, todas as ligações ligadas e Banco Central acreditado.
2. **Intensidade e laboratório.** As ligações e o desvio moram em `backend/features/government/linked_economy.py`, com as fórmulas em `backend/features/economy/links.py`. O desvio de cada ligação passa a sair multiplicado pelo fator de intensidade e zerado quando a ligação está desligada. O painel da Economia mostra a parcela de cada ligação e quais estão desligadas.
3. **Credibilidade.** As constantes e funções moram em `backend/features/economy/monetary.py` (`FULL_CREDIBILITY`, `CREDIBILITY_PREMIUM`, `next_credibility`). O ponto de partida da credibilidade, hoje sempre cheio, passa a ser o valor da regra; o prêmio e a recuperação seguem as funções que já existem.
4. **Conquistas.** Em `backend/features/achievements/` (`evaluator.py`, `catalog.py`, `service.py`) hoje nenhuma partida é excluída, então nasce aqui a marca de partida fora do padrão: intensidade diferente de Real ou alguma ligação desligada. Com a marca, nenhuma conquista da partida destrava; o Banco Central desacreditado não entra na marca.
5. **Telas e docs.** Aviso no lobby e no painel da Economia; cada chave do laboratório com a frase do mecanismo e o "Saiba mais" (D21), e a página da docs com os coeficientes. Mudou DTO e rota: `pnpm openapi`.

**Pendências para o plano.** (a) Confirmar se as seis ligações já são parcelas separadas do desvio, o que torna o liga e desliga barato. (b) Calibrar a Exagerada: a calibragem de 10 anos foi só em ×1, a bolsa segue a exponencial das forças (dobrar o desvio mais que dobra o efeito) e a espiral da dívida não tem teto (D20).

**Aceite:** a partida padrão sem governo continua idêntica à história; cada ligação desligada zera só a própria parcela no painel; a intensidade ×0,5 e ×2 multiplicam o desvio e ×1 não muda nada; a partida fora do padrão não destrava conquista e a com Banco Central desacreditado destrava; o desacreditado começa em 40 com prêmio de 1,2 ponto; a rodada de calibragem da Exagerada fica registrada.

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

<a id="f361"></a>
**F361 — Classificação da partida gravada a cada pregão.** Serve N40; segue a D24. A lista de partidas salvas e a rota de uma partida descobrem o líder e a colocação de cada jogador montando o relatório Geral inteiro (`build_overview_report`, com todos os snapshots de todos os jogadores) só para tirar dele o ranking. A partida terminada grava esse resultado no fim. A ativa, rodando ou pausada, refaz a conta a cada chamada: ~6 s de servidor ocupado disputando com o motor. A tela de Estatísticas aberta no meio da partida pede a lista inteira em segundo plano só para saber se a partida é em equipes e se terminou (`statistics-report/shared.tsx` e `overview-tab.tsx`).

A classificação de um dia só precisa do último valor de cada jogador. Pela D24 ela vira cópia derivada: uma linha por partida com o líder, a colocação de cada jogador e o resultado da meta e do último de pé, gravada no mesmo flush dos snapshots e reconstruível a partir deles. A lista e a rota leem a linha, e o cálculo pelo relatório vira o reconstrutor da linha que falta. O resultado guardado por ponto de retomada se funde nela. As Estatísticas passam a pedir só a rota de uma partida.

**Como medir:** a lista com 40 partidas salvas e uma ativa pausada, e a rota de uma partida ativa, antes e depois; o dia do motor pelo `profile:match`, para a gravação da linha não pesar no pregão.

**Aceite:** a rota de uma partida e a lista com a partida ativa respondem em menos de 50 ms no servidor; a classificação lida bate com a reconstruída até o mesmo dia; o dia do motor não fica mais lento além do ruído.

<a id="f365"></a>
**F365 — Enxugar o código do governo.** Achado na auditoria do `backend/features/government`. Por dentro, sai código morto, parâmetro que nenhuma função lê e regra escrita duas vezes. Por fora, nada muda: as mesmas telas, os mesmos números e os mesmos eventos gravados. Estimativa: umas 55 linhas a menos, nenhuma dependência a menos.

Simplifica sem perder nada:
- **Quem pode ser candidato, uma regra só:** `set_ticket` (`government_book.py:2151-2158`) e `_federation_candidate` (`:2419-2428`) checam a filiação a tempo, a elegibilidade e o vice de outra chapa, com as mesmas mensagens. Viram um `_ensure_can_run(person, party, cycle)`.
- **Juro real da história pelo helper:** a conta da SELIC de amanhã menos o IPCA de hoje está escrita à mão em `government_book.py:3990-3992`, ao lado do `_history_real_interest(day)` (`:4600`) que faz a mesma coisa.
- **Código morto:** `GovernmentBook.house_field` (`government_book.py:4892`, só repassa para `_house_field`), `house.Result.slate_of` (`house.py:101`) e `GovernmentState.is_federated` (`state.py:708`).
- **Parâmetros que a função nunca lê:** `_transfers(finalists)` (`government_book.py:4975`), `deal_broken(government_abbr)` (`headlines.py:990`), `_request(people)` (`house_panel.py:308`), `_history(today)` (`house_panel.py:345`), `_points(today)` (`map_timeline.py:153`), `_round(state)` (`panel.py:430`) e `build_preview(today)` (`promise_panel.py:116`, com a chamada em `simulation.py:1203`). Sai o parâmetro e o argumento de cada chamada, inclusive nos testes.
- **Ramos que nunca acontecem:** o filtro `if item is not None` em `government_book.py:815` e o `house.flag_rules(flags) if flags else house.flag_rules(None)` em `:1546`, que vira `house.flag_rules(flags or None)`.
- **Acordo recém-criado pelo ID:** `max(self.state.deals.values(), key=lambda d: d.id)` (`government_book.py:1751` e `:1863`) acha o acordo que acabou de ser gravado varrendo todos; lê `self.state.deals[deal_id]` com o próximo ID guardado antes de gravar.
- **Helpers repetidos:** `shared_flags` em `federations.py:163` e `deals.py:111`; `points` em `economy_panel.py:216` e `spending_panel.py:25`. Fica um de cada.
- **Linha do tempo refeita a cada mês da projeção:** em `budget_panel.py:191-196`, `timeline.with_measure(measure, effective)` roda dentro do lambda, uma vez por mês projetado; sai para fora e roda uma vez.

Corta flexibilidade que ninguém usa:
- `federations.effective_rejection(limit=voters.HUNDRED)` (`federations.py:153`): as 4 chamadas usam o teto padrão. O teto vira constante.
- `selic_cap()` (`government_book.py:3758`) só devolve `monetary.PRESIDENT_CAP`; as chamadas (`:3784`, `:3982` e `governance.py:319`) leem a constante.
- Métodos só de teste: `LinkedEconomy.links_until` (`linked_economy.py:224`) e `GovernmentBook.risk_premium_on` (`government_book.py:538`). Os testes passam a conferir pelo caminho que o jogo usa.

Fica como está, porque as cadeiras do Congresso por região ([F176](#f176)) vão usar: `house.distribute_lists(votes, alliances, seats, barrier)` (`house.py:214`) e `voters.merge(..., weights)` (`voters.py:452`), que reparte a mistura de cada lugar.

**Como se confere:** o `pnpm run check` passa e uma partida de teste do começo ao fim grava os mesmos eventos do governo de antes, comparados pelo replay.

<a id="f374"></a>
**F374 — Correções do playtest de 08/12: gráfico em tela cheia, switch, ofertas da renda fixa, faixa do jornal, preço da cota e dica ⓘ.** Achados na partida de 08/12/2026 com a lista curta da conferência. Decidido em 08/12/2026:

- **Botão de recolher as ferramentas da tela cheia:** é o menor controle da tela (`size="icon-xs"`, 24 px com ícone de 12 px, em `frontend/features/variable-income/components/stock-chart/drawing-toolbar.tsx:102-124`) e o ícone de painel (`PanelLeftClose`/`PanelLeftOpen`) lembra o de abrir e fechar a barra lateral do app. Fica no mesmo canto, com 32 px como o resto da coluna e setas duplas (`ChevronsLeft`/`ChevronsRight`). Se na tela ainda destoar, a alternativa é um botão "« Recolher" no pé da coluna, do tamanho das ferramentas, que recolhida mostra só "»": a troca é pergunta ao usuário, com a captura das duas.
- **Bolinha do switch fora do trilho:** desligado, a bolinha aparece deslocada para fora do trilho (visto no stop e na margem da boleta). O componente é `frontend/shared/components/ui/switch.tsx`; as classes parecem simétricas, então a causa se confirma no navegador antes do conserto, e o conserto fica no componente do design system.
- **Rolagem horizontal nas Ofertas do mês da renda fixa:** a ~1375 px a tabela (`frontend/features/fixed-income/pages/fixed-income.tsx`, linha em `components/offer-row.tsx`) passa da largura útil e ganha rolagem; o nome com os selos e as células `whitespace-nowrap` empurram as colunas. A tabela cabe sem rolagem de 1366 a 1920 px: o nome quebra em duas linhas (ou os selos descem para baixo dele) em vez de esticar a coluna.
- **Ferramenta Texto não põe o texto:** o clique abre o campo (`text-request-input.tsx`, com `autoFocus`), mas o `mousedown` que vem depois do `pointerdown` capturado (`frontend/features/variable-income/lib/chart-drawing-editor.ts:217`, `:309`) tira o foco, o `onBlur` responde com o campo vazio e o texto é descartado. Causa a confirmar no navegador. O campo continua aberto até o jogador confirmar ou sair dele de verdade.
- **Sai o período 1S do gráfico:** o jogo anda de pregão em pregão e 1S mostra 5 velas. `TIME_SCALES` (`frontend/features/variable-income/components/stock-chart/chart-config.ts:4`), o rótulo e os dias saem; os períodos ficam 1M, 3M, 1A, 3A, 5A e Tudo, e o gráfico continua abrindo em 1M.
- **Vão abaixo da faixa do jornal:** com o jornal em faixa, o formulário de Fundar gestora (`frontend/features/funds/components/fund-found-form.tsx:197`) e a boleta da Renda variável (`frontend/features/variable-income/pages/variable-income-details.tsx:197`) grudam no topo com `top-(--topbar-height)` e encostam na faixa. O topo do elemento preso passa a ser a altura do topo mais o vão que a página usa entre os cartões, e a altura máxima desconta o mesmo vão.
- **Preço da cota no gráfico diferente do livro:** a AURO11 mostrava R$ 79,88 no gráfico e R$ 343,98 na melhor venda do livro. O livro está certo (o formador vende ao PL por cota × 1,02). O gráfico aplica à cota de gestora o fator de mercado das ações, que segue a SELIC e o PIB do governo (`get_stock_details`, `backend/features/simulation/simulation.py:5522-5525`, via `PriceImpact._market`, `price_impact.py:157`, e `economic.stock_factor`, `backend/features/economy/layer.py:482-506`): R$ 115,29 × ~0,693 = R$ 79,88, com os degraus mensais desse fator. A cota de gestora tem fator 1 (o preço dela é o do livro e o do PL), e isso vale também para os outros que leem o fator: `statistics/operations.py:99`, `statistics/report.py:525` e `strategy/price_history.py:57`. A lista do mercado já mostra o preço sem o fator.
- **ⓘ acima da linha do texto:** na Profissão CLT, a ⓘ depois de "hoje +2,3%" da Hora extra fica acima da linha (`frontend/features/profession/components/clt-block.tsx:96-99`). O `InfoHint` (`frontend/shared/components/info-hint.tsx:20-27`) é um botão sem alinhamento dentro de um `<p>`; a ⓘ em linha com texto se alinha ao meio da linha, no próprio `InfoHint`, para valer em todo lugar que a usa assim.

**Testes:** o fator de mercado de uma cota de gestora é 1 com a SELIC e o PIB mudando, e o histórico do gráfico da cota é o preço gravado; a ferramenta Texto com um clique no gráfico mantém o campo aberto e grava o texto digitado; os períodos do gráfico não têm 1S.

<a id="f376"></a>
**F376 — Barra de filtros da lista de ações que não quebra linha.** Achado no playtest de 08/12/2026: em ~1400 px a barra de filtros da Renda variável (`frontend/features/variable-income/pages/variable-income.tsx:119-175`) quebra, e o bloco da direita ("Na carteira" e o select de Setor, num `ml-auto flex flex-wrap` com `min-w-[200px]` no Setor) cai sozinho para a linha de baixo, encostado à direita. A medida mostrou que a quebra é de todas as resoluções: os cinco controles pedem ~1336 px numa linha, e o card dá 1222 px em 1920 e 1036 px em 1366.

Decidido em 08/12/2026, no desenho pela impeccable (variante "Coluna de filtros"; HTML local em `.claude/trabalho/desenho-filtros-acoes/index.html`, modo foto `index.html?v=2&foto=1&estado=filtrado&oculta=faixa`):

- Os filtros saem da barra e viram uma coluna de 220 px à esquerda da tabela, dentro do mesmo card e separada por uma borda. De cima para baixo: "Na carteira" (switch com a contagem), "Tipo" como lista vertical de escolha única com a contagem de cada item, "Origem" como caixas de marcar com a bandeira e a contagem (várias marcadas ao mesmo tempo, nenhuma marcada vale todas) e "Setor" com o select.
- Acima da tabela, a busca (até 420 px) e, no fim da linha, o resumo "X de N ativos"; com algum filtro ligado, o resumo ganha "Limpar filtros" com o número de filtros ligados.
- A contagem de cada tipo é a da base da partida e não reage à busca nem aos outros filtros. Tipo sem nenhum ativo na partida some da lista.
- O gatilho do Setor diz "Todos os setores", e o select fica destacado (fundo `info-soft`) quando o valor sai do padrão.
- A tabela passa a `Table density="compact"`. Abaixo de 1536 px de janela (o `2xl`), a coluna "Faixa do dia" some, e as outras dividem a largura.
- O preço a partir de R$ 10.000 sai curto, pelo `displayMoneyCompact` ("R$ 342,2 mil"); as pontas da faixa do dia saem sem casa decimal ("R$ 330 mil"). Abaixo disso, o preço fica completo.
- Variantes de design system que nascem: o item do `ToggleGroup variant="list"` (o das lentes do mapa) com a contagem à direita; o mesmo item com caixa de marcar, para o `ToggleGroup` com `multiple`; e o `OptionSelect` destacado quando o valor sai do padrão.
- Medido no mock, com o bitcoin na lista: nada vaza nem rola de lado em 1366, 1400, 1440, 1536 e 1920 px.

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F5** | Spike | Spike: provider de túnel pela internet | N2 | — | M27 · 5.1 | — | Escolhe o provider da F6 |
| **F123** | Melhoria | Redesenhar o aviso de conquista desbloqueada | N22, N15 | — | M28 · 5.2 | — | Escolher o desenho do aviso no canvas; liga à F122 |
| **F131** | Feature | Catálogo de padrões de vela | N19 | — | M28 · 5.2 | — | Tópico do Como jogar com cada padrão animado |
| **F158** | Melhoria | Animações do Como jogar revistas | N25 | — | M28 · 5.2 | — | O visual numa rodada no canvas dedicada: animações atuais contra as primeiras, número do passo fora da cena, cursor e destaque, e o palco em tamanho real mostrando só o trecho do passo |
| **F159** | Feature | Rodada de novas conquistas e revisão das existentes | N22 | D1 | M28 · 5.2 | [F123](#f123) | Quais conquistas novas entram e o que muda nas existentes; decidido com o usuário numa rodada de ideias |
| **F193** | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | N25, N19 | D21 | M28 · 5.2 | [F158](#f158) | O molde do tópico em fases, quais indicadores entram primeiro e onde o 'i' abre o tópico sem cobrir a tela (F183). |
| **F202** | Performance | Backtest que corre mais rápido que a partida comum | N10 | D8 | M25 · 5.0 | — | Medir o dia do backtest por etapa e escolher quais custos saem do caminho dele (eventos em memória gravados em lote, leituras do que o motor acabou de gravar, trava por pregão, imposto por dia), e como vários backtests rodam ao mesmo tempo |
| **F279** | Feature | Estratégias automáticas novas e revisão das atuais | N4, N8 | — | M25 · 5.0 | [F202](#f202) | Medir as estratégias e os presets em várias bases e sorteios, fixar o limite de cada nível e escolher as estratégias novas |
| **F285** | Feature | Modo daltonismo: limitar as cores às que um daltônico distingue | N20 | — | — | — | Escolher o mecanismo (filtrar o seletor, recolorir na tela de quem liga ou reforçar além da cor) e medir o tamanho do conjunto distinguível sob as três simulações |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | — | [F202](#f202) | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F358** | Spike | Varredura dos recálculos caros que podem virar cópia derivada | N40 | D24 | M25 · 5.0 | — | Quais candidatos da lista viram cópia derivada |
| **F359** | Manutenção | Fim da retrocompatibilidade na 5.0 | — | D25 | M25 · 5.0 | — | Quais itens da varredura saem |
| **F360** | Manutenção | Banco redesenhado para a 5.0, sem migration da 4.4 | N40, N10 | D24, D25, D18 | M25 · 5.0 | [F358](#f358), [F359](#f359) | O desenho sai das duas varreduras |

<a id="f5"></a>
**F5 — Spike: provider de túnel pela internet.** Origem: #77. Candidatos da issue: LocalTunnel, Playit, zrok (sugestão para entrar na comparação: Cloudflare Quick Tunnel, que não exige conta). Falta medir, para cada um: (1) **quanto o `.exe` cresce** — critério eliminatório da issue; (2) se exige conta ou cadastro (fere N1); (3) se baixa binário em runtime ou vai empacotado; (4) se passa o WebSocket do Socket.IO; se não passar, se ao menos o polling atravessa (o SSE saiu na D13, então o polling é o único fallback). O cliente oficial do LocalTunnel é Node, o que provavelmente o elimina. Sai daqui com um provider escolhido para a F6.

<a id="f123"></a>
**F123 — Redesenhar o aviso de conquista desbloqueada.** Hoje o aviso (`achievement-toast.tsx`, aberto com `toast.custom` do sonner) é um cartão escuro de 380 px com uma faixa amarela de 3 px à esquerda, o ícone, o rótulo amarelo em maiúsculas ("Conquista desbloqueada"), o nome e a descrição; quando várias saem no mesmo dia, vira uma lista com "Ver todas". O incômodo existe, mas não está claro de onde vem: pode ser a faixa amarela do canto, o rótulo, o peso do cartão escuro, o tamanho ou a falta de movimento. Falta escolher o desenho depois de ver variantes lado a lado no canvas: (a) o cartão atual sem a faixa, com o ícone em destaque; (b) um cartão claro, no tema do app; (c) um formato compacto, com o ícone e o nome numa linha só e a descrição ao passar o mouse; (d) um formato de "selo" com a categoria e a cor dela. A rodada cobre os estados uma conquista, várias no mesmo dia, secreta revelada e conquista com barra de progresso completa, e decide a posição na tela e a entrada e saída. Sai daqui para Pendente com a variante escolhida.

<a id="f131"></a>
**F131 — Catálogo de padrões de vela.** Serve N19. Um tópico do "Como jogar" (F126) que lista todos os padrões que as dicas de análise técnica (F96) reconhecem, cada um com o ícone e o nome que aparecem no gráfico (o martelo com o símbolo dele, por exemplo). Navegar pelo catálogo mostra um padrão por vez, com a animação das velas se formando no molde dos roteiros do tutorial, o que o padrão costuma sugerir e o lembrete de que padrão não é garantia. Em aberto: se o catálogo é um tópico do tutorial ou uma tela própria, e se o card do padrão no gráfico ganha um "ver no catálogo". Gatilho: com as dicas de análise técnica e a janela "Como jogar" prontas.

<a id="f158"></a>
**F158 — Animações do Como jogar revistas.** Serve N25; retrabalho da F126. No playtest, o tutorial pareceu estranho: o estilo das animações ficou parecido com o do Create, e o número do passo que aparece no meio da animação, num círculo ao lado do alvo (`StepMarker` em `tutorial/stage/stage-kit.tsx:144`, número vindo de `topic-illustration.tsx:57`, usado em `buy-stock.tsx` e `order-types.tsx`), polui a cena. O salto para o trecho do passo ao clicar numa etapa funciona bem e fica como está. Falta escolher o visual numa rodada no canvas: comparar as animações atuais com as primeiras, feitas no canvas a partir das Dicas e truques do Factorio, decidir se o número sai da cena (o passo ativo já fica destacado na lista) e o que muda no cursor e no destaque. **Palco do tutorial (avaliado em 03/11):** a captura mostra o palco com a tela inteira encolhida a uns 70%, então o texto de 12 px do livro de ofertas chega a uns 8 px, e o marcador do passo cobre o texto que aponta. O desenho do retrato (palco em tamanho real mostrando só o trecho que o passo explica, o marcador numa margem à esquerda com uma linha até o alvo e os passos numa fileira abaixo) é coerente e o usuário o reconhece como a direção, mas não vai ser implementado a partir desse board: entra na rodada de canvas dedicada desta F, com o método completo (variantes e estados).

<a id="f159"></a>
**F159 — Rodada de novas conquistas e revisão das existentes.** Serve N22; segue a D1. Sessão de iteração com o usuário: ele dá as ideias, o Claude ajuda a pensar, critica e propõe, e a mesma rodada revê o catálogo atual (`backend/features/achievements/catalog.py`): quais conquistas ficam, quais mudam de condição ou de texto e quais saem. Vem depois da Gestoras, quando dá para ver todas as features que pedem conquista, e depois da redesenhada do aviso, para as conquistas novas já nascerem no desenho novo. Entra nela a conquista "Ordem com paciência", já planejada: coluna `order_type` em `event_equity` (mercado ou limitada), por migration, com as linhas antigas como mercado; o `Broker` grava o tipo na execução; uma `@metric` em `metrics.py` conta as execuções de ordem limitada do jogador, e a conquista entra no `catalog.py`. Vale qualquer ordem limitada executada, inclusive a que executa na hora porque o preço já estava bom. Sai daqui para Pendente com a lista aprovada e o plano de cada conquista nova.

<a id="f193"></a>
**F193 — Indicadores técnicos e padrões de vela explicados no Como jogar.** Serve N25 e N19. Hoje cada indicador técnico diz Compra, Venda ou Neutro, com um "i" de texto curto que não ensina a ler, e o "i" dos padrões de vela nem abre. A ideia do playtest de 31/out: um tópico por indicador no Como jogar, em fases: o que é e como se calcula; por que ele aponta compra ou venda; um caso em que acerta; as ressalvas, quando ele engana. O "i" do indicador abre o tópico na aba dele. O mesmo molde serve aos padrões de vela, junto do catálogo (F131). As ordens a mercado e limitada já têm o tópico "Ordem a mercado e limitada" (`tutorial/topics/order-types.tsx`), que mostra a limitada esperando o preço chegar ao limite, e ficam como estão.

<a id="f202"></a>
**F202 — Backtest que corre mais rápido que a partida comum.** Serve N10; segue a D8. Depois da correção do dia que crescia, o backtest de 10 anos com 5 bots já fica mais rápido a cada pregão, mas ainda corre no ritmo de uma partida comum na velocidade máxima. Pelo `profile:match`, com 7 bots o dia custa ~90 ms: os ~2.500 pregões de 10 anos levam perto de 4 minutos. Um backtest não tem ninguém olhando cada pregão, então tudo o que o dia faz para a tela e para retomar a partida no meio é custo sem retorno.

**Segundo motivo: o bot treinado por neuroevolução (F347).** A evolução dá nota a cada rede com um backtest inteiro, então uma rodada de treino pede milhares deles: 100 redes por 50 gerações são 5.000 backtests, e a 4 minutos cada isso são 14 dias de máquina. Por isso o alvo é o backtest mais rápido que o motor permitir, e não só a metade do tempo do aceite: a 10 s por backtest de 10 anos, as mesmas 5.000 notas levam 14 horas; a 2 s, menos de 3. O ganho vem de otimizar o próprio motor, pela D8, e de rodar vários backtests ao mesmo tempo, um por núcleo, já que a evolução avalia a população inteira de uma vez.

O backtest já pula os avisos por pregão e o governo e grava os snapshots em lote (`_record_backtest_day`, `flush_backtest`). O que continua igual à partida comum, e é candidato a sair do caminho do dia: gravar no banco os eventos de cada pregão no `flush` em vez de acumular em memória e gravar em lote, ler do banco o que o próprio motor acabou de escrever (fluxos de ordens no fator de impacto, preços do dia), a trava do motor tomada a cada pregão, e o cálculo do imposto e do caixa por dia. Para os backtests em paralelo, a leitura que cai na "partida ativa" quando não recebe id passa a receber o id da partida, e cada backtest grava na sua. Pela D8 o executor rápido é o mesmo motor com as mesmas estratégias e as mesmas regras do dia: muda só onde o dado mora enquanto o backtest corre e quando ele vai para o banco.

**Como medir:** o tempo total do backtest de 10 anos com 5 bots, três rodadas no banco de teste, junto da medida por etapa do dia do modo debug e de um perfil do motor (yappi) de 200 pregões, antes e depois. Para conferir que o resultado não mudou, o mesmo backtest com a mesma semente dá o mesmo patrimônio final de cada bot, centavo por centavo.

**Aceite:** o backtest de 10 anos com 5 bots leva no máximo metade do tempo de 2.500 dias de partida comum com os mesmos bots, e o patrimônio final de cada bot sai igual ao de antes da mudança com a mesma semente.

<a id="f279"></a>
**F279 — Estratégias automáticas novas e revisão das atuais.** Serve N4 e N8. As estratégias automáticas e os bots foram desenhados antes do governo, do dólar, do crédito e das expansões. Precisa conferir se continuam competitivas e se faltam estratégias que usem o que entrou. Roda muitos backtests, por isso vem depois do backtest mais rápido.

**Dificuldade, modelo decidido:** o nível é global, medido, e não relativo a cada estratégia. Cada par estratégia + preset de parâmetros recebe Fácil, Médio ou Difícil pela medição: backtests em várias bases e vários sorteios contra a mesma referência da calibração das profissões (o poupador da sala), para o ativo sorteado não decidir o resultado (na base atual o buy and hold vence porque compra bitcoin). Uma estratégia fraca pode não ter nenhum preset Difícil (a 100% CDI talvez seja Fácil em qualquer parâmetro), e uma forte pode ser Difícil em todos. Os presets saem da medição: o padrão de hoje, o de melhor média nas bases e sorteios (e não o campeão de uma base só, que decora o passado) e o que gira demais e paga taxa e imposto. Ao adicionar um bot específico, a estratégia mostra os seus presets com o nível global de cada um; no sorteio de bots, o seletor de nível sorteia só entre os pares daquele nível, então "10 bots Difícil" são 10 pares que mediram Difícil. Partidas salvas continuam com os parâmetros de hoje.

**Estratégias novas** incluem as de renda fixa e de alocação, no molde da 100% CDI, além das de gráfico.

<a id="f285"></a>
**F285 — Modo daltonismo: limitar as cores às que um daltônico distingue.** Serve N20.

**O que o jogador passa a poder fazer.** Ligar uma opção "modo daltonismo", como os jogos têm, e ver jogadores e partidos só em cores que ele distingue. Com o modo desligado, as cores seguem escolhidas só pelo contraste e pela distância ΔE normal, sem a restrição de daltonismo.

**O que existe.** As 12 cores dos jogadores e as 20 dos partidos foram escolhidas para visão normal: contraste de 3 para 1 contra o fundo e ΔE (CIEDE2000, o quanto duas cores parecem diferentes; perto de 10 dá para distinguir lado a lado) de pelo menos 12. Simulando daltonismo (modelo de Machado, 2009: protanopia é a falta dos cones do vermelho, deuteranopia a dos cones do verde e tritanopia a dos cones do azul), vários pares colapsam. Na paleta de 16 cores medida, 19 pares ficam abaixo de ΔE 12 na protanopia, 25 na deuteranopia e 20 na tritanopia. Os piores: Caramelo e MNV (0,8 na protanopia), Vermelho e Caramelo (2,8 na deuteranopia) e Verde-água e o cinza do partido sem cor (2,4 na deuteranopia). Mesma ordem de grandeza da paleta das tintas do Minecraft, que a avaliação comparou.

**Falta decidir o mecanismo.**

1. Filtrar o seletor: com o modo ligado, o seletor oferece só um subconjunto de cores distinguíveis nas três simulações. É o mais simples, mas só vale para a cor que a pessoa escolhe; as cores que os outros escolheram ficam como estão e duas delas ainda podem se confundir.
2. Recolorir na tela de quem liga: o navegador troca a cor mostrada de cada jogador e de cada partido por uma de um conjunto distinguível, sem mexer no que o servidor guarda (a cor é só de exibição). Cobre as cores dos outros. O preço: a tela de quem liga o modo não bate com a dos demais.
3. Reforço além da cor: sigla, listra ou forma junto da cor, no mapa e nos gráficos. Vale para qualquer tipo de daltonismo, mas cada gráfico precisa de desenho próprio.

Recomendação: começar pelo 2, porque cobre as cores dos outros sem tocar no servidor, e deixar o 3 para onde só a cor carrega a informação (o mapa). O tamanho do conjunto distinguível sai de medir o ΔE sob as três simulações.

<a id="f347"></a>
**F347 — Bot treinado por neuroevolução (NEAT e EvoX).** Serve N8 e N4; segue a D8 e a D16. Uma estratégia nova cuja decisão é uma rede neural evoluída. A cada pregão a rede recebe o que um trader olharia: os indicadores técnicos que o app já calcula (MACD, IFR, médias móveis, Bollinger, estocástico), o preço, o caixa, as posições e o CDI, e devolve as ordens. Os indicadores entram como entradas prontas, então a rede começa sabendo o que um trader sabe e a evolução descobre como combiná-los. A nota de cada rede é o resultado dela num backtest: o patrimônio final ou a nota geral da partida (D10). Essa nota não tem derivada útil: mudar um peso um pouco quase nunca muda a ordem que a rede dá, então o patrimônio fica igual e o ajuste por gradiente (Adam) não tem inclinação para seguir. Sobra a busca sem gradiente, que só precisa da nota: o NEAT, que evolui a estrutura e os pesos da rede, e os algoritmos do EvoX (CMA-ES, PSO), que ajustam os pesos de uma rede de forma fixa e rodam na GPU em JAX. Cada nota é um backtest inteiro, então a rodada de treino depende do backtest rápido (F202). A rede treinada vira um arquivo de pesos carregado por uma classe de estratégia do app, como as prontas (D16).

<a id="f358"></a>
**F358 — Varredura dos recálculos caros que podem virar cópia derivada.** Serve N40; segue a D24. A lista de partidas salvas mostrou dois recálculos que crescem com cada partida jogada: o ranking refeito pelo relatório Geral e o último dia de cada partida, achado varrendo ~775 mil eventos de caixa e ~922 mil snapshots (`resume_point`). A varredura procura os outros: rotas e relatórios que refazem, a cada pedido, uma conta sobre o histórico, os eventos ou os snapshots, e cujo resultado muda pouco entre um pedido e outro.

**Como fazer:** as rotas do painel Desempenho e os perfis por rota numa partida longa (10 anos, 5 bots) com todas as telas caras abertas; o relatório de cada aba das Estatísticas; os replays feitos na leitura (posições de fundo, crédito). Para cada candidato, a lista diz o custo medido, a fonte da verdade, a cópia proposta, quando ela atualiza (qual flush), como se reconstrói e o custo estimado no dia do motor.

**Aceite:** a lista ordenada por custo chega ao usuário; cada item escolhido vira card da 5.0 ou entra no desenho do banco novo.

<a id="f359"></a>
**F359 — Fim da retrocompatibilidade na 5.0.** Segue a D25. A 5.0 já quebra a compatibilidade, então todo código que existe só para aceitar dado, formato ou configuração de versão anterior sai de uma vez. Entra aí também o que melhorias passadas deixaram na solução compatível para não quebrar.

**Como fazer:** primeiro uma varredura (Haikus, com arquivo:linha) de leitura tolerante de formato antigo, valor padrão que só serve a partida salva antiga, chave antiga do `config.toml` aceita por apelido, conversão de evento ou de JSON guardado, e ramo condicionado à versão de origem. A lista vai ao usuário, com o que cada item simplifica; o aprovado é removido junto do banco novo.

**Aceite:** os itens aprovados saíram, o check passa e o changelog da 5.0 lista o que deixou de valer para quem atualiza.

<a id="f360"></a>
**F360 — Banco redesenhado para a 5.0, sem migration da 4.4.** Serve N40 e N10; segue a D24, a D25 e a D18. A 5.0 é maior: pela D18, a linha de migrations recomeça numa só, e as partidas e os ativos da 4.4 não passam (o banco antigo vai para o backup). Isso libera a modelagem do zero: tabelas, chaves e índices, onde mora cada cópia derivada que as varreduras escolherem (a classificação da partida, o último dia de cada partida) e o que o backtest rápido pede (gravação em lote, leitura pela partida e não pela "partida ativa").

**Entrada:** a lista da varredura dos recálculos caros e a da retrocompatibilidade. **Saída:** o diagrama novo na docs (`diagrama-banco-dados.mdx`), a migration inicial única com o catálogo e o commit com `!`.

**Aceite:** a suíte passa sobre o banco novo; o `profile:match` e as rotas medidas na varredura não pioram, e as escolhidas melhoram pelo número dela.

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
| **F34** | Feature | Gráfico de ações em tela cheia, com ferramentas de trader | N19 | — | M24 · 4.4 |
| **F167** | Feature | Notícias do ativo como marcadores no gráfico de preço | — | — | M24 · 4.4 |
| **F197** | Melhoria | Rebalanceamento por meta com vários ativos | N4 | — | M24 · 4.4 |
| **F221** | Performance | Lista de ações que aguenta muitas ações | N40 | — | M24 · 4.4 |
| **F335** | Feature | Venda a descoberto e compra com margem | N43 | — | M24 · 4.4 |
| **F336** | Feature | Ordem stop e validade na boleta | N43 | — | M24 · 4.4 |
| **F345** | Manutenção | Dívida do frontend: tipos da API, boleta dividida e arquivos no lugar | N15 | — | M24 · 4.4 |
| **F346** | Manutenção | Dívida do backend: erros visíveis, dinheiro num lugar só e features sem ciclo | N3 | — | M24 · 4.4 |
| **F348** | Feature | Extrato de caixa | N3, N43 | — | M24 · 4.4 |
| **F349** | Correção | Fundo Soberano não acha empresa elegível | N34 | — | M24 · 4.4 |
| **F350** | Melhoria | Boleta: largura e a seção Avançado revistas | N43 | — | M24 · 4.4 |
| **F351** | Correção | Correções do playtest: gráfico, toasts, importação, calendário e console | N15 | — | M24 · 4.4 |
| **F352** | Performance | Tela de resultado esperando a lista de partidas | N40 | — | M24 · 4.4 |
| **F353** | Melhoria | Tela cheia do gráfico redesenhada | N19 | — | M24 · 4.4 |
| **F354** | Melhoria | Emprestar minhas ações: lugar e efeito do controle | N43 | — | M24 · 4.4 |
| **F355** | Correção | Rebalanceamento por meta aplica o caixa aos pedaços | N4 | — | M24 · 4.4 |
| **F356** | Correção | Primeira eleição acompanha a janela da partida | N34 | — | M24 · 4.4 |
| **F357** | Correção | Central de dados atualizada para todos os jogadores | N23 | — | M24 · 4.4 |
| **F362** | Correção | Correções das promessas de campanha | N34 | — | M24 · 4.4 |
| **F363** | Correção | Estatal não fundada tentada de novo depois de recarregar | N34 | — | M24 · 4.4 |
| **F364** | Performance | Aporte do Fundo Soberano consultado no banco a cada pregão | N34, N40 | — | M24 · 4.4 |
| **F366** | Correção | Correções do playtest: retrospectivas, link do extrato e notícias no gráfico | N15 | — | M24 · 4.4 |
| **F367** | Melhoria | Venda a descoberto e margem: recompra, encerrar e chamada à vista | N43 | — | M24 · 4.4 |
| **F368** | Melhoria | Carteira: tabela de Renda variável com o Emprestar | N43 | — | M24 · 4.4 |
| **F369** | Melhoria | Tela cheia do gráfico: segunda rodada | N19 | — | M24 · 4.4 |
| **F370** | Correção | Correções da conferência: extrato, dica da boleta, posição vendida e profissões | N43, N15 | — | M24 · 4.4 |
| **F371** | Correção | Recompra e compra com margem que não usam o dinheiro da garantia | N43 | — | M24 · 4.4 |
| **F372** | Correção | Correções da segunda conferência: reserva pendente e gestora | N43, N4, N23, N33 | — | M24 · 4.4 |
| **F373** | Correção | Extrato repete ou some linha quando um pregão passa entre as páginas | N3 | — | M24 · 4.4 |
| **F375** | Correção | Proventos e taxas da gestora sobre todas as cotas | N41, N23 | — | M24 · 4.4 |

<a id="f34"></a>
**F34 — Gráfico de ações em tela cheia, com ferramentas de trader.** Serve N19; segue a D2. Um botão no card "Histórico de Preços" abre o gráfico em tela cheia, com os indicadores da F33 e o que uma plataforma de trader oferece: barra de ferramentas de desenho (linha de tendência, linha horizontal de suporte e resistência, canal, retângulo, retração de Fibonacci, texto), régua que mede variação % e pregões entre dois pontos, escala logarítmica, legenda com abertura, máxima, mínima, fechamento e volume do candle sob o cursor, comparação com outro ticker ou com o Ibovespa em %, e uma boleta compacta para comprar e vender sem sair da tela. Tudo entra na mesma entrega: a comparação e a boleta são o que faz da tela uma mesa de operação. Os desenhos ficam salvos por jogador e ticker numa tabela nova (`chart_drawings`, com os pontos em JSON), entrando por migration (D9). A posição da boleta se decide no código, e uma sessão de canvas entra só se o resultado ficar ruim.

**Biblioteca: `lightweight-charts`, decidida pelo protótipo avulso.** O protótipo desenhou nas duas opções, com as velas de PETR4 e VALE3 de uma partida do banco de teste, a linha de tendência, o Fibonacci, a comparação em % e a anotação de vela. O KLineChart pediu menos código (185 linhas contra 329), mas a diferença vem quase toda de uma base comum aos desenhos e de um editor que cria, seleciona, arrasta e apaga, escritos uma vez só; depois deles, a linha de tendência custou 6 linhas e o Fibonacci 24. Pesaram a favor do `lightweight-charts`: o app já o usa em cinco arquivos (o gráfico de ações, as anotações de padrão de vela, o `ChartOverlay` e o gráfico de sinais das estratégias), e trocar obrigaria a migrar tudo ou carregar as duas bibliotecas; o KLineChart teve dois defeitos que falham sem erro no console (um `Map` no `extendData` chega vazio, e mudar o `extendData` não recalcula, o que deixou a comparação em -16,94% onde a conta dá -16,02%); pegar a linha com o mouse pede chegar a 2 px nele, fixo, contra 6 px ajustáveis no editor próprio; e o visual sai melhor sem ajuste. O tamanho pela rede empata (59,4 KB contra 60,9 KB em gzip).

**Como fica no `lightweight-charts`:** as ferramentas de desenho são primitives da versão 5 sobre a base e o editor do protótipo (`.claude/trabalho/prototipo-grafico/src/`), que atende desenhos de dois pontos; o canal, de três, pede generalizar o editor. A legenda do candle sob o cursor se escreve (não vem pronta). Os desenhos guardam o índice do pregão, convertido em data para salvar em `chart_drawings`. A comparação usa o eixo percentual (`PriceScaleMode.Percentage`) com a segunda série alinhada por data, e a escala logarítmica vem pronta. A anotação de vela reaproveita `chart-annotations.ts` e o `ChartOverlay`. O logo da TradingView no canto do gráfico fica ligado, como no card "Histórico de Preços": ele é o link que a licença pede.

**Decidido na implementação:**
- Os desenhos são por partida: a chave é partida, jogador e ticker, e apagar a partida apaga os desenhos.
- A comparação usa o eixo em %, que exclui a escala logarítmica. Ligar a comparação trava o log, com a dica "a comparação usa a escala em %", e desligá-la devolve o log como estava.
- A régua é temporária: some no próximo clique ou no Esc e não é salva.
- Entram também:
  - o ímã nas velas, que gruda o ponto na abertura, máxima, mínima ou fechamento mais perto;
  - um botão que apaga todos os desenhos do ticker, com confirmação;
  - atalhos de teclado, uma tecla por ferramenta, com Esc para cancelar.

<a id="f167"></a>
**F167 — Notícias do ativo como marcadores no gráfico de preço.** Serve N31. As manchetes do noticiário (F92) sobre a própria empresa aparecem também na tela do ativo, como marcadores no gráfico de preço, com a manchete ao passar o mouse; as do setor e da economia ficam só no Jornal. O marcador entra pelo mesmo caminho das anotações de vela (`chart-annotations.ts` e o `ChartOverlay` do `lightweight-charts`), então o formato e o agrupamento de várias notícias no mesmo pregão se decidem no código, no molde dos marcadores de padrão de vela; a tela vai ao canvas depois de pronta, para registro.

**Decidido na implementação:**

- **Quais manchetes:** as que citam o ticker. As da economia não citam nenhum, e não existe manchete só de setor.
- **Onde e quando:** um selo na base do gráfico, no esquema dos selos de provento e desdobramento: sempre visível, no modo linha e no modo vela, com ou sem as dicas do gráfico, e com o item "Notícia" na legenda. Um selo por pregão, com o número de manchetes quando há mais de uma; no pregão que também tem provento ou desdobramento, o selo da notícia fica acima.
- **Preferências:** seguem as do Jornal. O tipo de manchete desligado não aparece, e o tipo "só carteira" aparece só para quem tem o ativo.
- **Ao passar o mouse:** com o cursor num pregão com notícia, uma caixa junto ao selo mostra as manchetes do dia (até 3, e "mais N").
- **Cor:** verde quando a manchete é de alta, vermelha quando é de queda, neutra sem variação.
- **Dado:** uma rota com as manchetes do ativo na partida, e a manchete nova chega pelo aviso que o Jornal já recebe.

<a id="f197"></a>
**F197 — Rebalanceamento por meta com vários ativos.** Serve N4. Hoje o `TargetRebalance` (`backend/features/strategy/rebalance.py:55`) divide só entre um ativo de ações (BOVA11 por padrão) e a renda fixa de liquidez diária: a meta em ações vai de 10% a 90% (padrão 60%), e o desvio máximo, de 1 a 20 pontos (padrão 5). O playtest de 31/out pediu configurar a meta de cada classe.

**O que muda:** os parâmetros viram uma lista de alvos, cada um com um ticker e a sua meta; a renda fixa de liquidez diária fica com o resto até 100%. Quem quer uma classe inteira (FII, por exemplo) escolhe um FII ou um ETF dela. Ações fora da lista ficam fora da conta: as metas valem sobre a soma dos alvos e da renda fixa. O limite é o do rebalanceamento por meta do Finance Manager, com dois números para a carteira toda: o **desvio máximo de um item** (padrão 5 pontos) e o **desbalanceamento máximo** (padrão 8 pontos), que junta os desvios de todos os itens num número só, a raiz da soma dos quadrados: desvios de +4, +3 e −5 pontos dão √(16+9+25) ≈ 7,1 pontos. Se um dos dois estoura, a carteira inteira volta à meta, vendendo o que passou antes de comprar o que ficou abaixo; dentro dos limites, só o caixa parado se move, primeiro para quem está mais abaixo da meta. Com alavancagem, a dívida financia os alvos de ações na proporção das metas. O formulário da estratégia mostra a lista com o total e o que sobra para a renda fixa, e recusa a lista que passa de 100%; o painel da estratégia mostra o desvio de cada item e o desbalanceamento com o limite. O padrão continua 60% em BOVA11 e 40% em renda fixa com 5 pontos por item; com dois itens o desbalanceamento é 1,41 vez o desvio, e o limite de 8 deixa o do item agir primeiro, então partidas salvas e backtests antigos dão o mesmo resultado; um teste compara os dois. Os parâmetros gravados (perfil, histórico da estratégia, bots e backtests) passam para a lista por uma migração.

<a id="f221"></a>
**F221 — Lista de ações que aguenta muitas ações.** Serve N40. A tela de ações (`variable-income.tsx`) busca todas as cotações de uma vez (`useVariableIncomeStocks`), filtra e ordena no navegador e desenha um mini gráfico por linha. A cada pregão chega um `stocks_update` com todas as ações, e a tabela inteira renderiza de novo. Com poucas ações não pesa; com muitas (uma base importada grande) o navegador trava. O playtest de 05/11 sugeriu paginar com carregamento por rolagem (como no Jornal) e só atualizar o que está na tela. O primeiro passo é medir: o custo do render por pregão com 100, 1.000 e 5.000 ações, para escolher entre paginar a busca, virtualizar as linhas (só as visíveis existem no DOM) ou assinar a atualização só das linhas visíveis. O filtro e a ordenação hoje são do navegador; paginar do lado do servidor leva os dois junto.

<a id="f335"></a>
**F335 — Venda a descoberto e compra com margem.** Serve N43. Qualquer jogador pode vender uma ação que não tem, ou comprar com dinheiro emprestado pela corretora. As duas são os lados de uma operação alavancada só: travam uma garantia, pagam um custo por pregão e, se o preço andar contra, sofrem chamada de margem e corte de perdas forçado. Jogo base, sem expansão, só na conta pessoal; estratégias, bots e gestoras não abrem operação alavancada.

**Regras decididas:**
- **Quem empresta as ações:** o mercado simulado, que não tem estoque e empresta sempre. O jogador que marca na carteira "emprestar minhas ações" recebe a taxa do doador a cada pregão, haja ou não alguém vendido. As ações emprestadas continuam dele e podem ser vendidas; a venda encerra o empréstimo daquela parte. Ações compradas com margem ficam fora, porque são garantia.
- **Classes:** ações, FII, ETF e BDR, tanto para vender a descoberto, comprar com margem e emprestar. Cripto e cota de gestora ficam fora.
- **Custo:** o vendido paga 3% ao ano sobre o valor da venda; o doador recebe 1% ao ano sobre o valor atual das ações; a compra com margem paga a SELIC do dia mais 4 pontos ao ano sobre o empréstimo. As três são regras numéricas do lobby, cobradas por pregão atravessado na base de 252. Abrir e fechar no mesmo pregão não paga nada. Ex.: R$ 10.000 vendidos por um mês custam uns R$ 25.
- **Sua parte na operação:** (garantia + valor comprado − empréstimo − valor vendido) ÷ valor da posição. A operação abre em 50%: vender 100 ações a R$ 40 prende R$ 6.000 (R$ 4.000 da venda + R$ 2.000 do jogador), e comprar 100 a R$ 40 pede R$ 2.000 do jogador e R$ 2.000 emprestados. A parte do jogador sai do caixa livre e, se faltar, bloqueia renda fixa de liquidez diária, que continua rendendo presa.
- **Chamada de margem e corte:** no fechamento do pregão, abaixo de 30% chega a chamada (a vendida acima, com a ação a R$ 46,15; a comprada, a R$ 28,57). No pregão seguinte o jogo puxa sozinho do caixa livre e da renda fixa até voltar a 50%; se não bastar, fecha só a quantidade que devolve 50% (recompra na vendida, venda na comprada). O que faltar sai pelo débito automático, e o caixa pode ficar negativo.
- **Proventos:** o vendido paga o dividendo da data com, e o dinheiro sai do jogo; o doador recebe o da empresa, uma vez, como na vida real. O desdobramento ajusta a posição vendida. Na comprada com margem o dividendo vai ao jogador.
- **Venda da comprada com margem:** o dinheiro paga primeiro o empréstimo; quitado, o bloqueio da renda fixa sai e o resto vai ao caixa.
- **Imposto:** venda e recompra no mesmo pregão é day trade (20%). Em pregões diferentes, o lucro e o valor da venda entram no mês da recompra, com a isenção até R$ 20 mil desse mês, a 15%. O corte da comprada é uma venda comum.
- **Patrimônio:** a posição vendida entra subtraindo e a garantia somando; a comprada com margem entra pelo valor menos o empréstimo.

Na boleta, vender mais do que se tem ou comprar com margem abre a confirmação com o custo, a garantia e o risco; o servidor só aceita a operação alavancada com essa confirmação. O card da posição mostra a sua parte na operação, a chamada e o custo pago.

<a id="f336"></a>
**F336 — Ordem stop e validade na boleta.** Serve N43. A boleta ganha um "Avançado" recolhido, fechado por padrão, com o stop (vira ordem a mercado ou limitada quando o preço cruza o gatilho: o stop loss limita a perda, o stop gain realiza o lucro) e a validade (vale hoje ou até cancelar; o padrão é até cancelar, como a limitada de hoje). `OrderType` ganha o stop e o stop limitado, o `order_book` dispara o gatilho a cada pregão e a lista de ordens pendentes mostra o gatilho. O stop bloqueia o dinheiro (na compra) ou as ações (na venda) ao ser enviado, como a limitada, e o bloqueio dura até executar ou ser cancelado: assim o stop sempre consegue executar quando o preço bate no gatilho. A boleta padrão continua com a ordem a mercado e a limitada. Fica fora a OCO e as outras ordens de nicho.

<a id="f345"></a>
**F345 — Dívida do frontend: tipos da API, boleta dividida e arquivos no lugar.** Serve N15 pela base que sustenta a interface; vem da varredura de dívida técnica do frontend. Entra antes da venda a descoberto e da ordem stop, que acrescentam valores justamente às uniões e à boleta que este card arruma. Por dentro muda: (1) **tipos da API**: `"buy" | "sell"` e `"market" | "limit"` escritos à mão em `order-ticket.tsx`, `order-ticket-account.ts`, `fund-quota-block.tsx`, `fund-quota-order.ts` e `tutorial/topics/buy-stock.tsx` passam a vir de `OrderAction` e `OrderType` exportados em `types/api.ts`; `PromiseDraft` (`government/lib/promises.ts`) vira o `PromiseRequest`; o argumento inline de `useJoinMatch` vira o `JoinMatchRequest`; `ProgressEvent` (`shared/lib/backtest-progress.ts`), `BrazilRegionCode` (`brazil-geometry.ts`) e o retorno `"FOUND" | "NONE"` de `fund-preparation.ts` puxam o schema ou o enum que repetem; o `BacktestFormValues` de `backtest/lib/form.ts` passa a ser inferido do zod do mesmo arquivo; (2) **boleta**: `order-ticket.tsx` (558 linhas, 198 caminhos, 9 `useState`) se divide em um hook com o estado e a conta do tamanho da ordem (texto de quantidade, valor e limite, `orderSizeOf`, o preenchimento vindo do livro), com teste, e em componentes para o resumo e a estimativa de imposto; o componente que sobra só monta; (3) **dependências**: `shadcn` vai para `devDependencies` e o `pnpm install` acerta o `@hookform/resolvers` instalado (7.0.0) com o que o `package.json` pede (^7.0.6); (4) **utilitárias**: o `capitalize` copiado em 5 arquivos vira um só em `shared/lib`, e `map-trend.ts` e `map-fills.ts` formatam percentual e "p.p." pelo `displayPercent` e pelo `displayPercentagePoints`; (5) **o que tem um consumidor desce**: `useGovernment`, `useBudget` e `party-mark-pair` vão para `government`; `useSubmitOrder` e `fund-distributions-card` para `variable-income`; `useRedeemFixedIncome` para `fixed-income`; `useBacktestResult` e `useStatisticsNextUpdate` para `statistics`; `useNow` e `useAsyncLock` para `lobby`; `strategy-data-block` para `strategies`; `toFormData` para `import-assets`; `useActivePage` para `layouts`. A pasta `player-line-chart/` fica com o card dos gráficos padronizados, que a reorganiza; (6) **import cruzado**: o `usePending`, usado também por `funds/components/fund-room-list.tsx`, sobe para `shared/hooks/queries/`. O tutorial segue importando os componentes da renda variável: ele é composição, como `layouts/` e `App.tsx`. Por fora nada muda: mesmas telas, mesmos textos, mesma boleta. Confere-se pelo `pnpm run check` (o `tsc` acusa união divergente e import quebrado, o `knip` acusa arquivo órfão), pelo teste novo do hook da boleta e por uma compra e uma venda a mercado e limitada no app de teste, inclusive pelo livro de ofertas e no tutorial "comprar ação". Gatilho: antes da venda a descoberto e da ordem stop.

**Aceite:** `order-ticket.tsx` com nota do FTA abaixo de 60 (hoje 88), e nenhuma união `"buy" | "sell"` ou `"market" | "limit"` fora de `types/`.

<a id="f346"></a>
**F346 — Dívida do backend: erros visíveis, dinheiro num lugar só e features sem ciclo.** Serve N3 pelos helpers de dinheiro e pelas mensagens que dizem o número certo; vem da varredura de dívida técnica do backend e é o par do card da dívida do frontend. Entra antes da venda a descoberto e da ordem stop, que mexem no corretor e no livro de ofertas, justamente onde estão os ciclos de `variable_income`. O jogo não muda por fora: mesmos valores, mesmos textos (exceto onde o número escrito à mão já divergia da constante) e mesma API. Por dentro muda:

(1) **exceções que escondem erro**: o `except Exception` de `strategy/runner.py` (`_run_one`) passa a cobrir só a chamada ao código da estratégia, e o erro do próprio motor sobe; `fetch_profile` em `import_data/importer_service.py` separa falha de rede (registra e devolve a falha) de perfil que não existe; os blocos de `simulation.py` (noticiário, conquistas, retrospectiva, prévias de ordem) e o de `feed_support.py` encolhem para a chamada ao subsistema, que continua isolada do pregão. Os três de `simulation_loop.py` ficam como a guarda final do loop.

(2) **dinheiro e calendário num lugar só**, no `core`: `CENT` (hoje em 16 arquivos) e uma conversão para dinheiro só, no lugar de `to_money` (`variable_income/broker.py`), `money` (`strategy/fair_value_trading.py`) e `money` (`credit/price.py`), recebendo o modo de arredondamento do chamador, que fica explícito (para baixo nas taxas das gestoras, bancário no crédito); `log_return` e `dividend_factor` com uma versão cada, em vez da de `float` e da de `Decimal`; a diferença de meses (`months_between` de `funds/fund_book.py` e as cópias em `state_companies/book.py`, `state_companies/detail.py`, `variable_income/income_tax.py`, `profession/page.py` e `landlord.py`) e o `_next_month` de `strategy/momentum.py` e `state_companies/book.py` juntam-se ao `subtract_months` de `core/utils`, e o `timedelta(days=32)` de `funds/fund_details.py` vira esse helper; as três tabelas de meses (`government/measures.py`, `newsroom/text.py` e a das regras) e os formatadores de data do governo (`_day_month`, `_month_year`, `month_label`, `short_date`) viram uma só; o `_percent` copiado em `funds/headlines.py`, `state_companies/headlines.py` e três estratégias vira um; o `param_int(...) / 100` das estratégias ganha um helper de percentual; o bloco `urlopen` com timeout de `bcb_focus.py`, `bcb_sgs.py` e `fred.py` vira uma função. O `float` do preço de ordem, do livro e do PL dos fundos fica fora: é decisão separada.

(3) **ciclos de execução entre features**: hoje 12 pares se importam nos dois sentidos fora de `TYPE_CHECKING` (`backtest`↔`simulation`, `candle_challenge`↔`realtime`, `credit`↔`statistics`, `economy`↔`government`, `funds`↔`simulation`, `funds`↔`variable_income`, `government`↔`simulation`, `market_maker`↔`variable_income`, `profession`↔`simulation`, `realtime`↔`variable_income`, `simulation`↔`strategy`, `statistics`↔`strategy`). Fica a direção de quem orquestra para quem é orquestrado. Na outra ponta, o import que só anota tipo vai para `TYPE_CHECKING` (é o caso do `SimulationEngine` em `funds`, `government` e `profession`, que fora da simulação nunca é instanciado), e o valor usado de verdade sobe para o ancestral comum (`RealizedKind`, `variable_income/quantity.py`, `variable_income/price_impact.py`, `funds/fund_account.py`, o `log_return` do item 2). Um teste em `tests/` percorre os imports de `backend/features` e falha quando aparece par em ciclo fora de `TYPE_CHECKING`. Par que só se desfaz com redesenho vira pergunta antes de ser contornado.

(4) **mensagens montadas da constante**: "0,25 ponto" do passo da SELIC (`government_book.py`) sai de `SELIC_STEP`; "6 ou 12 meses" (`profession/exporter.py`) de `LOCK_TERMS_MONTHS`; "20% abaixo a 50% acima" (`profession/freelancer.py`) dos limites do freelancer; "2 a 8 letras" e "4 letras e 1 número" (`government_book.py`) da regra da sigla.

(5) **cópias mecânicas**: os seis `_*_state_of` de `simulation.py` (graduado, assistência, corretor, administrador, CLT, exportador) viram um `_state_of(user_id, tipo)` tipado, que também apaga os cerca de 20 `cast()` de estado em `profession/`; os cinco `watch_fund_*_preview` viram um, recebendo o tipo da prévia.

(6) **eventos do governo tipados**: cada evento de `government/state.py` ganha o seu `TypedDict` de payload (o JSON gravado não muda), o `apply` (267 linhas, 48 casos) vira um caso de uma linha por evento chamando o handler dele, e a regra `next_X_id = max(next_X_id, id + 1)`, copiada em seis handlers, vira um helper. Saem os `type: ignore` de `state.py`, `preparation.py` e `room_preparation.py`.

(7) **consultas em loop**: `list_simulations` (`routes/simulation.py`) busca as cores de todas as partidas salvas numa consulta só; `add_bots` lê o estado da sala uma vez, e não cinco cópias de dicionário por bot; `house_report.resolve`, `stock.save_price_corrections`, `fund.save_issuance`, o INSERT por usuário de `repository/profession.py` e as consultas por período e por série de `generated_future.py` viram operação em lote.

(8) **repositório só acessa dado**: a conta de `credit_history` e a propagação de aquisição hostil de `eliminations` (`core/repository/fund.py`) vão para `funds`, conferindo antes se os cinco campos fixos em `Decimal(0)` de `credit_history` são intenção; `portfolio.py`, `user.py`, `snapshot.py` e `series_version.py` recebem o `simulation_id` em vez de ler o `SimulationManager`.

(9) **código morto e dependência**: saem `clear_broker` (`realtime_broker_manager.py`), `get_last_simulated` (`repository/simulation.py`) e `voter_group` (`core/enum`); a gravação do `config.toml` (`backend/config/toml_settings.py`) troca a biblioteca `toml`, sem versão nova desde 2020, pelo `tomli-w`, e a leitura segue no `tomllib`.

Como se confere que nada quebrou: `pnpm run check` verde a cada item, com o pytest rodando os testes de banco; o item 2 roda antes do 3, porque é ele que tira o `log_return` de `statistics`; o `config.toml` gravado pelo `tomli-w` relido pelo `tomllib` dá o mesmo dicionário.

**Aceite:** o teste de ciclos passa com zero pares fora de `TYPE_CHECKING`; nenhum `type: ignore` em `government/`; `CENT` definido uma vez; `toml` fora do `pyproject.toml`.

<a id="f348"></a>
**F348 — Extrato de caixa.** Uma tela de extrato de caixa da conta pessoal, com cada lançamento que mexe no dinheiro do jogador: data, descrição, ativo quando há, valor e saldo depois. Hoje o jogo grava esses lançamentos, mas não tem onde mostrá-los. Os aportes, o salário, as despesas, o IR, os proventos e o crédito aparecem cada um no seu card, e os resgates automáticos da renda fixa aparecem só no aviso da hora.

A venda a descoberto e a compra com margem deixaram a falta mais visível. O aluguel pago e o recebido, o juro da margem, a garantia presa e a liberada, o empréstimo tomado e o quitado, o provento pago pela vendida e o corte de perdas forçado só aparecem somados no card da posição. Já no histórico de negócios, a recompra e a venda do corte aparecem como negócios comuns.

**Decidido na implementação:**
- **Onde:** tela própria "Extrato" na barra lateral, em "Você", e um link "Ver extrato" na Carteira, perto do caixa.
- **Filtros:** numa coluna à esquerda da tabela, como na loja da Steam: período (mês ou intervalo de datas), entrou ou saiu, tipo em grupos que abrem para os subtipos, e ativo, numa lista com busca. Cada tipo e cada ativo mostram quantos lançamentos têm.
- **Tabela:** uma linha de data antes dos lançamentos de cada pregão, e o saldo depois de cada lançamento calculado no servidor. Uma faixa acima da tabela mostra quanto entrou, quanto saiu e a variação do caixa, seguindo os filtros.
- **Lançamentos sem efeito no caixa:** a renda fixa bloqueada e liberada como garantia, o juro somado ao empréstimo e a marca do corte forçado entram na lista com o valor em cinza, a nota "sem efeito no caixa" e o saldo igual ao da linha anterior.
- **Corte forçado:** a compra ou venda do corte leva o selo "corte forçado" só no extrato. O histórico de negócios do livro de ofertas é o do mercado inteiro e não muda.
- **Tipos de lançamento:**
  - a compra, a venda, a reserva e a devolução de dinheiro das ordens, a aplicação e os resgates da renda fixa, o depósito inicial e os demais movimentos que hoje caem em "Depósito" ou "Saque" ganham cada um o seu tipo;
  - as linhas antigas das partidas em andamento aparecem como "Movimentação", no grupo "Outros".
- **Ordem limitada executada:** a reserva volta inteira e a compra sai pelo preço executado, então toda compra tem a sua linha com o valor real. As reservas são um subtipo de Negociação.
- **Quantidade:** a compra e a venda mostram a quantidade ("Compra de 100 ações"), numa coluna nova do lançamento; as linhas antigas ficam sem ela.

<a id="f349"></a>
**F349 — Fundo Soberano não acha empresa elegível.** Do playtest de 04/12. Na boleta do Fundo Soberano, toda empresa mostra "Sem o número de ações em circulação, o fundo não compra esta empresa", e a fatia "Sem o número de papéis em circulação não há fatia para medir" (`sovereign-stake.tsx:28-53`). O número sai só de `issued_of()` (`government_book.py:351-358`), que lê o `ticker_profile.shares_outstanding`. Esse perfil só é gravado pelo yFinance quando a linha de classificação da importação busca o perfil (`importer_service.py:294-353`); ativo que nunca teve o perfil buscado, ou que o yFinance não devolve, fica sem número. A estatal fundada na partida também fica sem: o número existe em `state_companies.shares` (`state_companies/book.py:207-219`), mas `issued_of` não lê essa tabela, nem o "Ações da empresa" da marcação de estatal (`state_owned_stocks.shares`).

Junto: a nota "Sai no Diário do Pregão de amanhã: Fundo Soberano compra R$ …" (`order-ticket-reading.ts:190-197`) aparece mesmo com a recusa na tela, e mostrou R$ 999.999.999.999,48. Com a recusa, a nota some.

**Decidido em 06/12/2026:** o número sai das duas fontes.

- `issued_of` lê, nesta ordem: a estatal fundada na partida (`state_companies.shares`), a marcação de estatal (`state_owned_stocks.shares`) e o perfil do yFinance (`ticker_profile.shares_outstanding`).
- A importação busca o perfil do yFinance de todo ativo que está sem o número, e não só na linha de classificação. Ativo que o yFinance não devolve continua recusado com a frase de hoje.
- A nota do Diário do Pregão some quando a boleta mostra a recusa, e o valor absurdo (R$ 999.999.999.999,48) se investiga junto: ele não aparece com a boleta válida.
- Testes: estatal fundada e marcada são elegíveis sem perfil; ativo sem nenhuma fonte é recusado; a nota não aparece com a recusa.

<a id="f350"></a>
**F350 — Boleta: largura e a seção Avançado revistas.** Do playtest de 04/12 e 05/12. Três queixas na boleta da Renda variável:

- **Transborda:** na coluna da boleta, com "Comprar com margem" ligado, o conteúdo passa da borda na horizontal (o "Máx" cortado, os valores do resumo e o botão "Comprar com margem 2561 PETR4 · R$ 107.587,6…" cortados) e o painel ganha barra de rolagem vertical.
- **Avançado desmarca A mercado e Limitada:** escolher Stop ou Stop limitada no Avançado deixa os dois seletores de cima sem nenhum marcado (`order-ticket-fields.tsx:152`), o que parece quebrado.
- **Desenho do Avançado** (`order-ticket-fields.tsx:266`), com a ordem stop e a validade: revisto com variantes lado a lado num mockup local em HTML, como foi feito com os filtros do extrato (`.claude/trabalho/mockup-extrato/`), ou no canvas, se a tela pedir o registro de antes e depois.

**Decidido em 06/12/2026:** no mockup local em HTML (`.claude/trabalho/mockup-boleta/index.html`, combinação "A · Duas chaves" com "M2 · Resumo enxuto"), a boleta vira dois seletores e duas chaves, e a seção Avançado sai. O motor já aceita as 16 combinações de lado (compra, venda) × execução (a mercado, limitada) × gatilho (sem, stop) × alavancagem (margem na compra, descoberto na venda); a boleta passa a alcançar todas sem esconder nenhuma.

- **Ordem dos campos:** Comprar/Vender; A mercado/Limitada, sempre um dos dois marcado; Quantidade (o seletor Quantidade/Valor continua só na compra a mercado sem margem); Preço limite, quando Limitada sem gatilho; a chave "Esperar um gatilho (stop)", que abre um bloco recuado com o Preço do gatilho e, quando Limitada, o "Preço limite depois do gatilho"; a chave "Comprar com margem", só na compra pela conta pessoal em ativo alavancável; resumo; botão.
- **Stop e Stop limitada** deixam de ser tipos à parte na tela: são A mercado ou Limitada com a chave do gatilho ligada. O cabeçalho da boleta mostra o nome que o mercado usa num selo ("Stop", "Stop limitada", "com margem").
- **Margem ligada, resumo enxuto:** o botão diz só "Comprar com margem" (ou "Programar compra com margem" com gatilho), sem quantidade e valor; o caixa vira uma linha "agora → depois"; um quadro âmbar "Margem" com o empréstimo, os juros de um mês e o preço da chamada de margem; a dica da quantidade fica curta ("Com a margem, paga até N."), com separador de milhar.
- **Largura:** nada passa da coluna; o texto do botão quebra linha em vez de alargar a boleta.
- **Venda a descoberto** continua sem chave: vender acima da posição vende a descoberto, com a confirmação de hoje, e a dica sob a quantidade avisa ("Você tem N. Acima disso, vende a descoberto.").
- **Validade sai do jogo:** toda ordem que fica no livro vale até executar ou ser cancelada. Sai de ponta a ponta: o enum e o campo da ordem, o campo do pedido e a recusa de "vale hoje" na ordem a mercado na rota, o vencimento das ordens do dia no motor de casamento, o rótulo da validade na lista de ordens, o tutorial e os testes do back e do front; `pnpm openapi` depois. Tirar um campo do pedido quebra cliente da API: o commit leva `!`.

<a id="f351"></a>
**F351 — Correções do playtest: gráfico, toasts, importação, calendário e console.** Do playtest de 04/12 e 05/12. Seis consertos:

- **Cabeçalho do gráfico de preço quebrando linha:** no card Histórico de Preços, a legenda dos selos (Provento, Desdobramento ou grupamento, Notícia), "Ir pro dia de hoje" e "Tela cheia" ficam num grupo à direita da linha do período e do tipo (`stock-chart/index.tsx:408-440`). Na largura do detalhe do ativo o grupo inteiro cai para uma segunda linha e o cabeçalho fica torto. A legenda dos selos sai dessa linha e vai para perto do que ela explica (a base do gráfico ou a linha de legenda do preço), e o período, o tipo e os dois botões cabem numa linha só.
- **Código HTTP nos toasts:** todo erro da API mostra embaixo da mensagem a linha "Erro 409 · conflito" (`ApiError.statusLine`, `toast-api-error.ts:6`), que não diz nada ao jogador. O toast fica só com a mensagem. A linha técnica continua onde ajuda a diagnosticar: a tela de erro (`error-state.tsx`) e o cadastro (`login.tsx`).
- **Segmento na classificação do ativo:** o campo Segmento é um `Input` com `datalist` nativo (`classify-row.tsx:111-116`), que abre a lista do navegador, com outra cara, ao lado do Setor feito com `OptionSelect`. Passa a usar o mesmo `OptionSelect`, com busca e "Criar o segmento …", e continua opcional.
- **Seletor de mês e ano do calendário:** no calendário (`ui/calendar.tsx:40-51`, usado na data da primeira eleição do lobby), o mês e o ano são um `select` nativo invisível sobre o rótulo, e escolher pede segurar o clique; soltar não seleciona. O mês e o ano passam a abrir uma lista do design system com um clique.
- **Placeholder do console:** o campo vazio mostra "help" (`debug-console.tsx:210`), que parece a sugestão que o Tab aceita, e o Tab não faz nada até digitar. O placeholder passa a dizer o que fazer sem parecer sugestão, como "Digite um comando".
- **Argumento do give_event:** a chave do imprevisto vem de `debug_life_events()` (`debug_console/service.py:48-52`). Na partida sem imprevistos a lista é vazia, e o console mostra o comando sem nenhuma sugestão para o último argumento. Comando cujo argumento de escolha não tem opção na partida some da lista.

<a id="f352"></a>
**F352 — Tela de resultado esperando a lista de partidas.** Do playtest de 04/12: a tela de resultado demorou a abrir, com o log "GET /api/simulation/list levou 30391 ms". A tela de resultado (`match-result.tsx:36-63`) mostra o esqueleto até a lista de partidas chegar, só para saber se é backtest e para o topo. A lista (`list_simulations`, `routes/simulation.py:544`, e `describe` em `saved_simulation.py:103-126`) faz umas 8 consultas por partida salva, sem limite, e recalcula o relatório inteiro (`build_overview_report`, com todos os snapshots) de toda partida sem resultado guardado. A partida ativa nunca guarda o resultado (`saved_simulation.py:98`), e no `end_match` a que acabou de terminar ainda é a ativa (`simulation_loop.py:191-196`): o relatório dela é refeito a cada chamada, e chamadas simultâneas refazem em paralelo. Primeiro passo: medir a rota com muitas partidas salvas e logo depois do fim da partida, separando o recálculo do resto.

<a id="f353"></a>
**F353 — Tela cheia do gráfico redesenhada no canvas.** Do playtest de 05/12: a tela cheia funciona, mas a cara ficou ruim. A F34 previa uma sessão de canvas se o resultado ficasse ruim. Pontos vistos no print: a barra de cima espalha período, tipo, Log, comparação, a legenda dos selos e "Ir pro dia de hoje" numa linha só, com a legenda do candle (abertura, máxima…) solta embaixo; a barra de ferramentas de desenho é só de ícones; a boleta compacta usa "Tudo" e o seletor Quantidade/Valor, enquanto a boleta da tela do ativo usa "Máx".

**Decidido em 06/12/2026:** no mockup local em HTML, a barra de cima em duas faixas, as ferramentas de desenho numa coluna com nome que recolhe, e o "Máx" nas duas boletas.

- **Cabeçalho:** o ativo com o nome, a cotação e a variação do dia. Ao lado, a legenda da vela sob o cursor: o dia, a abertura, a máxima, a mínima, o fechamento com a variação e o volume. O rótulo fica em cinza, o valor na cor do texto e só a variação leva verde ou vermelho. O X no canto do cabeçalho fecha a tela inteira.
- **Faixa de controles:** à esquerda o período, Linha/Velas, o Log e a comparação; à direita os Padrões de vela, os Indicadores e "Ir pro dia de hoje".
- **Sobre o gráfico:** as séries (o preço e as médias) e o aviso dos padrões viram chips no canto de cima ("20 padrões de vela no período · Ver em velas"). A faixa azul dos padrões sai.
- **Legenda dos selos:** provento, desdobramento ou grupamento e notícia, numa linha fina embaixo do gráfico.
- **Ferramentas:** coluna à esquerda com ícone, nome e tecla, em dois grupos: Desenhar (tendência, horizontal, canal, retângulo, Fibonacci, texto) e Medir (régua). Depois vêm o ímã nas velas e, no pé, "Apagar todos". Um botão recolhe a coluna para só os ícones, com o nome e a tecla na dica; a tela abre com a coluna aberta.
- **Boleta:** a mesma boleta compacta de hoje. O atalho do total passa a ser "Máx" em toda ordem, inclusive na compra a mercado, nas duas boletas: a compacta e a da tela do ativo.
- **Tela de 1366×768:** tudo cabe sem passar da borda, e o gráfico fica com ~810×570 px com a coluna aberta.

<a id="f354"></a>
**F354 — Emprestar minhas ações: lugar e efeito do controle.** Do playtest de 05/12. O "Emprestar minhas ações" é um interruptor colado em cima da tabela de Renda variável da Carteira, e parece empresta tudo sem dizer o que acontece. Hoje o efeito é só ganho: a taxa de 1% ao ano entra a cada pregão, as ações continuam suas, podem ser vendidas na hora e o dividendo chega como sempre. Sem custo nenhum, ligar é sempre a escolha certa, e o controle vira um botão que todo mundo liga uma vez. Na vida real (o aluguel da B3) o doador recebe o provento por reembolso, mas para vender o papel emprestado pede a devolução, que leva uns dias.

**Decidido em 06/12/2026:** a contrapartida é a devolução, como na B3.

- **Por posição:** o interruptor sai de cima da tabela. Cada posição da Carteira ganha o controle "Emprestar", com a frase do efeito: "Rende 1% ao ano a cada pregão e os proventos chegam como sempre. Para vender, você pede a devolução, e as ações voltam no pregão seguinte."
- **Devolução leva um pregão:** a ação emprestada não entra no Máx da venda, não arma stop e não vende na hora. "Pedir devolução" na posição devolve as ações no pregão seguinte; enquanto isso a linha mostra "volta amanhã". A venda que passa das ações livres diz o motivo na boleta ("N ações estão emprestadas; peça a devolução").
- **Emprestar só as livres:** ação reservada por ordem aberta e ação comprada com margem não entram no empréstimo.
- Partida salva com o interruptor antigo ligado abre com as posições emprestadas.
- Testes: vender ação emprestada é recusado; pedir a devolução libera no pregão seguinte; a taxa para de entrar no dia da devolução.

<a id="f355"></a>
**F355 — Rebalanceamento por meta aplica o caixa aos pedaços.** Do playtest de 05/12. Dentro dos limites, o rebalanceamento manda o caixa parado para o item mais abaixo da meta toda vez que sobra caixa: o histórico da estratégia fica com dezenas de linhas de R$ 7 a R$ 90 ("O caixa parado foi para o item abaixo da meta: aplicou R$ 19,52 em CDB…") e compras de 1 cota. O Finance Manager não faz assim: o aporte é dividido de uma vez entre todos os itens, o mais perto possível da meta (`distribute` em `backend/domain/rebalance.py`), e o caixa parado vira um aviso de saúde dos dados, não uma ordem por dia.

**Decidido em 06/12/2026:** o caixa parado se aplica por limiar, como o aviso de caixa parado do Finance Manager.

- A estratégia de rebalanceamento ganha o campo "Aplicar o caixa quando passar de R$ X", na tela da estratégia. Estratégia salva antes abre com um padrão.
- Quando o caixa parado é **maior ou igual** ao limiar, ele é aplicado de uma vez, dividido entre todos os itens o mais perto possível da meta, pelo `distribute` que já existe em `backend/features/strategy/allocation.py`. Item cuja parte não compra 1 cota fica no caixa para a próxima vez.
- Abaixo do limiar o caixa fica parado e não gera linha no histórico. Cada aplicação vira uma linha só, com o total e a divisão.
- Testes: abaixo do limiar nada acontece; no limiar exato aplica; a divisão bate com o `distribute`; o histórico ganha uma linha por aplicação.

<a id="f356"></a>
**F356 — Primeira eleição acompanha a janela da partida.** Do playtest de 05/12. A data da primeira eleição é uma data fixa no lobby (`first_election`, `simulation-form.ts:299,355`). Mudar a janela da partida deixa a data fora dela, e a partida dá erro em vez de ajustar.

**Decidido em 06/12/2026:** a data vai à próxima eleição real.

- No lobby, ao mudar o início ou o fim da partida, se a primeira eleição cai fora da janela, ela vai para o primeiro domingo de outubro do primeiro ano eleitoral de verdade (2002, 2006, 2010…) depois do início e dentro da partida, com um aviso embaixo do campo ("A eleição foi para 06/10/2002, a primeira dentro da partida"). Data que continua dentro não muda. A partida com governo tem 5 anos ou mais, então sempre há um ano eleitoral dentro.
- O que a partida e o preset guardam não muda; o backend continua validando. Preset carregado com a data fora da janela passa pelo mesmo ajuste.
- Testes: a conta da próxima eleição real (início antes e depois de outubro do ano eleitoral); a data dentro da janela fica.

<a id="f357"></a>
**F357 — Central de dados atualizada para todos os jogadores.** Do playtest de 05/12. Os dois jogadores veem "24 desatualizadas" na Central de dados; o host atualiza, e o outro continua vendo 24 até o cache do navegador dele vencer. A atualização é HTTP e só o navegador de quem clicou relê. Pela regra do frontend, um aviso raro do websocket pede a releitura: ao terminar a atualização, o servidor avisa a sala e cada navegador relê a Central de dados. A varredura procura as outras ações do host com o mesmo defeito (o que um jogador muda por HTTP e outro vê com a tela aberta) e cada uma ganha o seu aviso.

<a id="f362"></a>
**F362 — Correções das promessas de campanha: recuo de setor e prévia da rejeição.** Achados na auditoria do governo. Dois consertos:

- **Manter a promessa de setor cobra recuo:** salvar a lista de promessas sem mexer numa promessa de setor (isenção de um setor ou segmento) conta como voltar atrás. `_dropped` (`promises.py:227-240`) devolve o pedaço abandonado sempre que a promessa é de setor, mesmo quando a lista nova traz a mesma promessa. Reproduzido: `backs_down(p, p)` dá verdadeiro, e `retreat(p, p)` cobra 4,40 de rejeição dos investidores, 5,96 dos empresários e 0,76 dos trabalhadores formais. O efeito aparece na lista do que recuou (`government_book.py:3178-3180`) e na rejeição gravada em `_apply_promises_set` (`state.py:1825`). O conserto: `new is None` continua devolvendo a promessa inteira, e a promessa de setor que segue na lista (a chave é a medida, o setor e o segmento) devolve nulo. Teste: manter a mesma promessa de setor não muda a rejeição.
- **Prévia da promessa com a rejeição errada:** a prévia (`promise_panel.py:142` e `:155`) desconta o rendimento pela rejeição própria do partido (`party.rejection[group]`), e o motor desconta pela rejeição sentida (`party.felt_rejection(group)`, `state.py:191-206`: a própria mais metade da de cada parceiro de federação). Exemplo: com 10 de rejeição própria e 40 no parceiro, o eleitor sente 30, e a prévia mostra 1,8 ponto de apoio quando o voto recebe 1,4. Fora de federação os dois números batem. O conserto: a prévia lê `felt_rejection`. A prévia da campanha (`campaign_panel`) continua com a rejeição própria, porque a ação de campanha muda a rejeição do próprio partido. Teste: partido federado com parceiro rejeitado, a prévia bate com o que o motor soma.

<a id="f363"></a>
**F363 — Estatal que não foi fundada volta a ser fundada depois de recarregar a partida.** Achado na auditoria do governo. Quando a fundação aprovada não acha ticker livre, `_found_state_company` (`government_book.py:4606-4627`) grava só uma manchete "não fundada" e um aviso no log, e guarda o número da medida em `_failed_foundings` (`government_book.py:254`), um conjunto que vive na memória. A cada pregão, `_put_state_measures_in_force` (`government_book.py:4539-4560`) pula a medida que está nesse conjunto. Depois de recarregar a partida o conjunto volta vazio, e no primeiro pregão a medida é tentada de novo: ou a manchete "não fundada" sai outra vez, ou, se o ticker ficou livre nesse meio tempo, a empresa nasce em silêncio com a data da vigência antiga.

Como reproduzir: aprovar a fundação de uma estatal com o ticker de uma empresa que já existe, deixar a vigência passar, salvar e recarregar a partida; a manchete se repete no primeiro pregão.

**Como fazer:** a falha vira um evento do governo (a fundação que não aconteceu, com a medida e o dia), e o replay do estado guarda as medidas que falharam. `_put_state_measures_in_force` lê do estado, e o `_failed_foundings` sai do livro. Teste: a fundação que falhou não é tentada de novo depois de remontar o estado pelos eventos.

<a id="f364"></a>
**F364 — Aporte do Fundo Soberano consultado no banco a cada pregão.** Achado na auditoria do governo. A cada pregão, `_put_state_measures_in_force` passa por todas as medidas e chama `_contribute_to_fund` (`government_book.py:4574-4589`) para cada aporte aprovado com vigência já passada. Cada chamada vira `SovereignFundBook.record` (`sovereign_fund/book.py:51-68`), que manda um `INSERT ... ON CONFLICT DO NOTHING` ao banco (`repository/sovereign_fund.py:79-84`). O banco descarta a repetição, e o resultado está certo, mas a partida com aportes aprovados paga um `INSERT` por aporte em todo pregão até o fim, e o número de aportes só cresce.

**Medida de hoje:** numa partida com N aportes aprovados em vigor, cada pregão faz N `INSERT` no fundo, todos descartados. Como medir: contar as chamadas de `add_flow` por pregão no `profile:match` de uma partida com aportes aprovados.

**Como fazer:** o livro do fundo já guarda os movimentos em memória (`self._flows`). Antes de ir ao banco, `record` confere se já existe movimento com aquele `measure_id` e, se existir, devolve falso. A restrição única do banco continua como garantia.

**Aceite:** um aporte aprovado faz um `INSERT` no dia em que entra em vigor e nenhum nos pregões seguintes; o caixa do fundo e o do governo ficam iguais aos de antes.

<a id="f366"></a>
**F366 — Correções do playtest de 06/12: retrospectivas, link do extrato e notícias no gráfico.** Três consertos pequenos:

- **Retrospectivas não chegam:** a aba Retrospectivas da Estatística diz "Nada por aqui ainda" numa partida com anos jogados. Na virada do ano, `SummaryDelivery.on_year_turn` (`backend/features/summaries/service.py:34-35`) busca os snapshots com `user.id`, mas `history_between` (`backend/core/repository/summaries.py:61-80`) filtra por `portfolio_id` desde a separação da carteira em tabela própria. O histórico vem vazio, `year_review` devolve `None` e nada é gravado nem avisado. O `portfolio_id` certo já é calculado duas linhas abaixo; a consulta passa a usá-lo. O `tests/test_summaries.py` (`test_only_the_year_turn_delivers_the_review`) passa porque o id do jogador e o da carteira coincidem no teste: o teste passa a montar ids diferentes.
- **"Ver extrato" escondido:** o link mora no bloco de dívida da Carteira (`portfolio-summary.tsx:107`, `{indebted && <DebtBreakdown/>}`) e só aparece com empréstimo em aberto. O card do extrato pedia o link perto do caixa, para todo jogador.
- **Notícia no gráfico segue o Jornal:** o gráfico de preço aplica as preferências do Jornal aos selos "N" (`visibleNews` em `variable-income/lib/chart-news.ts:8`, chamado em `stock-chart/index.tsx:210-216`): tipo desligado some e "só carteira" só aparece para quem tem o ativo. As preferências do Jornal governam a manchete que aparece na faixa; o gráfico mostra toda notícia do ativo, tenha ou não a ação.

<a id="f367"></a>
**F367 — Venda a descoberto e margem: recompra, encerrar e chamada à vista.** Do playtest de 06/12, na partida "Simulação #25" (vendeu 20 mil PETR4 a R$ 23,42 em 17/07/2029, sofreu o corte de 4.764 em 24/08/2029; vendeu 40 mil a R$ 16,22 em 12/04/2030, corte de 16.754 em 19/12/2030). O corte é parcial e devolve a operação a 50%, como manda o card da venda a descoberto, e os dividendos e o aluguel saíram no valor certo; o que quebra é a recompra, que não usa o dinheiro da garantia, e o jogador não consegue encerrar a posição nem ver para onde foi o dinheiro.

- **Bug: a recompra não usa o dinheiro da garantia.** A recompra voluntária solta a fatia da garantia tirando primeiro a renda fixa bloqueada (`_share_release`, `leverage.py:487-496`), que volta para a renda fixa e não para o caixa; a checagem da compra (`_validate_market_order`, `broker.py:695-701`) só conta o caixa. O dinheiro da venda fica preso exatamente onde deveria pagar a recompra. Reproduzido em 07/12 com o motor de verdade: caixa zerado, venda de 100 a R$ 40 com o complemento vindo da renda fixa (R$ 4.500 de dinheiro na garantia e R$ 1.500 de renda fixa bloqueada); recomprar 50 a R$ 40 (custa R$ 2.000) é recusado, e recomprar tudo a R$ 46 (garantia em 130%, acima da chamada) também. Na partida, depois do corte de 19/12/2030 sobraram R$ 281 mil de dinheiro e R$ 312 mil de renda fixa na garantia para uma recompra de R$ 396 mil: o jogador não consegue encerrar. Em 14/01/2030 a recompra só saiu em degraus (292, 653, 1.463, 3.276, 7.336…).
- **Encerrar a posição:** falta o "recomprar tudo" da vendida e o "vender tudo" da comprada com margem; hoje o jogador digita a quantidade exata. Comprar mais do que a vendida já recompra tudo e abre comprada com o resto (`apply_buy`, `position.py:75-88`), o que ninguém descobre sem errar.
- **Máx da venda:** vai só até as ações livres (`size_max_order`, `simulation_engine.py:707-717`); para vender a descoberto o jogador digita, e o clique no Máx parece quebrado.
- **Preço da chamada no card da posição:** o card da venda a descoberto pedia "a sua parte, a chamada e o custo pago", mas `LeverageRows` (`position-card.tsx:100-127`) e a Carteira (`positions-card.tsx:79-90`) mostram só a parte, o quanto repor e o prazo; o preço da chamada só aparece na boleta e no diálogo de confirmação. Ele muda com cada venda, recompra, dividendo pago e corte, então mora na posição.
- **O corte parcial não se explica:** depois do corte a posição continua vendida (14.905 ações no primeiro caso), e o jogador entende que o corte falhou. O aviso do corte diz quantas recomprou, quantas continuam vendidas e o novo preço da chamada; o aviso da chamada (`MarginCallLineDTO`) ganha o preço.
- **Para onde foi o dinheiro:** nada no card explica o resultado. Na venda de 40 mil a R$ 16,22, a perda de R$ 229 mil em 8 meses foi R$ 174,6 mil de dividendos da PETR4 repassados ao dono das ações (R$ 0,7552 por ação em 13/05/2030, o mesmo que receberam os comprados), R$ 40,5 mil de preço e R$ 14,2 mil de aluguel.
- **Extrato:** a venda a descoberto entra como "Venda de 40.000 ações" e a recompra como "Compra", iguais às comuns (`statement-types.ts:40`), no meio de centenas de linhas diárias de "Aluguel recebido" e "Aluguel das ações vendidas" (797 e 364 na partida). O jogador não acha a operação.

**Decidido em 07/12/2026:**

- **Recompra (correção, commit fix: próprio antes do resto):** a recompra voluntária paga primeiro com o dinheiro da garantia (o da venda) e depois com a renda fixa bloqueada, desbloqueada e resgatada para pagar (`cover_before_debit`), na mesma ordem da recompra forçada; a fatia proporcional da garantia que sobra volta ao caixa e à renda fixa. A checagem e o Máx da compra contam o dinheiro e a renda fixa da garantia que a recompra solta; com a vendida aberta, o Máx da compra alcança pelo menos a recompra inteira, e encerrar só é recusado quando a garantia inteira não paga a recompra.
- **Máx da venda:** continua sendo as ações livres. A dica da quantidade passa a dizer até quanto dá para vender a descoberto com a garantia de hoje; vender a descoberto segue sendo um número digitado.
- **Encerrar:** o card da posição alavancada (na Carteira e na Renda variável) ganha "Encerrar posição", que abre a boleta preenchida a mercado: recompra das N vendidas, ou venda das N compradas com margem. Na boleta, com o lado que desfaz a operação, aparece ao lado do Máx o atalho "Recomprar N (zera a vendida)" ou "Vender N (zera a margem)". Comprar mais que a vendida continua recomprando tudo e abrindo comprada com o resto, e a dica da quantidade diz isso.
- **Resultado à vista:** o card da posição alavancada mostra o resultado até agora separado em preço, dividendos pagos (ou juros, na margem) e aluguel, e "Se encerrar agora, volta R$ X ao caixa". A confirmação da venda a descoberto avisa quanto a ação pagou de dividendo por ação nos últimos 12 meses, que é o que a vendida paga ao dono das ações.
- **Chamada à vista:** o card da posição mostra o preço da chamada; o aviso da chamada traz o preço, e o do corte diz quantas recomprou (ou vendeu), quantas continuam e o novo preço da chamada.
- **Extrato:** a venda que abre a vendida sai como "Venda a descoberto de N ações" e a compra que a cobre como "Recompra de N ações"; a venda forçada e a recompra forçada mantêm o selo "corte forçado". O aluguel do mês vira uma linha só por ativo, no último pregão do mês ("Aluguel recebido de PETR4 em abril · 21 pregões"); o juro da margem e o resgate automático da renda fixa que paga o aluguel seguem a mesma regra. O saldo e o rendimento da renda fixa não mudam: muda só como o extrato agrupa.
- Testes: com o caixa zerado e o complemento na renda fixa, recomprar metade ao mesmo preço passa, e recomprar tudo com o preço 15% acima passa resgatando a renda fixa; o "se encerrar agora" bate com o caixa depois de encerrar; o Máx da compra com vendida aberta cobre a recompra; o aviso do corte traz o resto e o novo preço da chamada; o extrato de um mês com aluguel diário mostra uma linha por ativo, com a soma do mês.

<a id="f368"></a>
**F368 — Carteira: tabela de Renda variável com o Emprestar.** Do playtest de 06/12. O empréstimo por posição ficou melhor de usar, mas a tabela piorou: o controle "Emprestar" com ⓘ entra embaixo do nome da empresa, a linha engorda e a tabela ganha rolagem horizontal (no print, com uma posição só, as colunas Qtd., Preço médio, Preço atual, Valor, % do investido, DY 12m, YoC e Resultado não cabem). A tela foi desenhada no experimento dos quatro métodos (canvas, mockup local, a skill frontend-design e a skill impeccable), junto com a tela cheia do gráfico.

**Decidido em 07/12/2026:** no desenho da skill impeccable (`.claude/trabalho/experimento/impeccable/carteira/index.html?v=1&foto=1`, variante "O empréstimo ganha coluna"; notas em `entrega.md` na mesma pasta), o empréstimo vira uma coluna sempre visível e a tabela cabe sem rolar:

- Coluna **Empréstimo** com a chave e o efeito em reais ao lado ("rende R$ 11,37/mês"). Desligar uma posição emprestada pede a devolução, e a linha mostra "Volta amanhã · pode vender em 19 mar". O clique na chave não abre a tela da ação.
- Quando não dá para emprestar, a célula diz a causa: "Sem ações livres · 120 na ordem de venda", "Não se empresta · comprada com margem / venda a descoberto".
- As colunas viram pares: preço atual com o médio embaixo, valor com o % do investido embaixo; DY 12m e YoC entram juntos numa coluna **Proventos** em âmbar; Resultado vem logo depois do valor. São 6 colunas de número no lugar de 8, todas as linhas da mesma altura.
- A tabela usa a densidade compacta (12 px de lado na célula, 10 px abaixo de 1400 de largura). Em 1366 sobram só 7 px; a implementação confere essa folga.
- A ordenação usa o valor de cima de cada par. O rendimento do mês é valor × taxa ÷ 12, entregue pelo servidor junto com a posição.

<a id="f369"></a>
**F369 — Tela cheia do gráfico: segunda rodada.** Do playtest de 06/12, sobre o redesenho que acabou de entrar. A tela inteira ainda incomoda:

- O gráfico tem rolagem vertical dentro da tela cheia, e a legenda dos selos embaixo ("Desdobramento ou grupamento", "Notícia") sai cortada pela borda de baixo e pela esquerda.
- A boleta compacta não combina com o visual da tela cheia.
- O Log é um botão solto; os Padrões de vela, os Indicadores e o "Ir pro dia de hoje" também destoam da faixa de controles.

A tela foi desenhada de novo no experimento dos quatro métodos (canvas, mockup local, a skill frontend-design e a skill impeccable), junto com a tabela da Carteira com o Emprestar.

**Decidido em 07/12/2026:** no desenho da skill impeccable (`.claude/trabalho/experimento/impeccable/tela-cheia/index.html?v=1&foto=1`, variante "Coluna da ordem"; notas em `entrega.md` na mesma pasta), a arquitetura de hoje fica (ferramentas à esquerda, ordem à direita) e tudo passa a falar a mesma língua:

- A tela é uma grade da altura da janela; o gráfico divide o que sobra entre preço, volume e IFR, e nada mora embaixo dele. A rolagem de hoje vem da altura do gráfico descontar um valor fixo que esquece a linha dos chips, a legenda dos selos e a lista de padrões.
- Todo controle tem 32 px; só o botão de enviar a ordem tem 40 px. A escala vira o grupo "Normal | Log", irmão de "Linha | Velas".
- Padrões de vela e Indicadores viram o mesmo botão de camada, com ícone, contagem e seta, azul suave quando ligados. O liga/desliga dos padrões, a dica ⓘ e a lista do período passam para o painel que ele abre; desligar os padrões custa dois cliques.
- A legenda dos selos sobe para a linha dos chips das séries, à direita. O "Hoje" vai para o canto onde o eixo do tempo encontra a escala de preço.
- O desenho do jogador passa a grafite (o laranja fica só para a média de 20 dias). O nome do padrão aparece só onde não colide com outro rótulo; o marcador aparece sempre.
- A boleta vira um painel chapado, com os mesmos controles de 32 px da faixa; o resumo do custo e o botão ficam presos ao pé, alinhados ao fim do gráfico. O vão em 1920 é onde o Avançado abre.
- Variantes novas do design system: tamanho strip no `toggle-group`, variante layer e tamanho field-sm no `button`, variante pane no `card`; o token do desenho muda para grafite.

<a id="f370"></a>
**F370 — Correções da conferência de 07/12: extrato, dica da boleta, posição vendida e textos das profissões.** Achados da conferência da partida "Simulação #25" depois da venda a descoberto com recompra e encerramento. Decidido em 07/12/2026:

- **Saldo do extrato segue as linhas:** a linha mensal do aluguel, do juro da margem e do resgate automático do aluguel aparece no último lançamento do mês, mas o saldo de cada linha é o caixa real daquele ponto (`_ledger`, `backend/core/repository/statement.py:87-106`, soma acumulada sobre o livro diário). Uma linha do meio do mês mostra o saldo já sem o aluguel dos dias anteriores, sem linha que explique: em 04/06/2030 a "Renda fixa liberada da garantia" termina em R$ 4.922,76 depois de um "Aporte" que terminava em R$ 5.000,00, um degrau de R$ 77,24 (um dia de aluguel). O saldo passa a ser a soma das linhas como aparecem: cada saldo é o anterior mais o valor da linha, a linha mensal entra na posição dela, e no fim de cada mês e na linha do topo ele bate com o caixa real. Com filtro ligado, o saldo continua sendo calculado sobre todas as linhas agrupadas, antes do filtro.
- **Datas repetidas no extrato:** `groupByDay` (`frontend/features/statement/lib/statement-days.ts:7-15`) agrupa só linhas consecutivas da mesma data, e `statement-table.tsx:111-112` usa a data como chave; a mesma data vira duas faixas e o React avisa de chave duplicada (ex.: 2030-11-22). Uma data é uma faixa só.
- **Dica da quantidade de outra ordem:** ao alternar Comprar e Vender no VALE3 sem posição, a dica mostra por um instante "Você tem 179. Acima disso, vende a descoberto." (179 é o "O caixa paga até" da compra), e na stop com margem aparece "A margem paga até 0." durante "Conferindo a ordem…". `readOrderTicket` (`order-ticket-reading.ts:102`, `:157-186`) lê `preview.max_quantity` e `preview.held` sem checar se a prévia é da ordem na tela; só a alavancagem usa `requestMatches` (`order-ticket-state.ts:171-186`). Dica e erro da quantidade saem só da prévia que confere com a ordem; enquanto ela não chega, o campo fica sem dica.
- **Venda de quem já está vendido:** na aba Vender da PETR4 vendida (−11.837) a boleta diz "Você não tem PETR4: vender abre uma venda a descoberto", a frase de quem não tem a ação (`free` e `max_quantity` são 0 para a vendida). A dica passa a dizer "Você está vendido em 11.837 PETR4: vender aumenta a venda a descoberto." seguida de até quanto a garantia de hoje sustenta.
- **FGTS na troca de profissão:** a regra de saída (`LockedAssetKind.FGTS` em `backend/core/locked_assets.py:42-45`), mostrada na ⓘ da linha travada, diz "Sai só na demissão sem justa causa, com a multa de 40%"; na troca de profissão o saldo cai inteiro, sem multa, como diz o Como jogar (`docs/docs/como-usar/lobby.md:251`). O texto passa a dizer as duas saídas.
- **Histórico do Locador:** o histórico da página Profissão não registra imóvel vago nem aluguel reajustado (`life_history.py:128-150` só escreve reajuste de salário e de despesa, e o de salário é pulado para o Locador). Entram "Imóvel X ficou vago", "Imóvel X voltou a alugar por R$ Y" e "Aluguel do imóvel X reajustado para R$ Y: IGP-M de Z%", no molde do reajuste de salário.
- **Juro real do Aposentado é o de Fisher:** a renda vitalícia usa (1 + SELIC) ÷ (1 + IPCA esperado) − 1 (`backend/core/pension.py:70-72`), e a dica da tela já explica assim (`profession-metrics.ts:307`). O código fica; o Como jogar (`lobby.md:258`, "a SELIC acima do IPCA esperado") passa a dar a conta com um exemplo: SELIC de 13,76% e IPCA de 5,2% dão 8,1% ao ano.

**Testes:** saldo de cada linha igual ao anterior mais o valor, com um mês de aluguel entre lançamentos comuns, e a linha do topo igual ao caixa; `groupByDay` com a mesma data fora de ordem; a dica não sai de uma prévia de outra ordem; a dica da venda com posição vendida; o histórico do Locador com vago, volta e reajuste.

<a id="f371"></a>
**F371 — Recompra e compra com margem que não usam o dinheiro da garantia.** Achado na implementação da recompra a mercado, em 07/12/2026, e ampliado na conferência da 4.4, em 08/12/2026. A ordem limitada (e a stop) de compra sem margem reserva o preço reservado × a quantidade só do caixa (`reserve_limit_order`, `backend/features/variable_income/broker.py:416-418`): com o caixa zerado e a garantia sobrando, a recompra da venda a descoberto é recusada por falta de caixa. A compra a mercado já soma ao caixa o que a recompra solta da garantia, em dinheiro e em renda fixa (`market_buy_limit`, `broker.py:611`, com `cover_release`).

A compra **com margem** de quem está vendido tem o mesmo buraco. Vendido em 200 ações com o caixa zerado, o Máx da boleta com margem dá 0 em vez de 200: `_buying_power` (`broker.py:607-609`) não soma o `cover_release`, e o `size_max_order` (`simulation_engine.py:739-743`) e a prévia (`simulation_engine.py:839-848`) leem esse número. E a compra com margem de 201 a 300 ações, que recompra as 200 e abre 100 novas, falha em `_require_blockable` (`backend/features/variable_income/leverage.py:482`) depois de já ter aplicado a recompra e debitado o caixa: a ordem sai pela metade.

- A ordem de compra que cobre uma posição vendida passa na checagem com o caixa mais o que a recompra da quantidade dela solta da garantia, como a compra a mercado — com ou sem margem.
- O teto da boleta da ordem limitada, da stop e da compra com margem conta a mesma soma: hoje o Máx usa só o caixa (`simulation_engine.py:749-762`), a prévia só soma a garantia quando não há preço limite (`simulation_engine.py:872-879`) e o poder de compra da margem ignora a garantia solta.
- A compra com margem que recompra e abre posição nova confere tudo antes de aplicar a primeira parte: ou executa inteira, ou é recusada sem mexer em nada.
- A recompra limitada ou stop tira do caixa, ao entrar no livro, só o que a garantia não paga; a garantia continua presa à venda até a execução. Uma segunda recompra pendente da mesma venda conta só a garantia da parte que a primeira ainda não cobre.
- Se a venda acaba antes (recompra a mercado, encerrar, chamada à vista), a recompra pendente que contava com a garantia é cancelada, devolve o que reservou e o jogador é avisado; a que reservou o preço inteiro do caixa continua no livro.
- A compra limitada ou stop com margem de quem está vendido continua recusada: com margem e vendido, só a compra a mercado recompra e abre a posição nova de uma vez.

**Testes:** com o caixa zerado e a garantia em dinheiro e em renda fixa, a recompra limitada de metade e a de tudo são aceitas e executam; o Máx da compra com margem de quem está vendido em 200 é pelo menos 200; a compra com margem que passa do que a garantia cobre é recusada sem mudar a posição nem o caixa; a compra limitada de outro ativo continua olhando só o caixa.

<a id="f372"></a>
**F372 — Correções da segunda conferência: reserva pendente e gestora.** Achados na conferência da 4.4, em 08/12/2026. Três consertos pequenos, cada um com o sintoma, como reproduzir, a causa e o conserto decidido.

- **Reserva da venda limitada pendente some ao sair e entrar.** Com uma venda limitada pendente da BBAS3, a quantidade reservada aparece na posição; o jogador sai e entra de novo, e a reserva volta zerada: as ações ficam livres para uma segunda venda (ou para o Emprestar) que, somada à pendente, passa do que ele tem. Reproduz: comprar BBAS3, lançar uma venda limitada acima do preço, sair e entrar com o mesmo jogador e ler a posição. Causa: sair da conta chama `clear_user_cache` (`backend/features/simulation/simulation.py:5693`), e a posição é remontada por `replay_positions` (`backend/features/variable_income/broker.py:64-99`), que refaz as operações executadas mas não a reserva que `reserve_limit_order` (`broker.py:401-438`) fez para as ordens pendentes. Conserto: ao remontar a posição, refazer a reserva das ações de cada venda limitada ou stop pendente do jogador, pela quantidade que falta executar. A reserva da compra já volta sozinha, porque é um lançamento de caixa gravado.
- **Estratégia da gestora sempre em "Prévia · ainda não salva".** Com os parâmetros já salvos, a página Estratégias operando a gestora continua oferecendo "Descartar" e "Salvar parâmetros". Reproduz: salvar a estratégia da gestora com o ativo ITUB4 e ler de volta: `GET /api/strategies?fund=true` lista só o parâmetro `asset`, mas o `PUT` gravou `{"asset": "ITUB4", "leverage": false, "target_debt": 20}`. Causa: `with_defaults` (`backend/features/strategy/catalog.py:78-99`) preenche também os parâmetros de alavancagem que `base_strategy.py:131-135` acrescenta, e o catálogo da gestora os tira (`catalog.py:66-70`); o front compara os dois (`sameValues`, `frontend/shared/lib/strategy-params.ts:137-147`, chamado em `frontend/features/strategies/components/strategy-detail.tsx:72-75`) e acha duas chaves a mais. Conserto: o servidor grava na estratégia da gestora só os parâmetros do catálogo dela.
- **Consignado na conta da gestora cai em "a simulação não respondeu".** Operando a gestora, Crédito → Novo empréstimo → "Consignado da sua profissão" mostra "Não deu para calcular a parcela", e "Calcular de novo" repete o erro. Reproduz: `GET /api/credit/payroll/quote` com o `X-Account` da gestora responde 409 "O consignado é da conta pessoal, não da gestora." (`_payroll_salary`, `simulation.py:2881`). Causa: a aba aparece em qualquer conta, e a tela trata todo erro da cotação como falha de conexão. Conserto: na conta da gestora fica só o empréstimo comum, e a recusa da cotação mostra a mensagem do servidor.

**Testes:** venda e compra limitadas pendentes, limpar o cache do jogador e remontar: a reserva continua igual e a segunda venda acima do livre é recusada; salvar a estratégia da gestora e ler de volta dá exatamente os parâmetros do catálogo dela, e a da conta pessoal mantém a alavancagem; e, na conta da gestora, Novo empréstimo mostra só o comum, e uma recusa 409 da cotação mostra o texto do servidor.

<a id="f373"></a>
**F373 — Extrato repete ou some linha quando um pregão passa entre as páginas.** Achado na conferência da 4.4, em 08/12/2026. Com a partida rodando, o jogador rola o extrato: quando entra um lançamento novo entre o carregamento de uma página e o da seguinte, a primeira linha da página nova repete a última da anterior (e a mesma data aparece repartida em dois blocos); se um lançamento sai do topo, uma linha some.

**Como reproduzir:** ler a primeira página do extrato, registrar um lançamento novo para o jogador e ler a segunda página com o mesmo tamanho: a linha que fechava a primeira página volta no começo da segunda.

**Causa:** a paginação é por deslocamento (`offset`): a consulta pula as N primeiras linhas da ordem do momento (`backend/core/repository/statement.py:243-248`, rota em `backend/routes/statement.py:60-67`), e o front pede a página seguinte pelo número dela (`pageParam` em `frontend/features/statement/hooks/queries/useStatement.ts:29-33`). Lançamento novo empurra tudo uma posição para baixo.

**Conserto decidido (corte no servidor):** a primeira página devolve o id do último lançamento gravado (`as_of_id`); as páginas seguintes pedem "até este id", e a consulta ignora o que entrou depois. Os lançamentos novos continuam anunciados pela barra "N lançamentos novos · Atualizar", e o Atualizar recomeça a lista com um corte novo.

**Testes:** primeira página, um lançamento novo e a segunda página: nenhuma linha repetida nem faltando, e a soma das duas páginas é a lista inteira de antes do lançamento novo.

<a id="f375"></a>
**F375 — Proventos e taxas da gestora sobre todas as cotas, com o formador de mercado como cotista.** Achado no playtest de 08/12/2026: na partida #27 o fundador da Aurora, com 2,3% das cotas, recebeu R$ 81,5 milhões num só rendimento (65% do patrimônio da gestora) e R$ 137 milhões em 19 pagamentos.

**Causa:** o rendimento por cota é `parte distribuída × lucro realizado ÷ cotas fora do formador` (`settle_month`, `backend/features/funds/distribution.py:30-48`), e o formador não recebe. Na #27 o formador tinha 97,7% das cotas (365.725 de 374.304), quase todas compradas na sobra das emissões com caixa sintético (`_maker_buys_leftover`, `backend/features/funds/fund_book.py`); a gestora aplicou esse dinheiro, e o lucro dele foi quase todo para o único cotista de fora. As taxas seguem a mesma base: a de administração e a de performance são calculadas só sobre as cotas de fora (`management_fee` e `performance_charge`, `backend/features/funds/fees.py:19-63`).

**Na vida real:** o fundo distribui o mesmo valor por cota a todos os cotistas da data-com; o formador de mercado é um cotista como os outros e recebe pelas cotas que carrega. O que não se distribui fica no patrimônio do fundo, de todos os cotistas. A taxa de administração e a de performance incidem sobre o patrimônio inteiro.

**Conserto decidido em 08/12/2026 (regra real):**

- O rendimento por cota é `parte distribuída × lucro realizado ÷ todas as cotas em circulação`, e cada cotista recebe pelas cotas dele. A parte do formador sai do caixa da gestora para o caixa sintético dele (`maker_cash` em `backend/core/maker_account.py`). Quando o caixa não cobre, o valor por cota é o caixa ÷ todas as cotas (`payout_per_quota`).
- A queda do PL por cota causada pelo pagamento passa a ser igual ao valor pago por cota (`drained_since`, `distribution.py:86-104`), e a marca d'água da performance segue essa conta.
- A taxa de administração e a de performance são calculadas sobre todas as cotas em circulação, inclusive as do formador.
- A compra da sobra da emissão pelo formador fica como está.
- O texto da dica do rendimento por cota (`frontend/shared/lib/fund-metrics.ts:238-239`, hoje "O Mercado não recebe: a conta usa só as cotas de fora") e o Como jogar das gestoras (`docs/docs/como-usar/gestoras.md`) passam a dizer a regra: o mesmo valor por cota para todos, o Mercado inclusive, e as taxas sobre o patrimônio inteiro, com um exemplo numérico.
- `outside_quotas` deixa de ser a base de rendimento e taxa; continua só onde a conta precisa mesmo das cotas fora do formador (o placar da assembleia, o teto da aquisição hostil), conferido em cada uso.

**Testes:** com o formador tendo 90% das cotas e um lucro realizado, cada cotista recebe o mesmo valor por cota e o caixa sintético do formador sobe pela parte dele; com o caixa curto, o valor por cota é o caixa ÷ todas as cotas; a taxa de administração de um mês é a taxa anual ÷ 12 × PL por cota × todas as cotas; a performance acima do CDI cobra sobre todas as cotas e a marca d'água fica certa depois de um rendimento pago.

---

## 🚫 Descartado

| ID | Tipo | Resumo | Serve |
| --- | --- | --- | --- |
| **F72** | Manutenção | Gráficos padronizados sobre o ChartContainer do shadcn | N15 |

<a id="f72"></a>
**F72 — Descartado.** 🚫 O jogador não veria diferença: as cores dos gráficos já vêm das variáveis do tema, então o tema escuro funciona sem a padronização, e o que sobrava era deixar os arquivos parecidos entre si (5 tooltips próprios e o mesmo esqueleto em 17 gráficos), ao custo de uma sessão de canvas e da migração de todos. O componente de gráfico do shadcn, sem nenhum uso, saiu do código.
