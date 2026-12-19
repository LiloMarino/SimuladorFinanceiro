<!-- ARQUIVO GERADO POR scripts/roadmap.py (skill feature-roadmap) -- NÃO EDITAR À MÃO. -->

> ⚠️ **Este arquivo é gerado automaticamente — não edite manualmente.** Toda mudança (inserir/atualizar/concluir/descartar/remover um item, cadastrar ou atualizar uma necessidade/decisão/marco, o cabeçalho) passa por `scripts/roadmap.py` (ver `SKILL.md`); uma edição direta aqui é sobrescrita sem aviso na próxima regeneração.

# Roadmap do Simulador Financeiro

> Kanban do projeto, segue a metodologia da skill `feature-roadmap`. Companion: [DECISIONS.md](DECISIONS.md) — lá está o "porquê" (necessidades `N#` e decisões `D#`); aqui fica só o "o quê construir, em que ordem e em que estado está".
>
> **Regra de sincronização:** os dois documentos usam os mesmos IDs (`N#`, `D#`) e devem sempre concordar sobre a decisão vigente de cada item.
>
> **Arquivo morto:** [DECISIONS_ARCHIVE.md](DECISIONS_ARCHIVE.md) — itens encerrados saem dos dois documentos pra lá, inteiros. Consulta por ID.
>
> **Última mudança (2026-12-16):** Descartados combinar estratégias, a janela desktop e o modo daltonismo; entram o bot que opera vendido e a calibração no tamanho da partida.

## Glossário

> Descrição completa de cada `N#`/`D#` em `DECISIONS.md`; `F#` é espelho do kanban abaixo. "Condiciona" é derivado dos cards: as `F#` que citam aquele `N#`/`D#`.

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N1** | — | Baixar o executável e jogar, sem instalar nem configurar nada ⭐ | — | — | — | — | — |
| **N2** | — | Jogar com amigos pela internet sem que cada um instale uma VPN | — | [F5](#f5), [F6](#f6) | — | — | — |
| **N3** | — | Confiar que os números do simulador são exatos e reprodutíveis | — | — | — | — | — |
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F279](#f279), [F347](#f347), [F391](#f391) | — | — | — |
| **N7** | — | Que o simulador cobre os custos de operar do mercado real | — | — | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F279](#f279), [F347](#f347), [F391](#f391), [F392](#f392), [F396](#f396), [F397](#f397) | — | — | — |
| **N9** | — | Saber num número só quem jogou melhor, pesando retorno e risco — e entender de onde vem esse número | — | — | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F28](#f28), [F202](#f202), [F360](#f360), [F382](#f382), [F385](#f385), [F388](#f388), [F390](#f390), [F397](#f397) | — | — | — |
| **N11** | — | Que o cenário econômico simulado seja o histórico real | — | — | — | — | — |
| **N12** | — | Continuar jogando depois do último dia com dado real | — | [F389](#f389) | — | — | — |
| **N13** | — | Saber que dados a base tem e mantê-los atualizados, fora da partida | — | — | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | [F56](#f56) | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F123](#f123), [F377](#f377), [F378](#f378) | — | — | — |
| **N19** | — | Analisar um ativo com as ferramentas de um trader | — | [F131](#f131), [F193](#f193) | — | — | — |
| **N20** | — | Reconhecer cada jogador, de relance, pela mesma cor e sigla em todo lugar | — | — | — | — | — |
| **N21** | — | Jogar "na unha", sem a interface apontar a melhor escolha | — | — | — | — | — |
| **N22** | — | Ter objetivos para buscar além de vencer a partida | — | [F123](#f123), [F159](#f159) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | — | — | — | — |
| **N24** | — | Saber onde está a lentidão durante uma partida | — | — | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F132](#f132), [F133](#f133), [F139](#f139), [F140](#f140), [F141](#f141), [F158](#f158), [F193](#f193), [F225](#f225), [F380](#f380), [F395](#f395) | — | — | — |
| **N26** | — | Achar a causa de um erro sem vasculhar o log inteiro | — | — | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | [F93](#f93) | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | — | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F227](#f227), [F284](#f284), [F365](#f365), [F377](#f377), [F378](#f378) | — | — | — |
| **N39** | — | Chegar ao primeiro dia da partida com as próprias escolhas já feitas | — | — | — | — | — |
| **N40** | — | Jogar partidas longas e na velocidade máxima sem a tela travar | — | [F358](#f358), [F360](#f360), [F361](#f361), [F381](#f381), [F382](#f382), [F383](#f383), [F384](#f384), [F385](#f385), [F387](#f387) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F225](#f225), [F227](#f227) | — | — | — |
| **N42** | — | Chegar a um estado da partida sem jogar até ele | — | — | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F379](#f379), [F380](#f380), [F393](#f393), [F394](#f394), [F396](#f396) | — | — | — |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.2 | — | — | — | 🔍 |
| [**F6**](#f6) | Feature | Link de convite pela internet no lobby | M27 · 5.2 | — | Médio | Bom | ⏳ |
| [**F56**](#f56) | Feature | Novidades no app | M27 · 5.2 | — | Baixo | Bom | ⏳ |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.2 | — | Baixo | Bom | ⏳ |
| [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | M27 · 5.2 | — | Baixo | Médio | ⏳ |
| [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | M28 · 5.1 | — | — | — | 🔍 |
| [**F131**](#f131) | Feature | Catálogo de padrões de vela | M28 · 5.1 | — | — | — | 🔍 |
| [**F132**](#f132) | Feature | Tópicos de "como se joga" do Como jogar | M28 · 5.1 | — | Médio | Bom | ⏳ |
| [**F133**](#f133) | Feature | Tópicos de conceitos do Como jogar | M28 · 5.1 | — | Baixo | Bom | ⏳ |
| [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | M28 · 5.1 | — | Médio | Bom | ⏳ |
| [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | M28 · 5.1 | — | Alto | Bom | ⏳ |
| [**F141**](#f141) | Docs | README com as features de hoje | M28 · 5.1 | — | Baixo | Excelente | ⏳ |
| [**F158**](#f158) | Melhoria | Animações do Como jogar revistas | M28 · 5.1 | — | — | — | 🔍 |
| [**F159**](#f159) | Feature | Rodada de novas conquistas e revisão das existentes | M28 · 5.1 | — | — | — | 🔍 |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | — | Médio | Médio | 💤 |
| [**F193**](#f193) | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | M28 · 5.1 | — | — | — | 🔍 |
| [**F225**](#f225) | Docs | Conceitos de economia real na docs e nomeados na tela | M28 · 5.1 | — | Alto | Bom | ⏳ |
| [**F227**](#f227) | Feature | Intensidade das ligações e laboratório da economia | M28 · 5.1 | — | Alto | Médio | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | — | — | — | 🔍 |
| [**F380**](#f380) | Spike | Reavaliar o stop avulso depois do Como jogar | M28 · 5.1 | — | — | — | 🔍 |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.2 | — | Baixo | Bom | ⏳ |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | — | — | — | 🔍 |
| [**F399**](#f399) | Correção | Correções do playtest de 18/12: telas dos futuros, lote de bots, sala e Central de dados | M25 · 5.0 | — | Médio | Bom | ⏳ |
| [**F401**](#f401) | Melhoria | Escolha de nível e nota dos bots redesenhada | M25 · 5.0 | — | Médio | Bom | ⏳ |
| [**F404**](#f404) | Melhoria | Quantos processos a rodada de futuros usa, com a estimativa de memória | M25 · 5.0 | — | Médio | Bom | ⏳ |
| [**F405**](#f405) | Melhoria | Itens da Vida real recolhidos nas regras da partida | M25 · 5.0 | — | Baixo | Bom | ⏳ |
| [**F406**](#f406) | Melhoria | Busca na aba Ativos e códigos do lote em pílulas | M25 · 5.0 | — | Baixo | Bom | ⏳ |
| [**F407**](#f407) | Melhoria | Alvo e proteção em porcentagem sobre o preço médio | M25 · 5.0 | — | Baixo | Bom | ⏳ |
| [**F408**](#f408) | Feature | Comprar ou vender a descoberto já com alvo e proteção | M25 · 5.0 | — | Alto | Bom | ⏳ |
| [**F409**](#f409) | Melhoria | Alíquotas e valores com limite nas medidas do governo por slider | M25 · 5.0 | — | Baixo | Bom | ⏳ |

<details>
<summary><strong>Concluído / decidido / descartado (60 itens — clique pra expandir)</strong></summary>

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1** | — | Eventos são a fonte da verdade; snapshots são derivados | — | [F159](#f159) | — | — | ✅ |
| **D2** | — | Cálculo financeiro acontece só no backend; o frontend exibe | — | — | — | — | ✅ |
| **D3** | — | Dinheiro e quantidade trafegam como Decimal serializado em string | — | — | — | — | ✅ |
| **D4** | — | Banco de dados embarcado no executável | — | — | — | — | ✅ |
| **D6** | — | A retomada continua no dia seguinte ao último evento | — | — | — | — | ✅ |
| **D7** | — | O simulador lê as séries sem saber a origem | — | [F28](#f28), [F388](#f388), [F390](#f390) | — | — | ✅ |
| **D8** | — | Bot, modo automático e backtest são o mesmo mecanismo | — | [F202](#f202), [F347](#f347), [F388](#f388), [F390](#f390) | — | — | ✅ |
| **D9** | — | De onde nasce uma mudança de schema | — | — | — | — | ✅ |
| **D10** | — | Como a nota geral é calculada | — | — | — | — | ✅ |
| **D11** | — | Sobre qual base o shadcn monta os componentes: Radix ou Base UI | — | — | — | — | ✅ |
| **D12** | — | Como numerar as versões | — | — | — | — | ✅ |
| **D13** | — | Um canal de tempo real só: Socket.IO, com fallback de polling | — | — | — | — | ✅ |
| **D14** | — | Como o futuro é gerado: bootstrap em blocos conjunto, com biomas e encaixe de nível | — | — | — | — | ✅ |
| **D15** | — | Lint com oxlint, formatação com oxfmt e o TypeScript 7 com a API do 6 ao lado | — | — | — | — | ✅ |
| **D16** | — | Estratégias do app no host, personalização pela API | — | [F347](#f347) | — | — | ✅ |
| **D17** | — | Os tópicos do tutorial se animam em código, com o motion | — | — | — | — | ✅ |
| **D18** | — | Uma migration por versão; caminho antigo só cai numa major | — | [F93](#f93), [F360](#f360) | — | — | ✅ |
| **D19** | — | O eleitorado são grupos, cada um com apoio e rejeição por partido | — | [F176](#f176) | — | — | ✅ |
| **D20** | — | A economia da partida é a história mais o desvio que o governo causa | — | [F227](#f227) | — | — | ✅ |
| **D21** | — | O jogo ensina a jogar, a docs explica o modelo | — | [F132](#f132), [F133](#f133), [F140](#f140), [F193](#f193), [F225](#f225), [F227](#f227) | — | — | ✅ |
| **D22** | — | O k do impacto de preço fica sem teto, avisa acima de 0,10, e o impacto vale só do pregão seguinte | — | — | — | — | ✅ |
| **D23** | — | A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia | — | — | — | — | ✅ |
| **D24** | — | Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos | — | [F358](#f358), [F360](#f360), [F361](#f361), [F383](#f383) | — | — | ✅ |
| **D25** | — | Uma versão maior junta todas as quebras e remove a retrocompatibilidade | — | [F359](#f359), [F360](#f360) | — | — | ✅ |
| **D26** | — | O gerador sempre gera um futuro plausível | — | [F391](#f391) | — | — | ✅ |
| [**F14**](#f14) | Feature | Janela desktop nativa | — | — | — | — | 🚫 |
| [**F28**](#f28) | Feature | Muitos futuros (Monte Carlo) | M25 · 5.0 | — | — | — | ✅ |
| [**F37**](#f37) | Feature | Tema escuro | — | — | — | — | 🚫 |
| [**F90**](#f90) | Feature | Cenários | — | — | — | — | 🚫 |
| [**F93**](#f93) | Feature | Rumores antecipados | M25 · 5.0 | — | — | — | ✅ |
| [**F110**](#f110) | Feature | Combinar estratégias | — | — | — | — | 🚫 |
| [**F202**](#f202) | Performance | Backtest que corre mais rápido que a partida comum | M25 · 5.0 | — | — | — | ✅ |
| [**F279**](#f279) | Feature | Estratégias automáticas novas e revisão das atuais | M25 · 5.0 | — | — | — | ✅ |
| [**F285**](#f285) | Feature | Modo daltonismo: limitar as cores às que um daltônico distingue | — | — | — | — | 🚫 |
| [**F358**](#f358) | Spike | Varredura dos recálculos caros que podem virar cópia derivada | M25 · 5.0 | — | — | — | ✅ |
| [**F359**](#f359) | Manutenção | Fim da retrocompatibilidade na 5.0 | M25 · 5.0 | — | — | — | ✅ |
| [**F360**](#f360) | Manutenção | Banco redesenhado para a 5.0, sem migration da 4.4 | M25 · 5.0 | — | — | — | ✅ |
| [**F361**](#f361) | Performance | Classificação da partida gravada a cada pregão | M25 · 5.0 | — | — | — | ✅ |
| [**F365**](#f365) | Manutenção | Enxugar o código do governo | M25 · 5.0 | — | — | — | ✅ |
| [**F377**](#f377) | Correção | Correções do playtest de 11/12: diálogo do acordo da base, boleta e cor do Fundo Soberano | M25 · 5.0 | — | — | — | ✅ |
| [**F378**](#f378) | Melhoria | Nome e ticker sorteados ao fundar uma estatal | M25 · 5.0 | — | — | — | ✅ |
| [**F379**](#f379) | Feature | Ordem OCO: saída programada com alvo e proteção | M25 · 5.0 | — | — | — | ✅ |
| [**F381**](#f381) | Performance | Projeção do orçamento do governo sem refazer as estatais desde a fundação | M25 · 5.0 | — | — | — | ✅ |
| [**F382**](#f382) | Performance | Fator de impacto guardado por dia na janela de preços das estratégias | M25 · 5.0 | — | — | — | ✅ |
| [**F383**](#f383) | Performance | Imposto da carteira sem reler o histórico inteiro a cada pregão | M25 · 5.0 | — | — | — | ✅ |
| [**F384**](#f384) | Performance | Participantes da partida guardados no motor | M25 · 5.0 | — | — | — | ✅ |
| [**F385**](#f385) | Performance | Indicadores das estratégias atualizados um dia por vez | M25 · 5.0 | — | — | — | ✅ |
| [**F386**](#f386) | Performance | Visão geral das Estatísticas sem um objeto validado por linha do histórico | — | — | — | — | 🚫 |
| [**F387**](#f387) | Performance | Extrato que abre rápido em carteira grande | M25 · 5.0 | — | — | — | ✅ |
| [**F388**](#f388) | Performance | Rodada de muitos futuros mais rápida, na tela e no script | M25 · 5.0 | — | — | — | ✅ |
| [**F389**](#f389) | Melhoria | Taxa longa do Tesouro ancorada num juro real de longo prazo | M25 · 5.0 | — | — | — | ✅ |
| [**F390**](#f390) | Performance | Futuro da rodada lido da memória e os gargalos que sobraram | M25 · 5.0 | — | — | — | ✅ |
| [**F391**](#f391) | Melhoria | Futuro gerado com metade da vantagem de cada ativo sobre os pares | M25 · 5.0 | — | — | — | ✅ |
| [**F392**](#f392) | Melhoria | Importar várias ações de uma vez pela Central de dados | M25 · 5.0 | — | — | — | ✅ |
| [**F393**](#f393) | Feature | Ordem OCO para recomprar a venda a descoberto | M25 · 5.0 | — | — | — | ✅ |
| [**F394**](#f394) | Feature | Linhas das ordens pendentes no gráfico do ativo | M25 · 5.0 | — | — | — | ✅ |
| [**F398**](#f398) | Correção | Chamada de margem zera a operação inteira | M25 · 5.0 | — | — | — | ✅ |
| [**F400**](#f400) | Melhoria | Cinco níveis de dificuldade para os presets dos bots | M25 · 5.0 | — | — | — | ✅ |
| [**F402**](#f402) | Melhoria | Resultado parcial enquanto a rodada de futuros roda | M25 · 5.0 | — | — | — | ✅ |
| [**F403**](#f403) | Melhoria | Rodar de novo uma rodada de futuros e cancelar sem perder a configuração | M25 · 5.0 | — | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.0 — Futuros e estratégias (M25)

> **Objetivo:** A versão que quebra a compatibilidade e aproveita a quebra inteira: o banco é redesenhado, a retrocompatibilidade sai, os recálculos caros viram cópias gravadas aos poucos e o backtest corre rápido. Sobre essa base, a partida testa a carteira em muitos futuros, e as estratégias dos bots são revistas e medidas nesses futuros, cada uma com nível e nota. A mesa ganha a ordem OCO nos dois lados e as linhas das ordens no gráfico.
>
> **Serve:** N4, N8, N10, N12, N31, N40
>
> **Progresso:** 29/37 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F365**](#f365) | Manutenção | Enxugar o código do governo | — | ✅ Concluído |
| 2 | [**F358**](#f358) | Spike | Varredura dos recálculos caros que podem virar cópia derivada | — | ✅ Concluído |
| 3 | [**F359**](#f359) | Manutenção | Fim da retrocompatibilidade na 5.0 | — | ✅ Concluído |
| 4 | [**F360**](#f360) | Manutenção | Banco redesenhado para a 5.0, sem migration da 4.4 | — | ✅ Concluído |
| 5 | [**F377**](#f377) | Correção | Correções do playtest de 11/12: diálogo do acordo da base, boleta e cor do Fundo Soberano | — | ✅ Concluído |
| 6 | [**F378**](#f378) | Melhoria | Nome e ticker sorteados ao fundar uma estatal | — | ✅ Concluído |
| 7 | [**F381**](#f381) | Performance | Projeção do orçamento do governo sem refazer as estatais desde a fundação | — | ✅ Concluído |
| 8 | [**F382**](#f382) | Performance | Fator de impacto guardado por dia na janela de preços das estratégias | — | ✅ Concluído |
| 9 | [**F383**](#f383) | Performance | Imposto da carteira sem reler o histórico inteiro a cada pregão | — | ✅ Concluído |
| 10 | [**F384**](#f384) | Performance | Participantes da partida guardados no motor | — | ✅ Concluído |
| 11 | [**F385**](#f385) | Performance | Indicadores das estratégias atualizados um dia por vez | — | ✅ Concluído |
| 12 | [**F387**](#f387) | Performance | Extrato que abre rápido em carteira grande | — | ✅ Concluído |
| 13 | [**F202**](#f202) | Performance | Backtest que corre mais rápido que a partida comum | — | ✅ Concluído |
| 14 | [**F361**](#f361) | Performance | Classificação da partida gravada a cada pregão | — | ✅ Concluído |
| 15 | [**F28**](#f28) | Feature | Muitos futuros (Monte Carlo) | — | ✅ Concluído |
| 16 | [**F388**](#f388) | Performance | Rodada de muitos futuros mais rápida, na tela e no script | — | ✅ Concluído |
| 17 | [**F389**](#f389) | Melhoria | Taxa longa do Tesouro ancorada num juro real de longo prazo | — | ✅ Concluído |
| 18 | [**F390**](#f390) | Performance | Futuro da rodada lido da memória e os gargalos que sobraram | — | ✅ Concluído |
| 19 | [**F391**](#f391) | Melhoria | Futuro gerado com metade da vantagem de cada ativo sobre os pares | — | ✅ Concluído |
| 20 | [**F279**](#f279) | Feature | Estratégias automáticas novas e revisão das atuais | — | ✅ Concluído |
| 21 | [**F392**](#f392) | Melhoria | Importar várias ações de uma vez pela Central de dados | — | ✅ Concluído |
| 22 | [**F93**](#f93) | Feature | Rumores antecipados | — | ✅ Concluído |
| 23 | [**F379**](#f379) | Feature | Ordem OCO: saída programada com alvo e proteção | — | ✅ Concluído |
| 24 | [**F393**](#f393) | Feature | Ordem OCO para recomprar a venda a descoberto | — | ✅ Concluído |
| 25 | [**F394**](#f394) | Feature | Linhas das ordens pendentes no gráfico do ativo | — | ✅ Concluído |
| 26 | [**F398**](#f398) | Correção | Chamada de margem zera a operação inteira | — | ✅ Concluído |
| 27 | [**F399**](#f399) | Correção | Correções do playtest de 18/12: telas dos futuros, lote de bots, sala e Central de dados | — | ⏳ Pendente |
| 28 | [**F400**](#f400) | Melhoria | Cinco níveis de dificuldade para os presets dos bots | — | ✅ Concluído |
| 29 | [**F401**](#f401) | Melhoria | Escolha de nível e nota dos bots redesenhada | [F400](#f400) | ⏳ Pendente |
| 30 | [**F402**](#f402) | Melhoria | Resultado parcial enquanto a rodada de futuros roda | — | ✅ Concluído |
| 31 | [**F403**](#f403) | Melhoria | Rodar de novo uma rodada de futuros e cancelar sem perder a configuração | — | ✅ Concluído |
| 32 | [**F404**](#f404) | Melhoria | Quantos processos a rodada de futuros usa, com a estimativa de memória | — | ⏳ Pendente |
| 33 | [**F405**](#f405) | Melhoria | Itens da Vida real recolhidos nas regras da partida | — | ⏳ Pendente |
| 34 | [**F406**](#f406) | Melhoria | Busca na aba Ativos e códigos do lote em pílulas | — | ⏳ Pendente |
| 35 | [**F407**](#f407) | Melhoria | Alvo e proteção em porcentagem sobre o preço médio | — | ⏳ Pendente |
| 36 | [**F408**](#f408) | Feature | Comprar ou vender a descoberto já com alvo e proteção | [F407](#f407) | ⏳ Pendente |
| 37 | [**F409**](#f409) | Melhoria | Alíquotas e valores com limite nas medidas do governo por slider | — | ⏳ Pendente |

### 5.1 — Ensino (M28)

> **Objetivo:** O Como jogar ensina o jogo e os conceitos sobre as telas mais recentes, e a docs, a demonstração e o README mostram o jogo com tudo que entrou.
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
| 11 | [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | — | ⏳ Pendente |
| 12 | [**F141**](#f141) | Docs | README com as features de hoje | [F139](#f139) | ⏳ Pendente |
| 13 | [**F380**](#f380) | Spike | Reavaliar o stop avulso depois do Como jogar | [F133](#f133), [F379](#f379) | 🔍 Em avaliação |

### 5.2 — Jogo pela internet e servidor (M27)

> **Objetivo:** Amigos de longe entram na sala por um link de convite, o servidor roda sem tela e com CORS certo, o app conta o que há de novo, e o README e a docs mostram o jogo pela internet.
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
| 5 | [**F56**](#f56) | Feature | Novidades no app | — | ⏳ Pendente |
| 6 | [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | — | ⏳ Pendente |

### Sem versão

> Os itens ⏳ e 🔍 que ainda não entraram em nenhuma versão, do que mais destrava trabalho para o que menos ("Destrava" é quantos itens em aberto esperam por aquele). É daqui que sai a próxima versão; os 💤 ficam só no kanban.

| ID | Tipo | Resumo | Serve | Depende de | Destrava | Status |
| --- | --- | --- | --- | --- | --- | --- |
| [**F284**](#f284) | Feature | Ministério para o partido da base | N34 | — | 0 | ⏳ Pendente |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | [F202](#f202) | 0 | 🔍 Em avaliação |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | N8, N43 | [F279](#f279) | 0 | 🔍 Em avaliação |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | 0 | 🔍 Em avaliação |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F399**](#f399) | Correção | Correções do playtest de 18/12: telas dos futuros, lote de bots, sala e Central de dados | M25 · 5.0 · 27º | 0 | Médio | Bom | ⏳ |
| [**F401**](#f401) | Melhoria | Escolha de nível e nota dos bots redesenhada | M25 · 5.0 · 29º | 0 | Médio | Bom | ⏳ |
| [**F404**](#f404) | Melhoria | Quantos processos a rodada de futuros usa, com a estimativa de memória | M25 · 5.0 · 32º | 0 | Médio | Bom | ⏳ |
| [**F405**](#f405) | Melhoria | Itens da Vida real recolhidos nas regras da partida | M25 · 5.0 · 33º | 0 | Baixo | Bom | ⏳ |
| [**F406**](#f406) | Melhoria | Busca na aba Ativos e códigos do lote em pílulas | M25 · 5.0 · 34º | 0 | Baixo | Bom | ⏳ |
| [**F407**](#f407) | Melhoria | Alvo e proteção em porcentagem sobre o preço médio | M25 · 5.0 · 35º | 1 | Baixo | Bom | ⏳ |
| [**F409**](#f409) | Melhoria | Alíquotas e valores com limite nas medidas do governo por slider | M25 · 5.0 · 37º | 0 | Baixo | Bom | ⏳ |
| [**F158**](#f158) | Melhoria | Animações do Como jogar revistas | M28 · 5.1 · 1º | 1 | — | — | 🔍 |
| [**F132**](#f132) | Feature | Tópicos de "como se joga" do Como jogar | M28 · 5.1 · 2º | 0 | Médio | Bom | ⏳ |
| [**F133**](#f133) | Feature | Tópicos de conceitos do Como jogar | M28 · 5.1 · 3º | 1 | Baixo | Bom | ⏳ |
| [**F131**](#f131) | Feature | Catálogo de padrões de vela | M28 · 5.1 · 4º | 0 | — | — | 🔍 |
| [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | M28 · 5.1 · 6º | 1 | — | — | 🔍 |
| [**F227**](#f227) | Feature | Intensidade das ligações e laboratório da economia | M28 · 5.1 · 8º | 0 | Alto | Médio | ⏳ |
| [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | M28 · 5.1 · 9º | 1 | Alto | Bom | ⏳ |
| [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | M28 · 5.1 · 11º | 1 | Médio | Bom | ⏳ |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.2 · 1º | 2 | — | — | 🔍 |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.2 · 4º | 0 | Baixo | Bom | ⏳ |
| [**F56**](#f56) | Feature | Novidades no app | M27 · 5.2 · 5º | 0 | Baixo | Bom | ⏳ |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.2 · 6º | 0 | Baixo | Bom | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | 0 | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | 0 | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | 0 | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | 0 | — | — | 🔍 |

---

## ⏳ Pendente

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F6** | Feature | Link de convite pela internet no lobby | N2 | — | M27 · 5.2 | [F5](#f5) | Médio | Médio | Alto | Bom |
| **F56** | Feature | Novidades no app | N14 | — | M27 · 5.2 | — | Baixo | Baixo | Médio | Bom |
| **F60** | Feature | Modo servidor dedicado (--headless) | — | — | M27 · 5.2 | — | Baixo | Baixo | Baixo | Bom |
| **F81** | Manutenção | CORS restrito à mesma origem | — | — | M27 · 5.2 | [F6](#f6) | Baixo | Médio | Baixo | Médio |
| **F132** | Feature | Tópicos de "como se joga" do Como jogar | N25 | D21 | M28 · 5.1 | — | Médio | Baixo | Alto | Bom |
| **F133** | Feature | Tópicos de conceitos do Como jogar | N25 | D21 | M28 · 5.1 | — | Baixo | Baixo | Médio | Bom |
| **F139** | Docs | Demonstração regravada com o jogo de hoje | N25 | — | M28 · 5.1 | — | Médio | Baixo | Alto | Bom |
| **F140** | Docs | Docs reorganizada por tipo de leitor | N25 | D21 | M28 · 5.1 | — | Alto | Baixo | Alto | Bom |
| **F141** | Docs | README com as features de hoje | N25 | — | M28 · 5.1 | [F139](#f139) | Baixo | Baixo | Alto | Excelente |
| **F225** | Docs | Conceitos de economia real na docs e nomeados na tela | N41, N25 | D21 | M28 · 5.1 | [F140](#f140) | Alto | Baixo | Alto | Bom |
| **F227** | Feature | Intensidade das ligações e laboratório da economia | N41, N34 | D20, D21 | M28 · 5.1 | — | Alto | Médio | Médio | Médio |
| **F284** | Feature | Ministério para o partido da base | N34 | — | — | — | Alto | Médio | Médio | Médio |
| **F395** | Docs | README e docs revisados depois do jogo pela internet | N25 | — | M27 · 5.2 | — | Baixo | Baixo | Médio | Bom |
| **F399** | Correção | Correções do playtest de 18/12: telas dos futuros, lote de bots, sala e Central de dados | — | — | M25 · 5.0 | — | Médio | Baixo | Alto | Bom |
| **F401** | Melhoria | Escolha de nível e nota dos bots redesenhada | — | — | M25 · 5.0 | [F400](#f400) | Médio | Baixo | Alto | Bom |
| **F404** | Melhoria | Quantos processos a rodada de futuros usa, com a estimativa de memória | — | — | M25 · 5.0 | — | Médio | Médio | Médio | Bom |
| **F405** | Melhoria | Itens da Vida real recolhidos nas regras da partida | — | — | M25 · 5.0 | — | Baixo | Baixo | Médio | Bom |
| **F406** | Melhoria | Busca na aba Ativos e códigos do lote em pílulas | — | — | M25 · 5.0 | — | Baixo | Baixo | Alto | Bom |
| **F407** | Melhoria | Alvo e proteção em porcentagem sobre o preço médio | — | — | M25 · 5.0 | — | Baixo | Baixo | Alto | Bom |
| **F408** | Feature | Comprar ou vender a descoberto já com alvo e proteção | — | — | M25 · 5.0 | [F407](#f407) | Alto | Médio | Alto | Bom |
| **F409** | Melhoria | Alíquotas e valores com limite nas medidas do governo por slider | — | — | M25 · 5.0 | — | Baixo | Baixo | Médio | Bom |

<a id="f6"></a>
**F6 — Link de convite pela internet no lobby.** Origem: #77. Implementa o provider escolhido na F5 como subclasse de `TunnelProvider` (`start`/`stop`/`get_public_url`, a mesma interface do `lan_provider`), selecionável em `[server] provider` do TOML. O link copiável que o lobby já mostra para LAN passa a mostrar a URL pública quando o túnel está ativo. Abrir para a internet exige fechar antes a tomada do host: hoje ser host é ter o nickname do `config.toml`, e com o host desconectado qualquer jogador assume esse nickname por `/api/user/claim` e passa a poder parar a partida e apagar partidas salvas. O app gera um segredo a cada abertura e abre o navegador do host com ele; o servidor reconhece como host só a sessão que apresentou o segredo, e `/api/user/claim` recusa o nickname do host. O endereço de origem não distingue o host, porque num túnel o tráfego de fora costuma chegar ao servidor pela própria máquina. Gatilho: F5 concluída.
**Aceite:** um amigo fora da rede local entra na partida só abrindo o link, sem instalar nada; com o host desconectado, nenhum outro jogador consegue virar host.

<a id="f56"></a>
**F56 — Novidades no app.** Serve N14. Como as notas de patch de um jogo: o `CHANGELOG.md` da F51 vai junto no executável, o backend o serve com a versão, e o lobby mostra as novidades da versão atual. Na primeira abertura depois de atualizar, o card ou o selo de novidades fica em destaque até ser aberto (o navegador guarda a última versão vista); aberto, mostra "O que há de novo na versão X" e dá acesso ao histórico inteiro. O lugar exato no lobby, que já está cheio, sai de uma iteração no Claude Design antes de implementar.

<a id="f60"></a>
**F60 — Modo servidor dedicado (`--headless`).** O mesmo executável, sem o navegador: para rodar numa VPS ou num PC ligado direto, sem ninguém jogando nele. `--headless` na linha de comando, ou `[server] headless = true` no `config.toml`, pula o `webbrowser.open` do `main.py`, que hoje roda sempre que o app é o executável, e imprime no terminal os endereços para entrar (o da rede local e, com a F6, o do túnel). O administrador é quem entra com o apelido de `[host] nickname`, que é como o host é definido hoje (`routes/simulation.py`). Como a recuperação de login é por apelido, num servidor exposto à internet qualquer um que digite esse apelido viraria o host; por isso, no modo servidor, o `config.toml` ganha `[host] pin`, e o login com o apelido do host só passa com ele. Serve a quem quer deixar uma sala aberta para os amigos entrarem quando quiserem, sem depender de o host estar com o computador ligado jogando.

<a id="f81"></a>
**F81 — CORS restrito à mesma origem.** O backend libera CORS para qualquer origem com credenciais (`allow_origins=["*"]` e `allow_credentials=True` no FastAPI, `cors_allowed_origins="*"` no Socket.IO). Não é necessário: o front é servido pelo próprio backend e, no `pnpm dev`, chega pelo proxy do Vite. Hoje o que protege o jogador de um site malicioso aberto durante a partida é o cookie `client_id` com `SameSite=Lax`, que o navegador não manda em requisição de outro site; o CORS liberado só deixa outro site ler as rotas que não pedem identidade. (1) Sai o `CORSMiddleware` de `main.py`. (2) O Socket.IO fica com `cors_allowed_origins` na mesma origem, mais `http://localhost:5173` quando o modo debug estiver ligado: o proxy do Vite troca o `Host` (`changeOrigin: true`) mas mantém o `Origin` do Vite, e o Socket.IO recusaria a conexão em dev sem essa exceção. (3) Teste manual antes de fechar: jogo pelo `localhost`, por outro computador da LAN pelo IP e pelo `pnpm dev`. Gatilho: junto com o link de convite pela internet, quando o servidor passa a ficar exposto fora da LAN.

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

<a id="f395"></a>
**F395 — README e docs revisados depois do jogo pela internet.** Serve N25. Uma revisão geral do que apresenta o jogo, feita por último na versão, para mostrar o jogo pela internet e o servidor dedicado que a versão traz. A versão de Ensino já reescreve o README, regrava a demonstração e reorganiza a docs, mas sai antes do convite pela internet existir. Esta passada confere o README, a página inicial da docs, o Como usar (lobby, convite, servidor) e o Como jogar contra o jogo da versão, e atualiza o que ficou para trás: textos, capturas e a demonstração, se o lobby mudou o bastante para ela parecer antiga. Fica no fim da versão, depois de todos os outros itens.

<a id="f399"></a>
**F399 — Correções do playtest de 18/12: telas dos futuros, lote de bots, sala e Central de dados.** Achados na partida de 18/12/2026, rodando futuros, montando bots e importando ações. Decidido em 18/12/2026:

- **Quantidade de ações travada com "Mais negociadas":** o campo tem `enabled_by` apontando para a escolha "Como escolher o ativo" (`backend/features/strategy/asset_rule.py:111-124`), que é texto, e o formulário habilita só quando o valor é `true` (`frontend/shared/components/strategy-params-form.tsx:148`). O campo fica sempre desabilitado, também o "Tamanho da lista" das estratégias com lista de ações. O motor usa a quantidade nesse modo (`chosen_assets`, `asset_rule.py:265-275`). A visibilidade já é tratada por `hiddenByChoice` (`frontend/shared/lib/strategy-params.ts:75-79`); o `enabled_by` passa a valer só para chave booleana (alavancagem), e o campo da regra de ativos fica habilitado sempre que visível.
- **Chip vazando do cartão da estratégia:** os chips de `ParamPills` (`frontend/shared/components/param-pills.tsx:13-19`) usam o `Badge` com `whitespace-nowrap overflow-hidden` (`frontend/shared/components/ui/variants/badgeVariants.ts:4`), e o "Alvos Ações pela regra 50%, CDI de liquidez diária 20%, …" do Balanceado passa da borda do cartão (`frontend/features/backtest/components/participant-cards.tsx:76`). O chip fica limitado à largura do cartão, com reticências e o texto inteiro no `title`, por uma variante no `Badge` do design system.
- **"Anos de cada futuro" desalinha o formulário:** o rótulo quebra em duas linhas na coluna de 110/170px (`frontend/features/backtest/components/futures-card.tsx:175` e `:185`) e o campo fica mais baixo que o "Quantos futuros" ao lado. Os campos da linha ficam alinhados, nos dois modos do cartão.
- **Texto grande em minúscula e "faltam calculando":** a tela da rodada mostra "futuro 1 de 100" em fonte de título (`frontend/features/backtest/pages/futures-running.tsx:62`), que passa a começar em maiúscula, assim como todo texto em tamanho de título das telas novas da 5.0; "faltam calculando" (`frontend/features/backtest/lib/futures.ts:31-33`) vira "calculando quanto falta".
- **Botão "Adicionar Comprar e segurar" no estado vazio:** o "Adicionar estratégia" já começa pela primeira estratégia, que é o Comprar e segurar (`frontend/shared/lib/bot-form.ts:39-41`). O botão extra (`frontend/features/backtest/components/backtest-form.tsx:232-241`, com `REFERENCE_STRATEGY` em `:39`) sai.
- **Cabeçalho do consolidado quebrado:** o grupo "Pior, do meio e melhor futuro" com o subtexto (`frontend/features/backtest/components/run-table.tsx:42-46`, `HeadLabel` em `:74-76`) fica mais alto que as colunas de `rowSpan` 2 e o fundo do grupo começa no meio do cabeçalho. As duas linhas do cabeçalho ficam alinhadas e com o mesmo fundo.
- **Nota inteira e faixa sem explicação:** a nota aparece arredondada (`shownScore`, `frontend/shared/lib/strategy-presets.ts:15`), e um preset de razão 0,95 mostra "Nota 10" com nível Fácil. A nota passa a ter uma casa decimal ("Nota 9,4"), a faixa vira "entre 8,1 e 10,2", e a dica ⓘ (`frontend/shared/components/preset-score-hint.tsx`) diz que, medido de novo em outros futuros, o preset fica nessa faixa 95 de 100 vezes. O filtro do sorteio compara a nota com a mesma casa decimal. O comentário de `backend/features/strategy/presets.py:85` passa a descrever a faixa como os mil sorteios de `:426-428`.
- **Seletores do sorteio:** os dois `ToggleGroup` segmentados de `frontend/shared/components/preset-draw-field.tsx:25-56` esticam na largura inteira com as opções à esquerda, e o primeiro abre com o anel de foco à mostra. Ficam na largura do conteúdo, e o anel aparece só com teclado (o mesmo vale para o "Lista / Cartões" do backtest).
- **Estratégia do bot cortada na sala:** "Termômetro do mercado" é cortado na lista de participantes (`frontend/features/lobby/components/lobby-player-list.tsx:164`, `truncate`). O nome da estratégia quebra em até duas linhas.
- **Botão de atualizar muda de cara:** na aba Ativos da Central de dados, o botão de atualizar da linha troca de `ghost` para `outline` quando a situação não é "em dia" (`frontend/features/import-assets/components/assets-table.tsx:198`). Fica com a mesma variante em todas as linhas; a situação já aparece no selo ao lado.
- **Varredura visual das telas da 5.0:** depois dos consertos acima, cada tela mexida na 5.0 (backtest e rodada de futuros, diálogo de bot e de lote, sala, Central de dados, boleta com alvo e proteção, gráfico do ativo, Tesouro, Jornal, governo) é fotografada em 1920 e em 1366×768, e o que estiver quebrado entra nesta lista e é corrigido.

**Testes:** o formulário de parâmetros deixa editar a quantidade com "Mais negociadas"; `shownScore` com uma casa e o filtro do sorteio com nota decimal.

<a id="f401"></a>
**F401 — Escolha de nível e nota dos bots redesenhada.** Pedido no playtest de 18/12/2026, com três queixas: o preset de cada bot se escolhe num combobox (`frontend/shared/components/preset-picker.tsx:19-47`), e o jogador esperava um seletor por nível, como o do lote; o sorteio "Pela nota" são dois campos de número (`frontend/shared/components/preset-draw-field.tsx:59-80`), sem escala nem os cortes de nível; e a sala não mostra o nível dos bots (`frontend/features/lobby/components/lobby-player-list.tsx:126-170`), que não guardam o preset (`RoomBotDTO`, `backend/core/dto/bot.py:5-12`; o preset se reconhece pelos parâmetros, `matchingPreset`, `frontend/shared/lib/strategy-presets.ts:22-33`).

Decidido em 18/12/2026, a partir do desenho da impeccable (crítica da tela de hoje e duas variantes num HTML local). Entra a variante dos segmentos, com a sala da outra variante:

- **Diálogo do bot:** a Configuração sobe para logo depois da prévia, e a prévia ganha o selo do nível. A escolha vira o mesmo controle segmentado do lote, ocupando a largura toda, com um segmento por nível (ponto na cor do nível e quantas configurações a estratégia tem nele); nível sem nenhuma fica desligado. Abaixo, um cartão de rádio por configuração do nível escolhido, com o nome, "Nota 17,6" e "entre 14,5 e 20,1". Bot com parâmetros mexidos fica sem segmento marcado e mostra "Personalizado".
- **Sorteio pela nota:** faixa de 0 a 25 com o fundo nas cores dos cinco níveis, claras fora do intervalo e fortes dentro; um contorno escuro de 2 px marca o intervalo no lugar da barra azul, com alças brancas nas pontas, e arrastar o meio leva o intervalo inteiro. Em cima da faixa, uma bolinha por configuração mostra onde elas ficam (colorida dentro do intervalo); embaixo, os cortes 0, 10, 13, 16, 20 e 25 com os nomes dos níveis, e os números digitáveis. Sem nenhuma configuração no intervalo, a mensagem diz a mais alta ("Nenhuma configuração tem nota entre 20,0 e 25,0. A mais alta é Comprar e segurar · Melhor por setor, com 18,0.") e o botão fica desligado.
- **"Pelo nível | Pela nota"** ocupa a largura toda.
- **Sala:** cada bot mostra "Estratégia · Configuração", e o selo do nível fica numa coluna à direita, alinhado entre os bots, para o nome longo não cortar o selo. Bot personalizado diz "· Personalizado" e não tem selo. O cabeçalho do card fica como hoje, sem resumo por nível.
- **Nota com uma casa decimal** em todo lugar que mostra a nota de configuração.
- **Design system:** o `ToggleGroupItem` do segmentado ganha `leading` (o ponto de cor) e `count`; nasce o `PresetOption` (cartão de rádio com a nota à direita); o `RangeSlider` ganha `variant="outline"` e o fundo por segmentos (`segments`).

**Testes:** o segmento sem configuração fica desligado; a sala mostra o selo do preset reconhecido e "Personalizado" sem selo; a faixa vazia desliga o botão e cita a configuração mais alta.

<a id="f404"></a>
**F404 — Quantos processos a rodada de futuros usa, com a estimativa de memória.** Pedido no playtest de 18/12/2026: a rodada usa no máximo 6 processos em qualquer computador. Hoje `round_processes` (`backend/features/backtest/monte_carlo.py:248-251`) usa o menor entre 6 (`MAX_ROUND_PROCESSES`, `:75`), os núcleos menos 2 (`SPARE_CORES`, `:76`) e o número de futuros; cada processo joga um futuro inteiro, com todas as estratégias, e pega o próximo ao terminar (`_run_in_processes`, `:311-352`). O comentário de `:72-74` diz que, de 6 em diante, banco e memória limitam mais que os núcleos. Plano:

- Medir a memória de um processo de rodada (pico do RSS, o quanto de RAM o processo ocupa) jogando um futuro, variando anos e número de estratégias, e o tempo da rodada com 4, 6, 8, 12 e 16 processos na máquina de desenvolvimento, para conferir se o teto de 6 ainda vale. A medição vira uma fórmula simples de memória por processo (base mais uma parte por estratégia e por ano) gravada como constantes.
- O cartão "Futuros e dinheiro" ganha o campo "Processos em paralelo": "Automático" (a regra de hoje, como padrão) ou um número de 1 até os núcleos da máquina. Ao lado, a estimativa "~2,4 GB de memória com 6 processos" e a memória total do computador; acima de 80% da memória, o campo avisa que o computador pode travar.
- A dica ⓘ explica que cada processo joga um futuro por vez, que mais processos terminam antes até o limite do banco e dos núcleos, e que a memória sobe com cada processo.

**Aceite:** a estimativa fica a menos de 25% do pico medido em rodadas de 5 e 20 anos com 1 e 6 estratégias.

<a id="f405"></a>
**F405 — Itens da Vida real recolhidos nas regras da partida.** Pedido no playtest de 18/12/2026: as regras da partida ficam compridas, porque cada família da Vida real (Despesas com 12 itens, Renda e emprego com 2, Eventos bons com 7) mostra a frequência e, embaixo, a lista inteira de itens com o "Sortear" e o "× despesa" (`frontend/features/lobby/components/life-events-editor.tsx:50-129`). No uso comum, só a frequência (Desligado, Raro, Normal, Frequente) importa. Plano: cada família mostra a frequência e um "Ajustar cada item (12)" recolhido; aberto, a lista é a de hoje. A família com item mudado do padrão abre já expandida e o resumo diz quantos itens mudaram ("3 itens ajustados").

**Testes:** a família com item fora do padrão abre expandida.

<a id="f406"></a>
**F406 — Busca na aba Ativos e códigos do lote em pílulas.** Pedido no playtest de 18/12/2026, em duas partes. A aba Ativos da Central de dados é uma tabela plana, só com o filtro "Todas / Precisam de atenção" (`frontend/features/import-assets/components/assets-table.tsx:87-95`), e a ação recém-importada some no meio da lista. E no campo de importar várias ações (`frontend/features/import-assets/components/add-asset-panel.tsx:167-180`) a sugestão de nome só aparece para o primeiro código: ela se desliga quando o texto tem vírgula (`:176`) e usa o texto inteiro (`frontend/features/import-assets/components/ticker-combobox.tsx:23`). Plano:

- Um campo "Buscar por código ou nome" na barra da tabela, à esquerda do filtro, que filtra por código, nome e setor enquanto se digita, junto com o filtro de atenção; o contador do filtro mostra o resultado da busca.
- No campo do lote, cada código fechado com vírgula ou Enter vira uma pílula com o nome da empresa e um × para tirar; o código que a busca de tickers não reconhece fica com a pílula de aviso. A sugestão vale para o código que está sendo digitado. As pílulas usam o `Badge` do design system.

**Testes:** a busca filtra por código e por nome; o campo do lote separa as pílulas e sugere para o último código.

<a id="f407"></a>
**F407 — Alvo e proteção em porcentagem sobre o preço médio.** Pedido no playtest de 18/12/2026: o alvo e a proteção da saída programada se digitam em reais (`frontend/features/variable-income/components/order-exit-fields.tsx:11-51`), e num ativo como o Bitcoin isso é digitar "205.000" e calcular de cabeça o preço que dá 2%. A distância "+x,x% de hoje" (`frontend/features/variable-income/lib/order-exit.ts:69-72`) é só leitura. Decidido em 18/12/2026:

- Cada campo ganha o seletor R$ | % dentro dele, à direita. Em %, o alvo é "+2%" e a proteção "−2%" sobre o preço médio da posição; embaixo aparece o preço em reais ("+2% = R$ 102,00") e o resultado bruto da saída ("lucro de R$ 40,00 sobre o custo, antes de corretagem e IR"). A troca de modo converte o valor já digitado.
- A dica ⓘ diz que +2% é 2% de lucro sobre o que se pagou e que a proteção vira ordem a mercado ao ser tocada, então o preço pode sair pior se o ativo abrir abaixo dela.
- O que vai ao servidor continua sendo o preço em reais; o modo é só da boleta, lembrado por jogador no navegador.

**Testes:** a conversão de % para preço e de volta, nos dois lados (venda e recompra da venda a descoberto).

<a id="f408"></a>
**F408 — Comprar ou vender a descoberto já com alvo e proteção.** Pedido no playtest de 18/12/2026: programar a saída exige ter a posição antes, porque o "Alvo e proteção" só aparece com ações livres ou venda a descoberto sem recompra (`ocoAvailable`, `frontend/features/variable-income/components/order-ticket.tsx:147-148`), e o backend exige a posição (`ensure_exit_position`, `backend/features/variable_income/broker.py:460-486`). Logo depois da compra a boleta oferece "programar a saída" (`order-ticket.tsx:379-395`), mas é um segundo passo. Decidido em 18/12/2026:

- A boleta de compra (e a de venda a descoberto) ganha "Com alvo e proteção", com os mesmos campos da saída programada, em R$ ou % sobre o preço da compra.
- A ordem de entrada leva a saída junto: quando executa, o par OCO nasce com a quantidade executada e os preços em reais, pelo mesmo caminho de `create_exit_pair` (`backend/features/simulation/simulation.py:1003-1010`). Execução parcial arma o par com o que executou e o aumenta a cada parte; entrada cancelada ou vencida não arma nada. Em %, a base é o preço médio da execução.
- "Suas ordens" mostra a entrada com a saída anexada, e cancelar a entrada cancela a saída que ainda não nasceu.
- Bots não usam a saída junto.

**Testes:** compra com saída anexada que executa arma o par com a quantidade executada; execução parcial arma e aumenta o par; entrada cancelada não arma nada; a mesma regra na venda a descoberto.

<a id="f409"></a>
**F409 — Alíquotas e valores com limite nas medidas do governo por slider.** Pedido no playtest de 18/12/2026: no diálogo de nova medida, a "Nova alíquota (%)" é um campo de número livre (`frontend/features/government/components/new-measure-dialog.tsx:268-287`) e o limite só aparece como erro do servidor (piso e teto em `backend/features/government/government_book.py:3577-3584`, tetos em `TAX_LIMITS`, `backend/features/government/promises.py:41-47`). O mesmo vale para "Quanto (pontos)" do IR de setor (0,1 a 20, `:322-332`) e "Novo limite por mês" (`:254-265`). O editor de promessas já usa o `Slider` do design system com piso e teto (`frontend/features/government/components/promise-editor.tsx:190-198`). Plano: os três campos viram `Slider` com o piso e o teto de cada tipo, vindos do servidor no mesmo dado que o editor de promessas usa, com o valor atual marcado e o número escolhido ao lado; o teto de cada imposto aparece no fim da barra.

**Testes:** o slider de cada imposto vai do piso ao teto do servidor.

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F5** | Spike | Spike: provider de túnel pela internet | N2 | — | M27 · 5.2 | — | Escolhe o provider da F6 |
| **F123** | Melhoria | Redesenhar o aviso de conquista desbloqueada | N22, N15 | — | M28 · 5.1 | — | Escolher o desenho do aviso no canvas; liga à F122 |
| **F131** | Feature | Catálogo de padrões de vela | N19 | — | M28 · 5.1 | — | Tópico do Como jogar com cada padrão animado |
| **F158** | Melhoria | Animações do Como jogar revistas | N25 | — | M28 · 5.1 | — | O visual numa rodada no canvas dedicada: animações atuais contra as primeiras, número do passo fora da cena, cursor e destaque, e o palco em tamanho real mostrando só o trecho do passo |
| **F159** | Feature | Rodada de novas conquistas e revisão das existentes | N22 | D1 | M28 · 5.1 | [F123](#f123) | Quais conquistas novas entram e o que muda nas existentes; decidido com o usuário numa rodada de ideias |
| **F193** | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | N25, N19 | D21 | M28 · 5.1 | [F158](#f158) | O molde do tópico em fases, quais indicadores entram primeiro e onde o 'i' abre o tópico sem cobrir a tela (F183). |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | — | [F202](#f202) | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F380** | Spike | Reavaliar o stop avulso depois do Como jogar | N43, N25 | — | M28 · 5.1 | [F133](#f133), [F379](#f379) | O tópico do Como jogar que ensina o stop e a OCO, o critério de o stop ter deixado de confundir e o que sai se não resolver (só o controle avulso da boleta). |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | — | [F279](#f279) | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | — | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |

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

<a id="f347"></a>
**F347 — Bot treinado por neuroevolução (NEAT e EvoX).** Serve N8 e N4; segue a D8 e a D16. Uma estratégia nova cuja decisão é uma rede neural evoluída. A cada pregão a rede recebe o que um trader olharia: os indicadores técnicos que o app já calcula (MACD, IFR, médias móveis, Bollinger, estocástico), o preço, o caixa, as posições e o CDI, e devolve as ordens. Os indicadores entram como entradas prontas, então a rede começa sabendo o que um trader sabe e a evolução descobre como combiná-los. A nota de cada rede é o resultado dela num backtest: o patrimônio final ou a nota geral da partida (D10). Essa nota não tem derivada útil: mudar um peso um pouco quase nunca muda a ordem que a rede dá, então o patrimônio fica igual e o ajuste por gradiente (Adam) não tem inclinação para seguir. Sobra a busca sem gradiente, que só precisa da nota: o NEAT, que evolui a estrutura e os pesos da rede, e os algoritmos do EvoX (CMA-ES, PSO), que ajustam os pesos de uma rede de forma fixa e rodam na GPU em JAX. Cada nota é um backtest inteiro, então a rodada de treino depende do backtest rápido (F202). A rede treinada vira um arquivo de pesos carregado por uma classe de estratégia do app, como as prontas (D16).

<a id="f380"></a>
**F380 — Reavaliar o stop avulso depois do Como jogar.** Serve N43 e N25. O stop está na boleta para o jogador aprender como funciona uma ordem de gatilho, mas no uso ele confundiu: a ordem dorme até o preço tocar o gatilho, e a boleta não diz para que isso serve (a limitada de venda abaixo do preço executa na hora, e o stop é o que espera a queda). A decisão é manter o stop até o Como jogar da versão de ensino estar pronto, e só então julgar se ele ensinou.

**O que falta definir para sair deste estado:**

1. **O tópico do Como jogar.** Os tópicos de conceitos precisam ensinar o stop e a OCO: o que o gatilho faz, a diferença para a limitada, o exemplo de proteger uma posição. Conferir se o tópico de conceitos já cobre isso ou se o stop entra como tópico novo.
2. **O critério de "resolveu".** Como se julga que o tópico explicou o stop: o jogador entende para que serve ao ler a boleta, sem abrir a docs. É julgamento do usuário numa sessão de jogo, depois do tópico no ar.
3. **O que sai se não resolver.** O stop continua no motor, porque a proteção da OCO é uma ordem stop. O que pode sair é o controle avulso "Esperar um gatilho (stop)" da boleta: nesse caso o stop passa a existir só dentro da OCO, e a docs e o Como jogar deixam de falar de stop avulso.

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
| **F28** | Feature | Muitos futuros (Monte Carlo) | N10 | D7 | M25 · 5.0 |
| **F93** | Feature | Rumores antecipados | N31 | D18 | M25 · 5.0 |
| **F202** | Performance | Backtest que corre mais rápido que a partida comum | N10 | D8 | M25 · 5.0 |
| **F279** | Feature | Estratégias automáticas novas e revisão das atuais | N4, N8 | — | M25 · 5.0 |
| **F358** | Spike | Varredura dos recálculos caros que podem virar cópia derivada | N40 | D24 | M25 · 5.0 |
| **F359** | Manutenção | Fim da retrocompatibilidade na 5.0 | — | D25 | M25 · 5.0 |
| **F360** | Manutenção | Banco redesenhado para a 5.0, sem migration da 4.4 | N40, N10 | D24, D25, D18 | M25 · 5.0 |
| **F361** | Performance | Classificação da partida gravada a cada pregão | N40 | D24 | M25 · 5.0 |
| **F365** | Manutenção | Enxugar o código do governo | N34 | — | M25 · 5.0 |
| **F377** | Correção | Correções do playtest de 11/12: diálogo do acordo da base, boleta e cor do Fundo Soberano | N34, N15 | — | M25 · 5.0 |
| **F378** | Melhoria | Nome e ticker sorteados ao fundar uma estatal | N34, N15 | — | M25 · 5.0 |
| **F379** | Feature | Ordem OCO: saída programada com alvo e proteção | N43 | — | M25 · 5.0 |
| **F381** | Performance | Projeção do orçamento do governo sem refazer as estatais desde a fundação | N40 | — | M25 · 5.0 |
| **F382** | Performance | Fator de impacto guardado por dia na janela de preços das estratégias | N40, N10 | — | M25 · 5.0 |
| **F383** | Performance | Imposto da carteira sem reler o histórico inteiro a cada pregão | N40 | D24 | M25 · 5.0 |
| **F384** | Performance | Participantes da partida guardados no motor | N40 | — | M25 · 5.0 |
| **F385** | Performance | Indicadores das estratégias atualizados um dia por vez | N40, N10 | — | M25 · 5.0 |
| **F387** | Performance | Extrato que abre rápido em carteira grande | N40 | — | M25 · 5.0 |
| **F388** | Performance | Rodada de muitos futuros mais rápida, na tela e no script | N10 | D7, D8 | M25 · 5.0 |
| **F389** | Melhoria | Taxa longa do Tesouro ancorada num juro real de longo prazo | N12 | — | M25 · 5.0 |
| **F390** | Performance | Futuro da rodada lido da memória e os gargalos que sobraram | N10 | D7, D8 | M25 · 5.0 |
| **F391** | Melhoria | Futuro gerado com metade da vantagem de cada ativo sobre os pares | N4, N8 | D26 | M25 · 5.0 |
| **F392** | Melhoria | Importar várias ações de uma vez pela Central de dados | N8 | — | M25 · 5.0 |
| **F393** | Feature | Ordem OCO para recomprar a venda a descoberto | N43 | — | M25 · 5.0 |
| **F394** | Feature | Linhas das ordens pendentes no gráfico do ativo | N43 | — | M25 · 5.0 |
| **F398** | Correção | Chamada de margem zera a operação inteira | — | — | M25 · 5.0 |
| **F400** | Melhoria | Cinco níveis de dificuldade para os presets dos bots | — | — | M25 · 5.0 |
| **F402** | Melhoria | Resultado parcial enquanto a rodada de futuros roda | — | — | M25 · 5.0 |
| **F403** | Melhoria | Rodar de novo uma rodada de futuros e cancelar sem perder a configuração | — | — | M25 · 5.0 |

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

**Tempo da rodada (medido em 14/12).** O backtest já tinha ficado mais rápido na F202, então a rodada não otimiza nada. Num futuro de 5 anos com 5 estratégias e o 100% CDI, a rodada leva cerca de 15 s: gerar o futuro leva 0,45 s, gravar as cerca de 36 mil linhas leva 1,2 s, e o resto é a partida. Cada estratégia a mais soma cerca de 0,7 s por futuro. Com isso, 20 futuros levam cerca de 5 min, 50 levam 12 min e 100 levam 25 min. A rodada corre em segundo plano, com barra de progresso e o tempo que falta, e a limpeza do espaço morto (`VACUUM`) roda no fim, em menos de meio segundo.

**Aceite:** a mesma semente reproduz o mesmo resultado; ao fim da rodada não sobra linha das versões descartáveis nem partida de rascunho; a série comum (versão 0) e as partidas salvas ficam intactas; o resultado sai como distribuição, com o tamanho da amostra; o tempo de cada quantidade de futuros oferecida fica medido e registrado no card.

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

<a id="f202"></a>
**F202 — Backtest que corre mais rápido que a partida comum.** Serve N10; segue a D8. Um backtest não tem ninguém olhando cada pregão, então tudo o que o dia faz para a tela e para retomar a partida no meio é custo sem retorno.

**Segundo motivo: o bot treinado por neuroevolução (F347).** A evolução dá nota a cada rede com um backtest inteiro, então uma rodada de treino pede milhares deles: 100 redes por 50 gerações são 5.000 backtests, e a 30 s cada isso são 42 horas de máquina. Por isso o alvo é o backtest mais rápido que o motor permitir, e não só a metade do tempo do aceite: a 10 s por backtest de 10 anos, as mesmas 5.000 notas levam 14 horas; a 2 s, menos de 3.

**A regra do backtest: vale tudo que deixa o resultado idêntico.** A partida comum otimiza em Python, sem mudar resultado nem o que a tela mostra. O backtest vai tão longe quanto der: tudo em memória, conta vetorizada com NumPy, trecho quente compilado (Cython), a tela e a gravação de cada pregão desligadas. O limite é um só: com a mesma semente, o mesmo patrimônio final de cada bot, centavo por centavo, e as mesmas ordens. Pela D8 continua um motor só, com as mesmas estratégias e as mesmas regras do dia; o que muda é onde o dado mora e o que o dia deixa de fazer. O ganho é de um backtest só, numa thread: rodar vários ao mesmo tempo fica fora, porque dá a aparência de velocidade sem deixar cada backtest mais rápido.

**Medido em 14/12, no i9** (banco de teste, semente 42, 10 anos com 5 bots, 2.609 pregões, três rodadas até o ranking gravado): **29,9 s**, 11,5 ms por pregão, com ruído de ~1,3 s entre rodadas. A partida comum de 2.500 dias com os mesmos 5 bots leva 39,2 s, 15,7 ms por pregão; o aceite pede o backtest em até ~20 s. O banco leva ~60% do tempo: ~18.000 consultas em 10 anos, das quais 8.500 gravações.

| O que pesa (perfil amostral, py-spy) | Por pregão | Causa |
|---|---|---|
| Gravação dos snapshots e das notas diárias | 3,0 ms | INSERT de várias linhas montado e compilado a cada lote |
| Gravação dos eventos do dia | 1,9 ms | uma transação por pregão pelo ORM |
| Casamento de ordens e liquidez | 1,8 ms | metade é o livro de ofertas montado para a tela a cada pregão, mesmo sem ninguém assinando |
| Bots e estratégias | 1,7 ms | a renda fixa relê o id do título no banco a cada compra e resgate; os indicadores pesam só ~0,35 ms |
| Nota diária dos jogadores | 1,0 ms | — |
| Leituras do que o próprio motor gravou | ~2 ms | histórico de patrimônio do crédito, eventos de ação do imposto, totais da carteira |

Os indicadores calculados de uma vez para o período inteiro ficam para depois: pesam ~3% do tempo.

**Passos, em degraus, cada um num commit medido e com a paridade conferida:**
1. A medição do `profile_match` lê o patrimônio só no fechamento e espera o ranking gravado.
2. Gravar do jeito rápido: snapshots, notas diárias e eventos em lote, sem mudar quem lê.
3. O livro de ofertas montado só quando alguém assina o aviso dele; vale também para a partida comum.
4. Cada leitor que relê o que o motor gravou passa a ler da memória, um por vez: o id do título de renda fixa, o histórico do crédito, os eventos do imposto e os totais da carteira.
5. Gravar só no fim do backtest.
6. Pelo perfil que sobrar: liquidez sintética, nota diária, indicadores em lote, Cython.

**Como medir:** o tempo do backtest de 10 anos com 5 bots até o ranking gravado, três rodadas no banco de teste, junto de um perfil amostral (py-spy) e da contagem de consultas por pregão, antes e depois de cada passo. Para conferir que o resultado não mudou, o mesmo backtest com a mesma semente dá o mesmo patrimônio final de cada bot e o mesmo hash das ordens.

**Aceite:** o backtest de 10 anos com 5 bots leva no máximo metade do tempo de 2.500 dias de partida comum com os mesmos bots, e o patrimônio final de cada bot sai igual ao de antes da mudança com a mesma semente.

<a id="f279"></a>
**F279 — Estratégias automáticas novas e revisão das atuais.** Serve N4 e N8. As estratégias automáticas e os bots foram desenhados antes do governo, do dólar, do crédito e das expansões. Precisa conferir se continuam competitivas e se faltam estratégias que usem o que entrou. Roda muitos backtests em muitos futuros, por isso vem depois do backtest mais rápido e dos muitos futuros (Monte Carlo), cuja rodada de futuros é a mesma que mede os níveis aqui.

**Dificuldade, modelo decidido:** o nível é global, medido, e não relativo a cada estratégia. Cada par estratégia + preset de parâmetros recebe Fácil, Médio ou Difícil pela medição: backtests em muitos futuros gerados contra a mesma referência da calibração das profissões, o poupador da sala. O backtest não paga salário, então ali o poupador é a 100% CDI desde o primeiro dia. A régua é a razão entre o patrimônio final do bot e o do poupador no futuro do meio (a mediana): 1,5 quer dizer 50% a mais que o CDI. Os cortes entre os níveis se fixam depois da primeira medição, com a distribuição das razões de todos os pares na mão; o ponto de partida é Fácil abaixo de 1,0, Médio de 1,0 a 1,5 e Difícil de 1,5 para cima. Uma estratégia fraca pode não ter nenhum preset Difícil, e uma forte pode ser Difícil em todos. Os presets saem da medição: o padrão de hoje, o de melhor mediana nos futuros de treino (e não o campeão de um futuro só, que decora o passado) e o que gira demais e paga taxa e imposto. Ao adicionar um bot específico, a estratégia mostra os seus presets com o nível global de cada um; no sorteio de bots, o seletor de nível sorteia só entre os pares daquele nível, então "10 bots Difícil" são 10 pares que mediram Difícil. Partidas salvas continuam com os parâmetros de hoje.

**Alavancagem é parâmetro do preset.** Investir com dinheiro emprestado muda o nível, então ela é medida junto: "momentum alavancado" é um par com nível próprio, e o sorteio deixa de sortear a alavancagem por cima.

**Escolha do ativo é uma regra do preset.** As estratégias que operam ações recebem hoje as 10 mais negociadas, cripto incluída, e a escolha do ativo é o parâmetro que mais pesa. O preset guarda uma regra, e não um ticker: as mais negociadas sem cripto, as de maior alta em 12 meses, as de menor oscilação, as que mais pagam proventos, uma por setor. A regra vale em qualquer futuro, e a medição descobre qual combina com cada estratégia.

**Estratégias novas e ampliadas:**
- **Bandas de Bollinger:** de gráfico, por reversão: compra quando o preço cai muito abaixo da média recente e vende quando sobe muito acima.
- **Dividendos:** compra as ações que mais pagaram proventos nos últimos 12 meses e reinveste o que recebe.
- **Renda fixa** no lugar da 100% CDI: parâmetros de indexador (CDI, IPCA+, prefixado) e de prazo. O comportamento de hoje fica como o preset "100% CDI", que continua sendo a régua da medição.
- **Rebalanceamento por meta ampliado:** a meta passa a aceitar renda fixa por indexador e a conta em dólar, e a carteira permanente (ações, prefixado longo, CDI e dólar, com limites largos para rebalancear poucas vezes) vira um preset dele.
- **Termômetro do mercado:** combina vários indicadores de uma vez. Cada um dá um voto de −1 (vende) a +1 (compra): RSI, preço contra a média de 200 dias, Bollinger, MACD. A soma é a nota do humor do mercado, e a estratégia compra ou vende quando a nota passa dos limites, que são parâmetros medidos como os outros.

**Treino e teste:** o preset de melhor mediana se escolhe num conjunto de sementes de futuro (por exemplo, 1 a 50), e o nível de todos os presets se mede em outro conjunto, que a busca nunca viu (por exemplo, 1001 a 1100). Assim o nível mede a estratégia, e não o quanto a busca decorou os futuros de treino. A busca dos parâmetros é guiada (o otimizador sugere lotes de candidatos perto dos que foram bem), e não uma grade com todas as combinações, que só para o RSI passaria de 900.

**Decidido em 14/12, na rodada depois dos muitos futuros:**
- **Reavaliação da regra do ativo:** todo mês, no primeiro pregão, igual para todas as estratégias e fora da busca. A ação que sai da lista é vendida na reavaliação, porque a lista é a carteira permitida; o custo desse giro entra na medição.
- **Prazo da Renda fixa:** é o vencimento-alvo do título, em anos (0 = liquidez diária). O bot compra a oferta do indexador escolhido com vencimento mais perto do alvo e reinveste quando vence.
- **Dividendos:** a quantidade de ações (3 a 10) e a revisão da lista (semestral ou anual) são parâmetros medidos, com padrão de 5 ações e revisão anual.
- **Busca:** pelo Optuna (busca guiada, em lotes de 11 candidatos que jogam juntos a mesma partida de cada futuro, ao lado do 100% CDI). A nota que a busca maximiza é a média geométrica da razão contra o CDI (decidido depois da primeira busca, abaixo). Orçamento: 44 tentativas por estratégia (4 lotes) em 30 futuros de treino; a medição dos níveis fica nos 100 futuros de teste.
- **Paralelismo:** o script reparte os futuros de cada lote entre 6 processos no mesmo banco de teste, e junta as notas. O primeiro passo mede o ganho com 1, 3 e 6 processos, e fica o que render.
- **Regra do ativo, detalhes:** a quantidade de ações que a regra escolhe é parâmetro medido, de 3 a 15, com padrão 10. "Uma por setor" pega a mais negociada de cada setor. A lista digitada vira a regra "Lista própria", e os parâmetros salvos com lista de tickers abrem nela, sem mudar o resultado. O Comprar e segurar ganha a regra, mas ela escolhe uma vez só, no primeiro pregão, e o bot segura até o fim. Todas as regras escolhem só entre ações, e a cripto entra no bot só pela "Lista própria". "Mais proventos" é o rendimento sobre o preço: a soma dos proventos por ação nos últimos 12 meses dividida pelo preço de hoje (a ação de R$ 10 que pagou R$ 1 rende 10%), e vale também para a estratégia Dividendos.
- **Etapa das estratégias, decidido:** o prazo da Renda fixa tem também a opção "qualquer vencimento: a melhor taxa depois do IR", e o preset "100% CDI" usa ela, então a régua fica idêntica à de hoje. O termômetro do mercado soma os votos com pesos iguais, e só os limites de compra e de venda são medidos. O rebalanceamento continua agindo pelos limites, sem parâmetro de calendário. A meta ganha o alvo "ações pela regra": uma cesta escolhida pela regra do ativo, em partes iguais e reavaliada todo mês; os alvos por ticker continuam. Os alvos de renda fixa da meta compram só o que se vende em qualquer pregão (Tesouro, para prefixado e IPCA+, e o CDI de liquidez diária), porque o CDB com vencimento não se vende antes e o rebalanceamento precisa vender.

**Decidido em 15/12, na etapa dos presets:**
- **Nota geral do preset:** a medição grava, junto do nível, a nota do preset: 10 × a razão contra o 100% CDI no futuro do meio. O 100% CDI tem nota 10, quem perde tudo tem 0, e não há teto (1,32× é 13,2; 3,5× é 35), então uma estratégia muito acima das outras aparece como tal. Os cortes dos níveis se dizem na mesma escala (ponto de partida: Fácil abaixo de 10, Médio de 10 a 15, Difícil de 15 para cima). A tela dos bots mostra a nota de cada preset, com os presets em ordem dela, o que dá o ranking geral das estratégias; diferença menor que a margem da medição aparece como empate.
- **Sorteio por nível ou por nota:** o sorteio de bots ganha um seletor. "Pelo nível" sorteia ao acaso entre os presets de Fácil, Médio ou Difícil; "pela nota" recebe uma nota mínima e uma máxima (por exemplo, de 18 a 30) e sorteia ao acaso entre os presets dessa faixa.
- **Pesos do rebalanceamento:** a busca escolhe também os pesos de cada tipo de alvo (ações pela regra, Tesouro prefixado, Tesouro IPCA+, CDI de liquidez diária, conta em dólar), além da regra, da quantidade e dos limites.
- **Preset que gira demais:** entra só para a estratégia que ficar sem nenhum preset Fácil na primeira medição, escrito à mão e medido numa segunda rodada.
- **Cotas de fundos e Estatais:** se calibram numa etapa própria, depois da busca principal. Só a rodada de medição liga o governo e as gestoras: 3 ou 4 bots fundam uma gestora no primeiro dia e a fazem operar com uma estratégia existente, e o bot de Cotas de fundos compra as cotas delas. Para o jogador, o backtest continua sem as expansões.

**Decidido em 15/12, depois da primeira busca:**
- **Comprar e segurar:** a regra escolhe de 1 a 15 ações (padrão 1), medidas pela busca, com o caixa dividido em partes iguais.
- **Folga na alavancagem:** o bot só alavanca com o Ibovespa 2% acima da média de 200 pregões e só desfaz com ele 2% abaixo. Isso corta o vai-e-vem perto da média; na semente 1, 17 de 27 empréstimos duraram até 5 dias.
- **Busca salva e lote espalhado:**
  - a busca de cada estratégia fica salva, para retomar somando tentativas (o rebalanceamento ganha 2 a 3× mais);
  - o TPE usa a "mentira constante" (`constant_liar`), para os candidatos do mesmo lote se espalharem.
- **Antes das buscas completas** vêm a rodada de muitos futuros mais rápida (F388) e a taxa longa do Tesouro ancorada (F389): o IPCA+ de 20 anos dava de 0,64 a 6,3× o 100% CDI por causa da curva.

**Decidido em 15/12, depois das buscas completas:**
- **Nota da busca:** a média geométrica das razões nos futuros de treino, no lugar da mediana. Ela pesa o futuro ruim tanto quanto o bom: razões 4,0 e 0,25 dão média simples 2,1 e geométrica 1,0. A mediana ignorava o quanto o preset perde nos futuros ruins. O nível continua pela mediana nos futuros de teste.
- **Temperatura:** a busca treina na temperatura 1; a medição dos níveis roda nos futuros de teste nas temperaturas 0,5, 1 e 1,5, e a tabela mostra a razão de cada preset nas três, para ver se ele aguenta um mercado mais calmo ou mais agitado.
- **Recalibrar:** o `optimize_presets.py` aceita só algumas estratégias e um modo de recalibração, que abre uma busca nova com o preset do catálogo como primeira tentativa (`enqueue_trial`) e segue o TPE a partir dele. A busca salva vale até o código das estratégias ou do gerador mudar; depois disso se recalibra.
- **Mais ações:** 30 ações entraram na base (25 da B3 e 5 americanas: KO, JPM, XOM, WMT, PG), todas com setor e segmento, para a regra do ativo ter mais por onde escolher.
- **Futuro com metade da vantagem de cada ativo (F391):** vem antes das buscas finais, porque a primeira busca premiou quem pegava NVDA, AAPL e MSFT pela regra "mais negociadas".

<a id="f358"></a>
**F358 — Varredura dos recálculos caros que podem virar cópia derivada.** Serve N40; segue a D24. A lista de partidas salvas mostrou dois recálculos que crescem com cada partida jogada: o ranking refeito pelo relatório Geral e o último dia de cada partida, achado varrendo ~775 mil eventos de caixa e ~922 mil snapshots (`resume_point`). A varredura procurou os outros: rotas e relatórios que refazem, a cada pedido, uma conta sobre o histórico, os eventos ou os snapshots, e cujo resultado muda pouco entre um pedido e outro.

**Medido em 09/12** no banco de teste, chamando as funções direto (sem o cache da partida ativa), mediana de 3 rodadas, na maior partida salva (3.823 pregões, 13 carteiras, 38 mil snapshots). Por custo:

| Recálculo | Tempo | Onde vai o tempo |
|---|---|---|
| Risco | 4,7 s | ~40% em logaritmo decimal (153 mil chamadas, cada dia refeito ~3 vezes); ~1 s carregando os snapshots |
| Geral, e o resultado da partida sem o guardado | 3,9 s | o mesmo logaritmo (115 mil chamadas) |
| Composição | 2,9 s | 1,3 s na mesma consulta do último fechamento, repetida por jogador; ~0,9 s carregando os snapshots |
| Histórico da nota | 2,8 s | não perfilado |
| Operações | 1,9 s | 0,5 s refazendo o fator de impacto de cada dia com negócio; ~0,8 s carregando os snapshots |
| Histórico patrimonial (13 carteiras) | 1,7 s | ~130 ms por carteira |
| Retornos | 1,5 s | não perfilado |
| Destaques | 1,3 a 2,0 s | não perfilado |
| Bots, dividendos, último dia da partida | menos de 50 ms | — |
| Lista de 30 partidas | 0,2 s | 210 consultas |

No dia do motor, numa partida comum de 2.500 dias com 5 bots, o snapshot do dia vai de 5,7 a 7,9 ms entre os 50 primeiros e os 50 últimos dias (1,39 vez), porque soma todo o caixa da carteira desde o início. A renda fixa cresce 5,4 vezes, mas de 0,1 para 0,5 ms. O aviso da gestora a cada pregão não foi medido.

**Escolhido (09/12), entra no banco novo ([F360](#f360)):**
- **Série diária por jogador:** retorno do dia, logaritmo do retorno, cota, queda desde o pico, nota e CDI acumulado, gravados junto do snapshot do dia a partir da linha do dia anterior. Risco, Geral, Histórico da nota, Retornos, Destaques e o resultado da partida passam a ler a série. A reconstrução é o cálculo inteiro de hoje. Custo estimado no dia do motor: menos de 0,5 ms por pregão.
- **Soma incremental no snapshot:** o snapshot do dia soma o caixa do dia ao saldo do anterior, em vez de varrer todo o caixa da carteira.
- **Fator de impacto na compra e na venda:** o evento grava o fator do dia em que foi executado, e o custo de impacto de Operações vira uma soma.

Fora do banco novo: a consulta do último fechamento da Composição passa a rodar uma vez por relatório (correção à parte, sem mudar número). O aviso da gestora fica como está.

<a id="f359"></a>
**F359 — Fim da retrocompatibilidade na 5.0.** Segue a D25. A 5.0 já quebra a compatibilidade, então todo código que existe só para aceitar dado, formato ou configuração de versão anterior sai de uma vez. Entra aí também o que melhorias passadas deixaram na solução compatível para não quebrar. A remoção vai junto do banco novo ([F360](#f360)).

**Política (decidida em 09/12): sai o dado antigo, fica o mecanismo.** Pela D18, na versão maior o banco antigo vai para o backup e o novo sobe vazio, só com o catálogo: contas, presets, preferências e bots salvos da 4.4 não passam, então nenhum dado antigo chega à 5.0. Mas a D25 manda a 5.1 abrir o que a 5.0 salvou, e isso funciona por mecanismo: regra nova da partida é campo com valor padrão, preset e última sala completam o que falta com o padrão e avisam "veio do padrão", e parâmetro de estratégia ausente vira o padrão. Esses mecanismos ficam, porque a primeira regra nova da 5.1 vai precisar deles. Sai a tolerância amarrada a um campo que a 4.4 já grava sempre.

**Sai:**
- **Eventos do governo:** os campos opcionais que o emissor atual sempre grava passam a obrigatórios no esquema (`event_payloads.py`: bandeiras e Congresso na fundação do partido, Congresso na filiação e na contribuição, vice aceito na chapa, verba de campanha, ação paga do caixa, grupos e abstenção na rodada da eleição, demanda e satisfação na aprovação, impeachment nas promessas, chapas na eleição da Câmara, a apuração da votação). Saem os `.get` com padrão correspondentes no replay (`state.py`) e a leitura tolerante da preparação dos partidos (`preparation.py`, `PreparedPayload` e `from_payload`).
- **Escolha de bandeiras para partido sem bandeiras (decidido em 09/12: sai inteira):** a rota `PUT /api/government/parties/flags`, `Simulation.set_party_flags`, `GovernmentBook.set_flags`, o replay de `PARTY_VALUES_SET` com o `_set_flags` e o valor do enum; no front, `useSetPartyFlags.ts`, `choose-flags-dialog.tsx` e `PartyFlagsRequest`.
- **Colunas que aceitam vazio só por linha antiga:** moeda e origem da ação, partidos da notícia e pauta da assembleia da gestora viram obrigatórias, sem `server_default` (os tickers da notícia viram a tabela `news_stocks` na F360). **Profissão (decidido em 09/12):** todo jogador tem período de profissão, os modos sem profissões abrem um período CLT na entrada, `simulation_players.profession` sai e a profissão atual é o último período; saem os ramos de vazio de `repository/profession.py`, `repository/simulation_player.py` e `simulation.py` `_profession_periods`. **Lançamento de caixa (decidido em 09/12):** quantidade, tipo coberto e imóvel são obrigatórios por tipo, por CHECK (F360); saem os ramos de vazio de `repository/event.py` e `life_history.py`. `fixed_income/liquidity.py` (a Selic gravada sem a marca de liquidez) sai depois de conferir que toda Selic nasce com a marca.
- **Migrations de dados da série 4:** somem com a linha recomeçando numa migration só.
- **Eventos de vida:** `dto/life.py` `fill_family` (lista sem família) e o conjunto reduzido de chaves obrigatórias das salas antes do catálogo ampliado.
- **Depósito e saque no extrato:** nenhum código atual gera esses tipos de lançamento; saem do enum do backend, o rótulo "Movimentação" do extrato (`statement-types.ts`) e os testes dele.
- **Textos e sobras:** a promessa de que partidas salvas e `config.toml` continuam valendo na página do changelog (`scripts/changelog_page.py`) muda para a 5.0; a pasta `backend/features/inbox`, que só tem cache do Python, sai.

**Fica (mecanismo entre versões menores ou fora do banco):** o backup e a recriação do banco de revisão desconhecida (`core/migration.py`, é o que leva a 4.4 ao backup); o merge de preset e da última sala com o aviso "veio do padrão"; o valor padrão por campo de regra da partida, das preferências e de parâmetro de estratégia (`base_strategy.param_bool`, `catalog.with_defaults`, a retomada da estratégia no `runner`); o descarte do bot salvo de estratégia removida (`saved_bots.py`); a checagem do cluster do Postgres de versão anterior (`embedded_postgres.py`); a leitura defensiva do estado do tutorial no navegador (`tutorial-storage.ts`), porque o armazenamento do navegador sobrevive ao banco recriado; e o ajuste da primeira eleição à janela da partida (`settings_manager._fit_first_election`), que é regra de jogo.

**Aceite:** os itens da lista "Sai" saíram, o check passa e o changelog da 5.0 lista o que deixou de valer para quem atualiza.

<a id="f360"></a>
**F360 — Banco redesenhado para a 5.0, sem migration da 4.4.** Serve N40 e N10; segue a D24, a D25 e a D18. A 5.0 é maior: pela D18, a linha de migrations recomeça numa só, e as partidas e os ativos da 4.4 não passam (o banco antigo vai para o backup). Isso libera a modelagem do zero: tabelas, chaves e índices, onde mora cada cópia derivada e o que o backtest rápido pede.

**Avaliação (09/12).** As 51 tabelas, pelo catálogo do Postgres e por contagem nos dados: o jogador da partida espalhado em quatro tabelas sem coluna de tipo, com o bot dentro de `users`; o registro da estratégia com duas famílias numa tabela; as ações criadas na partida no catálogo global; tabelas únicas por tipo sem o CHECK que as completa; ticker em texto, `loan_id` e `asset_uuid` sem alvo, versão do preço sem FK e referência entre duas coisas da mesma partida sem garantir que são da mesma partida; fatos em dois lugares (a perna de caixa repete ação e quantidade, e 143 das 1.987 compras já não batem pela quantidade; o nome da gestora; os totais do snapshot; o vendido da emissão; duas formas de vazio no JSON); uns 30 campos de tipo e situação em texto livre.

**Modelo decidido (09/12):**
- **Jogador da partida:** `simulation_players`, `portfolios` e `sovereign_funds` viram `players`, tabela única com `kind` (humano, bot, gestora, fundo soberano) e as colunas "só em" exigidas por CHECK pelo `kind`. A gestora é subtipo com tabela própria: `funds.id` com FK (`id`, `kind`) para `players`. O bot do lobby vive em memória e vira jogador quando a partida começa; `users` fica só com humanos. Toda referência a jogador é por chave composta (partida, jogador), e a tabela que liga duas coisas da partida ganha `simulation_id` para o banco recusar a linha que mistura partidas. Os ids de usuário no payload do governo passam a ids de jogador; o governo continua como sequência de eventos.
- **Um fato num lugar só:** a perna de caixa da operação fica com ação e quantidade, porque uma ordem pode gerar duas pernas com quantidades diferentes sob um evento de ação só (recompra mais compra) e a recompra de cotas da gestora não tem evento de ação; a ação criada na partida é linha de `stock` com `simulation_id`, uma por partida, e o nome mora só em `stock.name` (sai `funds.name`); saem `fund_issuances.sold` (é a soma das vendas da oferta) e `asset_name`; a tabela `loans` guarda os termos do empréstimo, e `event_credit` aponta para ela; o imóvel do Locador vira `property_id` mais `igpm_rate`; o JSON opcional tem um vazio só.
- **Chaves e domínios:** `stock_id` no lugar do ticker em texto; `news_stocks` no lugar de `news.tickers[]`; o registro da estratégia numa tabela só, com CHECK pelo tipo da linha, porque o filtro "Tudo" da tela lê ordens e mudanças de modo juntas; a versão de preço, indicador e evento corporativo como `simulation_id` opcional com FK (vazio é comum, chave única `NULLS NOT DISTINCT`); enums nativos nos campos de tipo e situação (partido continua texto); CHECK por tipo em `event_cashflow`, `event_credit`, `players`, `fund_assemblies`, `fund_comanager_events`, `house_recommendations`, `state_companies`, `real_estate_properties` e `strategy_logs`, montado de uma constante Python. Antes de cada CHECK, conferir que todo caminho de gravação do tipo preenche a coluna: o tipo coberto falta em 167 dos 259 resgates automáticos do banco de teste.
- **Tipos e nomes:** quantidade de ativo com 8 casas; o snapshot em parcelas (6 classes, vendido a descoberto, garantia e empréstimo de margem), com `total_equity` e `total_networth` como colunas geradas; `created_at` só em `presets`, `users` e `simulations`; tabelas no plural, `event_government`, `cum_date`.

**Cópias derivadas** (da varredura dos recálculos, [F358](#f358), gravadas na transação do fato, D24):
- `player_daily_stats`, chave (partida, jogador, dia), gravada com o snapshot: os valores do dia (retorno, logaritmo do retorno, cota, queda desde o pico, CDI e IBOV acumulados, nota) e os acumuladores do passeio da nota (`_ScoreWalk`), que vira o cálculo único do motor e do reconstrutor. Risco, Geral, Histórico da nota, Retornos, Destaques e o resultado da partida leem dela.
- O snapshot com o caixa do motor e o aporte acumulado num contador do motor, sem varrer todo o caixa da carteira.
- `event_equity.impact_factor`, e o custo de impacto de Operações e das equipes vira uma soma.

**O que o backtest pede** (da medição do dia do backtest, [F202](#f202)): o catálogo da partida em memória (ações, preços da versão em blocos de um ano, eventos corporativos); a janela do impacto em memória, sem releitura. Os jogadores e os ativos de renda fixa ficam com uma consulta leve por pregão (menos de 0,4 ms cada), e a gravação dos eventos em lote no backtest ficou de fora: rendia de 3 a 4 s num backtest de 86 s e pedia refazer mais de 15 pontos que gravam e releem no mesmo pregão. A leitura pelo id fica na versão curta: o atalho da partida ativa continua para o motor e o backtest, e as rotas de partida salva passam o id.

**Ordem:** medição de referência; a retrocompatibilidade sem schema ([F359](#f359)); a linha recomeçada numa migration inicial, como na 4.0; o resto da F359; jogador da partida; fatos; chaves e domínios; tipos e nomes; snapshot pelo motor; série diária; fator de impacto; catálogo em memória; junção das migrations numa só, diagrama, página de desenvolvimento, medição do depois e a comparação do banco antes e depois no editor do diagrama. Fica de fora: as 40 colunas de `funds`, os contadores que não se derivam de outra tabela, os documentos JSON, `ticker_profile` sem FK, as ordens pendentes só em memória, o preço em `double`, a classificação gravada ([F361](#f361)) e o que o F202 pede do motor.

**Saída:** a migration inicial única com o catálogo, o diagrama novo na docs (`diagrama-banco-dados.mdx`), uma página de desenvolvimento sobre o modelo e o commit com `!`.

**Aceite:** a suíte passa sobre o banco novo; o backtest de 10 anos com a semente fixa dá o mesmo patrimônio final de cada bot, centavo por centavo; o `profile:match` e o dia do backtest não pioram; Risco, Geral, Histórico da nota, Retornos, Destaques e Operações caem na partida de referência (hoje de 1,5 a 4,7 s cada).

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

<a id="f377"></a>
**F377 — Correções do playtest de 11/12: diálogo do acordo da base, boleta e cor do Fundo Soberano.** Achados na partida de 11/12/2026, com a expansão Governo & Política ligada e o jogador operando pela conta do Fundo Soberano. Decidido em 11/12/2026:

- **Prazo do acordo invade a coluna ao lado:** no diálogo "O governo X propõe que o PL entre na base" (`frontend/features/government/components/deal-proposal-dialog.tsx:59-83`), os três números ficam em três colunas, e o Prazo tem como valor o texto "até o fim do mandato". O valor do `Kpi` é `font-mono whitespace-nowrap` (`frontend/shared/components/kpi.tsx:21`), então o texto não quebra e passa por cima do "21 → 38" da Base do governo. O Prazo mostra a data do fim do mandato (`term_end` do painel do governo, que o diálogo já carrega com `useGovernment`, no formato mês/ano de `displayMonthSlashYear`), e a nota embaixo diz "fim do mandato, a partir da sua resposta". Os três valores usam o `size="sm"` do `Kpi` no lugar do `text-lg` posto por fora, num `<span>` dentro do valor.
- **Fundo Soberano não compra cota de gestora:** o backend aceita ação e cota de gestora (`_ensure_sovereign_order`, `backend/features/simulation/simulation.py:1646-1648`), e o governo.md, o cartão do fundo e o aviso de troca de conta dizem que ele compra as duas. A boleta bloqueia a cota para qualquer conta que não seja a pessoal: `quotaOnFundAccount = quotaFund !== undefined && fund !== null` (`frontend/features/variable-income/components/order-ticket.tsx:92`), e o Fundo Soberano é uma conta com `fund_id` 0, não nula. O `canSubmit` (`frontend/features/variable-income/lib/order-ticket-reading.ts:150`) fica falso e a boleta mostra "Cota de gestora se compra na sua carteira pessoal." O bloqueio vale só para a carteira de gestora; com o Fundo Soberano ativo a cota se compra e se vende como uma ação, com o teto de 20%.
- **Máx do Fundo Soberano dá erro ao comprar:** o Máx calcula a quantidade só pelo caixa (`size_max_order`, `backend/features/simulation/simulation_engine.py:805-850`, e `max_quantity` da prévia, `simulation_engine.py:952-954`), e o teto de 20% das ações emitidas é conferido depois, no envio (`simulation.py:1654-1661`, com `fund_rules.room`, `backend/features/sovereign_fund/rules.py:27-29`). Com R$ 500 mi de caixa, ação a R$ 10 e 1 mi de ações emitidas, o Máx pede 50 mi e o teto aceita 200 mil, e a ordem volta com "O fundo não passa de 20% do que existe". Com o Fundo Soberano ativo, o Máx e o `max_quantity` da prévia são o menor entre o que o caixa paga e o que cabe no teto (o `room`, que já desconta a posição e as ordens de compra abertas), e a dica do Máx diz qual dos dois limitou.
- **IR estimado na venda do Fundo Soberano:** a prévia da venda mostra "IR estimado nessa venda" (`frontend/features/variable-income/components/order-tax-estimate.tsx`, a partir de `tax` calculado em `simulation_engine.py:1053-1056`), mas o fundo nunca paga esse IR: o DARF mensal (`_collect_income_tax`, `simulation.py:5925-5941`) só passa pelos participantes com apelido, humanos e bots, e a venda e o provento do fundo voltam brutos ao Tesouro (`backend/features/government/government_book.py:431-451`). O fundo é do governo, que é quem receberia o imposto, então ele é isento: a prévia da venda com o Fundo Soberano ativo vem com `tax` nulo e sem a régua da isenção, e a boleta não mostra o bloco do IR.
- **Fundo Soberano com a cor da gestora:** no menu "Operar com" o selo "FS" do Fundo Soberano é verde, a cor da expansão Gestoras, e não a da expansão Governo. O `FundMark` (`frontend/shared/components/fund-mark.tsx`) usa a cor de gestora quando `palette` fica de fora, e três lugares que mostram a conta ativa não passam a paleta: o menu (`frontend/layouts/partial/account-menu.tsx:46`, onde o item escolhido também usa a variante `fund`, com `bg-fund-soft`), o aviso de origem das boletas (`frontend/shared/components/account-origin-notice.tsx:13-14`, com `bg-fund-soft` no fundo) e o cabeçalho do Automático (`frontend/features/strategies/components/account-header.tsx:9`). A cor sai de `accountTone` (`frontend/shared/lib/active-account.ts:59-64`) nos três: o selo leva `palette="government"` e o fundo claro vira `bg-expansion-government-soft`; o `DropdownMenuItem` ganha a variante `government` no componente do design system, ao lado da `fund`.

**Testes:** com o Fundo Soberano ativo, a boleta de uma cota de gestora deixa enviar a compra e a ordem passa no backend; o Máx do fundo numa ação com teto menor que o caixa devolve a quantidade do teto e a compra é aceita; a prévia de venda do fundo vem sem IR; o diálogo do acordo mostra a data do fim do mandato no Prazo.

<a id="f378"></a>
**F378 — Nome e ticker sorteados ao fundar uma estatal.** Pedido no playtest de 11/12/2026: o diálogo "Fundar uma estatal" (`frontend/features/government/components/state-companies/found-state-company-dialog.tsx:80-83`) abre com nome e ticker vazios, e o presidente digita os dois a cada fundação. Os bots já ganham nome sorteado de uma lista da estratégia (`bot_names`, entregue pelo catálogo em `backend/features/strategy/catalog.py:58` e sorteado por `drawBotName`, `frontend/shared/lib/bot-names.ts`).

Decidido em 11/12/2026:

- **A lista mora com a alavanca:** cada alavanca (Combustíveis, Energia, Banco) tem uma lista de pares nome e ticker fictícios, no tom de estatal brasileira ("Combustíveis do Brasil" · CBRS3, "Centrais Elétricas do Norte" · ELNO3, "Banco Federal de Fomento" · BFFO3), com uns dez pares por alavanca. O backend entrega no `StateLeverRuleDTO` das regras do painel (`backend/core/dto/state_company.py:181-189`) só os pares ainda livres na partida: o nome e o ticker que nenhuma estatal e nenhum ativo da partida usam.
- **O diálogo abre preenchido:** nome e ticker vêm sorteados da alavanca escolhida. Ao trocar a alavanca, um nome que ainda é o sorteado é trocado por um da nova alavanca; um nome digitado fica. Ao lado do nome, um botão de dado sorteia outro par. Os campos continuam editáveis, com a mesma validação de hoje.
- **Lista esgotada:** sem par livre na alavanca, os campos abrem vazios, como hoje.

**Testes:** o sorteio só devolve par livre na partida; trocar a alavanca troca o nome sorteado e mantém o digitado; o dado troca o par.

<a id="f379"></a>
**F379 — Ordem OCO: saída programada com alvo e proteção.** Serve N43. Quem tem uma posição programa de uma vez as duas saídas: um alvo (ordem limitada, para realizar o ganho) e uma proteção (ordem stop, para limitar a perda). Quando uma executa, a outra é cancelada. Na posição comprada as duas são vendas (alvo acima do preço, proteção abaixo); na posição vendida a descoberto são recompras (alvo abaixo, proteção acima). Exemplo: ações compradas a R$ 40, alvo em R$ 45 e proteção em R$ 38. O F336 deixou a OCO de fora de propósito; o uso mostrou que o par é mais útil que o stop avulso, porque o jogador deixa a posição inteira resolvida sem ficar olhando a tela. Hoje as ordens não têm ligação nenhuma entre si: cada uma tem id próprio e o cancelamento é por `order_id`.

**Decidido em 15/12/2026 (desenho).** Das duas variantes desenhadas, ficou a OCO como terceiro tipo da ordem de venda. Na venda de quem tem ações livres, o controle de tipo passa a ser A mercado · Limitada · Alvo e proteção; quem só compra, ou vende sem posição, não vê nada novo. No modo OCO, o campo de preço vira uma escada vertical: o alvo em cima ("vende a"), uma linha com o preço de hoje no meio e a proteção embaixo ("se cair a, vende a mercado"), cada um com a distância de hoje em %. A quantidade abre com todas as ações livres e é editável, e o switch do stop some nesse modo. Abaixo dos preços aparece a frase da regra ("Vende a R$ 13,50; se cair a R$ 11,40, vende a mercado. Quando uma sai, a outra cancela."), com uma dica ⓘ e o exemplo. O resumo mostra dois cenários lado a lado: o verde com o total e o lucro sobre o preço médio se o alvo executar, o vermelho com o total aproximado e o prejuízo se a proteção disparar. O botão diz "Programar saída de N PETR4". Na proteção acima do preço de hoje, o campo fica com erro ("A proteção vende quando o preço cai: ela fica abaixo de hoje (R$ 12,20)") e o botão desabilita. Logo depois de uma compra, uma faixa verde no topo da boleta oferece "Comprou 300 PETR4 a R$ 12,35 · Programar saída", que abre a boleta em Vender e OCO com as ações livres. Em "Suas ordens", o par vira uma linha com os selos Venda e OCO e um "Cancelar par", e as duas pernas aparecem embaixo; no parcial, o alvo mostra "executou 120 de 300" e a proteção diz que encolheu. Com o par armado, o gráfico mostra as duas linhas tracejadas de alvo e proteção. Regras: a proteção que executa só em parte encolhe o alvo, que fica no livro. No design system nascem uma variante de sucesso compacta, com ação, do `Alert` (a faixa da compra) e a escada de preços da boleta.

**Mecanismo.**

1. **Ligação.** `Order` (`backend/features/variable_income/entities/order.py`) ganha o `group_id` das duas pernas, e o `OrderDTO` (`backend/core/dto/order.py`) o devolve. A perna do alvo é um `LimitOrder` e a da proteção, um `StopOrder` (a mercado, ou limitada se o jogador informar o preço limite depois do gatilho).
2. **Reserva única.** As duas pernas protegem as mesmas ações, e reservar nas duas passaria da posição (`position.reserve`, `broker.py:449-453`). O par reserva uma vez, na primeira perna, e a segunda entra no livro com a reserva da primeira; `release_limit_order` (`broker.py:523-550`) devolve a reserva quando a última perna fecha. Na posição vendida, o par reserva a recompra pelo caminho da garantia (`_reserve_leveraged`, `broker.py:488-521`). Esta é a parte de maior risco do card.
3. **Execução de uma perna cancela a outra.** O gancho é o fechamento da ordem no `matching_engine.py` (`_closed`, 533-535, e `cancel`, 181-202): ao fechar uma perna com `group_id`, a irmã é cancelada e a reserva sobrante volta. Execução parcial do alvo encolhe a proteção na mesma quantidade, porque ela só protege o que sobrou.
4. **Pregão em que o candle toca os dois.** Com candle diário não se sabe qual preço veio primeiro. O contrato é que a proteção vence: se a mínima do dia toca o gatilho, a proteção dispara e o alvo é cancelado, mesmo que a máxima também tenha tocado o alvo. `_fire_triggered_stops` (`matching_engine.py:264-268`) roda antes da execução do alvo nesse par, e um comentário no código afirma essa ordem. A docs diz o mesmo em uma frase.
5. **Envio e cancelamento.** `SubmitOrderRequest` (`backend/routes/operation.py:65-91`) ganha o preço do alvo; `_build_order` (224-274) monta as duas pernas e `submit_order` (277-336) as envia como uma operação só, recusando o par inteiro se uma perna for inválida. Cancelar uma perna cancela o par (DELETE em 339-359). A validação exige alvo e gatilho em lados opostos do preço atual, e a OCO só existe para quem tem posição (a conta pessoal na posição vendida, como a venda a descoberto de hoje, `simulation.py:952-966`).
6. **Sem banco.** Ordem aberta não é persistida (`simulation_loop.py:180-182`): o fim da partida cancela tudo e devolve as reservas. O par nasce e morre no livro, sem migration. `cancel_ticker` (desdobramento) e `cancel_all` já cancelam as duas pernas, porque as duas estão no livro.
7. **Avisos em tempo real.** `order_added`, `order_updated` e `order_canceled` já existem e passam a carregar o `group_id`; o front aplica no cache com `setQueryData` (`usePendingOrders.ts:23-32`), como hoje. Rota ou DTO novos pedem `pnpm openapi`.

**Frontend.** A boleta ganha o modo OCO (`order-ticket.tsx`, `order-ticket-fields.tsx`, `lib/order-ticket-state.ts`), com o selo **OCO** na leitura da ordem (`order-ticket-reading.ts:20`) e em `shared/lib/order-kind.ts`. A faixa "Suas ordens" (`my-orders-strip.tsx`) mostra as duas pernas juntas, com um "Cancelar par". Qualquer estilo novo nasce como variante do componente do design system, nunca como `className` por cima.

**Docs.** `renda-variavel.md` ganha a OCO ao lado do stop, com o exemplo numérico e a regra do pregão que toca os dois; o tópico de conceitos do Como jogar a explica.

**Testes.** `tests/test_oco_orders.py`, no molde de `tests/test_stop_orders.py`: executar o alvo cancela a proteção e devolve a reserva; a proteção disparada cancela o alvo; o alvo parcial encolhe a proteção; o candle que toca os dois dispara só a proteção; cancelar uma perna cancela o par; a reserva do jogador volta ao valor anterior ao fim, na posição comprada e na vendida; o par recusado inteiro quando uma perna é inválida. No front, um teste do selo e do agrupamento das pernas, ao lado de `order-ticket-reading.test.ts`.

**Fora deste card:** a ordem de entrada com as saídas já anexadas (comprar e, ao executar, armar o par). Ela reaproveita o par e a reserva única deste card e pode vir depois como melhoria.

**Gatilho:** livre; não depende de outra feature. Entra depois do desenho da boleta.

<a id="f381"></a>
**F381 — Projeção do orçamento do governo sem refazer as estatais desde a fundação.** Serve N40. `StateCompanyBook.fair_value_after` (`backend/features/state_companies/book.py`) anda mês a mês desde a fundação da estatal a cada chamada, e a projeção do orçamento (`BudgetCourse.project`, em `backend/features/government/budget.py`) a chama por mês projetado e por estatal: ~300 mil `add_months` numa prévia. Passam por ela a prévia de medida, o orçamento, a prévia e a proposta de acordo, a SELIC, o aporte do Fundo Soberano e a fundação de estatal; no motor, a abertura e o fechamento do pregão das estatais (6% do pregão).

**Medido em 11/12** (partida do playtest em 2032, perfil das rotas ligado, que infla os tempos em ~2,2 vezes): de 1 a 5 s por chamada, todas sob o lock da partida. A janela de nova medida (`new-measure-dialog.tsx`) pede uma prévia por tecla, sem esperar o jogador parar de digitar: 25 prévias seguidas formaram uma fila de 38 s que travou o pregão e todas as telas, com a partida pausada.

**Plano:** (1) o caminho do valor justo de cada estatal guardado por mês fechado, já que o mês fechado depende só dos campos fixos da empresa, do PIB e do histórico de ordens das estatais, gravado na virada do mês; cada chamada estende o caminho guardado em vez de refazê-lo, e o caminho de uma estatal é refeito quando o histórico de ordens dela muda. (2) A prévia de medida espera ~300 ms sem digitação antes de pedir ao servidor. (3) A mesma memória em `_policy_price_factor`, que anda desde a primeira ordem da estatal importada.

**Como medir:** prévia de medida, orçamento e prévia de acordo na partida do playtest, servidor sem o perfil das rotas, 5 rodadas cada; o pregão pelo `profile:match`. Para conferir que nada mudou: orçamento projetado e valor justo de cada estatal iguais antes e depois.

**Aceite:** cada uma dessas rotas responde em menos de 100 ms no servidor; digitar um valor na medida dispara uma prévia só; orçamento e preço das estatais iguais centavo por centavo.

<a id="f382"></a>
**F382 — Fator de impacto guardado por dia na janela de preços das estratégias.** Serve N40 e N10. `PriceHistory.window` (`backend/features/strategy/price_history.py`) passa a janela inteira para `PriceImpact.factors_on`, que recalcula `_market` (o impacto do book, o fator da economia e o efeito setorial do governo, `sector_boost_on`) para cada dia da janela, a cada chamada, sem guardar nada.

**Medido em 11/12** (perfil do motor, 43 pregões, 12 jogadores e 11 bots): 1.773 janelas fizeram 301 mil cálculos de `_market`, 19% do pregão. O fator de um dia passado só depende de fluxos anteriores a ele (`_factor_on` corta com `bisect_left`), e o fim de um acordo não muda o histórico de preços.

**Plano:** (1) primeiro, o `profile:match` passa a conferir que o resultado não mudou, e as otimizações seguintes do motor usam a mesma conferência: `--seed` fixa a semente do rascunho, e ao fim ele imprime o patrimônio de cada participante e uma impressão digital (hash) das ordens de cada pregão. Assim, o código antigo e o novo rodam lado a lado com a mesma semente e comparam a saída. (2) O fator guardado por (ação, dia) na `PriceImpact`, preenchido uma vez; o dia corrente segue calculado a cada pregão. Antes, confirmar por teste que nenhum evento (acordo, medida, estatal fundada) reescreve o fator de um dia passado. O backtest roda o mesmo motor e ganha o mesmo.

**Como medir:** `profile:match --days 1000 --seed` fixa, 3 rodadas sem o perfil para o tempo e uma com `--profile` para a proporção, no código antigo e no novo; o backtest de 10 anos com 5 bots e semente fixa.

**Aceite:** `_market` roda no máximo uma vez por ação e dia; a etapa "Bots e estratégias" cai pelo menos 30% no `profile:match`; com a mesma semente, o patrimônio de cada participante e a impressão digital das ordens saem iguais aos do código antigo, no `profile:match` e no backtest.

<a id="f383"></a>
**F383 — Imposto da carteira sem reler o histórico inteiro a cada pregão.** Serve N40; segue a D24. `SimulationEngine.get_portfolio` roda `assess_income_tax`, que lê todos os eventos de patrimônio do jogador desde o começo da partida (`PortfolioRepository.get_equity_events`, sem limite de data) e refaz o day trade e o prejuízo a compensar mês a mês. O pregão publica a carteira de cada jogador com a tela aberta e o painel do governo monta a do presidente, então a conta cresce com a duração da partida.

**Medido em 11/12** (perfil do motor, 43 pregões): 86 carteiras custaram 16% do pregão.

**Plano:** pela D24, o resultado de cada mês fechado (prejuízo a compensar, day trade apurado, imposto devido) vira cópia derivada guardada no motor, refeita dos eventos na retomada, como já são as posições; a avaliação lê só os eventos do mês corrente. A prévia de venda usa o mesmo caminho.

**Como medir:** `profile:match` de 200 pregões no começo e no fim de uma partida de 5 anos, para ver que o custo não cresce; o imposto de todos os meses da partida de teste comparado antes e depois.

**Aceite:** imposto devido e prejuízo acumulado iguais aos de hoje em todos os meses; o tempo da carteira no pregão não cresce com os meses da partida.

<a id="f384"></a>
**F384 — Participantes da partida guardados no motor.** Serve N40. `PlayerRepository.participants` consulta o banco a cada chamada; `Simulation._client_of_player` a chama para achar um id, e `FundBook.audience_of` a chama uma vez por operador de gestora a cada aviso. `_participants` só usa a lista guardada dentro da rodada de publicação.

**Medido em 11/12** (perfil do motor, 43 pregões): 705 consultas, 5% do pregão.

**Plano:** a lista mora no `Simulation`, refeita nos pontos que mudam participante (entrada, saída, remoção e troca de apelido); `_client_of_player` vira consulta a um dicionário.

**Como medir:** consultas por pregão no modo debug e `profile:match` de 200 pregões, antes e depois.

**Aceite:** nenhuma consulta de participantes num pregão sem entrada ou saída de jogador; os avisos chegam aos mesmos destinatários (testes do websocket).

<a id="f385"></a>
**F385 — Indicadores das estratégias atualizados um dia por vez.** Serve N40 e N10. As estratégias de médias móveis, IFR e rompimento por volume montam séries do pandas com a janela inteira a cada pregão (`_crossings` em `moving_average.py` e `rsi.py`, `rsi` em `technical_analysis/indicators.py`).

**Medido:** ~13% do pregão da partida em 11/12 (perfil do motor, 11 bots) e 37% do dia do backtest em 09/12 (~93 séries por pregão).

**Plano:** estado por (bot, ativo) atualizado com o candle do dia: soma deslizante para as médias e as médias de Wilder para o IFR; a série inteira só na primeira chamada e na retomada. O risco é o arredondamento: uma diferença na casa decimal pode inverter um cruzamento, então a conta incremental reproduz a ordem das operações da série do pandas.

**Como medir:** o backtest de 10 anos com 5 bots e semente fixa, 3 rodadas, com as ordens de cada pregão comparadas; `profile:match` de 200 pregões.

**Aceite:** as mesmas ordens em todos os pregões e o mesmo patrimônio final de cada bot, centavo por centavo; a etapa "Bots e estratégias" do backtest cai pela metade.

<a id="f387"></a>
**F387 — Extrato que abre rápido em carteira grande.** Serve N40. A página do extrato calcula o saldo de cada linha juntando as linhas agrupadas com o extrato inteiro pela chave do grupo (`_rows` em `backend/core/repository/statement.py`). O Postgres estima 46 linhas de cada lado e escolhe o laço aninhado, que compara cada linha com todas as outras: o custo cresce com o quadrado do número de lançamentos. O total do rodapé paga o mesmo join, sem precisar do saldo.

**Medido em 13/12** no banco de teste, tempo de execução no Postgres (EXPLAIN ANALYZE), na maior carteira (15.896 lançamentos): a primeira página leva 15 s, com 252 milhões de comparações descartadas, e o total mais 14 s. Com o filtro "entradas", a página leva 9,5 s. As duas leituras do extrato que o join junta custam de 20 a 40 ms cada.

**A reescrita:** o total conta as linhas sem o saldo; sem filtro, o saldo sai na mesma passada das linhas, como soma corrida; com filtro, a página corta as 50 linhas antes de juntar o saldo do extrato inteiro. Testada à mão, a saída bateu linha a linha com a de hoje (primeira página, página 10, filtro "entradas" e total), com 56 ms a página sem filtro, 115 ms com filtro e 24 ms o total.

**Aceite:** na maior carteira do banco de teste, a página de 50 linhas mais o total abaixo de 500 ms no Postgres, sem filtro, com o filtro "entradas" e na página 10, com as linhas iguais às da consulta de hoje.

<a id="f388"></a>
**F388 — Rodada de muitos futuros mais rápida, na tela e no script.** Serve N10; segue a D7 e a D8. A rodada de muitos futuros reaproveita o backtest comum, feito para uma partida que se acompanha dia a dia, e nunca teve otimização própria. A busca dos presets e a medição dos níveis das estratégias rodam milhares de futuros, por isso este card entra antes delas.

**Medida de hoje (15/12, i9, banco de teste).** Um futuro de 5 anos, com 10 presets padrão e a régua, leva cerca de 24 s com um processo:

| Etapa | Por futuro | Parte |
| --- | --- | --- |
| Gerar o futuro | 0,5 s | 2% |
| Gravar as ~50 mil linhas no banco | 1,6 s | 6% |
| Preparar a partida (relê as séries do banco) | 1,4 s | 5% |
| Jogar os 5 anos (1.304 pregões) | 24,2 s | 86% |
| Apagar a partida | 0,3 s | 1% |

(28 s no total, medidos com outra busca rodando no mesmo banco.) Dentro do jogo, o perfil do yappi divide assim:
- **45%** nos bots: a lógica das estratégias ocupa 16%. Os outros 29% vão no retrato que cada bot recebe a cada pregão: as ordens abertas, achadas percorrendo o livro inteiro (`OrderBook.orders_of`), e o valor de mercado dos títulos, recalculado bot a bot (`mark_factor`, `_fixed_holding`);
- **28%** no livro de ofertas artificial (`MarketLiquidity.refresh`): cerca de 800 mil ordens inventadas em 5 anos, cada uma com um `uuid4`;
- **18%** no registro diário do backtest (`_record_backtest_day`: balanço e estatística de cada bot), que a rodada não lê, porque só usa o patrimônio do último dia.

**Frentes (decididas em 15/12):**
1. **Retrato do bot por dia.** O que é igual para todos os bots no pregão (o valor de cada título, os preços) é calculado uma vez, e as ordens abertas ficam indexadas por dono.
2. **Pular o registro diário na rodada.** A partida de rascunho da rodada guarda só o que `final_standing` lê.
3. **Livro artificial mais barato e séries na memória.**
   - O livro gera as mesmas ordens, com o mesmo preço para o bot, com menos custo por ordem: id sem `uuid4`, geração em lote.
   - O futuro gerado passa direto para a partida, sem gravar e reler as linhas no banco. É o simulador lendo as séries sem saber a origem (D7).
4. **Tela com vários processos.** A rodada da tela reparte os futuros entre processos, como o script de busca já faz (143 s → 33 s num lote de 6 futuros, com 6 processos). O controlador global da partida hoje limita a uma rodada por processo.

**Como medir.** Seguir a skill `performance-tuning`.
- Cenário: o futuro acima, 3 rodadas de 5 futuros com as sementes 1 a 5, banco de teste e nada mais rodando.
- O tempo por etapa vem do script de cronometragem; a divisão do jogo, do yappi.
- O patrimônio final de cada participante nas sementes 1 a 5 é igual, centavo por centavo, antes e depois de cada frente.

**Resultado (15/12).** O patrimônio final ficou igual nas 55 comparações (11 participantes × 5 sementes) depois de cada frente.

| Medida | Antes | Depois |
| --- | --- | --- |
| Um futuro, 1 processo | 24,7 s | 17,3 s (frentes 1, 2 e o livro mais barato da 3) |
| Rodada de 30 futuros pela tela | 758 s | 109 s com 6 processos (7×) |

As séries na memória (a segunda metade da frente 3) ficaram de fora: o simulador lê as séries do banco em cerca de 15 pontos de 4 repositórios, e ler da memória pede um caminho paralelo em todos eles. Os gargalos que sobraram foram para um card de performance próprio.

**Aceite:** a rodada de 30 futuros pela tela pelo menos 3× mais rápida, com o mesmo patrimônio final. A meta de 12 s por futuro com um processo foi trocada pela medida acima (17,3 s), por decisão de 15/12.

<a id="f389"></a>
**F389 — Taxa longa do Tesouro ancorada num juro real de longo prazo.** Serve N12. Hoje a curva do Tesouro (`treasury.base_rate`) copia o juro do dia em todo prazo:
- o IPCA+ paga a Selic real do dia (`selic - ipca`) mais 0,1 ponto por ano;
- o prefixado paga a Selic do dia menos 1 ponto, mais 0,15 ponto por ano.

Com a Selic do gerador andando de 7 a 13 pontos em 5 anos, o título longo vira loteria pela marcação a mercado.
- Na semente 12, o IPCA+ 2047 comprado a 10,7% acima da inflação passa a valer 5× quando o juro real cai para −1%.
- Na semente 8, ele perde 36% quando o juro sobe.
- Contra o 100% CDI, a razão vai de 0,64 a 6,3. Sem a marcação, ficaria entre 0,98 e 1,28.

No Brasil real, o IPCA+ longo andou mais ou menos entre 3% e 7,5% acima da inflação nos últimos 15 anos, enquanto a Selic real ia de negativa a mais de 8%. O mesmo efeito vale na partida comum: o título longo é aposta de juro, e não investimento.

**Plano.**
1. **O prazo pesa entre o juro do dia e uma âncora de longo prazo.** A taxa base do IPCA+ passa a ser `w(anos) × (selic - ipca) + (1 - w(anos)) × LONG_REAL_RATE + IPCA_SLOPE × anos`.
   - O peso do dia cai com o prazo, por exemplo `w = MEIA_VIDA / (MEIA_VIDA + anos)`.
   - O título curto continua seguindo a Selic; o de 20 anos quase não sai da âncora.
2. **O prefixado segue a mesma forma**, com a âncora nominal (`LONG_REAL_RATE` mais o IPCA do dia, pesado igual).
   - O CDB da casa usa `treasury.base_rate`, então acompanha sozinho.
3. **Constantes de calibração** (`LONG_REAL_RATE` e `MEIA_VIDA`), medidas nos futuros de treino:
   - em 100 futuros de 5 anos, a taxa real do IPCA+ 20 anos fica quase sempre na faixa histórica (3% a 8%);
   - a do IPCA+ de 5 anos continua acompanhando a Selic real.
4. **Conferir as ofertas de banco** indexadas ao IPCA e prefixadas (`abstract_factory._generate_*`). Se a marcação a mercado as atinge do mesmo jeito, a mesma âncora entra nelas. Se não atinge, ficam como estão.
5. **O período real segue a mesma curva**: o efeito também aparece com a Selic histórica.

**Testes.**
- Curva com Selic alta e baixa: o curto acompanha e o longo fica perto da âncora.
- O preço do título antigo continua saindo de `mark_factor` sem mudança na fórmula.
- Os testes do Tesouro com números fixos são recalculados à mão.

**Aceite:** nos 30 futuros de treino (sementes 1 a 30, 5 anos), a razão do IPCA+ 20 anos sobre o 100% CDI fica com o pior e o melhor futuro dentro de 0,7 a 2,0, e a taxa real do IPCA+ 20 anos dentro de 2% a 9% em pelo menos 95% dos meses.

<a id="f390"></a>
**F390 — Futuro da rodada lido da memória e os gargalos que sobraram.** Serve N10; segue a D7 e a D8. Continua a rodada de muitos futuros mais rápida: depois dela, um futuro de 5 anos com 11 participantes e a régua leva 17,3 s com um processo. Entra antes das buscas completas dos presets, que rodam cerca de 1.800 futuros (decidido em 15/12).

**Frentes:**
1. **Séries na memória.** Hoje cada futuro grava as ~50 mil linhas numa versão do banco (1,6 s) e a partida as relê na preparação (1,4 s). Isso soma cerca de 3 s por futuro e ~50 MB escritos no disco (14,5 MB no diário do Postgres e 38 MB nas páginas).
   - O futuro gerado passa direto para a partida da rodada. É o simulador lendo as séries sem saber a origem (D7).
   - **Trava no funil (decidido em 15/12).** Todo filtro de versão passa pelo `seen_by` (15 chamadas em 5 repositórios). As linhas do futuro ficam num registro em memória do processo, por versão. Os carregadores que a partida da rodada usa leem o real comum do banco e juntam as linhas do registro. O `seen_by` recusa, com erro, a versão que mora na memória. Assim, uma leitura nova que esqueça o registro quebra na primeira rodada, em vez de ler vazio calada.
   - A partida comum, o backtest comum e o futuro gravado da Central continuam lendo do banco.
2. **Valor dos títulos.** A potência em `Decimal` de `mark_factor` ocupa cerca de 11% do jogo, com perto de 69 mil potências distintas por futuro.
3. **Livro de ofertas artificial.** O agrupamento em `MarketLiquidity.refresh`, a cada pregão.
4. **Retrato dos bots.** `track` e `_context` no `runner.py`, montados bot a bot a cada pregão.
5. **Preparação da partida.** `prepare` e `Simulation.__init__`, além da releitura das séries que a frente 1 tira.

**Como medir.** Seguir a skill `performance-tuning`, no mesmo cenário da rodada mais rápida.
- Cenário: um futuro de 5 anos com 11 presets padrão e a régua; 3 rodadas de 5 futuros com as sementes 1 a 5; banco de teste e nada mais rodando.
- O tempo por etapa vem do script de cronometragem e a divisão do jogo, do yappi. A escrita no disco vem do diário do Postgres (`pg_current_wal_lsn`) e de `pg_stat_io`, antes e depois.
- O patrimônio final de cada participante nas sementes 1 a 5 é igual, centavo por centavo, antes e depois de cada frente.

**Aceite:** com o mesmo patrimônio final, um futuro com um processo mais rápido que os 17,3 s de hoje, medido e registrado aqui por frente, e a rodada sem gravar as séries do futuro no banco.

**Resultado (15/12, i9, banco de teste).** Sementes 1 a 5, 11 presets e a régua, 5 anos, impacto desligado e 1 processo. Cada linha é a mediana de 3 rodadas, e cada frente foi medida em cima da anterior. O patrimônio final dos 55 participantes (5 futuros × 11) bateu centavo por centavo com a linha de base depois de cada frente.

| Passo | s/futuro | Ganho |
| --- | --- | --- |
| Linha de base | 17,40 | — |
| Séries na memória | 15,33 | −2,07 |
| Marcação dos títulos compartilhada no dia | 14,26 | −1,07 |
| Ordens do livro artificial em lote | 13,20 | −1,06 |
| Entrada e saída do livro em lote | 12,78 | −0,42 |
| Fim da série da estratégia guardado no dia | **12,29** | −0,49 |

- **Disco:** a escrita por futuro caiu de 14,4 MB no diário do Postgres e 28,1 MB nas páginas para 0,2 MB e 0,3 MB. A rodada não grava mais as séries do futuro, e o VACUUM das séries no fim da rodada saiu.
- **Ficou de fora, abaixo do ruído de 0,05 s:** o valor de mercado montado bot a bot (~0,06 s estimado) e o `is_founded` repetido no impacto de preço.
- **Preparação da partida (~1,3 s):** fica como está. O tempo é o primeiro pregão, em que cada estratégia percorre o histórico inteiro, mais ~0,3 a 0,4 s lendo o histórico real do banco. Cortar isso pediria guardar o histórico real entre futuros.

<a id="f391"></a>
**F391 — Futuro gerado com metade da vantagem de cada ativo sobre os pares.** Serve N4 e N8. O gerador monta cada dia do futuro copiando o retorno do próprio ativo num dia sorteado do passado, então quem subiu muito na história (NVDA, de 1999 a 2026) sobe muito em todo futuro. Na primeira busca de presets da F279, todas as estratégias de ações acharam o melhor na regra "mais negociadas" com poucas ações, porque ela pega NVDA, AAPL e MSFT. Isso mede quem apostou no vencedor do passado, e não a estratégia.

**Plano.**
- A vantagem de cada ação é α = a média do retorno diário dela menos a média das outras ações da mesma moeda de origem nos mesmos pregões: ação da B3 com ação da B3, ação americana com ação americana (em reais, então a alta do dólar fica nos dois lados). Só ação tem pares (decidido em 15/12, na revisão): ETF, FII, BDR e cripto repetem o próprio histórico, porque seguem índices diferentes entre si e as regras de escolha do ativo só escolhem ações.
- Cada dia gerado do ativo perde k × α, com k = 0,5 fixo. A oscilação, os tombos, as bolhas e a correlação entre os ativos ficam como estão: só a tendência de longo prazo encolhe pela metade em direção aos pares.
- O `AssetHistory` ganha a classe e a moeda do ativo, que o `load_market_history` lê do cadastro.
- O desconto entra em `_generate_asset` (`backend/features/import_data/synthetic.py`), depois do laço que monta `generated` e antes do choque da SELIC e do repasse da inflação.
- Muda o futuro de todo mundo, inclusive o comum da Central de dados e o das partidas novas; partidas salvas não mudam.
- Docs e o Como jogar, no trecho de como o futuro é gerado, ganham uma frase: o futuro repete o jeito de cada ativo oscilar, e a vantagem que ele teve sobre os pares chega pela metade.

**Medida.** Medido em 20 futuros de 5 anos (log anual): NVDA tem 0,355 de histórico e 0,141 de pares, e passou de 0,372 para 0,265 gerado; AAPL de 0,289 para 0,222; MSFT de 0,146 para 0,163; a oscilação diária de cada ação ficou idêntica. Um script mede, em 20 futuros de 5 anos, o retorno anual médio gerado de cada ação antes e depois, ao lado do histórico e da média dos pares. O esperado é cada ação ficar no meio do caminho entre o próprio histórico e o dos pares.

**Aceite:** a tabela antes e depois, com NVDA, AAPL e MSFT no meio do caminho, e a oscilação diária (desvio-padrão do retorno) de cada ação igual à de antes, com diferença abaixo de 1%.

<a id="f392"></a>
**F392 — Importar várias ações de uma vez pela Central de dados.** Serve N8. Hoje o campo do ticker importa uma ação por vez, e cada uma é uma chamada ao yfinance. Importar 30 ações para dar variedade aos futuros pede 30 idas.

**Plano.**
- O campo do ticker (`add-asset-panel.tsx`) aceita vários tickers separados por vírgula. Com mais de um, a importação vai pela rota de lote (`/api/import-assets/yfinance/batch`), que já baixa tudo numa chamada só ao yfinance (`update_from_yfinance_batch`).
- A rota de lote passa a devolver o resultado de cada ticker em vez de 204: importado (com a cobertura), não encontrado ou falhou (com o motivo), e a sugestão de setor e segmento de cada um importado.
- A tela mostra a lista do resultado: os importados ganham a linha de classificar (`classify-row.tsx`) com a sugestão já preenchida; os não encontrados aparecem com o ticker, para corrigir e tentar de novo.
- O aviso de mudança da base sai uma vez, no fim do lote.
- `pnpm openapi` depois da rota.

**Aceite:** importar "BBDC4, WEGE3, XXXX9" traz as duas primeiras com setor sugerido e diz que a XXXX9 não foi encontrada, numa chamada só ao yfinance.

<a id="f393"></a>
**F393 — Ordem OCO na recompra da venda a descoberto.** A boleta oferece "Alvo e proteção" também para quem está vendido a descoberto, com os lados invertidos: o alvo recompra mais barato, se o preço cair até ele, e a proteção recompra a mercado, se o preço subir até ela. O backend já aceita o par na recompra; falta a tela: a opção no tipo da ordem com a quantidade vendida, a escada com o alvo embaixo e a proteção em cima, os desfechos sobre o preço da venda e a entrada do par em "Suas ordens".

**Decidido em 15/12/2026.** A proteção fica do lado de cá do preço de chamada: no vendido, abaixo da chamada; na compra com margem, acima dela. Do outro lado, o encerramento forçado chega antes e a proteção nunca dispara, então o campo acusa o erro e o servidor recusa o par. Depois de abrir uma venda a descoberto, a boleta mostra "Vendeu N … a R$ …" com o botão "Programar saída", que abre a recompra já em Alvo e proteção com a quantidade vendida que ainda não tem recompra aberta.

<a id="f394"></a>
**F394 — Ordens pendentes desenhadas no gráfico.** O gráfico do ativo desenha o preço de cada ordem pendente do jogador como uma linha tracejada com rótulo: a limitada, o disparo do stop e as duas pernas da OCO (alvo e proteção). A linha some quando a ordem executa ou é cancelada.

**Decidido em 15/12/2026.** Junto das ordens, uma linha neutra do preço médio da posição, quando há posição, e a do preço de chamada da operação alavancada (venda a descoberto ou compra com margem), o preço em que a posição é encerrada à força. As linhas são só de leitura: cancelar e mudar continuam em "Suas ordens".

**Desenho decidido em 15/12/2026**, pela impeccable (variante "Faixas e resultado"; HTML local em `.claude/trabalho/desenho-linhas-grafico/index.html`, modo foto `index.html?v=2&foto=1&estado=comprado`, com os estados `vendido`, `margem`, `varias`, `fora` e `oculto`; notas em `entrega.md` na mesma pasta):

- Uma camada nova "Ordens e posição" entra na fileira de "Padrões de vela" e "Indicadores", com o mesmo gatilho de camada (ícone, nome, contagem de linhas e seta). O popover tem o interruptor "Mostrar no gráfico", a lista das linhas (cor, nome, preço e distância em % do preço de hoje) e o rodapé dizendo que cancelar e mudar ficam em "Suas ordens".
- Cada linha tem a etiqueta do preço no eixo, na cor dela: alvo em verde tracejado, proteção em vermelho tracejado, limitada e stop avulsos em cinza tracejado, preço médio em cinza contínuo e chamada de margem em âmbar pontilhado.
- À esquerda, cada linha ganha uma etiqueta com o nome, o que a ordem faz e o resultado em R$ se ela executar ("Alvo · vende 300 · +R$ 345,00", "Proteção · recompra 200 · −R$ 120,00"); o preço médio mostra a quantidade e a chamada diz "encerra a posição à força". Etiquetas que se sobrepõem empilham, com um conector até a linha delas.
- Com posição e OCO, uma faixa verde clara vai do preço médio ao alvo e uma vermelha clara do preço médio à proteção. Além da chamada de margem, a área fica hachurada em âmbar.
- A escala cobre o preço e as linhas até 15% do preço de hoje. Uma linha mais distante fica presa na borda de cima ou de baixo, com ▲/▼, o preço e a distância em %, sem esticar a escala.

<a id="f398"></a>
**F398 — Chamada de margem zera a operação inteira.** Achado no playtest de 18/12/2026, na venda a descoberto e na compra com margem: a chamada estava em R$ 220, o preço bateu nela, a posição não zerou, a chamada pulou para R$ 720 e o gatilho voltou a disparar a cada pregão, com o caixa ficando cada vez mais negativo. A causa é a regra atual, não um erro de conta: na abertura do dia seguinte à chamada, `_enforce_margin_calls` (`backend/features/simulation/simulation.py:6009-6038`) chama `LeverageDesk.restore` (`backend/features/variable_income/leverage.py:746-771`), que primeiro trava o caixa livre e a renda fixa de liquidez diária como garantia (na venda a descoberto, garantia maior empurra a chamada para cima, `_call_price`, `leverage.py:297-307`) e depois corta só a quantidade que devolve a parte do jogador a 50%. Com o preço seguindo contra, a chamada dispara de novo. Decidido em 18/12/2026:

- A chamada fecha a operação alavancada inteira. Na abertura do pregão seguinte ao aviso, se a parte do jogador continua abaixo de 30%, `broker.force_close` recebe a quantidade toda (`abs(position.size)`), no preço do dia, e nada do caixa livre nem da renda fixa livre é travado. O `restore` some do motor com o `OPENING_SHARE` usado só por ele; o aviso do dia da chamada continua (`deadline` e a linha da chamada no gráfico), e até a abertura o jogador pode reduzir ou fechar por conta própria.
- O `restore` do `PositionLeverageDTO` e o texto que pede "recompor até 50%" saem do cartão da posição (`frontend/features/variable-income/components/position-card.tsx:159-169`) e do aviso (`frontend/shared/lib/margin-call-toast.ts:17-36`); o aviso do dia diz que a operação fecha inteira na abertura se o preço não voltar, e o do fechamento diz quanto a operação rendeu ou perdeu.
- Vale para humanos e bots, e o Como jogar da alavancagem passa a descrever a regra nova.

**Testes:** venda a descoberto que bate na chamada fecha inteira na abertura seguinte, sem travar o caixa livre; idem para a compra com margem; operação que volta acima de 30% antes da abertura não fecha; depois do fechamento não sobra estado alavancado nem chamada nova.

<a id="f400"></a>
**F400 — Cinco níveis de dificuldade para os presets dos bots.** Pedido no playtest de 18/12/2026: graduar melhor a dificuldade, com níveis acima do Difícil. Hoje são três (`StrategyPresetLevel`, `backend/core/enum/__init__.py:942-947`), com cortes pela razão contra o 100% CDI em `backend/features/strategy/presets.py:40-41` e `:69-76` (Fácil abaixo de nota 10, Médio até 15, Difícil de 15 para cima), e a nota mais alta medida é 18. Decidido em 18/12/2026:

- Cinco níveis: Fácil (nota abaixo de 10), Médio (10 a 13), Difícil (13 a 16), Muito difícil (16 a 20) e Lendário (20 para cima). O Lendário fica vazio até existir preset que chegue lá; no sorteio pelo nível ele aparece desabilitado, com a dica de que nenhum preset chega a nota 20 ainda.
- O enum, os cortes, os rótulos (`frontend/shared/lib/strategy-presets.ts:5-12`) e as cores do selo (`frontend/shared/components/preset-level-badge.tsx:5`) ganham os dois níveis novos: verde, amarelo, vermelho, vermelho escuro e quase preto, com os tokens no design system.
- O Como jogar dos bots lista os cinco níveis com as notas.

**Testes:** o nível de cada preset sai dos cortes novos, inclusive nas bordas 13, 16 e 20; o sorteio pelo nível Lendário não sorteia nada.

<a id="f402"></a>
**F402 — Resultado parcial enquanto a rodada de futuros roda.** Pedido no playtest de 18/12/2026: durante a rodada só aparece a barra de progresso, e o backtest comum já mostra o resultado enquanto corre. Hoje o serviço recebe o resultado de cada futuro pronto (`finished`, `backend/features/backtest/monte_carlo_service.py:41-44`) e avisa só o progresso (`monte_carlo_progress`, lido por `frontend/features/backtest/hooks/queries/useMonteCarloStatus.ts:16-21`); o consolidado sai no fim, por `consolidate` (`backend/features/backtest/monte_carlo.py:472`). Plano:

- A cada futuro pronto, o serviço refaz o consolidado com os futuros prontos (o mesmo `consolidate`, sobre a lista parcial) e o aviso do progresso o carrega; o front aplica no cache com `setQueryData`, no molde do websocket do projeto. Com muitos futuros prontos de uma vez, o aviso sai no máximo a cada segundo.
- A tela da rodada (`frontend/features/backtest/pages/futures-running.tsx`) mostra a tabela do consolidado (`RunTable`) embaixo da barra, com o título "Parcial: 12 de 100 futuros" e a nota de que os números mudam até o fim. O aviso "O consolidado só aparece com todos os futuros prontos" sai.
- Com menos de 3 futuros prontos a tabela espera, porque pior, do meio e melhor futuro ainda não existem.

**Testes:** o consolidado parcial com 5 de 10 futuros é igual ao `consolidate` desses 5; o aviso do progresso leva o parcial.

<a id="f403"></a>
**F403 — Rodar de novo uma rodada de futuros e cancelar sem perder a configuração.** Pedido no playtest de 18/12/2026: cancelar a rodada volta ao formulário vazio, e rodar a mesma configuração mudando um parâmetro exige montar tudo de novo. Hoje o formulário nasce do backtest mais recente (`frontend/features/backtest/lib/form.ts:60-100`, com o `setup` de `useBacktestSetup`), a configuração da rodada vive só em memória no `_Round` (`backend/features/backtest/monte_carlo_service.py:31-38`) e o cancelar navega para o formulário recriado (`frontend/features/backtest/pages/futures-running.tsx:22-31`). O cartão da rodada salva tem "Ver o consolidado", que abre a tabela no próprio cartão, e "Abrir", que leva a `/backtest/futures/:id` (`frontend/features/backtest/pages/futures-run.tsx`) com a mesma tabela (`frontend/features/backtest/components/run-card.tsx:37-50`). Decidido em 18/12/2026:

- O cartão da rodada salva fica com "Ver o consolidado", "Rodar de novo com esta configuração" e "Apagar". A página `/backtest/futures/:id`, a rota e o "Abrir" saem.
- "Rodar de novo" abre o formulário de futuros preenchido com a configuração guardada da rodada: estratégias e parâmetros, anos, quantos futuros, quais futuros, saldo, aporte e impacto de preço. O formulário recebe os valores já resolvidos do pai, como o `?from=` do backtest por período (`frontend/features/backtest/pages/backtest-new.tsx:28`).
- Cancelar volta ao formulário preenchido com a configuração da rodada cancelada: o servidor guarda a configuração da última rodada iniciada na sala, salva ou cancelada, e o formulário de futuros abre com ela.

**Testes:** a rodada salva devolve a configuração completa; depois de cancelar, o formulário de futuros recebe a configuração da rodada cancelada.

---

## 🚫 Descartado

| ID | Tipo | Resumo | Serve |
| --- | --- | --- | --- |
| **F14** | Feature | Janela desktop nativa | — |
| **F37** | Feature | Tema escuro | N15 |
| **F90** | Feature | Cenários | N22 |
| **F110** | Feature | Combinar estratégias | N4 |
| **F285** | Feature | Modo daltonismo: limitar as cores às que um daltônico distingue | N20 |
| **F386** | Performance | Visão geral das Estatísticas sem um objeto validado por linha do histórico | N40 |

<a id="f14"></a>
**F14 — Descartado.** 🚫 Descartado em 16/12/2026: não atende necessidade nenhuma; o ganho seria só parecer app, e os convidados continuam entrando pelo navegador.

<a id="f37"></a>
**F37 — Descartado.** 🚫 Medido em 16/12/2026: são 293 tokens no index.css para redesenhar, 71 classes de cor fixa em 20 arquivos, 47 cores escritas no código (gráfico, notícias, avisos) e as 32 cores de jogador e partido validadas só contra o fundo claro. O contraste no escuro não se garante só pelo CSS: pediria conferir tela por tela, e o jogo é jogado no tema claro.

<a id="f90"></a>
**F90 — Descartado.** 🚫 Com o período real fixo, a segunda partida do mesmo cenário vira decoreba: o jogador já sabe quais ações se recuperaram, e o jogo não esconde nome nem data. A medalha, que existia para dar motivo de jogar de novo, deixa de medir decisão. Decidido em 16/12/2026.

<a id="f110"></a>
**F110 — Descartado.** 🚫 Descartado em 16/12/2026: dividir caixa e posições por estratégia mexe no motor inteiro, e o uso nunca pediu mais de uma estratégia ao mesmo tempo.

<a id="f285"></a>
**F285 — Descartado.** 🚫 Descartado em 16/12/2026: ninguém do grupo que joga precisa do modo daltonismo.

<a id="f386"></a>
**F386 — Descartado.** 🚫 Medido em 12/12 na partida do playtest (35 mil linhas): model_construct custa o mesmo que validar no pydantic 2, sem ganho no relógio. A validação pesa ~160 ms dos ~750 ms da visão geral; o ganho restante pede trocar o tipo da linha do histórico em ~8 módulos e na API, e a rota da partida aberta já tem cache.
