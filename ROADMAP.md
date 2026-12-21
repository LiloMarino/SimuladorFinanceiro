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
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F347](#f347) | — | — | — |
| **N7** | — | Que o simulador cobre os custos de operar do mercado real | — | — | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397) | — | — | — |
| **N9** | — | Saber num número só quem jogou melhor, pesando retorno e risco — e entender de onde vem esse número | — | — | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N11** | — | Que o cenário econômico simulado seja o histórico real | — | — | — | — | — |
| **N12** | — | Continuar jogando depois do último dia com dado real | — | — | — | — | — |
| **N13** | — | Saber que dados a base tem e mantê-los atualizados, fora da partida | — | — | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | [F56](#f56) | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F123](#f123) | — | — | — |
| **N19** | — | Analisar um ativo com as ferramentas de um trader | — | [F131](#f131), [F193](#f193), [F411](#f411), [F426](#f426), [F427](#f427) | — | — | — |
| **N20** | — | Reconhecer cada jogador, de relance, pela mesma cor e sigla em todo lugar | — | — | — | — | — |
| **N21** | — | Jogar "na unha", sem a interface apontar a melhor escolha | — | — | — | — | — |
| **N22** | — | Ter objetivos para buscar além de vencer a partida | — | [F123](#f123), [F159](#f159) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | — | — | — | — |
| **N24** | — | Saber onde está a lentidão durante uma partida | — | — | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F133](#f133), [F139](#f139), [F140](#f140), [F141](#f141), [F158](#f158), [F193](#f193), [F225](#f225), [F380](#f380), [F395](#f395), [F410](#f410), [F411](#f411), [F412](#f412), [F413](#f413), [F415](#f415), [F416](#f416), [F417](#f417), [F419](#f419), [F421](#f421), [F422](#f422), [F423](#f423), [F424](#f424), [F425](#f425), [F426](#f426), [F427](#f427), [F430](#f430) | — | — | — |
| **N26** | — | Achar a causa de um erro sem vasculhar o log inteiro | — | — | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | — | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | [F428](#f428), [F429](#f429), [F430](#f430) | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F227](#f227), [F284](#f284) | — | — | — |
| **N39** | — | Chegar ao primeiro dia da partida com as próprias escolhas já feitas | — | — | — | — | — |
| **N40** | — | Jogar partidas longas e na velocidade máxima sem a tela travar | — | — | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F225](#f225), [F227](#f227), [F415](#f415) | — | — | — |
| **N42** | — | Chegar a um estado da partida sem jogar até ele | — | — | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F380](#f380), [F396](#f396), [F428](#f428) | — | — | — |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.2 | — | — | — | 🔍 |
| [**F6**](#f6) | Feature | Link de convite pela internet no lobby | M27 · 5.2 | — | Médio | Bom | ⏳ |
| [**F56**](#f56) | Feature | Novidades no app | M27 · 5.2 | — | Baixo | Bom | ⏳ |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.2 | — | Baixo | Bom | ⏳ |
| [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | M27 · 5.2 | — | Baixo | Médio | ⏳ |
| [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | M28 · 5.1 | — | Médio | Bom | ⏳ |
| [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | M28 · 5.1 | — | Médio | Bom | ⏳ |
| [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | M28 · 5.1 | — | Alto | Bom | ⏳ |
| [**F141**](#f141) | Docs | README com as features de hoje | M28 · 5.1 | — | Baixo | Excelente | ⏳ |
| [**F159**](#f159) | Feature | Rodada de novas conquistas e revisão das existentes | M28 · 5.1 | — | — | — | 🔍 |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | — | Médio | Médio | 💤 |
| [**F225**](#f225) | Docs | Conceitos de economia real na docs e nomeados na tela | M28 · 5.1 | — | Alto | Bom | ⏳ |
| [**F227**](#f227) | Feature | Intensidade das ligações e laboratório da economia | M28 · 5.1 | — | Alto | Médio | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | — | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | — | — | — | 🔍 |
| [**F380**](#f380) | Spike | Reavaliar o stop avulso depois do Como jogar | M28 · 5.1 | — | — | — | 🔍 |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.2 | — | Baixo | Bom | ⏳ |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | — | — | — | 🔍 |
| [**F417**](#f417) | Docs | Versão da docs por versão do jogo | M28 · 5.1 | — | Médio | Bom | ⏳ |

<details>
<summary><strong>Concluído / decidido / descartado (52 itens — clique pra expandir)</strong></summary>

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
| **D21** | — | O jogo ensina a jogar, a docs explica o modelo | — | [F133](#f133), [F140](#f140), [F193](#f193), [F225](#f225), [F227](#f227), [F410](#f410), [F411](#f411), [F412](#f412), [F413](#f413), [F415](#f415), [F416](#f416), [F417](#f417), [F419](#f419), [F421](#f421), [F422](#f422) | — | — | ✅ |
| **D22** | — | O k do impacto de preço fica sem teto, avisa acima de 0,10, e o impacto vale só do pregão seguinte | — | — | — | — | ✅ |
| **D23** | — | A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia | — | — | — | — | ✅ |
| **D24** | — | Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos | — | — | — | — | ✅ |
| **D25** | — | Uma versão maior junta todas as quebras e remove a retrocompatibilidade | — | — | — | — | ✅ |
| **D26** | — | O gerador sempre gera um futuro plausível | — | — | — | — | ✅ |
| **D27** | — | A dica lê o número, o Como jogar ensina o conceito | — | [F133](#f133), [F193](#f193), [F225](#f225), [F410](#f410), [F411](#f411), [F412](#f412), [F413](#f413), [F415](#f415), [F416](#f416), [F422](#f422), [F423](#f423), [F426](#f426), [F427](#f427), [F430](#f430) | — | — | ✅ |
| **D28** | — | O ensino tem quatro camadas, e o que se ensina decide a camada | — | [F419](#f419), [F421](#f421), [F422](#f422), [F423](#f423), [F425](#f425), [F426](#f426), [F427](#f427), [F430](#f430) | — | — | ✅ |
| [**F131**](#f131) | Feature | Catálogo de padrões de vela | M28 · 5.1 | — | — | — | ✅ |
| [**F132**](#f132) | Feature | Tópico "Entrar na sala" do Como jogar | — | — | — | — | 🚫 |
| [**F133**](#f133) | Feature | Tópicos de conceitos do Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F158**](#f158) | Melhoria | Animações do Como jogar revistas | M28 · 5.1 | — | — | — | ✅ |
| [**F193**](#f193) | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F410**](#f410) | Melhoria | ⓘ em dois gestos: o mouse mostra a dica, o clique abre o Como jogar | M28 · 5.1 | — | — | — | ✅ |
| [**F411**](#f411) | Feature | Tópicos de conceito da boleta e da renda variável | M28 · 5.1 | — | — | — | ✅ |
| [**F412**](#f412) | Feature | Tópicos de conceito das estatísticas e do backtest | M28 · 5.1 | — | — | — | ✅ |
| [**F413**](#f413) | Feature | Tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos | M28 · 5.1 | — | — | — | ✅ |
| [**F414**](#f414) | Feature | Tópicos de conceito do lobby, dos bots e do modo automático | — | — | — | — | 🚫 |
| [**F415**](#f415) | Feature | Tópicos de conceito do governo, da eleição e da economia | M28 · 5.1 | — | — | — | ✅ |
| [**F416**](#f416) | Feature | Tópicos de conceito da profissão | M28 · 5.1 | — | — | — | ✅ |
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

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.1 — Ensino (M28)

> **Objetivo:** O Como jogar ensina o jogo e os conceitos sobre as telas mais recentes, e a docs, a demonstração e o README mostram o jogo com tudo que entrou.
>
> **Serve:** N25, N19, N22, N15, N41
>
> **Progresso:** 21/30 concluídos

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
| 22 | [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | — | ⏳ Pendente |
| 23 | [**F159**](#f159) | Feature | Rodada de novas conquistas e revisão das existentes | [F123](#f123) | 🔍 Em avaliação |
| 24 | [**F227**](#f227) | Feature | Intensidade das ligações e laboratório da economia | — | ⏳ Pendente |
| 25 | [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | — | ⏳ Pendente |
| 26 | [**F417**](#f417) | Docs | Versão da docs por versão do jogo | [F140](#f140) | ⏳ Pendente |
| 27 | [**F225**](#f225) | Docs | Conceitos de economia real na docs e nomeados na tela | [F140](#f140) | ⏳ Pendente |
| 28 | [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | — | ⏳ Pendente |
| 29 | [**F141**](#f141) | Docs | README com as features de hoje | [F139](#f139) | ⏳ Pendente |
| 30 | [**F380**](#f380) | Spike | Reavaliar o stop avulso depois do Como jogar | [F411](#f411) | 🔍 Em avaliação |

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
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | — | 0 | 🔍 Em avaliação |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | 0 | 🔍 Em avaliação |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | 0 | 🔍 Em avaliação |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F123**](#f123) | Melhoria | Redesenhar o aviso de conquista desbloqueada | M28 · 5.1 · 22º | 1 | Médio | Bom | ⏳ |
| [**F227**](#f227) | Feature | Intensidade das ligações e laboratório da economia | M28 · 5.1 · 24º | 0 | Alto | Médio | ⏳ |
| [**F140**](#f140) | Docs | Docs reorganizada por tipo de leitor | M28 · 5.1 · 25º | 2 | Alto | Bom | ⏳ |
| [**F139**](#f139) | Docs | Demonstração regravada com o jogo de hoje | M28 · 5.1 · 28º | 1 | Médio | Bom | ⏳ |
| [**F380**](#f380) | Spike | Reavaliar o stop avulso depois do Como jogar | M28 · 5.1 · 30º | 0 | — | — | 🔍 |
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
| **F123** | Melhoria | Redesenhar o aviso de conquista desbloqueada | N22, N15 | — | M28 · 5.1 | — | Médio | Baixo | Médio | Bom |
| **F139** | Docs | Demonstração regravada com o jogo de hoje | N25 | — | M28 · 5.1 | — | Médio | Baixo | Alto | Bom |
| **F140** | Docs | Docs reorganizada por tipo de leitor | N25 | D21 | M28 · 5.1 | — | Alto | Baixo | Alto | Bom |
| **F141** | Docs | README com as features de hoje | N25 | — | M28 · 5.1 | [F139](#f139) | Baixo | Baixo | Alto | Excelente |
| **F225** | Docs | Conceitos de economia real na docs e nomeados na tela | N41, N25 | D21, D27 | M28 · 5.1 | [F140](#f140) | Alto | Baixo | Alto | Bom |
| **F227** | Feature | Intensidade das ligações e laboratório da economia | N41, N34 | D20, D21 | M28 · 5.1 | — | Alto | Médio | Médio | Médio |
| **F284** | Feature | Ministério para o partido da base | N34 | — | — | — | Alto | Médio | Médio | Médio |
| **F395** | Docs | README e docs revisados depois do jogo pela internet | N25 | — | M27 · 5.2 | — | Baixo | Baixo | Médio | Bom |
| **F417** | Docs | Versão da docs por versão do jogo | N25 | D21 | M28 · 5.1 | [F140](#f140) | Médio | Baixo | Médio | Bom |

<a id="f6"></a>
**F6 — Link de convite pela internet no lobby.** Origem: #77. Implementa o provider escolhido na F5 como subclasse de `TunnelProvider` (`start`/`stop`/`get_public_url`, a mesma interface do `lan_provider`), selecionável em `[server] provider` do TOML. O link copiável que o lobby já mostra para LAN passa a mostrar a URL pública quando o túnel está ativo. Abrir para a internet exige fechar antes a tomada do host: hoje ser host é ter o nickname do `config.toml`, e com o host desconectado qualquer jogador assume esse nickname por `/api/user/claim` e passa a poder parar a partida e apagar partidas salvas. O app gera um segredo a cada abertura e abre o navegador do host com ele; o servidor reconhece como host só a sessão que apresentou o segredo, e `/api/user/claim` recusa o nickname do host. O endereço de origem não distingue o host, porque num túnel o tráfego de fora costuma chegar ao servidor pela própria máquina. Gatilho: F5 concluída.
**Aceite:** um amigo fora da rede local entra na partida só abrindo o link, sem instalar nada; com o host desconectado, nenhum outro jogador consegue virar host.

<a id="f56"></a>
**F56 — Novidades no app.** Serve N14. Como as notas de patch de um jogo: o `CHANGELOG.md` da F51 vai junto no executável, o backend o serve com a versão, e o lobby mostra as novidades da versão atual. Na primeira abertura depois de atualizar, o card ou o selo de novidades fica em destaque até ser aberto (o navegador guarda a última versão vista); aberto, mostra "O que há de novo na versão X" e dá acesso ao histórico inteiro. O lugar exato no lobby, que já está cheio, sai de uma iteração no Claude Design antes de implementar.

<a id="f60"></a>
**F60 — Modo servidor dedicado (`--headless`).** O mesmo executável, sem o navegador: para rodar numa VPS ou num PC ligado direto, sem ninguém jogando nele. `--headless` na linha de comando, ou `[server] headless = true` no `config.toml`, pula o `webbrowser.open` do `main.py`, que hoje roda sempre que o app é o executável, e imprime no terminal os endereços para entrar (o da rede local e, com a F6, o do túnel). O administrador é quem entra com o apelido de `[host] nickname`, que é como o host é definido hoje (`routes/simulation.py`). Como a recuperação de login é por apelido, num servidor exposto à internet qualquer um que digite esse apelido viraria o host; por isso, no modo servidor, o `config.toml` ganha `[host] pin`, e o login com o apelido do host só passa com ele. Serve a quem quer deixar uma sala aberta para os amigos entrarem quando quiserem, sem depender de o host estar com o computador ligado jogando.

<a id="f81"></a>
**F81 — CORS restrito à mesma origem.** O backend libera CORS para qualquer origem com credenciais (`allow_origins=["*"]` e `allow_credentials=True` no FastAPI, `cors_allowed_origins="*"` no Socket.IO). Não é necessário: o front é servido pelo próprio backend e, no `pnpm dev`, chega pelo proxy do Vite. Hoje o que protege o jogador de um site malicioso aberto durante a partida é o cookie `client_id` com `SameSite=Lax`, que o navegador não manda em requisição de outro site; o CORS liberado só deixa outro site ler as rotas que não pedem identidade. (1) Sai o `CORSMiddleware` de `main.py`. (2) O Socket.IO fica com `cors_allowed_origins` na mesma origem, mais `http://localhost:5173` quando o modo debug estiver ligado: o proxy do Vite troca o `Host` (`changeOrigin: true`) mas mantém o `Origin` do Vite, e o Socket.IO recusaria a conexão em dev sem essa exceção. (3) Teste manual antes de fechar: jogo pelo `localhost`, por outro computador da LAN pelo IP e pelo `pnpm dev`. Gatilho: junto com o link de convite pela internet, quando o servidor passa a ficar exposto fora da LAN.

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

<a id="f139"></a>
**F139 — Demonstração regravada com o jogo de hoje.** Serve N25; retrabalho da F47 e da F48. A última publicação do branch `demo` é de 2026-10-21, e de lá para cá entraram dezenas de features que a demonstração não mostra: modo automático com estratégias e bots na sala, backtest, crédito, governo e eleição, cripto, indicadores técnicos e dicas de análise técnica, presets e linha do tempo do período no lobby, compra a mercado por valor na boleta, a janela "Como jogar". Plano: (1) **Inventário:** cruzar o `git log` de `frontend/src` desde a última publicação com as cenas de `scripts/demo/script.py` (lobby, ações, renda fixa, tempo, estatísticas, fechamento) e as screenshots de `docs/static/demo/screens/`, listando cena por cena o que mudou na tela e o que não tem imagem. (2) **Cenas que mudaram:** o lobby passa pelo preset e pela linha do tempo; a cena de ações usa a compra por valor e mostra o gráfico com um indicador ligado. (3) **Cenas novas:** uma do modo automático (escolher a estratégia e ver o bot negociar) e screenshots de crédito, governo, análise técnica, backtest e "Como jogar"; o banco-base da demo ganha o que essas telas precisarem (um ativo cripto, os indicadores do governo). (4) **Página das imagens:** cada screenshot nova ganha o nome que a página dos docs vai usar, e a lista de screenshots esperadas fica no próprio roteiro, para a reorganização da docs (F140) pedir imagem acrescentando uma linha. (5) `pnpm demo` e `pnpm demo publish`. Gatilho: agora; destrava o README (F141).

<a id="f140"></a>
**F140 — Docs reorganizada por tipo de leitor.** Serve N25; retrabalho da F48. As páginas cresceram junto com as features e misturam três leituras: o passo a passo de quem joga, a referência campo a campo e a explicação de como o simulador calcula (o lobby tem 3 mil palavras e uma seção "Como funciona internamente"; estatísticas e futuro gerado carregam a metodologia inteira no meio do guia). "Novidades" mora dentro de "Como Usar", o "Desenvolvimento" põe o setup lado a lado com notas internas (async × sync, investigação de lentidão, cotações em lote, ordenação de tabelas), e há features sem página para quem joga (modo automático e backtest só aparecem em `desenvolvimento/estrategias.md`; a janela "Como jogar" não aparece em lugar nenhum); a intro e o README ainda dizem "Estratégias automáticas: em breve". Guia de escrita: o Diátaxis (https://diataxis.fr), que separa tutorial (aprender fazendo), guia prático (resolver uma tarefa), referência (consultar) e explicação (entender o porquê). Plano: (1) **Auditoria** página por página contra o app de hoje: o que está desatualizado, o que falta e de qual dos quatro tipos é cada seção, numa tabela entregue ao usuário com a barra lateral proposta antes de mover arquivo. (2) **Barra lateral nova:** "Primeiros passos" (instalação e uma primeira partida curta, apoiada no tour), "Como usar" com uma página curta por tela dizendo o que dá para fazer nela, "Referência" (os campos do lobby, as regras de imposto, os tipos de ordem) e "Como funciona" (a nota da partida, o futuro gerado, o governo, a correlação), para onde a metodologia sai do meio dos guias. "Novidades" vai para a barra superior, ao lado da API. (3) **Desenvolvimento:** o caminho de quem contribui (setup, estrutura de pastas, convenções, contribuindo, versionamento) separado das notas internas, num subgrupo próprio. (4) **Páginas novas:** modo automático e bots na sala, backtest, e a menção à janela "Como jogar" na primeira partida. (5) **Tom:** caixa-alta, negrito em sequência, avisos em excesso e seções "Próximos passos" saem; cada página abre dizendo para que serve a tela, e toda métrica ganha a definição curta e um exemplo numérico. (6) Os links do README, do app (link de ajuda da sala) e entre páginas são conferidos depois de mover, com o build do Docusaurus, que já falha em link quebrado entre páginas (`onBrokenLinks`); os links de fora (README e app) são conferidos à mão. As imagens que faltarem entram no roteiro da demonstração (F139). Gatilho: agora; a auditoria do passo 1 não depende da regravação.

<a id="f141"></a>
**F141 — README com as features de hoje.** Serve N25; retrabalho da F48. O README lista o que o jogo fazia em 2026-10-21 e termina em "Estratégias automáticas: em breve", que já existe. Plano: (1) "O que ele faz" ganha modo automático com estratégias e bots, crédito, governo e eleição, cripto e análise técnica, cada um com uma frase e a imagem da demonstração regravada (F139); as seções com GIF ficam nas quatro ou cinco mais fortes, e o resto vai para "E também", que deixa de ter item "em breve". (2) O parágrafo de abertura e os tipos de partida conferidos contra o lobby de hoje (presets, período). (3) Os links para os docs apontam para as páginas da reorganização (F140) quando ela tiver mudado os caminhos. (4) A intro dos docs repete a mesma lista, e as duas mudam juntas. Gatilho: F139 publicada.

<a id="f225"></a>
**F225 — Conceitos de economia real na docs e nomeados na tela.** Serve N41 e N25; condicionado por D21. **Para quem:** quem joga e quer entender por que a economia da partida reagiu como reagiu, e quem lê a docs sem jogar. **O que cobre:** uma página por conceito na categoria de explicação que a reorganização da docs cria: juro real e juro real neutro, curva IS, lei de Okun, curva de Phillips, princípio de Taylor e a reação do Banco Central, defasagem da política monetária, meta de inflação e tolerância, credibilidade e expectativas, prêmio de risco, dinâmica da dívida (r − g) e espiral da dívida, primário que estabiliza a dívida e dominância fiscal. Cada página diz o que o conceito mede, um exemplo numérico, o que é valor bom e ruim, a fonte (relatório do Banco Central, artigo ou livro-texto) e como o jogo o implementa, com a fórmula e os coeficientes: é o lugar único dos números do modelo (D21), e a seção de economia interligada de `docs/docs/como-usar/governo.md` passa a apontar para as páginas. Cada página fecha com o que o jogo simplifica em relação à economia real, e uma página própria reúne as simplificações do modelo inteiro: as defasagens comprimidas, os coeficientes fixos em todas as épocas, o Banco Central que reage só à inflação (e não ao hiato do PIB) e o câmbio representado pelo prêmio de risco enquanto o dólar não entra na partida. O conteúdo parte dos conceitos e das explicações do [EconomicStatistics](https://github.com/LiloMarino/EconomicStatistics) (`frontend/shared/concepts/concepts.tsx` e `frontend/features/explainers/`), adaptado ao que o jogo faz, e as fórmulas entram com KaTeX no Docusaurus (`remark-math` e `rehype-katex`). **Na tela:** onde um texto do jogo cita um conceito ("segue o princípio de Taylor"), o nome dele vem com o sublinhado pontilhado do app e o cursor de interrogação, o mesmo `HoverCardTrigger term` de `frontend/shared/components/ui/hover-card.tsx` que o nome do padrão de candle usa no desafio. Passar o mouse ou focar abre um cartão no molde de `pattern-hint.tsx`, com três blocos. Primeiro, o nome e uma frase do que o conceito é, sem fórmula. Depois, "Na partida agora": o conceito aplicado ao estado da partida, como "IPCA 6,2% contra meta de 3,0%: o Copom tende a subir a SELIC na próxima reunião". Por fim, o "Saiba mais" para a página da docs. Os dois primeiros funcionam sem rede, e só o link depende dela. **Mecanismo:** um componente `ConceptTerm` em `frontend/shared/components/` e um catálogo dos conceitos em `frontend/shared/lib/` (chave, nome, frase e caminho da página da docs). Cada tela que cita o conceito passa o trecho da partida que o cartão lê, já resolvido pela tela, e o "Na partida agora" é montado a partir desse trecho. No mesmo bloco de texto, só a primeira menção ao conceito leva o sublinhado. Um teste confere que o caminho de cada conceito do catálogo existe em `docs/docs/`. Os pontos de partida são o painel da Economia (cada parcela leva o nome do conceito), a decisão do Copom, o prêmio de risco do Tesouro e o card da dívida. **Onde mora:** `docs/docs/`, na categoria de explicação. **Com os tópicos de conceito:** o cartão do termo leva ao tópico do Como jogar quando o conceito tiver um (D27), e os tópicos do governo e da economia (F415) apontam o "Saiba mais" para as páginas daqui. **Gatilho:** depois da reorganização da docs.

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

<a id="f417"></a>
**F417 — Versão da docs por versão do jogo.** Serve N25; condicionado por D21. **Para quem:** quem lê a docs, dentro e fora do jogo, e precisa saber se ela descreve a versão que tem instalada. **Hoje:** a docs é uma só (`docs/`, sem `versions.json`) e muda junto com a `dev`, então quem joga a 5.1 lê o que ainda vai sair, e quando a docs fica para trás do jogo nada avisa. **O que cobre:** (1) **Versões do Docusaurus:** a cada versão menor do jogo (5.1, 5.2; os patches não geram versão), `docusaurus docs:version X.Y` congela a docs em `versioned_docs/version-X.Y/`. A última congelada é a padrão (`lastVersion`), a pasta `docs/docs/` passa a ser a "Próxima", com a faixa nativa de versão não lançada, e as versões antigas ganham a faixa nativa de versão antiga com o link para a atual. A barra superior ganha o seletor de versão (`docsVersionDropdown`). (2) **Docs atrás do jogo:** o `docusaurus.config.ts` lê a versão do jogo (`pyproject.toml`) e a última versão da docs (`versions.json`) no build. Se o jogo estiver numa versão menor mais nova, todas as páginas mostram a barra de aviso (`announcementBar`) "O jogo está na 5.2; esta documentação cobre até a 5.1. O que mudou está nas Novidades". A docs só é congelada quando a versão dela estiver escrita, e o aviso é o que diz a verdade enquanto isso. (3) **O link do jogo:** um helper só em `frontend/shared/lib/` monta o link da docs com a versão do executável (`/X.Y/caminho`) e cai na última versão quando a do jogo ainda não tem docs. Os três links que hoje têm o endereço escrito à mão (`lobby-header.tsx`, `future-readings.ts` e `pyspy-card.tsx`) e o "Saiba mais" dos tópicos passam por ele. (4) **Release:** o `scripts/release.py` avisa, sem bloquear, quando a versão menor que sai não tem docs congelada, e a página de versionamento (`docs/docs/desenvolvimento/versionamento.md`) ganha o passo. O build confere os links entre versões (`onBrokenLinks`). **Onde mora:** `docs/` e o helper do front. **Gatilho:** depois da reorganização da docs (F140), para a primeira versão congelada já nascer na estrutura nova.

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F5** | Spike | Spike: provider de túnel pela internet | N2 | — | M27 · 5.2 | — | Escolhe o provider da F6 |
| **F159** | Feature | Rodada de novas conquistas e revisão das existentes | N22 | D1 | M28 · 5.1 | [F123](#f123) | Quais conquistas novas entram e o que muda nas existentes; decidido com o usuário numa rodada de ideias |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | — | — | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F380** | Spike | Reavaliar o stop avulso depois do Como jogar | N43, N25 | — | M28 · 5.1 | [F411](#f411) | O tópico do Como jogar que ensina o stop e a OCO, o critério de o stop ter deixado de confundir e o que sai se não resolver (só o controle avulso da boleta). |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | — | — | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | — | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |

<a id="f5"></a>
**F5 — Spike: provider de túnel pela internet.** Origem: #77. Candidatos da issue: LocalTunnel, Playit, zrok (sugestão para entrar na comparação: Cloudflare Quick Tunnel, que não exige conta). Falta medir, para cada um: (1) **quanto o `.exe` cresce** — critério eliminatório da issue; (2) se exige conta ou cadastro (fere N1); (3) se baixa binário em runtime ou vai empacotado; (4) se passa o WebSocket do Socket.IO; se não passar, se ao menos o polling atravessa (o SSE saiu na D13, então o polling é o único fallback). O cliente oficial do LocalTunnel é Node, o que provavelmente o elimina. Sai daqui com um provider escolhido para a F6.

<a id="f159"></a>
**F159 — Rodada de novas conquistas e revisão das existentes.** Serve N22; segue a D1. Sessão de iteração com o usuário: ele dá as ideias, o Claude ajuda a pensar, critica e propõe, e a mesma rodada revê o catálogo atual (`backend/features/achievements/catalog.py`): quais conquistas ficam, quais mudam de condição ou de texto e quais saem. Vem depois da Gestoras, quando dá para ver todas as features que pedem conquista, e depois da redesenhada do aviso, para as conquistas novas já nascerem no desenho novo. Entra nela a conquista "Ordem com paciência", já planejada: coluna `order_type` em `event_equity` (mercado ou limitada), por migration, com as linhas antigas como mercado; o `Broker` grava o tipo na execução; uma `@metric` em `metrics.py` conta as execuções de ordem limitada do jogador, e a conquista entra no `catalog.py`. Vale qualquer ordem limitada executada, inclusive a que executa na hora porque o preço já estava bom. Sai daqui para Pendente com a lista aprovada e o plano de cada conquista nova.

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
| **F131** | Feature | Catálogo de padrões de vela | N19 | — | M28 · 5.1 |
| **F133** | Feature | Tópicos de conceitos do Como jogar | N25 | D21, D27 | M28 · 5.1 |
| **F158** | Melhoria | Animações do Como jogar revistas | N25 | — | M28 · 5.1 |
| **F193** | Feature | Indicadores técnicos e padrões de vela explicados no Como jogar | N25, N19 | D21, D27 | M28 · 5.1 |
| **F410** | Melhoria | ⓘ em dois gestos: o mouse mostra a dica, o clique abre o Como jogar | N25 | D27, D21 | M28 · 5.1 |
| **F411** | Feature | Tópicos de conceito da boleta e da renda variável | N25, N19 | D27, D21 | M28 · 5.1 |
| **F412** | Feature | Tópicos de conceito das estatísticas e do backtest | N25 | D27, D21 | M28 · 5.1 |
| **F413** | Feature | Tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos | N25 | D27, D21 | M28 · 5.1 |
| **F415** | Feature | Tópicos de conceito do governo, da eleição e da economia | N25, N41 | D27, D21 | M28 · 5.1 |
| **F416** | Feature | Tópicos de conceito da profissão | N25 | D27, D21 | M28 · 5.1 |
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

<a id="f131"></a>
**F131 — Catálogo de padrões de vela.** Serve N19. Um tópico do "Como jogar" (F126) que lista todos os padrões que as dicas de análise técnica (F96) reconhecem, cada um com o ícone e o nome que aparecem no gráfico (o martelo com o símbolo dele, por exemplo). Navegar pelo catálogo mostra um padrão por vez, com a animação das velas se formando no molde dos roteiros do tutorial, o que o padrão costuma sugerir e o lembrete de que padrão não é garantia. Em aberto: se o catálogo é um tópico do tutorial ou uma tela própria, e se o card do padrão no gráfico ganha um "ver no catálogo". Gatilho: com as dicas de análise técnica e a janela "Como jogar" prontas.

<a id="f133"></a>
**F133 — Tópicos de conceitos do Como jogar.** Serve N25; condicionado por D21 e D27. Completa o grupo de conceitos da janela (F126), ao lado de "Alavancagem", com médias móveis, nota de risco, correlação e corte de perdas forçado, e é o molde da ilustração de conceito que os cards de tópicos por área (F411 a F416) repetem. Cada tópico é uma ilustração numérica com um exemplo concreto: números pequenos que mostram a ideia, texto curto e o aviso "Bom e ruim" com o que é valor bom e ruim. O corte de perdas forçado usa o caso de 100 ações a R$ 40 com R$ 2.000 emprestados, em que a chamada vem a R$ 28,57. Entra no registro `features/tutorial/lib/topics.ts`, com a cena em `features/tutorial/topics/`. A dica de cada um desses conceitos encolhe para ~30 palavras e ganha o `topic`, e o clique no ⓘ abre o tópico (D27). **Antes do código:** o desenho da ilustração pela impeccable, com "Alavancagem" (`features/tutorial/topics/leverage.tsx`) como a tela de hoje e duas variantes; a escolhida vale para todos os tópicos de conceito. **Decidido em 19/12/2026:** o tópico de conceito toca no mesmo reprodutor das telas (passos ao lado, relógio, pausa), com peças desenhadas (pilhas, barras, linhas) no lugar da tela real. Um molde só, e o movimento varia com o conceito: onde a ideia é mudança no tempo ou causa e efeito (juros compostos, diversificação, liquidez, médias móveis, corte de perdas, inflação) a cena anima; onde é ler um número, os passos acendem as partes de uma figura parada. No exemplo dos juros compostos, a pilha de R$ 10 mil cresce ano a ano e a camada dos juros sobre juros aparece separada até R$ 25.937, contra R$ 20 mil dos juros simples. A rodada da impeccable desenha as duas formas: uma cena animada e uma parada. **Decidido em 20/12/2026:** no desenho da skill impeccable (`.claude/trabalho/desenho-conceito/index.html`, variante 1 "Gráfico do exemplo", modo foto `index.html?v=1&foto=1&estado=compostos&passo=4` e `estado=risco&passo=4`, fotos em `capturas/shot/`). O palco do reprodutor mostra uma figura com eixo e escala. Nos juros compostos, uma coluna por ano, de 0 a 10, numa escala fixa de 0 a R$ 30 mil, empilhada em três partes: os R$ 10.000 do começo, os juros sobre os R$ 10.000 e os juros sobre juros, com a linha tracejada dos juros simples por cima. Acima do gráfico, o "Ano N" e o valor de cada jeito, e no último passo uma chave marca "R$ 5.937 sobre juros" na última coluna. Na nota de risco, uma barra por parte (alavancagem até 40, volatilidade até 30, pagamentos em dia até 30) com o que se fez em azul e o que se perdeu hachurado ("−10"), depois a barra da soma na escala de 0 a 100 sobre as faixas de D a AAA, com o marcador no 78 e a faixa A acesa, e o veredito com a nota, o juro e quanto se pode dever. Cada passo acende a sua parte da figura e esmaece as outras; clicar num passo leva a cena até ele, o fim mostra "Rever", passar o mouse no palco pausa, e com animações reduzidas a cena abre parada no fim. O conceito só se assiste: o exemplo é fixo. Carregando é um skeleton no formato da figura; erro é o aviso "A animação não carregou" com "Tentar de novo" sobre o quadro final esmaecido. O "Bom e ruim" sai da dica cinza para o callout embaixo dos passos. Os tópicos de conceito ficam em grupos na lista lateral (Fundamentos, Crédito). Variantes do design system: `Figure.Columns`, `Figure.ScoreBar` e o `CreditGradeMark` no tamanho md; o tópico de conceito ganha passos, marcos de tempo e duração, e a cena é função do tempo do reprodutor.

<a id="f158"></a>
**F158 — Animações do Como jogar revistas.** Serve N25; retrabalho da F126. No playtest, o tutorial pareceu estranho: o estilo lembrava o do Create, e o número do passo num círculo ao lado do alvo poluía a cena. **Decidido em 19/12/2026:** no desenho da skill impeccable (`.claude/trabalho/desenho-como-jogar/index.html`, variante 2 "A peça do passo", fotos em `index.html?v=2&foto=1&estado=<compra|livro|carregando|erro>`). A crítica do palco atual deu 25 de 36 nas heurísticas, com quatro achados graves: a escala encolhe a tela e o texto chega a 8,4 px; o anel do passo 3 fica na quantidade, e não no total e no caixa de que o passo fala; o botão que fecha a compra aparece cortado; e o passo aparece em três lugares (número na cena, lista e barra do player). O palco passa a ser assim:
- **Só a peça do passo, em tamanho real:** uma peça por passo (no "Comprar uma ação", a lista de ações, a boleta e a carteira; no "Ordem a mercado e limitada", a boleta e o livro de ofertas), centrada no palco quando cabe e, quando não cabe, subida até o alvo ficar a um terço da altura, com um esmaecido na borda de baixo. Sem escala para baixo: o texto da cena tem o tamanho do app. Um caminho no topo do palco diz onde a peça mora ("Renda variável › PETR4 › Livro de ofertas").
- **Holofote no alvo:** anel de 2 px na cor primária e um véu claro (cerca de 40% de opacidade) sobre o resto da peça. O número do passo sai da cena.
- **A lista de passos vira o player:** pausa e tempo ("0:05 / 0:13") no cabeçalho da lista, e o passo ativo destacado com uma barra de progresso dentro dele. A barra escura do player sai. O clique numa etapa continua saltando para o trecho dela.
- **Comportamento:** a animação para no fim e mostra "Rever", em vez de recomeçar; passar o mouse ou focar o palco pausa; com movimento reduzido, o tópico abre já no resultado; o passo 3 destaca o total e o caixa, e o caixa conta de R$ 100.000,00 até R$ 96.188,00.
- **Estados:** carregando é um esqueleto no formato da peça; no erro, a peça aparece parada e esmaecida, com o aviso "A animação não carregou" e o botão "Tentar de novo", e a lista de passos continua legível. Um alvo que falta não derruba a cena: a peça aparece sem o holofote.
- **Em 1366:** nada passa da borda; o resumo da boleta (preço, total, caixa) fica abaixo da dobra do palco e entra no passo 3 pela subida até o alvo.

**Plano:** em `features/tutorial/`, o `TutorialStage` (`stage/tutorial-stage.tsx`) ganha `fit="piece"`, que posiciona a peça em vez de escalar a tela; o `stage-kit.tsx` ganha `Highlight variant="spotlight"` e perde o uso do `StepMarker` na cena; `topic-illustration.tsx` passa a altura do palco à coluna e entrega o player à lista (`StepList` com pausa, tempo e progresso), e o `player-bar.tsx` sai. `topics/buy-stock.tsx` e `topics/order-types.tsx` passam a montar só a peça, com o alvo do passo 3 no total e no caixa. Testes: os `beats` em ordem e dentro da `duration`, o fim sem laço, a pausa no passe do mouse e a cena sem alvo renderizando sem holofote.

<a id="f193"></a>
**F193 — Indicadores técnicos e padrões de vela explicados no Como jogar.** Serve N25 e N19. Hoje cada indicador técnico diz Compra, Venda ou Neutro, com um "i" de texto curto que não ensina a ler, e o "i" dos padrões de vela nem abre. A ideia do playtest de 31/out: um tópico por indicador no Como jogar, em fases: o que é e como se calcula; por que ele aponta compra ou venda; um caso em que acerta; as ressalvas, quando ele engana. O "i" do indicador abre o tópico na aba dele. O mesmo molde serve aos padrões de vela, junto do catálogo (F131). As ordens a mercado e limitada ganham conceito e passo a passo próprios (F426), e as médias móveis se dividem em o que é e como ler (F427).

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

---

## 🚫 Descartado

| ID | Tipo | Resumo | Serve |
| --- | --- | --- | --- |
| **F132** | Feature | Tópico "Entrar na sala" do Como jogar | N25 |
| **F414** | Feature | Tópicos de conceito do lobby, dos bots e do modo automático | N25 |
| **F418** | Feature | Tópico "Avançar o tempo" do Como jogar | N25 |
| **F420** | Feature | Tópico "Ler as estatísticas" do Como jogar | N25 |

<a id="f132"></a>
**F132 — Descartado.** 🚫 O Como jogar ensina o que se faz dentro da partida; entrar na sala, ajustar as regras e iniciar acontecem antes dela e se explicam na própria tela do lobby.

<a id="f414"></a>
**F414 — Descartado.** 🚫 O Como jogar ensina o que se faz dentro da partida; as regras da sala, os bots e o modo automático ficam com as dicas curtas de hoje.

<a id="f418"></a>
**F418 — Descartado.** 🚫 Avançar o tempo virou um objetivo da primeira partida guiada (F422): o controle do tempo se aprende jogando, com o mês virando de verdade.

<a id="f420"></a>
**F420 — Descartado.** 🚫 Ler as estatísticas virou um objetivo da primeira partida guiada (F422): o jogador abre o relatório da própria partida para ver se bateu o CDI.
