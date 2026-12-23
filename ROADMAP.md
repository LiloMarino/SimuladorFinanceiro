<!-- ARQUIVO GERADO POR scripts/roadmap.py (skill feature-roadmap) -- NÃO EDITAR À MÃO. -->

> ⚠️ **Este arquivo é gerado automaticamente — não edite manualmente.** Toda mudança (inserir/atualizar/concluir/descartar/remover um item, cadastrar ou atualizar uma necessidade/decisão/marco, o cabeçalho) passa por `scripts/roadmap.py` (ver `SKILL.md`); uma edição direta aqui é sobrescrita sem aviso na próxima regeneração.

# Roadmap do Simulador Financeiro

> Kanban do projeto, segue a metodologia da skill `feature-roadmap`. Companion: [DECISIONS.md](DECISIONS.md) — lá está o "porquê" (necessidades `N#` e decisões `D#`); aqui fica só o "o quê construir, em que ordem e em que estado está".
>
> **Regra de sincronização:** os dois documentos usam os mesmos IDs (`N#`, `D#`) e devem sempre concordar sobre a decisão vigente de cada item.
>
> **Arquivo morto:** [DECISIONS_ARCHIVE.md](DECISIONS_ARCHIVE.md) — itens encerrados saem dos dois documentos pra lá, inteiros. Consulta por ID.
>
> **Última mudança (2026-12-23):** Entrou a versão 5.2, de balanceamento da gestora e do mercado, e o jogo pela internet passou para a 5.3. Registradas as ideias de Vida e profissão, Banco, Empresas, crédito privado e opções.

## Glossário

> Descrição completa de cada `N#`/`D#` em `DECISIONS.md`; `F#` é espelho do kanban abaixo. "Condiciona" é derivado dos cards: as `F#` que citam aquele `N#`/`D#`.

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N1** | — | Baixar o executável e jogar, sem instalar nem configurar nada ⭐ | — | — | — | — | — |
| **N2** | — | Jogar com amigos pela internet sem que cada um instale uma VPN | — | [F5](#f5), [F6](#f6) | — | — | — |
| **N3** | — | Confiar que os números do simulador são exatos e reprodutíveis | — | — | — | — | — |
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F347](#f347), [F450](#f450) | — | — | — |
| **N7** | — | Que o simulador cobre os custos de operar do mercado real | — | — | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397), [F449](#f449) | — | — | — |
| **N9** | — | Saber num número só quem jogou melhor, pesando retorno e risco — e entender de onde vem esse número | — | — | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N11** | — | Que o cenário econômico simulado seja o histórico real | — | — | — | — | — |
| **N12** | — | Continuar jogando depois do último dia com dado real | — | — | — | — | — |
| **N13** | — | Saber que dados a base tem e mantê-los atualizados, fora da partida | — | — | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | [F56](#f56) | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F123](#f123), [F431](#f431), [F434](#f434), [F438](#f438), [F451](#f451) | — | — | — |
| **N19** | — | Analisar um ativo com as ferramentas de um trader | — | [F131](#f131), [F193](#f193), [F411](#f411), [F426](#f426), [F427](#f427), [F436](#f436) | — | — | — |
| **N20** | — | Reconhecer cada jogador, de relance, pela mesma cor e sigla em todo lugar | — | — | — | — | — |
| **N21** | — | Jogar "na unha", sem a interface apontar a melhor escolha | — | — | — | — | — |
| **N22** | — | Ter objetivos para buscar além de vencer a partida | — | [F123](#f123), [F159](#f159) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F446](#f446), [F447](#f447), [F448](#f448), [F449](#f449), [F452](#f452), [F453](#f453), [F454](#f454) | — | — | — |
| **N24** | — | Saber onde está a lentidão durante uma partida | — | — | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F133](#f133), [F139](#f139), [F140](#f140), [F141](#f141), [F158](#f158), [F193](#f193), [F225](#f225), [F395](#f395), [F410](#f410), [F411](#f411), [F412](#f412), [F413](#f413), [F415](#f415), [F416](#f416), [F417](#f417), [F419](#f419), [F421](#f421), [F422](#f422), [F423](#f423), [F424](#f424), [F425](#f425), [F426](#f426), [F427](#f427), [F430](#f430), [F431](#f431), [F432](#f432), [F433](#f433), [F434](#f434), [F435](#f435), [F436](#f436), [F437](#f437), [F439](#f439), [F440](#f440), [F441](#f441), [F442](#f442), [F443](#f443), [F444](#f444) | — | — | — |
| **N26** | — | Achar a causa de um erro sem vasculhar o log inteiro | — | — | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | [F451](#f451) | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | [F428](#f428), [F429](#f429), [F430](#f430), [F445](#f445) | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F227](#f227), [F284](#f284), [F431](#f431), [F438](#f438) | — | — | — |
| **N39** | — | Chegar ao primeiro dia da partida com as próprias escolhas já feitas | — | — | — | — | — |
| **N40** | — | Jogar partidas longas e na velocidade máxima sem a tela travar | — | — | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F225](#f225), [F227](#f227), [F415](#f415), [F452](#f452), [F453](#f453), [F454](#f454), [F455](#f455), [F456](#f456) | — | — | — |
| **N42** | — | Chegar a um estado da partida sem jogar até ele | — | — | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F396](#f396), [F428](#f428), [F445](#f445), [F456](#f456) | — | — | — |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.3 | — | — | — | 🔍 |
| [**F6**](#f6) | Feature | Link de convite pela internet no lobby | M27 · 5.3 | — | Médio | Bom | ⏳ |
| [**F56**](#f56) | Feature | Novidades no app | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | M27 · 5.3 | — | Baixo | Médio | ⏳ |
| [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | M28 · 5.1 | — | Médio | Bom | ⏳ |
| [**F141**](#f141) | Docs | README com as features de hoje | M28 · 5.1 | — | Baixo | Excelente | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | — | Médio | Médio | 💤 |
| [**F225**](#f225) | Docs | Conceitos de economia real na docs e nomeados na tela | M28 · 5.1 | — | Alto | Bom | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | — | — | — | 🔍 |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | — | — | — | 🔍 |
| [**F445**](#f445) | Feature | Gestora que compra com margem e vende a descoberto | M30 · 5.2 | — | — | — | 🔍 |
| [**F446**](#f446) | Melhoria | Cota de gestora que oscila todo dia | M30 · 5.2 | — | Médio | Bom | ⏳ |
| [**F447**](#f447) | Melhoria | Dinheiro dos investidores com limite na emissão de cotas | M30 · 5.2 | — | — | — | 🔍 |
| [**F448**](#f448) | Melhoria | Taxa e distribuição que pesam na escolha do cotista | M30 · 5.2 | — | — | — | 🔍 |
| [**F449**](#f449) | Melhoria | Bots compram cota de gestora pelas regras de escolha de ações | M30 · 5.2 | — | — | — | 🔍 |
| [**F450**](#f450) | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | M30 · 5.2 | — | Baixo | Excelente | ⏳ |
| [**F451**](#f451) | Melhoria | Resultado da eleição e jornal sem disputar a tela | M30 · 5.2 | — | — | — | 🔍 |
| [**F452**](#f452) | Feature | Expansão Vida e profissão, em qualquer tipo de partida | — | — | — | — | 🔍 |
| [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar | — | — | — | — | 🔍 |
| [**F454**](#f454) | Feature | Expansão Empresas: criar uma empresa que produz de verdade | — | — | — | — | 🔍 |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | — | — | — | — | 🔍 |
| [**F456**](#f456) | Feature | Opções e futuros | — | — | — | — | 🔍 |

<details>
<summary><strong>Concluído / decidido / descartado (73 itens — clique pra expandir)</strong></summary>

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1** | — | Eventos são a fonte da verdade; snapshots são derivados | — | [F159](#f159) | — | — | ✅ |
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
| **D20** | — | A economia da partida é a história mais o desvio que o governo causa | — | [F227](#f227) | — | — | ✅ |
| **D21** | — | O jogo ensina a jogar, a docs explica o modelo | — | [F133](#f133), [F140](#f140), [F193](#f193), [F225](#f225), [F410](#f410), [F411](#f411), [F412](#f412), [F413](#f413), [F415](#f415), [F416](#f416), [F417](#f417), [F419](#f419), [F421](#f421), [F422](#f422), [F444](#f444) | — | — | ✅ |
| **D22** | — | O k do impacto de preço fica sem teto, avisa acima de 0,10, e o impacto vale só do pregão seguinte | — | — | — | — | ✅ |
| **D23** | — | A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia | — | [F452](#f452) | — | — | ✅ |
| **D24** | — | Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos | — | — | — | — | ✅ |
| **D25** | — | Uma versão maior junta todas as quebras e remove a retrocompatibilidade | — | — | — | — | ✅ |
| **D26** | — | O gerador sempre gera um futuro plausível | — | — | — | — | ✅ |
| **D27** | — | A dica lê o número, o Como jogar ensina o conceito | — | [F133](#f133), [F193](#f193), [F225](#f225), [F410](#f410), [F411](#f411), [F412](#f412), [F413](#f413), [F415](#f415), [F416](#f416), [F422](#f422), [F423](#f423), [F426](#f426), [F427](#f427), [F430](#f430) | — | — | ✅ |
| **D28** | — | O ensino tem quatro camadas, e o que se ensina decide a camada | — | [F419](#f419), [F421](#f421), [F422](#f422), [F423](#f423), [F425](#f425), [F426](#f426), [F427](#f427), [F430](#f430) | — | — | ✅ |
| **D29** | — | Cada conceito real é explicado com a fonte e a data-base | — | [F225](#f225), [F445](#f445), [F453](#f453), [F455](#f455) | — | — | ✅ |
| [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | M28 · 5.1 | — | — | — | ✅ |
| [**F131**](#f131) | Feature | Catálogo de padrões de vela | M28 · 5.1 | — | — | — | ✅ |
| [**F132**](#f132) | Feature | Tópico "Entrar na sala" do Como jogar | — | — | — | — | 🚫 |
| [**F133**](#f133) | Feature | Tópicos de conceitos do Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | M28 · 5.1 | — | — | — | ✅ |
| [**F158**](#f158) | Melhoria | Animações do Como jogar revistas | M28 · 5.1 | — | — | — | ✅ |
| [**F159**](#f159) | Feature | Rodada de novas conquistas e revisão das existentes | M28 · 5.1 | — | — | — | ✅ |
| [**F193**](#f193) | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F227**](#f227) | Feature | Intensidade do efeito do governo | M28 · 5.1 | — | — | — | ✅ |
| [**F380**](#f380) | Spike | Reavaliar o stop avulso depois do Como jogar | — | — | — | — | 🚫 |
| [**F410**](#f410) | Melhoria | ⓘ em dois gestos: o mouse mostra a dica, o clique abre o Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F411**](#f411) | Feature | Tópicos de conceito da boleta e da renda variável | M28 · 5.1 | — | — | — | ✅ |
| [**F412**](#f412) | Feature | Tópicos de conceito das estatísticas e do backtest | M28 · 5.1 | — | — | — | ✅ |
| [**F413**](#f413) | Feature | Tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos | M28 · 5.1 | — | — | — | ✅ |
| [**F414**](#f414) | Feature | Tópicos de conceito do lobby, dos bots e do modo automático | — | — | — | — | 🚫 |
| [**F415**](#f415) | Feature | Tópicos de conceito do governo, da eleição e da economia | M28 · 5.1 | — | — | — | ✅ |
| [**F416**](#f416) | Feature | Tópicos de conceito da profissão | M28 · 5.1 | — | — | — | ✅ |
| [**F417**](#f417) | Docs | Versão da docs por versão do jogo | M28 · 5.1 | — | — | — | ✅ |
| [**F418**](#f418) | Feature | Tópico "Avançar o tempo" do Como jogar | — | — | — | — | 🚫 |
| [**F419**](#f419) | Feature | Tópico "Aplicar em renda fixa" do Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F420**](#f420) | Feature | Tópico "Ler as estatísticas" do Como jogar | — | — | — | — | 🚫 |
| [**F421**](#f421) | Feature | Tópico "Pegar crédito" do Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F422**](#f422) | Feature | Partida guiada: tutoriais jogáveis com roteiro gravado | M28 · 5.1 | — | — | — | ✅ |
| [**F423**](#f423) | Feature | Tópicos de conceito dos fundamentos de investir | M28 · 5.1 | — | — | — | ✅ |
| [**F424**](#f424) | Correção | Cursor reto e digitação no passo certo nos passo a passo do Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F425**](#f425) | Melhoria | Lista do Como jogar em trilhas | M28 · 5.1 | — | — | — | ✅ |
| [**F426**](#f426) | Feature | Ordem a mercado e limitada como conceito, e o passo a passo da limitada | M28 · 5.1 | — | — | — | ✅ |
| [**F427**](#f427) | Melhoria | Médias móveis em dois tópicos: o que é e como ler | M28 · 5.1 | — | — | — | ✅ |
| [**F428**](#f428) | Correção | Chamada de margem vende ao preço da abertura | M28 · 5.1 | — | — | — | ✅ |
| [**F429**](#f429) | Melhoria | Nota de risco conta a margem e a venda a descoberto como dívida | M28 · 5.1 | — | — | — | ✅ |
| [**F430**](#f430) | Feature | Trilha "Operar alavancado" do Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F431**](#f431) | Correção | Correções do playtest de 21/12: sorteio pela nota, formulário do gasto, juros compostos e cenas do Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F432**](#f432) | Spike | Varredura das animações do Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F433**](#f433) | Spike | Skill de animação para o Como jogar: pesquisa e teste com e sem | M28 · 5.1 | — | — | — | ✅ |
| [**F434**](#f434) | Melhoria | "Bom e ruim" com o bom separado do ruim | M28 · 5.1 | — | — | — | ✅ |
| [**F435**](#f435) | Melhoria | Animações dos Fundamentos refeitas pela impeccable | M28 · 5.1 | — | — | — | ✅ |
| [**F436**](#f436) | Melhoria | Animações da Renda variável refeitas pela impeccable | M28 · 5.1 | — | — | — | ✅ |
| [**F437**](#f437) | Melhoria | Animações da Renda fixa e do Tesouro refeitas pela impeccable | M28 · 5.1 | — | — | — | ✅ |
| [**F438**](#f438) | Feature | Alíquota própria do setor, de 0% ao teto, numa régua só | M28 · 5.1 | — | — | — | ✅ |
| [**F439**](#f439) | Melhoria | Animações de Fundos e gestoras refeitas pela impeccable | M28 · 5.1 | — | — | — | ✅ |
| [**F440**](#f440) | Melhoria | Animações da Análise refeitas pela impeccable | M28 · 5.1 | — | — | — | ✅ |
| [**F441**](#f441) | Melhoria | Animações do Crédito refeitas pela impeccable | M28 · 5.1 | — | — | — | ✅ |
| [**F442**](#f442) | Melhoria | Animações de Governo e economia refeitas pela impeccable | M28 · 5.1 | — | — | — | ✅ |
| [**F443**](#f443) | Melhoria | Animações de Sua profissão refeitas pela impeccable | M28 · 5.1 | — | — | — | ✅ |
| [**F444**](#f444) | Docs | Visual da docs com a identidade do jogo | M28 · 5.1 | — | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.1 — Ensino (M28)

> **Objetivo:** O Como jogar ensina o jogo e os conceitos sobre as telas mais recentes, e a docs, a demonstração e o README mostram o jogo com tudo que entrou.
>
> **Serve:** N25, N19, N22, N15, N41
>
> **Progresso:** 40/43 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F158**](#f158) | Melhoria | Animações do Como jogar revistas | — | ✅ Concluído |
| 2 | [**F133**](#f133) | Feature | Tópicos de conceitos do Como jogar | — | ✅ Concluído |
| 3 | [**F424**](#f424) | Correção | Cursor reto e digitação no passo certo nos passo a passo do Como jogar | — | ✅ Concluído |
| 4 | [**F422**](#f422) | Feature | Partida guiada: tutoriais jogáveis com roteiro gravado | — | ✅ Concluído |
| 5 | [**F425**](#f425) | Melhoria | Lista do Como jogar em trilhas | — | ✅ Concluído |
| 6 | [**F426**](#f426) | Feature | Ordem a mercado e limitada como conceito, e o passo a passo da limitada | — | ✅ Concluído |
| 7 | [**F427**](#f427) | Melhoria | Médias móveis em dois tópicos: o que é e como ler | — | ✅ Concluído |
| 8 | [**F428**](#f428) | Correção | Chamada de margem vende ao preço da abertura | — | ✅ Concluído |
| 9 | [**F429**](#f429) | Melhoria | Nota de risco conta a margem e a venda a descoberto como dívida | — | ✅ Concluído |
| 10 | [**F430**](#f430) | Feature | Trilha "Operar alavancado" do Como jogar | — | ✅ Concluído |
| 11 | [**F419**](#f419) | Feature | Tópico "Aplicar em renda fixa" do Como jogar | — | ✅ Concluído |
| 12 | [**F421**](#f421) | Feature | Tópico "Pegar crédito" do Como jogar | — | ✅ Concluído |
| 13 | [**F410**](#f410) | Melhoria | ⓘ em dois gestos: o mouse mostra a dica, o clique abre o Como jogar | — | ✅ Concluído |
| 14 | [**F423**](#f423) | Feature | Tópicos de conceito dos fundamentos de investir | — | ✅ Concluído |
| 15 | [**F411**](#f411) | Feature | Tópicos de conceito da boleta e da renda variável | — | ✅ Concluído |
| 16 | [**F412**](#f412) | Feature | Tópicos de conceito das estatísticas e do backtest | — | ✅ Concluído |
| 17 | [**F413**](#f413) | Feature | Tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos | — | ✅ Concluído |
| 18 | [**F415**](#f415) | Feature | Tópicos de conceito do governo, da eleição e da economia | — | ✅ Concluído |
| 19 | [**F416**](#f416) | Feature | Tópicos de conceito da profissão | — | ✅ Concluído |
| 20 | [**F193**](#f193) | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | — | ✅ Concluído |
| 21 | [**F131**](#f131) | Feature | Catálogo de padrões de vela | — | ✅ Concluído |
| 22 | [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | — | ✅ Concluído |
| 23 | [**F431**](#f431) | Correção | Correções do playtest de 21/12: sorteio pela nota, formulário do gasto, juros compostos e cenas do Como jogar | — | ✅ Concluído |
| 24 | [**F438**](#f438) | Feature | Alíquota própria do setor, de 0% ao teto, numa régua só | — | ✅ Concluído |
| 25 | [**F432**](#f432) | Spike | Varredura das animações do Como jogar | — | ✅ Concluído |
| 26 | [**F433**](#f433) | Spike | Skill de animação para o Como jogar: pesquisa e teste com e sem | — | ✅ Concluído |
| 27 | [**F434**](#f434) | Melhoria | "Bom e ruim" com o bom separado do ruim | — | ✅ Concluído |
| 28 | [**F435**](#f435) | Melhoria | Animações dos Fundamentos refeitas pela impeccable | — | ✅ Concluído |
| 29 | [**F436**](#f436) | Melhoria | Animações da Renda variável refeitas pela impeccable | — | ✅ Concluído |
| 30 | [**F437**](#f437) | Melhoria | Animações da Renda fixa e do Tesouro refeitas pela impeccable | — | ✅ Concluído |
| 31 | [**F159**](#f159) | Feature | Rodada de novas conquistas e revisão das existentes | — | ✅ Concluído |
| 32 | [**F227**](#f227) | Feature | Intensidade do efeito do governo | — | ✅ Concluído |
| 33 | [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | — | ✅ Concluído |
| 34 | [**F444**](#f444) | Docs | Visual da docs com a identidade do jogo | — | ✅ Concluído |
| 35 | [**F417**](#f417) | Docs | Versão da docs por versão do jogo | — | ✅ Concluído |
| 36 | [**F225**](#f225) | Docs | Conceitos de economia real na docs e nomeados na tela | [F140](#f140) | ⏳ Pendente |
| 37 | [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | — | ⏳ Pendente |
| 38 | [**F141**](#f141) | Docs | README com as features de hoje | [F139](#f139) | ⏳ Pendente |
| 39 | [**F439**](#f439) | Melhoria | Animações de Fundos e gestoras refeitas pela impeccable | — | ✅ Concluído |
| 40 | [**F440**](#f440) | Melhoria | Animações da Análise refeitas pela impeccable | — | ✅ Concluído |
| 41 | [**F441**](#f441) | Melhoria | Animações do Crédito refeitas pela impeccable | — | ✅ Concluído |
| 42 | [**F442**](#f442) | Melhoria | Animações de Governo e economia refeitas pela impeccable | — | ✅ Concluído |
| 43 | [**F443**](#f443) | Melhoria | Animações de Sua profissão refeitas pela impeccable | — | ✅ Concluído |

### 5.2 — Gestora e mercado balanceados (M30)

> **Objetivo:** A cota oscila, a emissão tem um dinheiro finito para disputar, a taxa e a distribuição pesam na escolha do cotista, e a gestora ganha margem e venda a descoberto dentro de um limite.
>
> **Serve:** N23, N8, N4, N15
>
> **Progresso:** 0/7 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F446**](#f446) | Melhoria | Cota de gestora que oscila todo dia | — | ⏳ Pendente |
| 2 | [**F447**](#f447) | Melhoria | Dinheiro dos investidores com limite na emissão de cotas | [F446](#f446) | 🔍 Em avaliação |
| 3 | [**F448**](#f448) | Melhoria | Taxa e distribuição que pesam na escolha do cotista | [F447](#f447) | 🔍 Em avaliação |
| 4 | [**F449**](#f449) | Melhoria | Bots compram cota de gestora pelas regras de escolha de ações | [F446](#f446) | 🔍 Em avaliação |
| 5 | [**F450**](#f450) | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | — | ⏳ Pendente |
| 6 | [**F451**](#f451) | Melhoria | Resultado da eleição e jornal sem disputar a tela | — | 🔍 Em avaliação |
| 7 | [**F445**](#f445) | Feature | Gestora que compra com margem e vende a descoberto | [F447](#f447) | 🔍 Em avaliação |

### 5.3 — Jogo pela internet e servidor (M27)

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
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | N41 | — | 1 | 🔍 Em avaliação |
| [**F284**](#f284) | Feature | Ministério para o partido da base | N34 | — | 0 | ⏳ Pendente |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | — | 0 | 🔍 Em avaliação |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | 0 | 🔍 Em avaliação |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | 0 | 🔍 Em avaliação |
| [**F452**](#f452) | Feature | Expansão Vida e profissão, em qualquer tipo de partida | N23, N41 | — | 0 | 🔍 Em avaliação |
| [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar | N23, N41 | [F447](#f447) | 0 | 🔍 Em avaliação |
| [**F454**](#f454) | Feature | Expansão Empresas: criar uma empresa que produz de verdade | N23, N41 | [F455](#f455) | 0 | 🔍 Em avaliação |
| [**F456**](#f456) | Feature | Opções e futuros | N43, N41 | — | 0 | 🔍 Em avaliação |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F225**](#f225) | Docs | Conceitos de economia real na docs e nomeados na tela | M28 · 5.1 · 36º | 0 | Alto | Bom | ⏳ |
| [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | M28 · 5.1 · 37º | 1 | Médio | Bom | ⏳ |
| [**F446**](#f446) | Melhoria | Cota de gestora que oscila todo dia | M30 · 5.2 · 1º | 5 | Médio | Bom | ⏳ |
| [**F450**](#f450) | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | M30 · 5.2 · 5º | 0 | Baixo | Excelente | ⏳ |
| [**F451**](#f451) | Melhoria | Resultado da eleição e jornal sem disputar a tela | M30 · 5.2 · 6º | 0 | — | — | 🔍 |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.3 · 1º | 2 | — | — | 🔍 |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.3 · 4º | 0 | Baixo | Bom | ⏳ |
| [**F56**](#f56) | Feature | Novidades no app | M27 · 5.3 · 5º | 0 | Baixo | Bom | ⏳ |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.3 · 6º | 0 | Baixo | Bom | ⏳ |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | — | 1 | — | — | 🔍 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | 0 | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | 0 | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | 0 | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | 0 | — | — | 🔍 |
| [**F452**](#f452) | Feature | Expansão Vida e profissão, em qualquer tipo de partida | — | 0 | — | — | 🔍 |
| [**F456**](#f456) | Feature | Opções e futuros | — | 0 | — | — | 🔍 |

---

## ⏳ Pendente

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F6** | Feature | Link de convite pela internet no lobby | N2 | — | M27 · 5.3 | [F5](#f5) | Médio | Médio | Alto | Bom |
| **F56** | Feature | Novidades no app | N14 | — | M27 · 5.3 | — | Baixo | Baixo | Médio | Bom |
| **F60** | Feature | Modo servidor dedicado (--headless) | — | — | M27 · 5.3 | — | Baixo | Baixo | Baixo | Bom |
| **F81** | Manutenção | CORS restrito à mesma origem | — | — | M27 · 5.3 | [F6](#f6) | Baixo | Médio | Baixo | Médio |
| **F139** | Docs | Demonstração regravada com o jogo de hoje | N25 | — | M28 · 5.1 | — | Médio | Baixo | Alto | Bom |
| **F141** | Docs | README com as features de hoje | N25 | — | M28 · 5.1 | [F139](#f139) | Baixo | Baixo | Alto | Excelente |
| **F225** | Docs | Conceitos de economia real na docs e nomeados na tela | N41, N25 | D21, D27, D29 | M28 · 5.1 | [F140](#f140) | Alto | Baixo | Alto | Bom |
| **F284** | Feature | Ministério para o partido da base | N34 | — | — | — | Alto | Médio | Médio | Médio |
| **F395** | Docs | README e docs revisados depois do jogo pela internet | N25 | — | M27 · 5.3 | — | Baixo | Baixo | Médio | Bom |
| **F446** | Melhoria | Cota de gestora que oscila todo dia | N23 | — | M30 · 5.2 | — | Médio | Médio | Alto | Bom |
| **F450** | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | N4 | — | M30 · 5.2 | — | Baixo | Baixo | Médio | Excelente |

<a id="f6"></a>
**F6 — Link de convite pela internet no lobby.** Origem: #77. Implementa o provider escolhido na F5 como subclasse de `TunnelProvider` (`start`/`stop`/`get_public_url`, a mesma interface do `lan_provider`), selecionável em `[server] provider` do TOML. O link copiável que o lobby já mostra para LAN passa a mostrar a URL pública quando o túnel está ativo. Abrir para a internet exige fechar antes a tomada do host: hoje ser host é ter o nickname do `config.toml`, e com o host desconectado qualquer jogador assume esse nickname por `/api/user/claim` e passa a poder parar a partida e apagar partidas salvas. O app gera um segredo a cada abertura e abre o navegador do host com ele; o servidor reconhece como host só a sessão que apresentou o segredo, e `/api/user/claim` recusa o nickname do host. O endereço de origem não distingue o host, porque num túnel o tráfego de fora costuma chegar ao servidor pela própria máquina. Gatilho: F5 concluída.
**Aceite:** um amigo fora da rede local entra na partida só abrindo o link, sem instalar nada; com o host desconectado, nenhum outro jogador consegue virar host.

<a id="f56"></a>
**F56 — Novidades no app.** Serve N14. Como as notas de patch de um jogo: o `CHANGELOG.md` da F51 vai junto no executável, o backend o serve com a versão, e o lobby mostra as novidades da versão atual. Na primeira abertura depois de atualizar, o card ou o selo de novidades fica em destaque até ser aberto (o navegador guarda a última versão vista); aberto, mostra "O que há de novo na versão X" e dá acesso ao histórico inteiro. O lugar exato no lobby, que já está cheio, sai de uma iteração no Claude Design antes de implementar.

<a id="f60"></a>
**F60 — Modo servidor dedicado (`--headless`).** O mesmo executável, sem o navegador: para rodar numa VPS ou num PC ligado direto, sem ninguém jogando nele. `--headless` na linha de comando, ou `[server] headless = true` no `config.toml`, pula o `webbrowser.open` do `main.py`, que hoje roda sempre que o app é o executável, e imprime no terminal os endereços para entrar (o da rede local e, com a F6, o do túnel). O administrador é quem entra com o apelido de `[host] nickname`, que é como o host é definido hoje (`routes/simulation.py`). Como a recuperação de login é por apelido, num servidor exposto à internet qualquer um que digite esse apelido viraria o host; por isso, no modo servidor, o `config.toml` ganha `[host] pin`, e o login com o apelido do host só passa com ele. Serve a quem quer deixar uma sala aberta para os amigos entrarem quando quiserem, sem depender de o host estar com o computador ligado jogando.

<a id="f81"></a>
**F81 — CORS restrito à mesma origem.** O backend libera CORS para qualquer origem com credenciais (`allow_origins=["*"]` e `allow_credentials=True` no FastAPI, `cors_allowed_origins="*"` no Socket.IO). Não é necessário: o front é servido pelo próprio backend e, no `pnpm dev`, chega pelo proxy do Vite. Hoje o que protege o jogador de um site malicioso aberto durante a partida é o cookie `client_id` com `SameSite=Lax`, que o navegador não manda em requisição de outro site; o CORS liberado só deixa outro site ler as rotas que não pedem identidade. (1) Sai o `CORSMiddleware` de `main.py`. (2) O Socket.IO fica com `cors_allowed_origins` na mesma origem, mais `http://localhost:5173` quando o modo debug estiver ligado: o proxy do Vite troca o `Host` (`changeOrigin: true`) mas mantém o `Origin` do Vite, e o Socket.IO recusaria a conexão em dev sem essa exceção. (3) Teste manual antes de fechar: jogo pelo `localhost`, por outro computador da LAN pelo IP e pelo `pnpm dev`. Gatilho: junto com o link de convite pela internet, quando o servidor passa a ficar exposto fora da LAN.

<a id="f139"></a>
**F139 — Demonstração regravada com o jogo de hoje.** Serve N25; retrabalho da F47 e da F48. A última publicação do branch `demo` é de 2026-10-21, e de lá para cá entraram dezenas de features que a demonstração não mostra: modo automático com estratégias e bots na sala, backtest, crédito, governo e eleição, cripto, indicadores técnicos e dicas de análise técnica, presets e linha do tempo do período no lobby, compra a mercado por valor na boleta, a janela "Como jogar". Plano: (1) **Inventário:** cruzar o `git log` de `frontend/src` desde a última publicação com as cenas de `scripts/demo/script.py` (lobby, ações, renda fixa, tempo, estatísticas, fechamento) e as screenshots de `docs/static/demo/screens/`, listando cena por cena o que mudou na tela e o que não tem imagem. (2) **Cenas que mudaram:** o lobby passa pelo preset e pela linha do tempo; a cena de ações usa a compra por valor e mostra o gráfico com um indicador ligado. (3) **Cenas novas:** uma do modo automático (escolher a estratégia e ver o bot negociar) e screenshots de crédito, governo, análise técnica, backtest e "Como jogar"; o banco-base da demo ganha o que essas telas precisarem (um ativo cripto, os indicadores do governo). (4) **Página das imagens:** cada screenshot nova ganha o nome que a página dos docs vai usar, e a lista de screenshots esperadas fica no próprio roteiro, para a reorganização da docs (F140) pedir imagem acrescentando uma linha. (5) `pnpm demo` e `pnpm demo publish`. Gatilho: agora; destrava o README (F141). **Decidido em 22/12/2026:** (a) **imagens:** todas as que o jogo alcança sozinho, cerca de 34 das 36 pedidas pela documentação; ficam fora a fusão de gestoras em assembleia e o backtest consolidado. (b) **GIFs:** os 6 de hoje regravados, com o mesmo nome, e 3 cenas novas (automático com Momentum, governo e backtest). (c) O README é vitrine: mostra só as 4 ou 5 cenas mais fortes, escolhidas depois da gravação, com texto curto e links para a documentação.

<a id="f141"></a>
**F141 — README com as features de hoje.** Serve N25; retrabalho da F48. O README lista o que o jogo fazia em 2026-10-21 e termina em "Estratégias automáticas: em breve", que já existe. Plano: (1) "O que ele faz" ganha modo automático com estratégias e bots, crédito, governo e eleição, cripto e análise técnica, cada um com uma frase e a imagem da demonstração regravada (F139); as seções com GIF ficam nas quatro ou cinco mais fortes, e o resto vai para "E também", que deixa de ter item "em breve". (2) O parágrafo de abertura e os tipos de partida conferidos contra o lobby de hoje (presets, período). (3) Os links para os docs apontam para as páginas da reorganização (F140) quando ela tiver mudado os caminhos. (4) A intro dos docs repete a mesma lista, e as duas mudam juntas. Gatilho: F139 publicada.

<a id="f225"></a>
**F225 — Conceitos de economia real na docs e nomeados na tela.** Serve N41 e N25; condicionado por D21, D27 e D29. **Para quem:** quem joga e quer entender por que a economia da partida reagiu como reagiu, e quem lê a docs sem jogar. **O que cobre:** uma página por conceito na categoria de explicação que a reorganização da docs cria: juro real e juro real neutro, curva IS, lei de Okun, curva de Phillips, princípio de Taylor e a reação do Banco Central, defasagem da política monetária, meta de inflação e tolerância, credibilidade e expectativas, prêmio de risco, dinâmica da dívida (r − g) e espiral da dívida, primário que estabiliza a dívida e dominância fiscal. Cada página diz o que o conceito mede, um exemplo numérico, o que é valor bom e ruim, a fonte (relatório do Banco Central, artigo ou livro-texto) e como o jogo o implementa, com a fórmula e os coeficientes: é o lugar único dos números do modelo (D21), e a seção de economia interligada de `docs/docs/como-usar/governo.md` passa a apontar para as páginas. Cada página fecha com o que o jogo simplifica em relação à economia real, e uma página própria reúne as simplificações do modelo inteiro: as defasagens comprimidas, os coeficientes fixos em todas as épocas, o Banco Central que reage só à inflação (e não ao hiato do PIB) e o câmbio representado pelo prêmio de risco enquanto o dólar não entra na partida. O conteúdo parte dos conceitos e das explicações do [EconomicStatistics](https://github.com/LiloMarino/EconomicStatistics) (`frontend/shared/concepts/concepts.tsx` e `frontend/features/explainers/`), adaptado ao que o jogo faz, e as fórmulas entram com KaTeX no Docusaurus (`remark-math` e `rehype-katex`). **Na tela:** onde um texto do jogo cita um conceito ("segue o princípio de Taylor"), o nome dele vem com o sublinhado pontilhado do app e o cursor de interrogação, o mesmo `HoverCardTrigger term` de `frontend/shared/components/ui/hover-card.tsx` que o nome do padrão de candle usa no desafio. Passar o mouse ou focar abre um cartão no molde de `pattern-hint.tsx`, com três blocos. Primeiro, o nome e uma frase do que o conceito é, sem fórmula. Depois, "Na partida agora": o conceito aplicado ao estado da partida, como "IPCA 6,2% contra meta de 3,0%: o Copom tende a subir a SELIC na próxima reunião". Por fim, o "Saiba mais" para a página da docs. Os dois primeiros funcionam sem rede, e só o link depende dela. **Mecanismo:** um componente `ConceptTerm` em `frontend/shared/components/` e um catálogo dos conceitos em `frontend/shared/lib/` (chave, nome, frase e caminho da página da docs). Cada tela que cita o conceito passa o trecho da partida que o cartão lê, já resolvido pela tela, e o "Na partida agora" é montado a partir desse trecho. No mesmo bloco de texto, só a primeira menção ao conceito leva o sublinhado. Um teste confere que o caminho de cada conceito do catálogo existe em `docs/docs/`. Os pontos de partida são o painel da Economia (cada parcela leva o nome do conceito), a decisão do Copom, o prêmio de risco do Tesouro e o card da dívida. **Onde mora:** `docs/docs/`, na categoria de explicação. **Com os tópicos de conceito:** o cartão do termo leva ao tópico do Como jogar quando o conceito tiver um (D27), e os tópicos do governo e da economia (F415) apontam o "Saiba mais" para as páginas daqui. **Fonte e data-base:** cada página fecha com a seção "Referências", com a fonte e o dia em que o texto foi conferido (D29). As páginas de explicação que já existem e imitam uma regra real sem citá-la ganham a mesma seção neste card: `gestoras.md`, `renda-fixa-e-tesouro.md`, `profissoes.md` e `preco-e-ofertas.md`, em `docs/docs/como-funciona/`, e o FGC em `docs/docs/como-usar/renda-fixa.md`. **Gatilho:** depois da reorganização da docs.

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

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F5** | Spike | Spike: provider de túnel pela internet | N2 | — | M27 · 5.3 | — | Escolhe o provider da F6 |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | — | — | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | — | — | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | — | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |
| **F445** | Feature | Gestora que compra com margem e vende a descoberto | N43, N33 | D29 | M30 · 5.2 | [F447](#f447) | Escolher a parte mínima das cotas de quem administra, o que o cotista vê do risco, o que acontece com patrimônio negativo e se alvo e proteção entram |
| **F447** | Melhoria | Dinheiro dos investidores com limite na emissão de cotas | N23 | — | M30 · 5.2 | [F446](#f446) | Calibrar o tamanho inicial do bolso, e escolher a medida do PIB que ele segue, a divisão entre gestoras e a regra da partida salva |
| **F448** | Melhoria | Taxa e distribuição que pesam na escolha do cotista | N23 | — | M30 · 5.2 | [F447](#f447) | Escolher o peso da taxa e da distribuição contra o desempenho e como o dinheiro se divide entre os públicos de renda e de crescimento |
| **F449** | Melhoria | Bots compram cota de gestora pelas regras de escolha de ações | N8, N23 | — | M30 · 5.2 | [F446](#f446) | Escolher a liquidez mínima, como tratar a distribuição que sai do próprio caixa e se a cota entra por padrão |
| **F451** | Melhoria | Resultado da eleição e jornal sem disputar a tela | N15, N31 | — | M30 · 5.2 | — | Desenhar as duas variantes pela impeccable e escolher entre o resultado como edição extra e o jornal depois do diálogo |
| **F452** | Feature | Expansão Vida e profissão, em qualquer tipo de partida | N23, N41 | D23 | — | — | Escolher o que acontece com quem fica sem dinheiro sem meta, como a nota e o ranking tratam salários diferentes e os valores padrão |
| **F453** | Feature | Expansão Banco: fundar um banco, captar e emprestar | N23, N41 | D29 | — | [F447](#f447) | Escolher as decisões do mês, quem pega emprestado, como o banco começa e como os bancões do jogo entram no ranking |
| **F454** | Feature | Expansão Empresas: criar uma empresa que produz de verdade | N23, N41 | — | — | [F455](#f455) | Achar a menor versão que já é divertida: setores, decisões por trimestre e o que faz uma empresa vender mais que a outra |
| **F455** | Feature | Crédito privado: debêntures das empresas da bolsa | N41 | D29 | — | — | Escolher de onde sai a nota de risco, como funciona o calote e como tratá-lo no backtest e com empresas reais |
| **F456** | Feature | Opções e futuros | N43, N41 | — | — | — | Escolher o formato (opção da sala ou expansão), como se forma o preço e o que entra primeiro |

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

<a id="f445"></a>
**F445 — Gestora que compra com margem e vende a descoberto.** Serve N43 e N33; condicionado por D29. Depende do dinheiro dos investidores com limite (F447), porque alavancar sobre um caixa que cresce sem limite só amplia o ciclo das emissões. Pedido do uso: operando a gestora, fez falta apostar na queda e comprar com dinheiro da corretora. Hoje as duas operações são só da conta pessoal, e na boleta da gestora o campo some sem explicação; a gestora só se endivida pelo empréstimo comum, em nome dela.

**O que já existe.** O livro das operações alavancadas (`LeverageDesk`, `backend/features/variable_income/leverage.py`) é por conta, e o patrimônio da gestora já soma posição vendida, garantia e empréstimo da margem (`_equity_term`, `simulation_engine.py`): a cota refletiria a operação sem conta nova.

**O que muda.**
- **Tipo da gestora:** escolhido na fundação, ele limita quanto do patrimônio pode ficar preso em garantia: conservadora até 20%, ações até 40% e multimercado até 70%. A operação abre com 50% de garantia, então 70% sustentam uma posição de até 1,4 vez o patrimônio. Trocar o tipo depois passa pela assembleia.
- **Dinheiro próprio em jogo:** para alavancar, quem administra precisa ter uma parte mínima das cotas, porque a taxa de performance premia a alta e a perda é dividida com os cotistas.
- **Quem opera:** o gestor principal e o co-gestor.
- **Recusas:** `_ensure_can_leverage` (`simulation.py`) deixa passar a gestora dentro do limite, e a boleta (`canLeverage`, `order-ticket.tsx`) mostra o campo e o quanto do limite está em uso.
- **Custo, chamada de margem e corte:** o custo diário e a chamada percorrem `_participants()`, que tem só pessoas e bots. Sem incluir as gestoras, a operação delas não pagaria aluguel nem juro e nunca seria cortada. É a parte obrigatória do card.
- **Quem recebe o aviso:** a chamada de margem da gestora vai para quem a administra.
- **Documentação:** as páginas de estratégias, da carteira e do catálogo de estratégias dizem que a gestora não alavanca. A página da gestora ganha os limites com a fonte e a data-base: o art. 73 do [Anexo Normativo I da Resolução CVM 175](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/100/resol175consolid_Anexo01.pdf), que limita a garantia do fundo a 20%, 40% ou 70% do patrimônio conforme o tipo.

**Em aberto.**
- **A parte mínima das cotas** de quem administra. Sai da calibragem.
- **O que o cotista vê.** Proposta: na página da gestora, o tipo, o limite e quanto dele está em uso, antes de comprar a cota.
- **Patrimônio negativo.** Uma alta forte contra a venda a descoberto pode custar mais do que a gestora tem. Falta decidir se a gestora fecha com a cota a zero e quem absorve o resto.
- **Alvo e proteção na ordem de entrada:** hoje também só da conta pessoal; entra junto ou fica de fora.
- **As gestoras já fundadas** numa partida salva. Proposta: nascem conservadoras.
- **Fora da proposta:** o Fundo Soberano, que é dinheiro público, e a estratégia automática da gestora.

<a id="f447"></a>
**F447 — Dinheiro dos investidores com limite na emissão de cotas.** Serve N23. Depende da cota que oscila todo dia (F446), porque a média dos fechamentos só dilui uma compra manipulada quando o preço volta à referência. Do playtest de 23/12: dá para ganhar a partida em poucos anos repetindo a emissão de cotas.

**Como o ciclo funciona.** Quem administra funda a gestora, aplica em renda fixa, compra as cotas que sobraram para criar ágio, emite de novo e repete. Cada regra funciona como foi escrita; juntas, elas criam dinheiro:
- O formador compra a sobra da emissão com caixa sintético, sem limite (`_maker_buys_leftover` em `backend/features/funds/fund_book.py`, `subscribe_maker` em `backend/core/maker_account.py`).
- O quanto ele compra vem do maior entre o desempenho e o ágio (`maker_attractiveness`), e o ágio vem do último negócio, de qualquer tamanho e idade.
- Cada emissão pode dobrar as cotas (`ISSUANCE_LIMIT`), sem intervalo entre elas, e as taxas incidem sobre todas as cotas.

**Medido em duas partidas:** uma gestora foi de R$ 40 mil a R$ 1,7 bilhão em seis anos, com 20 emissões, R$ 1,485 bilhão vindo do formador e 99,9% das cotas nas mãos dele. Na outra, cerca de R$ 22 mil em cotas compradas pelo fundador seguraram um ágio de 19,5% por quatro meses, e a emissão seguinte vendeu R$ 999 mil ao formador.

**Decidido.**
- **Um bolso finito, comum a todas as gestoras.** É o dinheiro dos investidores de fora da sala. Cada compra do formador tira do bolso, cada venda devolve, e bolso vazio é emissão que não vende. O modelo é o [Realistic Money Supply](https://www.capitalismlab.com/banking-dlc/realistic-money-supply/) do Capitalism Lab.
- **O tamanho acompanha a sala:** começa proporcional ao dinheiro dos participantes e cresce com o PIB.
- **Aparece na tela:** quanto há no bolso e quanto está livre, antes de emitir.
- **Regra do lobby, ligada por padrão.** Desligada, o formador compra sem limite, como hoje.
- **O ágio que conta na emissão é a média simples dos fechamentos dos últimos 20 pregões**, com o bolso ligado ou desligado: um dia manipulado pesa 1/20. A média ponderada por quantidade (`ranking_price`) não serve aqui, porque numa cota quase sem negócio a compra do fundador é a janela inteira.

**O que isso revê:** o ágio da emissão pelo fechamento anterior ao anúncio e a compra da sobra sem limite, escolhidos quando a emissão ganhou compradores automáticos.

**Em aberto.**
- **O múltiplo inicial.** Proposta: R$ 2 no bolso para cada R$ 1 de caixa inicial da sala. Quatro jogadores com R$ 10 mil dariam R$ 80 mil. O risco a medir é travar a gestora honesta.
- **A medida do PIB.** Proposta: o crescimento nominal do mês, com um máximo por ano, para uma disparada da economia não encher o bolso.
- **Como as gestoras disputam o bolso** quando duas emissões fecham no mesmo dia. Proposta: dividir pela atratividade de cada uma.
- **Partida salva antes da regra.** Proposta: continua com ela desligada.

**Aceite:** a receita repetida na partida de teste, com o antes e o depois de duas medidas: a parte do patrimônio da gestora que veio do formador e o que o fundador recebeu em taxas. Uma gestora que só investe bem, sem o ciclo, ainda vende as primeiras emissões.

<a id="f448"></a>
**F448 — Taxa e distribuição que pesam na escolha do cotista.** Serve N23. Depende do dinheiro dos investidores com limite (F447): com dinheiro infinito, ninguém precisa escolher entre duas gestoras. Do playtest de 23/12: cobrar menos ou distribuir mais não dá vantagem nenhuma sobre a gestora concorrente.

**Hoje.** Quem compra cota sozinho (o formador na sobra da emissão e os bots da estratégia "Cotas de gestoras", `backend/features/strategy/fund_quotas.py`) olha só o desempenho contra o CDI e o ágio. A taxa entra de lado, porque reduz o rendimento: 1 ponto a mais por ano tira cerca de meio ponto na janela de 126 pregões. A distribuição é neutra, porque o desempenho soma o que foi distribuído.

**A ideia: dois públicos, cada um com a sua parte do dinheiro dos investidores.**
- **Renda:** prefere a gestora que distribui bem e com regularidade, como quem compra fundo imobiliário.
- **Crescimento:** prefere taxa baixa e lucro reinvestido, como quem compra um ETF.

Duas gestoras passam a conviver ganhando públicos diferentes, e a taxa e a distribuição viram escolha de estratégia. A tela da gestora diz qual público ela atrai e o que a afasta do outro.

**Em aberto.**
- **O peso da taxa e da distribuição contra o desempenho.** Uma gestora barata que perde do CDI não deveria ganhar de uma cara que rende bem.
- **A divisão do dinheiro entre os dois públicos**, fixa ou mudando com a SELIC.
- **Os bots cotistas:** cada um segue um dos públicos, ou todos pesam os dois critérios.
- **A distribuição sustentável:** distribuir o próprio caixa esvazia a gestora e não deveria atrair o público de renda por muito tempo.

**Aceite:** na partida de teste, duas gestoras com o mesmo desempenho e taxas diferentes captam valores claramente diferentes do público de crescimento, e o mesmo vale para a distribuição no público de renda.

<a id="f449"></a>
**F449 — Bots compram cota de gestora pelas regras de escolha de ações.** Serve N8 e N23. Depende da cota que oscila todo dia (F446): com o preço parado, a cota ganharia sempre a regra da menor oscilação. Do playtest de 23/12: uma gestora que paga bons dividendos deveria atrair quem segue a regra do maior dividendo.

**Hoje.** As regras que escolhem ativos sozinhas (maior dividendo, maior alta, menor oscilação, mais negociadas e uma por setor) olham só ações: `_measure`, em `backend/features/strategy/asset_ranking.py`, pula o que não é `AssetClass.STOCK`. A cota é `AssetClass.FUND`, então só os bots da estratégia "Cotas de gestoras" a compram. A estatal fundada na partida já entra, porque nasce como ação.

**O que muda.**
- As regras passam a medir também a cota listada, e a distribuição da gestora conta como provento no `trailing_per_share` (`backend/features/variable_income/dividends.py`), que hoje não a enxerga.
- A estratégia automática de uma gestora continua sem comprar cota de outra gestora.

**Em aberto.**
- **Liquidez mínima** para entrar na lista, para o bot não ficar preso numa cota que ninguém negocia.
- **Distribuição inflada:** distribuir o próprio caixa sobe o dividendo dos últimos 12 meses e atrai compradores. Falta escolher entre contar só o que saiu do lucro e deixar o mercado aprender com a queda da cota.
- **Entrada por padrão ou por escolha:** a cota entra em toda regra, ou a regra ganha a opção "incluir cotas de gestoras".
- **O backtest**, que roda sem gestoras, dá o mesmo resultado de hoje.

<a id="f451"></a>
**F451 — Resultado da eleição e jornal sem disputar a tela.** Serve N15 e N31. Do playtest de 23/12: o diálogo do resultado é pequeno e centralizado, e o jornal da eleição sai por baixo dele, então ninguém lê.

**Hoje.** No mesmo instante aparecem três avisos da mesma notícia: o toast (`government-notifications.tsx`), a janela "Edição extra" do jornal (`frontend/features/news/components/news-window.tsx`, que some em 8 segundos) e o diálogo com a partida pausada (`round-result-dialog.tsx`). O impeachment tem o mesmo conflito, com o `ImpeachmentDialog`.

**Primeira etapa: desenho.** A impeccable desenha num HTML local, com o "Hoje" ao lado, em 1920 e conferido em 1366×768, duas variantes:
- **Fundida:** o resultado é a edição extra. O diálogo largo, de cerca de 1.000 px, traz a manchete no topo e o placar e o mapa em duas colunas.
- **Em sequência:** o diálogo largo mostra só o resultado, e o jornal abre quando ele fecha, com a manchete guardada no histórico.

A tela só muda depois da escolha entre as duas. Em qualquer uma, a manchete fica no histórico do jornal, e o toast deixa de repetir o que o diálogo já mostra.

**Em aberto.** A variante, o que o 1º turno mostra de diferente do 2º, e se o impeachment segue a mesma forma.

<a id="f452"></a>
**F452 — Expansão Vida e profissão, em qualquer tipo de partida.** Serve N23 e N41; condicionado por D23. Do playtest de 23/12: jogar com profissão exige a meta de viver de renda, e a meta acaba a partida cedo demais.

**Hoje.** A profissão só existe no tipo "Viver de renda" (`uses_professions`, `backend/core/dto/simulation.py`), e o orçamento de vida só é montado nele (`LifeBudget`, em `backend/features/simulation/simulation.py`). As outras partidas têm um aporte mensal fixo.

**Decidido.**
- **Tudo da vida mora na expansão:** salário, despesas, imprevistos, profissões e a vitória "Viver de renda", que passa a exigi-la, como a vitória política exige Governo & Política.
- **Liga em qualquer tipo de partida**, inclusive sem meta. Ligada, o salário menos a despesa toma o lugar do aporte mensal; desligada, fica o aporte fixo.
- **Mesmo salário para todos** continua como opção, dentro da expansão.

**Onde mexe.** Campo no DTO e no banco, com as partidas "Viver de renda" salvas convertidas para a expansão ligada; validação no molde de `validate_government`; `Expansion` (`backend/core/professions.py`); `EXPANSION_NAMES` (`backend/features/strategy/registry.py`); `frontend/shared/lib/expansions.ts`; o cartão das regras no lobby; e a barra lateral. O orçamento de vida deixa de pressupor uma meta, e as cerca de 40 leituras de `uses_professions` passam a olhar a expansão.

**Em aberto.**
- **O que acontece com quem fica sem dinheiro** numa partida sem meta.
- **A nota da partida e o ranking** com salários diferentes: o patrimônio puro premia a profissão que ganha mais no prazo da partida.
- **Os valores padrão** de salário e despesa fora do "Viver de renda".
- **A combinação com a corrida à meta e com equipes.**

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

<a id="f456"></a>
**F456 — Opções e futuros.** Serve N43 e N41. Ideia do playtest de 23/12: os dois instrumentos que faltam para operar como numa corretora completa.

**A ideia.**
- **Opção:** paga-se um valor pequeno pelo direito de comprar (call) ou vender (put) uma ação a um preço combinado até uma data. Serve de seguro: com a ação a R$ 100, uma put de R$ 95 que custa R$ 2 limita a perda a R$ 7 por ação, por mais que ela caia.
- **Futuro:** um contrato que trava hoje o preço de uma data adiante, com o ganho ou a perda acertado todo dia na conta. Serve para se proteger da bolsa ou do dólar, ou para apostar com pouco dinheiro.

O alvo e proteção, a margem e a venda a descoberto continuam no jogo base.

**Em aberto.**
- **O formato.** Dois instrumentos são pouco conteúdo ao lado de Governo & Política e Gestoras. Proposta: uma opção nas regras da sala, e não uma expansão.
- **O preço da opção:** Black-Scholes com a oscilação medida da ação, sem histórico real de opções na base.
- **Quem está do outro lado:** o formador de mercado, sempre.
- **O que entra primeiro:** a compra de call e put tem perda limitada ao que se pagou; vender opção e operar futuro exigem garantia e chamada de margem.
- **Como ensinar** a um leigo, com um tópico próprio no Como jogar.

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
| **F123** | Melhoria | Redesenhar o aviso de conquista desbloqueada | N22, N15 | — | M28 · 5.1 |
| **F131** | Feature | Catálogo de padrões de vela | N19 | — | M28 · 5.1 |
| **F133** | Feature | Tópicos de conceitos do Como jogar | N25 | D21, D27 | M28 · 5.1 |
| **F140** | Docs | Docs reorganizada por tipo de leitor | N25 | D21 | M28 · 5.1 |
| **F158** | Melhoria | Animações do Como jogar revistas | N25 | — | M28 · 5.1 |
| **F159** | Feature | Rodada de novas conquistas e revisão das existentes | N22 | D1 | M28 · 5.1 |
| **F193** | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | N25, N19 | D21, D27 | M28 · 5.1 |
| **F227** | Feature | Intensidade do efeito do governo | N41, N34 | D20 | M28 · 5.1 |
| **F410** | Melhoria | ⓘ em dois gestos: o mouse mostra a dica, o clique abre o Como jogar | N25 | D27, D21 | M28 · 5.1 |
| **F411** | Feature | Tópicos de conceito da boleta e da renda variável | N25, N19 | D27, D21 | M28 · 5.1 |
| **F412** | Feature | Tópicos de conceito das estatísticas e do backtest | N25 | D27, D21 | M28 · 5.1 |
| **F413** | Feature | Tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos | N25 | D27, D21 | M28 · 5.1 |
| **F415** | Feature | Tópicos de conceito do governo, da eleição e da economia | N25, N41 | D27, D21 | M28 · 5.1 |
| **F416** | Feature | Tópicos de conceito da profissão | N25 | D27, D21 | M28 · 5.1 |
| **F417** | Docs | Versão da docs por versão do jogo | N25 | D21 | M28 · 5.1 |
| **F419** | Feature | Tópico "Aplicar em renda fixa" do Como jogar | N25 | D21, D28 | M28 · 5.1 |
| **F421** | Feature | Tópico "Pegar crédito" do Como jogar | N25 | D21, D28 | M28 · 5.1 |
| **F422** | Feature | Partida guiada: tutoriais jogáveis com roteiro gravado | N25 | D21, D27, D28 | M28 · 5.1 |
| **F423** | Feature | Tópicos de conceito dos fundamentos de investir | N25 | D27, D28 | M28 · 5.1 |
| **F424** | Correção | Cursor reto e digitação no passo certo nos passo a passo do Como jogar | N25 | — | M28 · 5.1 |
| **F425** | Melhoria | Lista do Como jogar em trilhas | N25 | D28 | M28 · 5.1 |
| **F426** | Feature | Ordem a mercado e limitada como conceito, e o passo a passo da limitada | N25, N19 | D27, D28 | M28 · 5.1 |
| **F427** | Melhoria | Médias móveis em dois tópicos: o que é e como ler | N25, N19 | D27, D28 | M28 · 5.1 |
| **F428** | Correção | Chamada de margem vende ao preço da abertura | N33, N43 | — | M28 · 5.1 |
| **F429** | Melhoria | Nota de risco conta a margem e a venda a descoberto como dívida | N33 | — | M28 · 5.1 |
| **F430** | Feature | Trilha "Operar alavancado" do Como jogar | N25, N33 | D27, D28 | M28 · 5.1 |
| **F431** | Correção | Correções do playtest de 21/12: sorteio pela nota, formulário do gasto, juros compostos e cenas do Como jogar | N25, N15, N34 | — | M28 · 5.1 |
| **F432** | Spike | Varredura das animações do Como jogar | N25 | — | M28 · 5.1 |
| **F433** | Spike | Skill de animação para o Como jogar: pesquisa e teste com e sem | N25 | — | M28 · 5.1 |
| **F434** | Melhoria | "Bom e ruim" com o bom separado do ruim | N25, N15 | — | M28 · 5.1 |
| **F435** | Melhoria | Animações dos Fundamentos refeitas pela impeccable | N25 | — | M28 · 5.1 |
| **F436** | Melhoria | Animações da Renda variável refeitas pela impeccable | N25, N19 | — | M28 · 5.1 |
| **F437** | Melhoria | Animações da Renda fixa e do Tesouro refeitas pela impeccable | N25 | — | M28 · 5.1 |
| **F438** | Feature | Alíquota própria do setor, de 0% ao teto, numa régua só | N34, N15 | — | M28 · 5.1 |
| **F439** | Melhoria | Animações de Fundos e gestoras refeitas pela impeccable | N25 | — | M28 · 5.1 |
| **F440** | Melhoria | Animações da Análise refeitas pela impeccable | N25 | — | M28 · 5.1 |
| **F441** | Melhoria | Animações do Crédito refeitas pela impeccable | N25 | — | M28 · 5.1 |
| **F442** | Melhoria | Animações de Governo e economia refeitas pela impeccable | N25 | — | M28 · 5.1 |
| **F443** | Melhoria | Animações de Sua profissão refeitas pela impeccable | N25 | — | M28 · 5.1 |
| **F444** | Docs | Visual da docs com a identidade do jogo | N25 | D21 | M28 · 5.1 |

<a id="f123"></a>
**F123 — Redesenhar o aviso de conquista desbloqueada.** Hoje o aviso (`achievement-toast.tsx`, aberto com `toast.custom` do sonner) é um cartão escuro de 380 px com uma faixa amarela de 3 px à esquerda, o ícone, o rótulo amarelo em maiúsculas ("Conquista desbloqueada"), o nome e a descrição; quando várias saem no mesmo dia, vira uma lista com "Ver todas". **Decidido em 21/12/2026:** no desenho da skill impeccable (`.claude/trabalho/desenho-aviso-conquista/index.html`, variante 4 "Selo com a cor da categoria", fotos em `index.html?foto=1&v=4&estado=<uma|duas|cinco|secreta|meta>&w=<1920|1366>&h=<1080|768>`, mais `&anim=1` para a entrada). A crítica do aviso atual deu 14 de 28 nas heurísticas: o aviso de recompensa está vestido de aviso de sistema (mesmo cartão navy, mesmo amarelo do alerta, rótulo em caixa alta acima do nome), some na pilha de compras e vendas no ritmo rápido e não leva a lugar nenhum. As outras variantes ficaram de fora: o cartão escuro com selo (com a barra de ouro recusada e as duas versões de quadrado com poço) continuava se misturando na pilha, o cartão claro destoava do tema e o compacto ficou discreto demais. O aviso passa a ser assim:

- **Lugar e entrada:** no alto, no centro da área de conteúdo, longe dos avisos de sistema do canto inferior direito; desce 18 px em 450 ms, e o anel do selo se enche de 200 a 900 ms e "carimba". Com movimento reduzido no sistema, só aparece.
- **Uma conquista:** cartão de 440 px com um selo redondo de 64 px que sobressai à esquerda, com o anel e o ícone na cor da categoria; o nome como título, a descrição embaixo e, no rodapé, a categoria em etiqueta colorida, "Conquista desbloqueada" e "Ver conquista ›".
- **Várias:** até 4 selos sobrepostos, cada um na cor da sua categoria, o título "N conquistas desbloqueadas", os 3 primeiros nomes e "e mais N", as etiquetas das categorias presentes e "Ver as duas" ou "Ver as N".
- **Secreta revelada:** entra com o cadeado, que vira para o ícone verdadeiro, e o rodapé diz "Conquista secreta revelada".
- **Com meta:** barra cheia com o valor da meta dos dois lados ("R$ 1 mi de R$ 1 mi").
- **Cores das categorias:** Primeiros passos verde-água, Patrimônio dourado, Mercado azul, Partida lilás e Secretas rosa.

Regras decididas na sessão:

- Todo aviso leva à página de Conquistas pelo "Ver".
- O aviso fica 10 s na tela e tem um X para fechar antes.
- O servidor manda no aviso a categoria de cada conquista e, quando ela tem, a meta alcançada.
- O "Ver" leva às conquistas daquele aviso: a página rola até a primeira e acende um anel dourado de 1,5 s em cada uma delas.
- Comando no console de debug para desbloquear uma conquista de um jogador (`unlock_achievement <jogador> <código>`), que dispara o aviso de verdade pelo websocket; serve para testar o aviso e o destaque.

O que ainda deixa ruim: cria 5 cores de categoria que o app não tinha; no alto, cobre o cabeçalho do ativo enquanto está na tela; é o formato mais chamativo e pode cansar no ritmo rápido. Nascem no design system os tokens `--cat-first`, `--cat-wealth`, `--cat-market`, `--cat-match` e `--cat-secret`, o componente `AchievementSeal` e uma posição própria no `Toaster` (top-center) para o aviso de conquista. Liga à F122.

<a id="f131"></a>
**F131 — Catálogo de padrões de vela.** Serve N19. Um tópico do "Como jogar" (F126) que lista todos os padrões que as dicas de análise técnica (F96) reconhecem, cada um com o ícone e o nome que aparecem no gráfico (o martelo com o símbolo dele, por exemplo). Navegar pelo catálogo mostra um padrão por vez, com a animação das velas se formando no molde dos roteiros do tutorial, o que o padrão costuma sugerir e o lembrete de que padrão não é garantia. Em aberto: se o catálogo é um tópico do tutorial ou uma tela própria, e se o card do padrão no gráfico ganha um "ver no catálogo". Gatilho: com as dicas de análise técnica e a janela "Como jogar" prontas.

<a id="f133"></a>
**F133 — Tópicos de conceitos do Como jogar.** Serve N25; condicionado por D21 e D27. Completa o grupo de conceitos da janela (F126), ao lado de "Alavancagem", com médias móveis, nota de risco, correlação e corte de perdas forçado, e é o molde da ilustração de conceito que os cards de tópicos por área (F411 a F416) repetem. Cada tópico é uma ilustração numérica com um exemplo concreto: números pequenos que mostram a ideia, texto curto e o aviso "Bom e ruim" com o que é valor bom e ruim. O corte de perdas forçado usa o caso de 100 ações a R$ 40 com R$ 2.000 emprestados, em que a chamada vem a R$ 28,57. Entra no registro `features/tutorial/lib/topics.ts`, com a cena em `features/tutorial/topics/`. A dica de cada um desses conceitos encolhe para ~30 palavras e ganha o `topic`, e o clique no ⓘ abre o tópico (D27). **Antes do código:** o desenho da ilustração pela impeccable, com "Alavancagem" (`features/tutorial/topics/leverage.tsx`) como a tela de hoje e duas variantes; a escolhida vale para todos os tópicos de conceito. **Decidido em 19/12/2026:** o tópico de conceito toca no mesmo reprodutor das telas (passos ao lado, relógio, pausa), com peças desenhadas (pilhas, barras, linhas) no lugar da tela real. Um molde só, e o movimento varia com o conceito: onde a ideia é mudança no tempo ou causa e efeito (juros compostos, diversificação, liquidez, médias móveis, corte de perdas, inflação) a cena anima; onde é ler um número, os passos acendem as partes de uma figura parada. No exemplo dos juros compostos, a pilha de R$ 10 mil cresce ano a ano e a camada dos juros sobre juros aparece separada até R$ 25.937, contra R$ 20 mil dos juros simples. A rodada da impeccable desenha as duas formas: uma cena animada e uma parada. **Decidido em 20/12/2026:** no desenho da skill impeccable (`.claude/trabalho/desenho-conceito/index.html`, variante 1 "Gráfico do exemplo", modo foto `index.html?v=1&foto=1&estado=compostos&passo=4` e `estado=risco&passo=4`, fotos em `capturas/shot/`). O palco do reprodutor mostra uma figura com eixo e escala. Nos juros compostos, uma coluna por ano, de 0 a 10, numa escala fixa de 0 a R$ 30 mil, empilhada em três partes: os R$ 10.000 do começo, os juros sobre os R$ 10.000 e os juros sobre juros, com a linha tracejada dos juros simples por cima. Acima do gráfico, o "Ano N" e o valor de cada jeito, e no último passo uma chave marca "R$ 5.937 sobre juros" na última coluna. Na nota de risco, uma barra por parte (alavancagem até 40, volatilidade até 30, pagamentos em dia até 30) com o que se fez em azul e o que se perdeu hachurado ("−10"), depois a barra da soma na escala de 0 a 100 sobre as faixas de D a AAA, com o marcador no 78 e a faixa A acesa, e o veredito com a nota, o juro e quanto se pode dever. Cada passo acende a sua parte da figura e esmaece as outras; clicar num passo leva a cena até ele, o fim mostra "Rever", passar o mouse no palco pausa, e com animações reduzidas a cena abre parada no fim. O conceito só se assiste: o exemplo é fixo. Carregando é um skeleton no formato da figura; erro é o aviso "A animação não carregou" com "Tentar de novo" sobre o quadro final esmaecido. O "Bom e ruim" sai da dica cinza para o callout embaixo dos passos. Os tópicos de conceito ficam em grupos na lista lateral (Fundamentos, Crédito). Variantes do design system: `Figure.Columns`, `Figure.ScoreBar` e o `CreditGradeMark` no tamanho md; o tópico de conceito ganha passos, marcos de tempo e duração, e a cena é função do tempo do reprodutor.

<a id="f140"></a>
**F140 — Docs reorganizada por tipo de leitor.** Serve N25; retrabalho da F48. As páginas cresceram junto com as features e misturam três leituras: o passo a passo de quem joga, a referência campo a campo e a explicação de como o simulador calcula (o lobby tem 3 mil palavras e uma seção "Como funciona internamente"; estatísticas e futuro gerado carregam a metodologia inteira no meio do guia). "Novidades" mora dentro de "Como Usar", o "Desenvolvimento" põe o setup lado a lado com notas internas (async × sync, investigação de lentidão, cotações em lote, ordenação de tabelas), e há features sem página para quem joga (modo automático e backtest só aparecem em `desenvolvimento/estrategias.md`; a janela "Como jogar" não aparece em lugar nenhum); a intro e o README ainda dizem "Estratégias automáticas: em breve". Guia de escrita: o Diátaxis (https://diataxis.fr), que separa tutorial (aprender fazendo), guia prático (resolver uma tarefa), referência (consultar) e explicação (entender o porquê). Plano: (1) **Auditoria** página por página contra o app de hoje: o que está desatualizado, o que falta e de qual dos quatro tipos é cada seção, numa tabela entregue ao usuário com a barra lateral proposta antes de mover arquivo. (2) **Barra lateral nova:** "Primeiros passos" (instalação e uma primeira partida curta, apoiada no tour), "Como usar" com uma página curta por tela dizendo o que dá para fazer nela, "Referência" (os campos do lobby, as regras de imposto, os tipos de ordem) e "Como funciona" (a nota da partida, o futuro gerado, o governo, a correlação), para onde a metodologia sai do meio dos guias. "Novidades" vai para a barra superior, ao lado da API. (3) **Desenvolvimento:** o caminho de quem contribui (setup, estrutura de pastas, convenções, contribuindo, versionamento) separado das notas internas, num subgrupo próprio. (4) **Páginas novas:** modo automático e bots na sala, backtest, e a menção à janela "Como jogar" na primeira partida. (5) **Tom:** caixa-alta, negrito em sequência, avisos em excesso e seções "Próximos passos" saem; cada página abre dizendo para que serve a tela, e toda métrica ganha a definição curta e um exemplo numérico. (6) Os links do README, do app (link de ajuda da sala) e entre páginas são conferidos depois de mover, com o build do Docusaurus, que já falha em link quebrado entre páginas (`onBrokenLinks`); os links de fora (README e app) são conferidos à mão. As imagens que faltarem entram no roteiro da demonstração (F139). Gatilho: agora; a auditoria do passo 1 não depende da regravação.

<a id="f158"></a>
**F158 — Animações do Como jogar revistas.** Serve N25; retrabalho da F126. No playtest, o tutorial pareceu estranho: o estilo lembrava o do Create, e o número do passo num círculo ao lado do alvo poluía a cena. **Decidido em 19/12/2026:** no desenho da skill impeccable (`.claude/trabalho/desenho-como-jogar/index.html`, variante 2 "A peça do passo", fotos em `index.html?v=2&foto=1&estado=<compra|livro|carregando|erro>`). A crítica do palco atual deu 25 de 36 nas heurísticas, com quatro achados graves: a escala encolhe a tela e o texto chega a 8,4 px; o anel do passo 3 fica na quantidade, e não no total e no caixa de que o passo fala; o botão que fecha a compra aparece cortado; e o passo aparece em três lugares (número na cena, lista e barra do player). O palco passa a ser assim:
- **Só a peça do passo, em tamanho real:** uma peça por passo (no "Comprar uma ação", a lista de ações, a boleta e a carteira; no "Ordem a mercado e limitada", a boleta e o livro de ofertas), centrada no palco quando cabe e, quando não cabe, subida até o alvo ficar a um terço da altura, com um esmaecido na borda de baixo. Sem escala para baixo: o texto da cena tem o tamanho do app. Um caminho no topo do palco diz onde a peça mora ("Renda variável › PETR4 › Livro de ofertas").
- **Holofote no alvo:** anel de 2 px na cor primária e um véu claro (cerca de 40% de opacidade) sobre o resto da peça. O número do passo sai da cena.
- **A lista de passos vira o player:** pausa e tempo ("0:05 / 0:13") no cabeçalho da lista, e o passo ativo destacado com uma barra de progresso dentro dele. A barra escura do player sai. O clique numa etapa continua saltando para o trecho dela.
- **Comportamento:** a animação para no fim e mostra "Rever", em vez de recomeçar; passar o mouse ou focar o palco pausa; com movimento reduzido, o tópico abre já no resultado; o passo 3 destaca o total e o caixa, e o caixa conta de R$ 100.000,00 até R$ 96.188,00.
- **Estados:** carregando é um esqueleto no formato da peça; no erro, a peça aparece parada e esmaecida, com o aviso "A animação não carregou" e o botão "Tentar de novo", e a lista de passos continua legível. Um alvo que falta não derruba a cena: a peça aparece sem o holofote.
- **Em 1366:** nada passa da borda; o resumo da boleta (preço, total, caixa) fica abaixo da dobra do palco e entra no passo 3 pela subida até o alvo.

**Plano:** em `features/tutorial/`, o `TutorialStage` (`stage/tutorial-stage.tsx`) ganha `fit="piece"`, que posiciona a peça em vez de escalar a tela; o `stage-kit.tsx` ganha `Highlight variant="spotlight"` e perde o uso do `StepMarker` na cena; `topic-illustration.tsx` passa a altura do palco à coluna e entrega o player à lista (`StepList` com pausa, tempo e progresso), e o `player-bar.tsx` sai. `topics/buy-stock.tsx` e `topics/order-types.tsx` passam a montar só a peça, com o alvo do passo 3 no total e no caixa. Testes: os `beats` em ordem e dentro da `duration`, o fim sem laço, a pausa no passe do mouse e a cena sem alvo renderizando sem holofote.

<a id="f159"></a>
**F159 — Rodada de novas conquistas e revisão das existentes.** Serve N22; segue a D1. A rodada revê o catálogo de `backend/features/achievements/catalog.py` e acrescenta conquistas ligadas às features, difíceis e com nome de referência (personagem, meme, filme, ditado), no molde dos nomes de Victoria 3, Hades, Risk of Rain 2 e Balatro. Governo & Política e Gestoras viram categorias próprias, com o selo da expansão, as profissões ganham a categoria Carreira, e a tela de Conquistas é redesenhada.

**Decidido em 21/12/2026, completado em 22/12: o catálogo (84 conquistas: 62 do jogo base e 22 das expansões).** O `code` gravado nunca muda: renomear troca só o nome e a descrição. (N) é nova; os valores com ~ se calibram na implementação. A descrição diz o que fazer e o valor; a referência pode aparecer na frase ("O Tio Patinhas aprovaria").

- **Primeiros passos:** Agora sou sócio (era Primeira compra) · Seguro morreu de velho (era Renda fixa também conta) · Vendido! (era Primeira venda) · Mão na massa · Acendeu uma vela (era Primeira leitura) · Tocou o sino (era Partida até o fim, vem de Partida) · All-in (era Caixa zerado, deixa de ser secreta) · (N) Pescador: uma ordem limitada sua é executada, inclusive a que executa na hora · (N) Cinto de segurança: um stop ou uma OCO sua é executada.
- **Patrimônio:** Dobrou a aposta · Bola de neve (era Primeiros R$ 100 mil) · Show do Milhão (era Primeiro milhão) · Nadando em dinheiro (era Primeiro bilhão) · (N) This is Elon Musk: R$ 1 trilhão de patrimônio · Ovos em várias cestas · Pau pra toda obra (era Em todo setor) · (N) Stonks: lucro de R$ 1 mi em 12 meses · (N) O Lobo de Wall Street: lucro de R$ 1 bi em 12 meses · (N) Discípulo do Barsi: ~R$ 100 mil em dividendos numa partida.
- **Mercado:** Atravessou a tempestade · Sangue frio · Sangue nas ruas (era Comprou no pânico) · Acima do CDI · Macaco do dardo (era Mais que o Ibovespa) · (N) Oráculo de Omaha: bater o Ibovespa em 5 anos seguidos de partida · Leitor de velas · (N) Vidente: 10 de 10 numa rodada de leitura de velas · Driblou o Leão (era Dentro da isenção) · Day trader · Baleia (era Mexeu o mercado) · (N) A Grande Aposta: fechar uma venda a descoberto com ~R$ 100 mil de lucro · (N) Do fundo do poço: cair 50% do pico e terminar a partida acima do capital inicial mais os aportes · (N) Nome limpo: quitar um empréstimo antes do prazo · (N) Arquimedes: fechar uma compra com margem com ~R$ 100 mil de lucro · (N) Na corda bamba: 12 meses seguidos com operação alavancada aberta (compra com margem ou venda a descoberto) sem nenhuma chamada de margem.
- **Partida:** É campeão! (era Primeira vitória) · Casa cheia (era Sala cheia) · Bandeira quadriculada (era Primeiro na meta) · Viveu de renda · Sem rodinhas (era Sem muletas) · Um por todos (era Time vencedor) · Além do horizonte · Nota de craque · (N) Devagar e sempre: vencer uma partida sem nunca comprar ação.
- **Carreira** (nova, do jogo base; as profissões só existem na Independência Financeira com salário por profissão): Camaleão: levar o Administrador a sênior (12 meses no setor) em 3 setores na mesma partida · Me chama de doutor: concluir o doutorado com o Recém-formado · Carteira assinada: concluir o curso técnico do Auxílio e virar CLT · Do lixo ao luxo: vencer uma partida jogando de Auxílio do começo ao fim · Trabalhe enquanto eles dormem: somar 24 meses de hora extra como CLT · Unicórnio: vender 100% da empresa do Empreendedor por ~R$ 1 mi ou mais · Vida longa e próspera: converter a previdência do Aposentado em renda vitalícia e vencer a partida · Ao som dos canhões: o Servidor toma o consignado com o Ibovespa 30% ou mais abaixo do topo de 12 meses e o quita com a bolsa de volta a menos de 5% do topo · Dono da rua: ~5 imóveis do Locador alugados ao mesmo tempo · Valorize o seu trabalho: o Autônomo cobra o preço máximo (50% acima da referência) por 12 meses seguidos sem mês sem clientes · Funcionário do mês: o Corretor bate o teto da comissão num mês · Câmbio, desligo: o Exportador trava o câmbio e o dólar cai 10% ou mais durante a trava · Prata da casa: o Bancário tem ~R$ 500 mil aplicados no CDB da casa ao mesmo tempo.
- **Governo & Política** (nova, selo da expansão): Excelentíssimo: tomar posse como presidente · Bis!: ser reeleito · Meu partido, minhas regras: fundar um partido · Rolo compressor: maioria na Câmara (51 de 101) · Promessa é dívida: cumprir todas as promessas de um mandato · Sete vidas: sobreviver a uma votação de impeachment · Odiado por todos: sofrer impeachment · Amado pelo povo: terminar um mandato, na saída normal, com aprovação média de 70 ou mais · Herança bendita: terminar um mandato seu com a dívida bruta 20 pontos do PIB menor que na posse · Fez o dever de casa: fechar todos os anos do seu mandato com superávit primário · Joia da coroa: uma estatal fundada no seu mandato passa a valer 2× o que o governo investiu nela · Amigo do rei: jogando de Comissionado, 48 meses seguidos com o seu partido no poder ou na base · House of Cards: vencer uma partida política.
- **Gestoras** (nova, selo da expansão): Gestora de garagem: fundar uma gestora · Fã-clube: 3 ou mais jogadores com cotas do seu fundo · Faria Limer: receber taxa de performance de um fundo com 3 ou mais cotistas · Too big to fail: patrimônio do fundo passa de R$ 1 bi · Alta demanda: oferta de cotas vendida inteira · FUUUUUUUUUSÃO: aprovar a fusão de fundos · Motim: ser tirado do comando do seu fundo pela assembleia de cotistas (vai para o gestor derrubado) · Tirando uma lasquinha: o Banqueiro de ofertas recebe ~R$ 1 mi em comissões de oferta na partida · Bárbaros no portão: vencer uma partida de aquisição hostil.
- **Secretas** (as das trapalhadas): Paciência de monge · (N) Margin Call: sofrer um corte forçado · (N) Vivendo no limite: entrar no cheque especial · (N) Nepo baby: terminar a partida como Herdeiro com patrimônio abaixo do que herdou · (N) Devendo até as calças: a dívida de empréstimos passa do patrimônio.
- **Sai:** Pontual, por migration que apaga o registro dela de quem já tinha.

**De onde vem cada métrica nova.** Governo pelos `GovernmentEvent` (posse e mandato consecutivo, partido fundado, cadeiras da eleição da Câmara, promessas apuradas, votação de impeachment rejeitada com o jogador presidente, impeachment). Gestoras pelo fundador do fundo, pelos compradores de cota (equity no papel do fundo, vendas de oferta, emissões dirigidas), pela receita de taxa de performance no fluxo de caixa, pelo patrimônio diário do fundo, pela oferta vendida inteira e pelas assembleias aprovadas de troca de gestor e de fusão. Carreira pela experiência por setor do Administrador (estado da profissão, lido todo mês) e pelas conclusões de degrau e de curso no fluxo de caixa; Amado pelo povo pela aprovação média do mandato (ou pelo legado pago na saída normal); Nepo baby pela herança do Herdeiro. Mercado e crédito pelos eventos de venda a descoberto e recompra, pelo corte forçado, pelos dividendos e juros de cheque especial no fluxo de caixa, pela quitação antecipada do empréstimo, pela maior queda do pico e pela série de patrimônio e aportes (janela móvel de 12 meses para Stonks e Lobo). Alavancagem pela série diária do patrimônio (empréstimo da margem, valor vendido e dívida de crédito, já gravados por dia) e pelo replay da compra com margem até o fechamento; a chamada de margem pelo corte forçado. Profissões pelas ações de profissão no fluxo de caixa (hora extra, trava cambial, conversão da previdência, venda da empresa), pelos períodos de profissão, pelo estado da profissão lido todo mês (preço do Autônomo, imóveis alugados, CDB da casa), pelos empréstimos consignados e pela série do Ibovespa, pela comissão do Corretor e pela comissão de oferta. Joia da coroa pelo valor justo mensal da estatal contra o investido, com a fundação dentro do mandato do jogador. A dívida bruta e o resultado primário do mês são calculados e não ficam gravados: o fechamento do mês do governo passa a gravar os dois, por mês, para Herança bendita e Fez o dever de casa. Vitória por tipo de partida pelo resultado que a partida já calcula. O tipo da ordem executada passa a ser gravado: coluna `order_type` em `event_equity` por migration, com as linhas antigas nulas, gravada pelo `Broker` com o tipo da ordem de origem (o stop e a OCO executam como ordem a mercado, e o tipo de origem acompanha a execução).

**Decidido em 21/12/2026: a tela de Conquistas.** No desenho da skill impeccable (`.claude/trabalho/desenho-conquistas/index.html`, variante 1 "Seções por categoria", fotos em `index.html?v=1&foto=1&estado=<estado>&w=1920&h=1080`), a tela passa a ter:

- uma seção por categoria, na ordem do catálogo, com a cor dela, o emblema da expansão em Governo & Política e Gestoras, a contagem ("6 de 9") e uma barra; dentro da seção, as desbloqueadas primeiro (a mais recente em cima) e depois as bloqueadas da mais perto para a mais longe;
- cada linha com o selo do aviso na cor da categoria (aceso quando desbloqueada; cinza com um arco de progresso quando bloqueada; "?" tracejado na secreta), o nome, a descrição inteira, quebrando linha, e à direita a data e a partida ou o progresso num formato só; bloqueada sem meta fica sem texto à direita;
- todas as 84 na página, sem "Mostrar todas"; no lugar das abas, a busca (o atalho "/" foca, Esc limpa) e o interruptor "Esconder desbloqueadas";
- uma coluna direita com o resumo, a lista "Perto de desbloquear" (até 3, só acima de 25% do caminho, com uma dica quando não há nenhuma) e o índice das categorias e expansões, que rola até a seção;
- o número principal só do jogo base ("12 de 62"), com "+2 de 22 nas expansões" ao lado; o menu lateral mostra 12/62; a contagem "nesta partida" segue a mesma regra;
- Governo & Política e Gestoras sempre listadas, com o selo da expansão; numa partida com a expansão desligada aparecem bloqueadas como as outras;
- durante a partida, o nome da partida na conquista é texto, sem link; no lobby, é link para o fechamento.

Cores das categorias: cada categoria ganha um par, o tom claro para o selo no poço escuro e um tom escuro (`--cat-*-ink`) para texto, ponto e barra no fundo branco, onde o dourado de hoje dá contraste de 1,5:1. Com a paleta revisada, Primeiros passos vira verde-limão, Partida vira rosa, Secretas vira roxo (o mesmo do selo de secreta) e Gestoras fica com o verde-água da expansão; Governo & Política fica laranja e Carreira fica vermelho-coral. O aviso de desbloqueio aprovado na F123 muda só nas cores e ganha o selo da expansão. Nascem no design system os tokens `--cat-career`, `--cat-government`, `--cat-funds` e `--cat-*-ink`, o `AchievementSeal` com tamanho e o estado bloqueado com arco, e o `ExpansionEmblem` como selo da expansão.

A documentação das conquistas (`docs/docs/como-usar/conquistas.md`) e as receitas de estado da tela acompanham o catálogo novo. A Pontual some de quem já a tinha, por isso o commit leva `!`.

<a id="f193"></a>
**F193 — Indicadores técnicos e padrões de vela explicados no Como jogar.** Serve N25 e N19. Hoje cada indicador técnico diz Compra, Venda ou Neutro, com um "i" de texto curto que não ensina a ler, e o "i" dos padrões de vela nem abre. A ideia do playtest de 31/out: um tópico por indicador no Como jogar, em fases: o que é e como se calcula; por que ele aponta compra ou venda; um caso em que acerta; as ressalvas, quando ele engana. O "i" do indicador abre o tópico na aba dele. O mesmo molde serve aos padrões de vela, junto do catálogo (F131). As ordens a mercado e limitada ganham conceito e passo a passo próprios (F426), e as médias móveis se dividem em o que é e como ler (F427).

<a id="f227"></a>
**F227 — Intensidade do efeito do governo.** Serve N41 e N34; condicionado por D20. Pede um plano de implementação em Opus antes do Sonnet, porque toca o núcleo da economia e as conquistas.

**O que o jogador passa a poder fazer.** Escolher, nas configurações da expansão de governo no lobby (ao lado de quem decide a SELIC e da conta inicial), o tamanho do efeito que o governo tem na economia: Suave, Real ou Exagerada. Real é o padrão e é a partida de hoje.

**A regra.** Suave, Real e Exagerada multiplicam por 0,5, 1 e 2 o efeito de cada medida do governo na economia, na hora em que ele entra: o gasto, os impostos, o resultado primário escolhido e as estatais. O resto da economia (Banco Central, dívida, desemprego, bolsa) reage normalmente a esse impulso, e por isso todos os números contam a mesma história. Exemplo: um gasto que deixa a inflação 1 ponto acima da história passa a deixá-la cerca de 2 pontos acima na Exagerada, e o Banco Central sobe o juro reagindo a esses 2. O ×2 do resultado é aproximado, porque a economia não responde em linha reta (a dívida, por exemplo, pode disparar mais que o dobro). O dinheiro do orçamento não muda: o gasto custa o mesmo, o que muda é o efeito dele na economia (D20). A SELIC que o presidente escolhe vale como ele escolheu. Sem governo não há medida, e a partida continua sendo a história em qualquer intensidade. A Exagerada serve para ver o efeito com clareza num mandato curto; a Suave, para quem quer errar sem quebrar o país.

**Placar e conquistas.** O placar da partida vale sempre. As conquistas só destravam com intensidade Real: a Suave facilita, e a Exagerada dobra também o ganho (bolsa 10% acima da história vira cerca de 21%), o que permitiria farmar conquistas de retorno (repetir a partida fácil até acumular). A partida fora do Real mostra o aviso "intensidade fora do Real: não destrava conquistas" no lobby e no painel da Economia.

**Plano.**

1. **Configuração.** A intensidade é configuração da partida da expansão de governo, no mesmo caminho de `selic_control`: DTO em `backend/core/dto/simulation.py` e `backend/core/dto/preset.py`, livro do governo em `backend/features/government/government_book.py`, campo em `frontend/features/lobby/components/expansion-fields.tsx` com as opções em `frontend/features/lobby/lib/government-rules.ts` (rótulo, descrição e exemplo, como `SELIC_CONTROLS`). Sem a expansão de governo, o campo não aparece.
2. **Multiplicador.** O fator entra nas portas de entrada das medidas: os efeitos diretos do gasto em `backend/features/government/spending_effects.py` (`SpendingEconomy`), e, em `LinkedEconomy._close` (`backend/features/government/linked_economy.py`), os desvios que são decisão do governo antes de irem para `link_month` (`backend/features/economy/links.py`): primário escolhido, impostos sobre consumo, empresas e folha, e os pontos das estatais. Os desvios que são reação da economia (desemprego, prêmio, crescimento, juro real) seguem sem fator, e o orçamento em reais não muda.
3. **Conquistas.** Em `backend/features/achievements/` (`evaluator.py`, `catalog.py`, `service.py`) hoje nenhuma partida é excluída; nasce aqui a marca de partida fora do padrão (intensidade diferente de Real), e com ela nenhuma conquista da partida destrava.
4. **Telas e docs.** Aviso no lobby e no painel da Economia; a página da docs explica o multiplicador. Mudou DTO e rota: `pnpm openapi`. As regras da partida são JSON no banco: campo novo com padrão dispensa migration.

**Aceite:** a partida sem governo é idêntica à história nas três intensidades; ×1 não muda nada; ×0,5 e ×2 multiplicam o efeito direto de cada medida (o primeiro mês depois da medida, antes da reação da economia); a partida fora do Real não destrava conquista.

<a id="f410"></a>
**F410 — ⓘ em dois gestos: o mouse mostra a dica, o clique abre o Como jogar.** Serve N25; condicionado por D27 e D21. **Hoje:** o ⓘ (`shared/components/info-hint.tsx`) abre a dica ao passar o mouse, e o clique só a mantém aberta (`keepOpenOnTriggerPress`). O `MetricHint` (`shared/components/metric-hint.tsx`) mostra o "Saiba mais no Como jogar" dentro da dica quando o `MetricInfo` tem `topic`, e o `InfoHint` avulso não tem como apontar para um tópico. Das ~265 dicas do jogo, só Alavancagem aponta. **O que muda:** o `InfoHint` ganha a prop `topic?: TopicId`, e o `MetricHint` repassa o `metric.topic`. Com `topic`, o clique no ⓘ (e o Enter com o foco nele) chama `useTutorial().open(topic, rótulo)` e abre a janela direto no tópico, e a dica, que continua no mouse, termina com uma linha curta dizendo que o clique abre o tópico, no lugar do botão "Saiba mais" de hoje. O popover deixa de ser interativo, porque o link sai de dentro dele. Sem `topic`, o ⓘ fica como está. O ícone com tópico ganha um sinal visual de que leva a algum lugar (cursor de link e uma variante do ícone no componente, sem `className` avulso), para o jogador distinguir os dois. **Por quê:** a D27 põe a dica curta no mouse e o tópico no clique; abrir o Como jogar pausa a partida solo (`hooks/useTutorialPause.ts`), então só o clique, que é intenção, pode abri-lo. **Módulos:** `info-hint.tsx`, `metric-hint.tsx`, `learn-more-link.tsx` (sai ou vira a linha da dica) e o teste do componente (clique com `topic` abre o tópico, clique sem `topic` mantém a dica). Alavancagem é o primeiro caso e serve de conferência. **Gatilho:** antes dos cards de tópicos de conceito por área, que usam o `topic` em todas as dicas.

<a id="f411"></a>
**F411 — Tópicos de conceito da boleta e da renda variável.** Serve N25 e N19; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** clicar no ⓘ de qualquer conceito da boleta e da tela da ação e aprender com um exemplo, em vez de ler o textão da dica. Os textões de hoje estão aqui: "De onde vêm essas ofertas" (~130 palavras), alvo e proteção (~70), saída em par (~60), alvo e proteção em % (~50) e o risco da venda a descoberto (~40). **Conceitos:** livro de ofertas e preço típico; diferença entre compra e venda (spread); preço estimado e impacto da ordem no preço; ordem com gatilho e stop limitada; alvo e proteção em par (OCO), em reais e em % sobre o preço médio; escada de preços; preço médio e preço médio de venda; o Máx da quantidade; corretagem, IR estimado e isenção; proventos recebidos, DY 12m e YoC; renda fixa de liquidez diária presa como garantia; o Diário do Pregão; os níveis de Fibonacci do desenho. Ficam fora: os indicadores técnicos e os padrões de vela (F193 e F131), o preço limite (F426), a compra com margem e a venda a descoberto (F430), Alavancagem (já existe), médias móveis, correlação e corte de perdas forçado (F133), a cota de gestora (card da carteira) e as estatais e o Focus (card do governo). **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

<a id="f412"></a>
**F412 — Tópicos de conceito das estatísticas e do backtest.** Serve N25; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** entender cada número do relatório da partida e do resultado do backtest pelo exemplo, clicando no ⓘ. Os textões de hoje estão aqui: "De onde veio o retorno" (~147 palavras), Sortino (~89), nota ao longo da partida (~89), nota (~86), retorno sobre o aportado (~83), volatilidade (~75), pior, meio e melhor futuro (~75), retorno acumulado (~64), custo de impacto (~62) e IR pago (~55). **Conceitos:** retorno anual e retorno acumulado; comparação com o CDI e meses acima do CDI; queda máxima, distância do pico e maior tempo abaixo do pico; volatilidade (desvio-padrão, anual e em janela); índice de Sharpe; índice de Sortino; pior mês e amostra; número efetivo de setores e lucro por setor; giro e custo de impacto; IR pago (DARF, day trade, FII); a nota, os quatro eixos e a nota ao longo da partida; retorno sobre o aportado (no ranking e no backtest); de onde veio o retorno; no backtest, "ganhou do CDI" em N futuros, a razão mediana, o pior, o meio e o melhor futuro e a margem de ± pontos; o gráfico do patrimônio da carteira. Os dois "Retorno sobre o aportado" com definições diferentes (`features/statistics/lib/metrics.ts`) viram um tópico só, com o caso do ranking e o do backtest. **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

<a id="f413"></a>
**F413 — Tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos.** Serve N25; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** aprender pelo exemplo o que decide numa oferta de crédito, num título e numa gestora, clicando no ⓘ. Os textões de hoje estão aqui: captação estimada (~130 palavras), custo da dívida (~82), cheque especial (~71) e marcação do Tesouro (~70); e há campos sem explicação nenhuma (prazo e juro no prazo todo do empréstimo, o rendimento e a performance da gestora, os campos do resgate, a liquidez diária). **Conceitos:** no crédito, o spread sobre a SELIC, a parcela pela Tabela Price, prazo, juro no prazo todo e limite, margem consignável e juro travado, multa e mora, pagar antes (o juro que não correu), as faixas da nota e como subir, custo da dívida e cheque especial; no Tesouro, marcação a mercado, Selic, Prefixado e IPCA+, cobertura, termômetro de risco e prêmio de risco; na renda fixa, liquidez diária, valor bruto e líquido, IR que cai com o tempo, IOF dos 30 primeiros dias e conta em dólar (o ponto em que empata e o IR de 15%); nos fundos, ágio e P/VP, captação, preço de ranking, controle de 50%, taxa de administração, taxa de performance e marca d'água, emissão, oferta pública e sobra, caixa da gestora e relação de troca na fusão; na meta, a previsão pelo ritmo. Ficam fora: a nota de risco (F133) e Alavancagem (já existe). **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

<a id="f415"></a>
**F415 — Tópicos de conceito do governo, da eleição e da economia.** Serve N25 e N41; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** aprender a jogar o governo e a eleição pelo exemplo, clicando no ⓘ, em vez de ler as dicas mais longas do jogo: de 135 dicas nessas telas, 131 passam de 50 palavras, e a maior (o Focus na decisão do Copom) tem 174. **Conceitos:** na SELIC, a decisão do Copom, o Focus e a surpresa, o juro real, o teto por reunião e a credibilidade; na conta do governo, receita, resultado primário, juros da dívida, dívida sobre o PIB, primário que estabiliza a dívida e as causas da dívida; nos impostos, a alíquota, os quatro impostos e o ajuste ao primário; no gasto, o custo e o efeito na inflação; a fila das medidas, a inflação esperada e como uma medida vira regra; no Congresso, base do governo, bancada e orientação do líder, desobediência, emendas, verba equivalente, alta do setor e favorecimento; na eleição, barreira de 5%, como os votos viram cadeiras, intenção e votos válidos, segundo turno, indecisos, margem e empate técnico, apoio, rejeição e afinidade, chapa, federação, promessas (o que rendem e o custo de quebrar), capital político, legado e impeachment; na economia, as ligações do painel (curva de Phillips, risco fiscal, hiato do PIB, juro real e o hiato dele, impulso fiscal, freio da inflação, efeito expulsão, os impostos e as estatais), o IPCA, o dólar e a ligação dele com a bolsa; nas estatais, fatia do governo, dividendos ao Tesouro, valor justo, controle de preço, política de dividendos, fundar e abrir o capital, privatizar com ágio, Fundo Soberano e teto da fatia; o Focus da importação de ativos (SELIC, IPCA, PIB e dólar esperados). **Com a F225:** o tópico é o exemplo jogável, e a página da docs da F225 é o modelo com a fórmula; quando ela existir, o "Saiba mais" do tópico aponta para ela, e o cartão do termo da F225 aponta para o tópico quando houver um. **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

<a id="f416"></a>
**F416 — Tópicos de conceito da profissão.** Serve N25; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** entender a ação própria da profissão dele pelo exemplo, clicando no ⓘ. As dicas da profissão vão de 44 a 148 palavras (as do auxílio passam de 140), e o CDI, o Fed Funds e o regime CLT aparecem nas telas sem explicação. **Conceitos:** renda da profissão, ganho real, chance de demissão e custo de saúde; na CLT, o regime, o FGTS, a TR, a hora extra e o PIB de 12 meses; no servidor, o consignado e o juro travado; no bancário, o Tesouro prefixado e o placar da casa; na corretora, a comissão, o preço-alvo e o múltiplo; no empresário, o capital da empresa, a renda do capital, a parte reinvestida e a venda; no administrador, a experiência no setor; no autônomo, o preço do serviço e a referência do mercado; no exportador, o dólar travado, a mistura de exportação, o Fed Funds e o CDI da conta; no aposentado, o saldo da previdência, a renda convertida, o IR do resgate e o reajuste; no dono de imóveis, o rendimento do aluguel, a vacância e os índices de reajuste; no recém-formado, o múltiplo de fim de carreira, morar com os pais e o curso técnico; no auxílio, a poupança e o depósito do auxílio e a tarifa social. Os conceitos de crédito que a profissão usa (margem consignável) apontam para o tópico do card da carteira. **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

<a id="f417"></a>
**F417 — Versão da docs por versão do jogo.** Serve N25; condicionado por D21. **Para quem:** quem lê a docs, dentro e fora do jogo, e precisa saber se ela descreve a versão que tem instalada. **Hoje:** a docs é uma só (`docs/`, sem `versions.json`) e muda junto com a `dev`, então quem joga a 5.1 lê o que ainda vai sair, e quando a docs fica para trás do jogo nada avisa. **O que cobre:** (1) **Versões do Docusaurus:** a cada versão menor do jogo (5.1, 5.2; os patches não geram versão), `docusaurus docs:version X.Y` congela a docs em `versioned_docs/version-X.Y/`. A última congelada é a padrão (`lastVersion`), a pasta `docs/docs/` passa a ser a "Próxima", com a faixa nativa de versão não lançada, e as versões antigas ganham a faixa nativa de versão antiga com o link para a atual. A barra superior ganha o seletor de versão (`docsVersionDropdown`). (2) **Docs atrás do jogo:** o `docusaurus.config.ts` lê a versão do jogo (`pyproject.toml`) e a última versão da docs (`versions.json`) no build. Se o jogo estiver numa versão menor mais nova, todas as páginas mostram a barra de aviso (`announcementBar`) "O jogo está na 5.2; esta documentação cobre até a 5.1. O que mudou está nas Novidades". A docs só é congelada quando a versão dela estiver escrita, e o aviso é o que diz a verdade enquanto isso. (3) **O link do jogo:** um helper só em `frontend/shared/lib/` monta o link da docs com a versão do executável (`/X.Y/caminho`) e cai na última versão quando a do jogo ainda não tem docs. Os três links que hoje têm o endereço escrito à mão (`lobby-header.tsx`, `future-readings.ts` e `pyspy-card.tsx`) e o "Saiba mais" dos tópicos passam por ele. (4) **Release:** o `scripts/release.py` avisa, sem bloquear, quando a versão menor que sai não tem docs congelada, e a página de versionamento (`docs/docs/desenvolvimento/versionamento.md`) ganha o passo. O build confere os links entre versões (`onBrokenLinks`). **Onde mora:** `docs/` e o helper do front. **Gatilho:** depois da reorganização da docs (F140), para a primeira versão congelada já nascer na estrutura nova.

<a id="f419"></a>
**F419 — Tópico "Aplicar em renda fixa" do Como jogar.** Serve N25; condicionado por D21. Um tópico de passo a passo na tela de renda fixa: escolher a oferta pela taxa e pelo prazo, aplicar um valor, ver o rendimento correr e resgatar, com o IR e o IOF aparecendo no resgate. Animado como "Comprar uma ação", no visual que a revisão das animações (F158) definir: componentes reais do app no palco, com dados de exemplo, e cursor e destaque que medem o DOM. Entra no registro `features/tutorial/lib/topics.ts`, com a cena em `features/tutorial/topics/` e o ID em `shared/lib/tutorial-topic-ids.ts`; o dado novo do palco vai em `stage/stage-data.ts`, a rota falsa em `stage/stage-fetch.ts`, e o `screens` liga o aviso à tela. **Antes do código:** o roteiro em texto (os passos, a duração, o que o cursor toca e os dados de exemplo), aprovado junto com os outros tópicos de como se joga numa parada só. **Gatilho:** depois da revisão das animações.

<a id="f421"></a>
**F421 — Tópico "Pegar crédito" do Como jogar.** Serve N25; condicionado por D21. Um tópico de passo a passo na tela de crédito: comparar as ofertas, escolher o valor e o prazo, revisar a parcela e o juro total e confirmar. Acompanhar as parcelas ao longo dos meses fica para o cenário do empréstimo na partida guiada. Animado como "Comprar uma ação", no visual que a revisão das animações (F158) definir: componentes reais do app no palco, com dados de exemplo, e cursor e destaque que medem o DOM. Entra no registro `features/tutorial/lib/topics.ts`, com a cena em `features/tutorial/topics/` e o ID em `shared/lib/tutorial-topic-ids.ts`; o dado novo do palco vai em `stage/stage-data.ts`, a rota falsa em `stage/stage-fetch.ts`, e o `screens` liga o aviso à tela. **Antes do código:** o roteiro em texto (os passos, a duração, o que o cursor toca e os dados de exemplo), aprovado junto com os outros tópicos de como se joga numa parada só. **Gatilho:** depois da revisão das animações.

<a id="f422"></a>
**F422 — Partida guiada para aprender um fluxo jogando.** Serve N25; condicionado por D21, D27 e D28. A animação do Como jogar mostra um gesto numa tela. O fluxo que passa por várias telas e precisa de meses de partida se aprende fazendo: o presidente propondo, votando e acompanhando uma medida; a primeira partida, do lobby à primeira estatística; um empréstimo pagando as parcelas. A partida guiada é um tutorial jogável, de um jogador, que começa no ponto que o fluxo pede e conta uma história com objetivos. Referência: os tutoriais do Factorio, uma lista de cenários com objetivos num mapa limitado.

**O primeiro tutorial é a primeira partida:** do lobby à primeira estatística, passando por onde se compra e se vende, a boleta, as opções de investir e o tempo correndo até ver se bateu o CDI. Nas partidas com quem nunca jogou, as pessoas não achavam onde comprar e vender nem a boleta, e não sabiam quais opções tinham para investir. Este primeiro ensina só o básico de comprar; as expansões pedem tutoriais próprios depois dele, como o do presidente, o da gestora e o de quem deixa o dinheiro parado e perde para o CDI.

**Decidido em 19/12/2026:** os objetivos ficam numa lista num canto, com um destaque onde fazer. As camadas dividem o ensino: a dica lê o número, a animação mostra o gesto de uma tela, a partida guiada ensina o fluxo com tempo e várias telas, e a docs explica o modelo. O tutorial também serve à conferência dos fluxos difíceis de alcançar no banco de teste, como propor uma medida, que exige ganhar a eleição.

**Decidido em 20/12/2026 (regras):** o tutorial é **cravado e igual para todos, e o motor não roda**: é como assistir a um vídeo interagindo. **Entrada:** uma aba "Tutoriais" no lobby lista os tutoriais jogáveis, no molde da lista de partidas salvas (título, o que ensina, duração e ✓ de concluído); a primeira partida é o primeiro item, e o Como jogar ganha um item que abre essa lista. Qualquer jogador da sala abre e joga o seu, sozinho, no próprio navegador, sem hospedar e sem tocar na partida da sala. **Roteiro gravado:** a gravação sai uma vez de uma partida real com dados fixos (janeiro de 2019, R$ 10.000 em caixa, sem salário), com as ações do roteiro feitas, e guarda, quadro a quadro, as respostas das rotas e os avisos do websocket que as telas do tutorial leem; um script de gravação refaz os quadros. No tutorial, o `apiFetch` (`shared/lib/api/apiFetch.ts`) e o `SocketClient` (`shared/lib/realtime/SocketClient.ts`) respondem com o quadro atual em vez do servidor: as telas, os hooks e o cache são os de sempre e não sabem que é tutorial, e os quadros têm os tipos gerados da API, então o `tsc` acusa o roteiro defasado. **Ordem do roteiro:** um objetivo por vez, na ordem da história: comprar 10 PETR4, aplicar parte do caixa em renda fixa, avançar o tempo até virar o mês e abrir as estatísticas para ver se a carteira rendeu mais que o CDI. O play avança os pregões gravados, e o tutorial pausa sozinho quando um objetivo fica pronto ou quando o roteiro aponta algo. **Fora do roteiro trava com o motivo:** o menu mostra só as telas do tutorial, e as outras aparecem com cadeado e "fora deste tutorial"; a boleta aceita só a ordem do roteiro, e confirmar outra quantidade responde "este tutorial pede 10 PETR4". **Extensível:** o roteiro mora em dados, um arquivo por tutorial, com os quadros gravados, os objetivos, as falas e os destaques de cada passo ("olhe aqui: este é o seu preço médio"); um tutorial novo é um arquivo novo, sem código de tela. Com o último objetivo, o painel traz o resultado contra o CDI e "Encerrar", que volta ao lobby. O tutorial não destrava conquistas e avisa isso. Os tópicos "Avançar o tempo" e "Ler as estatísticas" viram objetivos deste tutorial e saem do Como jogar; "Entrar na sala", "Aplicar em renda fixa" e "Pegar crédito" seguem como animações. O presidente, a gestora e o empréstimo pagando as parcelas viram tutoriais em cards próprios.

**Decidido em 20/12/2026 (desenho):** desenho pela impeccable em `.claude/trabalho/desenho-guiada/index.html` (fora do git), variante 1 (`?v=1&foto=1&estado=<estado>`), sem rodada nova para a lista e para o véu, que seguem os moldes. No tutorial, os objetivos ficam numa coluna fixa de 340 px à direita da tela, aberta desde o começo e recolhível, sem cobrir nada; a aba do Como jogar vira um link no rodapé dela. O painel "Primeira partida" mostra o progresso em quatro marcas ("1 de 4"), e cada objetivo tem título, dica e "Mostrar onde", que acende o caminho a pedido: primeiro o item do menu e, ao chegar na tela, o botão. Ao cumprir um objetivo, o tutorial pausa (a topbar diz "Pausado · objetivo cumprido"), o objetivo ganha ✓ e um cartão verde no topo do painel diz o que aconteceu e o que observar ("Comprou 10 PETR4 por R$ 236,40. O preço muda a cada pregão: aperte o play para ver para onde ele vai"); o jogador segue pelo play, e o cartão vira uma linha curta sob o objetivo. "Avançar até virar o mês" mostra quantos pregões faltam. O rodapé do painel avisa "Partida guiada: não destrava conquistas", e Conquistas na barra lateral aparece "Desligadas". **Destaque:** um componente só no design system, o `Highlight` do palco do Como jogar (`features/tutorial/stage/stage-kit.tsx`) promovido a ele, com o parâmetro do véu: sem véu, é o contorno que pulsa três vezes e para, com o balão da próxima ação e "Ocultar" (o "Mostrar onde"); com véu, escurece o resto da tela em volta do componente apontado pelo roteiro e some no OK do balão ou no clique no destacado. O palco do Como jogar passa a importá-lo de lá. Nasce também o `GuidePanel` (painel do roteiro). Em 1366 a tela de dentro fica com ~794 px, e a tabela da Renda variável compacta durante o tutorial.

**Decidido em 20/12/2026 (lacunas):** **Renda fixa:** o objetivo é aplicar R$ 5.000 num CDB fixo do roteiro; outro título ou outro valor responde "este tutorial pede R$ 5.000 neste CDB". **Boleta:** o motivo aparece já na prévia: com quantidade diferente de 10, a prévia mostra "este tutorial pede 10 PETR4" e o Confirmar fica travado. **Partida da sala começando durante o tutorial:** o tutorial fecha na hora e o jogador vai para a partida, perdendo o progresso. **Item do Como jogar com a partida rodando:** a lista de tutoriais abre só no lobby; durante a partida o item mostra "disponível no lobby" e não abre.

<a id="f423"></a>
**F423 — Tópicos de conceito dos fundamentos de investir.** Serve N25; condicionado por D27 e D28. **O que o jogador passa a poder fazer:** entender o que vale para todas as telas antes de escolher onde pôr o dinheiro. Os cards por área ensinam o número de cada tela; estes conceitos atravessam as telas e não têm dono em nenhuma delas. **Conceitos:** as opções de investir do jogo e o que cada uma oferece (ações, renda fixa, Tesouro, fundos, e o crédito como dinheiro emprestado); juros compostos (R$ 10 mil a 10% ao ano viram R$ 25.937 em 10 anos, não R$ 20 mil); risco e retorno (quem promete mais pode cair mais); diversificação; inflação e retorno real (render 5% com inflação de 6% é perder poder de compra); o CDI como régua da nota e do ranking (estar ganhando é render acima do CDI); liquidez e prazo. **Mecanismo:** um tópico por conceito no molde da ilustração de conceito, com o exemplo numérico, o texto curto e o "Bom e ruim"; entram num grupo próprio no topo da lista da janela, como trilha de quem começa. As dicas das telas que citam esses conceitos (o CDI do relatório, a rentabilidade da renda fixa) apontam para o tópico, e a primeira partida guiada abre esses tópicos nos passos em que eles aparecem.

<a id="f424"></a>
**F424 — Cursor reto e a digitação no passo certo do "Comprar uma ação".** Serve N25. **Hoje:** o cursor dos tópicos de passo a passo ziguezagueia. Ele anda em reta de 0,7 s (`features/tutorial/stage/stage-kit.tsx`), mas o `useTargetRect` mede o alvo antes de a peça terminar de deslizar (a peça leva 0,7 s, a medida sai aos 450 ms) e mede de novo até quatro vezes; cada medida nova começa outra reta até um ponto um pouco diferente. Em "Comprar uma ação" o clique no campo de quantidade e a digitação caem em passos diferentes, e o "100" só aparece no passo 3. **O que muda:** o cursor mede o alvo uma vez, com a peça parada (a posição final do layout), e faz um movimento por passo, reto e preciso. "Comprar uma ação" passa a ter: passo 2, clicar no campo e digitar a quantidade; passo 3, o cursor vai até o resumo da boleta e destaca o preço e o total; passo 4, confirmar e destacar a posição na carteira. O tópico é o passo a passo da compra a mercado, e a ordem limitada ganha o passo a passo dela no card do livro de ofertas. **Aceite:** em todos os passos dos tópicos de passo a passo, o cursor vai em reta, sem trocar de direção no meio do movimento. **Módulos:** `stage/stage-kit.tsx` (Cursor, `useTargetRect`), `topics/buy-stock.tsx` e a entrada `buy-stock` em `lib/topics.ts` (passos e beats).

<a id="f425"></a>
**F425 — Lista do Como jogar em trilhas.** Serve N25; condicionado por D28. **Hoje:** a barra lateral da janela (`features/tutorial/components/topic-list.tsx`) tem dois níveis, área e tópico, e os tópicos de uma área aparecem sem a ordem de quem aprende. Com os cards de conceito por área, a Renda variável passa de dez tópicos. **O que muda:** três níveis, e o do meio é só um rótulo: a área abre e fecha; dentro dela, a trilha é um título pequeno, sem clique, na ordem de pré-requisito; sob ela, os tópicos na ordem de leitura. Exemplo da Renda variável: "Comprar e vender" (Comprar uma ação, Ordem a mercado e limitada, Comprar com ordem limitada), "Operar alavancado" (Alavancagem, Compra com margem, Venda a descoberto, Corte de perdas forçado) e "Ler o gráfico" (O que é uma média móvel, Como ler as médias móveis). Área com poucos tópicos fica sem rótulo de trilha. Um quarto nível fica de fora: na barra de ~280 px o recuo come o título e o jogador passa a abrir pastas para achar um tópico. **Mecanismo:** o `groups` de `lib/topics.ts` ganha as trilhas de cada área, em ordem, e cada tópico ganha o campo `track`, tipado pelas trilhas da área dele; a lista agrupa por área e trilha. Um teste confere que todo tópico aponta para uma trilha da própria área. **Módulos:** `lib/topics.ts`, `components/topic-list.tsx` e o teste do registro.

<a id="f426"></a>
**F426 — Ordem a mercado e limitada como conceito, e o passo a passo da ordem limitada.** Serve N25 e N19; condicionado por D27 e D28. **Hoje:** "Ordem a mercado e limitada" (`features/tutorial/topics/order-types.tsx`) mostra as duas ordens na boleta. A diferença entre elas é a regra de casamento no livro de ofertas, que a boleta não mostra, e na parte da limitada o cursor para sobre "A mercado" em vez de clicar em "Limitada". **O que muda:** dois tópicos na trilha "Comprar e vender", depois de "Comprar uma ação", que é o passo a passo da compra a mercado. (1) **Ordem a mercado e limitada**, conceito com figura própria no molde da correlação (`features/tutorial/figure/`): o livro de ofertas com as vendas em cima e as compras embaixo; a ordem a mercado come a melhor oferta na hora e, se a quantidade passa dela, a seguinte, mais cara; a limitada entra na fila no preço dela e espera, e quando o preço desce até ela, executa. O "Bom e ruim" sai do textão e vira cena: a mercado executa na hora, mas pode pagar mais; a limitada garante o preço, mas pode não executar. (2) **Comprar com ordem limitada**, passo a passo na boleta real: a boleta começa em Comprar e A mercado; o cursor clica em "Limitada" e a boleta muda na hora; digita o preço; confirma; a ordem aparece pendente e executa quando o preço chega. O conceito "preço limite" sai da lista do card da boleta e da renda variável, e o livro de ofertas da figura é o mesmo exemplo que aquele card usa em "De onde vêm essas ofertas". **Módulos:** `topics/order-types.tsx` vira a figura, um tópico novo para o passo a passo, as entradas em `lib/topics.ts` e o ID novo em `shared/lib/tutorial-topic-ids.ts`. Usa o cursor reto do card dos passo a passo.

<a id="f427"></a>
**F427 — Médias móveis em dois tópicos: o que é e como ler.** Serve N25 e N19; condicionado por D27 e D28. **Hoje:** "Médias móveis" junta a definição (passos 1 a 3) e a leitura (passo 4), e o uso fica num "Bom e ruim" de texto longo. **O que muda:** dois tópicos na trilha "Ler o gráfico". (1) **O que é uma média móvel**: os passos 1 a 3 de hoje, com a mesma figura. (2) **Como ler as médias móveis**, uma cena por caso, cada uma com a sua parte da figura acesa: a curta cruza a longa para cima, o que costuma ser lido como sinal de alta; cruza para baixo, sinal de baixa; e a ressalva, num mercado andando de lado, em que as linhas se cruzam várias vezes e cada sinal falha. A cena diz também que o sinal vem atrasado (no exemplo de hoje, veio no dia 11, com o preço já 24% acima). O texto fala em "costuma ser lido como" e não em "indica", porque a evidência de que o cruzamento dá lucro é fraca e mista. O "Bom e ruim" em textão sai: as cenas o mostram. **Módulos:** `topics/moving-averages.tsx` dividido em duas cenas, as entradas em `lib/topics.ts`, o ID novo em `shared/lib/tutorial-topic-ids.ts`; o ⓘ das médias no gráfico aponta para "O que é", e o "Como ler" fica ligado ao fim dele.

<a id="f428"></a>
**F428 — Chamada de margem vende ao preço da abertura.** Serve N33 e N43. **Hoje:** a operação com a parte do jogador abaixo de 30% no fechamento recebe a chamada e tem até a abertura seguinte; na abertura, `_enforce_margin_calls` (`backend/features/simulation/simulation.py`) roda antes de `update_market_data` e fecha a operação inteira ao preço do fechamento que disparou a chamada (`call.price`). Com isso, a queda na abertura não pesa: no exemplo do Como jogar, a chamada a R$ 28 vende a R$ 28 e sobram R$ 800 dos R$ 2.000, quando o tópico diz R$ 27 e R$ 700. E como a checagem da abertura reusa o mesmo fechamento, a abertura acima do gatilho não cancela a chamada. **O que muda:** como numa corretora, a venda forçada sai no preço do momento. Na abertura, depois de o candle do dia entrar e antes de o livro executar qualquer ordem, a parte do jogador é medida de novo com o preço de abertura: se continua abaixo de 30%, a operação fecha inteira a esse preço; se a ação abriu de volta acima do gatilho, ou se o jogador reduziu a posição, não há venda. O aviso de corte (`MarginCutLineDTO`) traz o preço e o resultado da abertura. Desdobramentos e proventos do dia continuam entrando antes, e a medida já vê a unidade nova. **Testes:** abertura abaixo do fechamento vende mais barato e o prejuízo cresce; abertura acima do gatilho não vende; venda a descoberto com abertura acima vende mais caro; caixa negativo depois do corte continua gerando a pendência de saldo negativo. **Módulos:** `simulation.py` (`_enforce_margin_calls` e a ordem dentro do pregão), `features/variable_income/leverage.py` (o status ao preço dado) e os testes da chamada de margem.

<a id="f429"></a>
**F429 — Nota de risco conta a margem e a venda a descoberto como dívida.** Serve N33. **Hoje:** a parte de alavancagem da nota (40 dos 100 pontos, `backend/features/credit/rating.py`) é dívida ÷ patrimônio, e a dívida é só a do crédito bancário (`credit_book.debt`, somado em `simulation_engine.py`). Quem tem R$ 10.000 e compra R$ 30.000 com R$ 20.000 de margem fica com alavancagem 0 e os 40 pontos inteiros; a margem só pesa de forma indireta, quando o prejuízo encolhe o patrimônio. **O que muda:** a dívida da nota passa a somar o crédito bancário, o empréstimo da compra com margem e o valor de mercado das ações vendidas a descoberto (a obrigação de recomprá-las). O patrimônio continua o líquido de hoje, que já desconta o empréstimo e põe a posição vendida como negativa. No exemplo, a alavancagem vai de 0 para 2 (R$ 20.000 ÷ R$ 10.000) e a parte de alavancagem cai de 40 para 0 pontos. A regra vale para todo cliente com nota, jogador ou bot. Na partida em curso, a nota muda no próximo fechamento de mês. A dica da alavancagem na tela do crédito passa a dizer o que entra na conta. **Testes:** compra com margem e venda a descoberto sobem a alavancagem; só crédito dá o mesmo número de hoje; patrimônio zero ou negativo continua sem pontuar. **Módulos:** `rating.py`, `simulation_engine.py` (a dívida que vai para a nota), `credit_book.py` (o retrato mensal) e o texto da métrica no front.

<a id="f430"></a>
**F430 — Trilha "Operar alavancado" do Como jogar.** Serve N25 e N33; condicionado por D27 e D28. **Hoje:** o corte de perdas forçado só existe na compra com margem e na venda a descoberto, e o Como jogar não ensina nenhuma das duas; a figura do corte não mostra onde fica o gatilho nem a venda terminando em prejuízo, e a Alavancagem fala só do empréstimo. **O que muda:** a trilha "Operar alavancado", na Renda variável, com quatro tópicos em ordem. (1) **Alavancagem**, ampliada para as três formas de operar com mais do que se tem: o empréstimo, a compra com margem e a venda a descoberto, e a nota de risco contando as três. (2) **Compra com margem**, passo a passo na boleta real: escolher a margem, a boleta mostra o valor emprestado e o juro, confirmar, e o gráfico da ação mostra a linha da chamada com a área hachurada embaixo, a faixa de preço em que a posição é encerrada à força. (3) **Venda a descoberto**, passo a passo: vender sem ter a ação, a boleta mostra a garantia presa, o aluguel e os proventos que o vendido paga, e o gráfico mostra a hachura acima da linha da chamada. (4) **Corte de perdas forçado**: a figura ganha a linha do gatilho com a área hachurada, o fechamento entrando nela e a venda na abertura terminando em prejuízo (a R$ 27, dos R$ 2.000 sobram R$ 700). Os conceitos "compra com margem e o juro dela" e "venda a descoberto, o aluguel e os proventos" saem do card da boleta e da renda variável e viram estes passo a passo. **Módulos:** `topics/` (Alavancagem, dois passo a passo novos, o corte), as entradas em `lib/topics.ts`, os IDs em `shared/lib/tutorial-topic-ids.ts`; o passo a passo reusa a hachura de `features/variable-income/lib/order-lines-primitive.ts` no gráfico do palco. Depende da venda na abertura e da nota contando a margem, porque os textos as descrevem.

<a id="f431"></a>
**F431 — Correções do playtest de 21/12: sorteio pela nota, formulário do gasto, juros compostos e cenas do Como jogar que não aparecem.** Achados na partida de 21/12/2026, quase toda no Como jogar. A régua única do imposto do setor saiu deste card e virou a [F438](#f438), porque pede alíquota própria no motor. Decidido em 21/12/2026:

- **Linha preta no sorteio pela nota:** no "Sortear · Pela nota" dos bots, a faixa entre as duas alças é um contorno escuro de 2px (`RangeSlider` com `variant="outline"`, `frontend/shared/components/preset-draw-field.tsx:168-178`; o contorno é o `RangeBar` em `frontend/shared/components/ui/slider.tsx:124-128`). O contorno sai: as alças ficam, e o trecho escolhido das faixas coloridas (Fácil a Lendário) aparece mais vivo que o resto, que fica esmaecido. O destaque nasce como variante do `RangeSlider`.
- **Ordem do formulário do gasto:** em `frontend/features/government/components/spending-form.tsx:85-109`, o "Novo valor" vem antes do nome do programa e do setor da obra. A ordem passa a ser nome do programa, setor da obra e, por último, o novo valor, logo acima dos efeitos da medida (a curva do IPCA e os outros quadros, `new-measure-dialog.tsx:401-415`), para ver o efeito enquanto se mexe na barra.
- **Juros compostos como no desenho aprovado:** com os 4 passos e os textos do desenho, e as colunas crescendo ano a ano enquanto a cena toca, a cena (`frontend/features/tutorial/topics/compound-interest.tsx`) mostra os juros sobre juros hachurados e quase invisíveis, sem a linha dos juros simples e sem a leitura do ano. Ela passa a seguir a variante 1 de `.claude/trabalho/desenho-conceito/index.html` (modo foto `index.html?v=1&foto=1&estado=compostos&passo=4`): coluna em três cores fortes (os R$ 10.000, os juros sobre os R$ 10.000 e os juros sobre juros), linha tracejada dos juros simples na divisa das duas cores de cima, "Ano N" com o valor de cada jeito e o ganho do ano acima do gráfico, e a chave "R$ 5.937 sobre juros" na última coluna.
- **Cartão do passo cortado:** o cartão azul do passo atual (`frontend/features/tutorial/components/step-list.tsx:53-56`, `ring-1`) tem as bordas laterais cortadas pela coluna com rolagem (`frontend/features/tutorial/components/topic-view.tsx:31`, `overflow-y-auto` sem respiro lateral). Visto em "Inflação e retorno real". O anel aparece inteiro.
- **Comprar com margem e Vender a descoberto não abrem:** as duas mostram "A animação não carregou", o aviso do `IllustrationBoundary` (`frontend/features/tutorial/components/illustration-boundary.tsx`) quando a cena dá erro. São as duas únicas cenas que montam o gráfico real da ação (`StockChart`, em `topics/margin-buy.tsx:47-57` e `topics/short-sell.tsx`), que chama consultas da tela da ação (catálogo de padrões, eventos, notícias) fora dela. A causa é achada pelo erro no console e corrigida; as duas tocam até o fim.
- **Gráfico de linhas vazio:** "Risco e retorno" saiu com o gráfico vazio no passo 4 e "Níveis de Fibonacci" não mostra a animação. As duas usam o `Figure.Lines` (`frontend/features/tutorial/figure/lines.tsx`), que revela as linhas por um recorte com a largura medida (`:74-76` e `:161-169`; antes de medir, a largura é negativa). A causa é achada no navegador; o conserto vale para as 18 cenas que usam o `Figure.Lines`, conferidas uma a uma.
- **Passo 5 de "Comprar com ordem limitada":** o destaque do passo da ordem pendente passa a acender também a linha da ordem no livro de ofertas embaixo, para ver que ela entrou na fila, e o contorno do cartão com o Cancelar fica igual ao das outras peças do palco.
- **Barra de rolagem em "Comprar uma ação":** a tabela de ações dentro da cena (`frontend/features/tutorial/topics/buy-stock.tsx:36-38`, `MarketTable` com o `overflow-x-auto` do `Table` em `frontend/shared/components/ui/table.tsx:24`) mostra a barra horizontal. Ela some na cena; a tabela do app não muda.

**Testes:** `margin-buy` e `short-sell` montam sem cair no aviso de erro (teste de render no vitest, se o ambiente do gráfico permitir).

<a id="f432"></a>
**F432 — Varredura das animações do Como jogar.** Pedido no playtest de 21/12/2026: boa parte dos 88 tópicos foi feita sem a impeccable e ficou abstrata, mostrando só números e cartões, o que quase não ensina. A Lilo apontou os que viu (os cards de refazer de cada trilha) e pediu uma passada geral nos outros. **Como:** Haikus assistem cada tópico no navegador (app de teste, foto por passo) e leem a cena, e classificam cada um: figura própria que mostra o mecanismo (bom), abstrato ou parecido com os outros (números e cartões, sem a causa), quebrado, ou em dúvida. O caso em dúvida vai a um Opus, e se a dúvida continuar, à Lilo. **Referência do que é bom:** "Nota de risco" e "Correlação" (figura dedicada ao conceito; se a varredura acusar essas duas, é falso positivo) e o desenho aprovado dos juros compostos. **Entrega:** uma tabela por trilha (tópico · o que a cena mostra · veredito · o que falta ensinar), e só o que a Lilo escolher pelo nome entra num card de refazer. Os tópicos já listados nos cards de refazer ficam de fora.

<a id="f433"></a>
**F433 — Skill de animação para o Como jogar: pesquisa e teste com e sem.** Pedido no playtest de 21/12/2026: as animações de conceito feitas sem a impeccable ficaram abstratas (números e cartões na tela), e a pergunta é se existe uma skill ou plugin de animação que melhore o resultado, como a impeccable melhorou o desenho de tela no experimento de 07/12 (`.claude/trabalho/experimento/gabarito.md`). **Passos:** (1) Pesquisa geral, sem citar Instagram: skills e plugins do Claude Code para animação e ilustração didática na web (SVG, Motion, Remotion, Lottie e o que mais aparecer), feita por Haikus em buscas separadas. (2) Só depois, a pesquisa das animações do Instagram "feitas com Claude": o que estão usando. (3) Uma ferramenta só entra no teste se as duas pesquisas, feitas sem saber uma da outra, chegarem nela. (4) Teste cego no molde do experimento de 07/12: o mesmo tópico (um dos que a Lilo apontou como ruins, por exemplo "Prêmio de risco do Tesouro") desenhado pela impeccable sozinha e pela impeccable com a skill nova, duas variantes cada, fotos e vídeo rotulados só por letra, com o custo de cada rodada medido. (5) O resultado decide se as rodadas de refazer as animações usam a skill. **Liberdade da cena:** a cena não precisa ser só gráfico animado; pode ter objetos, ícones, calendário, outros tipos de gráfico, desde que deixe o conceito mais didático.

<a id="f434"></a>
**F434 — "Bom e ruim" com o bom separado do ruim.** Pedido no playtest de 21/12/2026: o aviso "Bom e ruim" dos tópicos de conceito é um bloco azul com "Bom: … Ruim: …" num parágrafo só (`frontend/features/tutorial/components/topic-view.tsx:44-58`, campo `callout: string` em `frontend/features/tutorial/lib/topics.ts:59-60`), e os dois lados se confundem. A ideia dela: o bom em verde e o ruim em vermelho, ou em seções. **Antes do código:** o desenho pela impeccable, com o "Juros compostos" de hoje e duas variantes. O `callout` vira dois campos (`good` e `bad`) nos 79 tópicos de conceito que têm o aviso; os três sem ele (ordem a mercado e limitada, médias móveis, como ler as médias móveis) continuam sem. Decidido em 21/12/2026: 76 avisos seguem "Bom: … Ruim: …" e se dividem por script; os três em prosa corrida (Onde pôr o dinheiro, Alavancagem e Nota de risco) são reescritos em bom e ruim, e a Lilo confere os textos antes do commit.

<a id="f435"></a>
**F435 — Animações dos Fundamentos refeitas pela impeccable.** Pedido no playtest de 21/12/2026: os tópicos de "Antes de investir" feitos sem a impeccable ficaram abstratos e destoam dos bons. **Tópicos:** "Onde pôr o dinheiro"; "Risco e retorno" (ocupa espaço e ilustra pouco); "Diversificação"; "Inflação e retorno real" (talvez esteja bom: rever se dá para melhorar); "Liquidez e prazo"; "A previsão da meta". **Como (igual nos três cards de refazer):** a impeccable desenha cada tópico na sessão principal, com a cena de hoje ao lado e duas variantes, e com a skill de animação se o teste dela der vantagem. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não só os números e cartões (o exemplo da Lilo é o prêmio de risco do Tesouro, que só faz sentido com a dívida subindo e descendo ao lado). A cena pode ter objetos, ícones, calendário e outros gráficos além da animação. O roteiro dos passos fica onde está bom e muda onde a cena nova pedir. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos. Tópicos que a varredura achar e a Lilo escolher entram no card da trilha deles.

<a id="f436"></a>
**F436 — Animações da Renda variável refeitas pela impeccable.** Pedido no playtest de 21/12/2026: os tópicos de conceito da renda variável feitos sem a impeccable ficaram abstratos ou quebrados. **Tópicos:** "Preço médio" (o roteiro está bom; melhorar a ilustração e o exemplo); "Ordem com gatilho (stop)"; "Alvo e proteção"; "Corte de perdas forçado" (a linha de corte aparece desde o começo, e a cena mostra o lucro ou o prejuízo da posição); "Como ler um padrão de vela" (completamente quebrado); "Proventos, DY e YoC" (por exemplo, um calendário com os meses passando e os proventos caindo); e "Níveis de Fibonacci", conferido depois que o conserto do gráfico de linhas fizer a cena aparecer. **Junto, achado na varredura:** no "Resumo técnico", o passo 3 põe os rótulos "dia 50" e "R$ 38,50" um em cima do outro no gráfico. "Comprar com margem" e "Vender a descoberto" só voltam aqui se, depois do conserto, ainda estiverem ruins. **Como (igual nos três cards de refazer):** a impeccable desenha cada tópico na sessão principal, com a cena de hoje ao lado e duas variantes, e com a skill de animação se o teste dela der vantagem. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não só os números e cartões (o exemplo da Lilo é o prêmio de risco do Tesouro, que só faz sentido com a dívida subindo e descendo ao lado). A cena pode ter objetos, ícones, calendário e outros gráficos além da animação. O roteiro dos passos fica onde está bom e muda onde a cena nova pedir. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos. Tópicos que a varredura achar e a Lilo escolher entram no card da trilha deles.

<a id="f437"></a>
**F437 — Animações da Renda fixa e do Tesouro refeitas pela impeccable.** Pedido no playtest de 21/12/2026. **Tópicos:** "Aplicar em renda fixa" (entre o passo 2 e o 3 o tempo passa, mas a cena salta direto do depósito para o resgate e parece que o dinheiro entra e sai na hora: falta mostrar o tempo correndo e o dinheiro rendendo); "Marcação a mercado"; "Conta em dólar" e "Selic, Prefixado e IPCA+" (achados na varredura: a cena é uma pilha de cartões que acende um por passo, sem desenhar o dólar contra o CDI nem a régua que compara os três títulos); "Prêmio de risco do Tesouro" (abstrato demais: o jogador não vê que o prêmio vem da dívida, e a cena precisa da dívida subindo e descendo ligada ao prêmio). **Como (igual nos três cards de refazer):** a impeccable desenha cada tópico na sessão principal, com a cena de hoje ao lado e duas variantes, e com a skill de animação se o teste dela der vantagem. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não só os números e cartões (o exemplo da Lilo é o prêmio de risco do Tesouro, que só faz sentido com a dívida subindo e descendo ao lado). A cena pode ter objetos, ícones, calendário e outros gráficos além da animação. O roteiro dos passos fica onde está bom e muda onde a cena nova pedir. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos. Tópicos que a varredura achar e a Lilo escolher entram no card da trilha deles. **Decidido em 21/12/2026, no teste da skill de animação:** o "Prêmio de risco do Tesouro" parte do desenho do termômetro da dívida (a dívida de 0 a 120% do PIB ao lado dos três títulos novos, com a barra base e o prêmio por cima), e a cobertura automática sai do tópico. O passo 3 diz que quem compra ganha a taxa maior e que, se a dívida cai, o prêmio cai junto; o passo 4 mostra o governo pagando mais juros em cada título novo e perdendo aprovação, mais entre investidores e aposentados. O aviso fica: bom, aproveitar um prêmio alto sabendo que ele vem do risco do país; ruim, como presidente, deixar a dívida passar de 50% do PIB faz cada título novo sair mais caro para o governo e derruba a aprovação. A "Marcação a mercado" passa a contar que a perda se realiza na venda, seja o jogador vendendo, seja a cobertura vendendo para pagar uma despesa, e que quem compra com a taxa alta leva vantagem. **Método dos tópicos refeitos (aqui e nas outras duas trilhas):** em cada tópico, uma variante sai da impeccable sozinha e a outra da impeccable com o Motion, embaralhadas e às cegas; depois de 3 ou 4 tópicos, o placar decide o método dos restantes.

<a id="f438"></a>
**F438 — Alíquota própria do setor, de 0% ao teto, numa régua só.** Pedido no playtest de 21/12/2026. No diálogo de nova medida de imposto do setor, o seletor "Taxar a mais | Isentar" e a barra "Quanto (pontos)" (`frontend/features/government/components/new-measure-dialog.tsx:332-370`) complicam o que no imposto geral é uma régua só. **Decidido em 21/12/2026:** o seletor sai e fica uma régua em %, igual à da alíquota geral: vai de 0% (Isento) até a alíquota geral mais 20 pontos, nasce na alíquota de hoje do setor com a marca "Hoje X%", e a descrição embaixo acompanha a posição. Abaixo da geral, a régua dá um benefício fiscal: o setor paga menos que a média (com a geral em 15%, um setor em 10%). Hoje o motor só aceita isentar (0%) ou somar de 0,1 a 20 pontos à geral (`backend/features/government/government_book.py:3564-3571`), porque a expansão de governo nasceu com esses dois exemplos de medida. **O motor guarda a distância da geral:** a régua mostra a alíquota em %, e a medida grava quantos pontos o setor fica acima ou abaixo da geral (de −geral a +20; 0% continua a isenção). Com a geral em 15%, "Energia 10%" grava −5 pontos; se a geral for a 20%, a energia vai a 15%, e o day trade do setor anda os mesmos pontos (20% − 5 = 15%), como os pontos de hoje (`backend/features/variable_income/income_tax.py:219-230`, `:329-342`). Os saves da 5.0 abrem sem conversão. Se a geral cair abaixo da distância, a alíquota do setor para em 0%. Voltar à geral também é uma escolha da régua. **Efeitos do benefício parcial, pela fração do desconto:** a parte do imposto que o setor deixou de pagar (desconto ÷ geral) pesa no preço e nos eleitores. Com a geral em 15%, um setor a 7,5% tem metade do desconto: as ações sobem 5% em 6 meses, em vez dos 10% da isenção (`backend/features/government/sector_boost.py:20,46-48`), e os eleitores reagem a meio passo da isenção (`backend/features/government/voters.py:535-563`). A isenção total e o acima da geral ficam como hoje: a isenção vale 1 passo e +10% no preço, e cada 5 pontos acima vale 1 passo ao contrário, sem mexer no preço. **Promessa:** a de setor continua só isentar, cumprida com a régua em 0% (`backend/features/government/promises.py:88-90`, `frontend/features/government/components/promise-editor.tsx`). **Também muda:** a tabela "Medidas por setor" (`frontend/features/government/components/taxes-card.tsx:130-164`) e o orçamento (`backend/features/government/budget.py:137-154`) mostram a alíquota do setor; o guia do governo (`docs/docs/como-usar/governo.md:196-201`) passa a descrever a régua. **Testes:** pytest do pedido (0%, abaixo da geral, igual à geral, no teto, acima do teto recusado), do IR com setor abaixo da geral no comum e no day trade, do impulso e dos eleitores pela fração do desconto, e do save com as medidas de hoje; vitest da régua.

<a id="f439"></a>
**F439 — Animações de Fundos e gestoras refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. **Tópico de teste:** "Taxas da gestora e marca d'água" (a taxa de performance só incide sobre o que passa do pico anterior, e hoje isso é só número). **Os outros:** "Ágio, P/VP e preço de ranking" (a diferença entre o valor da cota e o preço nunca é desenhada); "Rendimento da gestora"; "Emissão de cotas"; "Controle e fusão". **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

<a id="f440"></a>
**F440 — Animações da Análise refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. Aqui a cena só acende cartões com os números do texto, sem figura do que eles explicam. **Tópico de teste:** "Giro e custo de impacto" (nenhuma figura mostra a compra que empurra o preço). **Os outros:** "Retorno sobre o aportado" (falta o aporte contra o ganho); "Ler o backtest". **Junto, fora da rodada de teste:** no "Retorno anual e acumulado", o passo 2 diz que o patrimônio "passa de R$ 13.000"; o texto passa a dizer o valor que a barra mostra, R$ 13.200. **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

<a id="f441"></a>
**F441 — Animações do Crédito refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. **Tópico de teste:** "Atraso e cheque especial" (o juro que se acumula com o tempo não aparece). **Os outros:** "Consignado"; "Juro do empréstimo e Tabela Price" (o gráfico das parcelas fica vazio nos passos 1 e 2, que falam do juro, e só aparece no 3). **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

<a id="f442"></a>
**F442 — Animações de Governo e economia refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. Vale para os 14 tópicos da trilha. **Tópico de teste:** "As ligações da economia" (quatro efeitos em cadeia, Phillips, hiato, impulso fiscal e efeito expulsão, que hoje são quatro cartões soltos). **Os outros:** A SELIC e o Copom; Juro real e inflação; O dólar e a bolsa; A conta do governo; Impostos, gastos e a fila das medidas; A base do governo; Emendas e favorecimento; Como os votos viram cadeiras; Pesquisas: intenção, válidos e margem; Apoio, rejeição e afinidade; Promessas, capital político e legado; Estatais; Fundar, vender e o Fundo Soberano. Em alguns deles o cartão aceso não é o que o texto do passo cita; a cena nova acerta a ordem. **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

<a id="f443"></a>
**F443 — Animações de Sua profissão refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. Vale para os 13 tópicos da trilha. **Tópico de teste:** "O Bancário e o Tesouro prefixado" (junta a profissão a um título, e a ligação entre os dois só existe no texto). **Os outros:** A renda da profissão; Demissão e imprevisto de saúde; Experiência no setor; O regime CLT; A sala do Corretor; O capital da empresa; O preço do Autônomo; O dólar travado do Exportador; O aluguel do Locador; O primeiro emprego; O Auxílio e o Pé-de-Meia; A previdência do Aposentado. **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

<a id="f444"></a>
**F444 — Visual da docs com a identidade do jogo.** Serve N25; condicionado por D21. **Para quem:** quem lê a docs, dentro e fora do jogo: o jogador leigo, quem avalia o projeto e, na API, quem escreve um bot. **Hoje:** a docs é o tema padrão do Docusaurus (`docs/src/css/custom.css` é o do template, só com o azul trocado) e não usa nada do `DESIGN.md` do jogo. Medido na crítica: sem busca; linhas de 93 a 119 caracteres em 1920; rodapé de 270 px, que no fim da página empurra a barra lateral para cima; na API, rótulos e tags em inglês, 27 categorias soltas (a "Operations" junta 22 rotas de três telas), exemplo que abre em C# e aponta para um servidor sem endereço, e os campos `type` e `action` da ordem sem os valores aceitos. **Decidido em 22/12/2026**, a partir de um desenho iterado com a impeccable: (1) **Moldura:** topo com Documentação, API, Novidades, busca, GitHub e tema; menu da esquerda azul-marinho, igual à barra lateral do jogo, nos dois modos de cor; rodapé de uma linha; IBM Plex Sans, com a Mono só em código; os tokens do `DESIGN.md` no `custom.css`. (2) **Introdução:** a frase principal, um parágrafo e os botões de baixar e de primeiros passos ao lado de uma captura grande do jogo; abaixo, três colunas (Quero jogar, Quero entender, Quero programar), cada página com uma linha que a explica; depois, "Como usar, por assunto" e "Tipos de partida" lado a lado. (3) **Guia:** cerca de 70 caracteres por linha, o recorte da tela logo abaixo do título da seção, índice à direita. (4) **Busca local** no topo, com Ctrl+K, índice gerado no build e nenhum serviço externo, cobrindo os guias. (5) **API no Scalar**, em português e no tema da docs, no lugar do docusaurus-openapi-docs: lê o `openapi.json`, mostra sempre a versão em desenvolvimento e fica fora das versões congeladas da docs; curl primeiro; o botão de testar fica escondido, porque o site publicado não alcança o servidor de quem lê. Os endereços antigos de `/api/...` redirecionam para a página nova. (6) **OpenAPI 100% gerada do código**, sem descrição, exemplo ou página de entrada escritos à mão: um enum de tags em português em que cada tag declara o seu bloco (Sessão, Mercado e ordens, Carteira, Governo, Gestoras, Sistema), usado pelos routers e de onde o app gera o `x-tagGroups`; "Operations" se divide em Renda variável, Renda fixa e Tesouro; o endereço do servidor local entra no app; `type` e `action` passam a usar os enums que já existem. Mudou o OpenAPI, `pnpm openapi`. **Depois:** imagens novas dos guias vêm da demonstração regravada (F139). Gatilho: depois da reorganização da docs.

---

## 🚫 Descartado

| ID | Tipo | Resumo | Serve |
| --- | --- | --- | --- |
| **F132** | Feature | Tópico "Entrar na sala" do Como jogar | N25 |
| **F380** | Spike | Reavaliar o stop avulso depois do Como jogar | N43, N25 |
| **F414** | Feature | Tópicos de conceito do lobby, dos bots e do modo automático | N25 |
| **F418** | Feature | Tópico "Avançar o tempo" do Como jogar | N25 |
| **F420** | Feature | Tópico "Ler as estatísticas" do Como jogar | N25 |

<a id="f132"></a>
**F132 — Descartado.** 🚫 O Como jogar ensina o que se faz dentro da partida; entrar na sala, ajustar as regras e iniciar acontecem antes dela e se explicam na própria tela do lobby.

<a id="f380"></a>
**F380 — Descartado.** 🚫 Decidido em 22/12/2026 não reavaliar o stop avulso: ele continua na boleta como está, e quem o explica é o Como jogar.

<a id="f414"></a>
**F414 — Descartado.** 🚫 O Como jogar ensina o que se faz dentro da partida; as regras da sala, os bots e o modo automático ficam com as dicas curtas de hoje.

<a id="f418"></a>
**F418 — Descartado.** 🚫 Avançar o tempo virou um objetivo da primeira partida guiada (F422): o controle do tempo se aprende jogando, com o mês virando de verdade.

<a id="f420"></a>
**F420 — Descartado.** 🚫 Ler as estatísticas virou um objetivo da primeira partida guiada (F422): o jogador abre o relatório da própria partida para ver se bateu o CDI.
