<!-- ARQUIVO GERADO POR scripts/roadmap.py (skill feature-roadmap) -- NÃO EDITAR À MÃO. -->

> ⚠️ **Este arquivo é gerado automaticamente — não edite manualmente.** Toda mudança (inserir/atualizar/concluir/descartar/remover um item, cadastrar ou atualizar uma necessidade/decisão/marco, o cabeçalho) passa por `scripts/roadmap.py` (ver `SKILL.md`); uma edição direta aqui é sobrescrita sem aviso na próxima regeneração.

# Roadmap do Simulador Financeiro

> Kanban do projeto, segue a metodologia da skill `feature-roadmap`. Companion: [DECISIONS.md](DECISIONS.md) — lá está o "porquê" (necessidades `N#` e decisões `D#`); aqui fica só o "o quê construir, em que ordem e em que estado está".
>
> **Regra de sincronização:** os dois documentos usam os mesmos IDs (`N#`, `D#`) e devem sempre concordar sobre a decisão vigente de cada item.
>
> **Arquivo morto:** [DECISIONS_ARCHIVE.md](DECISIONS_ARCHIVE.md) — itens encerrados saem dos dois documentos pra lá, inteiros. Consulta por ID.
>
> **Última mudança (2026-12-26):** Todo item em aberto entrou numa versão: 5.4 Crédito privado, 5.5 Expansão Banco com os ícones revisados, 5.6 Expansão Empresas, 5.7 Bots e 5.8 Governo com ministérios.

## Glossário

> Descrição completa de cada `N#`/`D#` em `DECISIONS.md`; `F#` é espelho do kanban abaixo. "Condiciona" é derivado dos cards: as `F#` que citam aquele `N#`/`D#`.

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N2** | — | Jogar com amigos pela internet sem que cada um instale uma VPN | — | [F5](#f5), [F6](#f6) | — | — | — |
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F347](#f347) | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397) | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | — | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F483](#f483) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F453](#f453), [F454](#f454) | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F395](#f395) | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | — | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | — | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F284](#f284) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F453](#f453), [F454](#f454), [F455](#f455) | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F396](#f396) | — | — | — |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.3 | — | — | — | 🔍 |
| [**F6**](#f6) | Feature | Link de convite pela internet no lobby | M27 · 5.3 | — | Médio | Bom | ⏳ |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | M27 · 5.3 | — | Baixo | Médio | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M35 · 5.8 | — | Médio | Médio | ⏳ |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M35 · 5.8 | — | Alto | Médio | ⏳ |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.7 | — | — | — | 🔍 |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.7 | — | — | — | 🔍 |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.7 | — | — | — | 🔍 |
| [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar | M32 · 5.5 | — | — | — | 🔍 |
| [**F454**](#f454) | Feature | Expansão Empresas: criar uma empresa que produz de verdade | M33 · 5.6 | — | — | — | 🔍 |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | M31 · 5.4 | — | — | — | 🔍 |
| [**F483**](#f483) | Melhoria | Ícones das conquistas revisados, com desenho próprio | M32 · 5.5 | — | Médio | Bom | ⏳ |

<details>
<summary><strong>Concluído / decidido / descartado (28 itens — clique pra expandir)</strong></summary>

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
| **D29** | — | Cada conceito real é explicado com a fonte e a data-base | — | [F453](#f453), [F455](#f455) | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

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

### 5.4 — Crédito privado (M31)

> **Objetivo:** Dá para emprestar para uma empresa da bolsa comprando a debênture dela, que paga mais que um CDB e pode levar calote.
>
> **Serve:** N41
>
> **Progresso:** 0/1 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | — | 🔍 Em avaliação |

### 5.5 — Expansão Banco (M32)

> **Objetivo:** Dá para fundar um banco, captar dos amigos e emprestar, vivendo da diferença entre as taxas; e cada expansão e cada conquista tem um ícone que se reconhece sem ler o nome.
>
> **Serve:** N23, N41, N15
>
> **Progresso:** 0/2 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar | — | 🔍 Em avaliação |
| 2 | [**F483**](#f483) | Melhoria | Ícones das conquistas revisados, com desenho próprio | — | ⏳ Pendente |

### 5.6 — Expansão Empresas (M33)

> **Objetivo:** Dá para criar uma empresa que produz de verdade, captar com dívida ou com sócios e levá-la à bolsa.
>
> **Serve:** N23, N41
>
> **Progresso:** 0/1 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F454**](#f454) | Feature | Expansão Empresas: criar uma empresa que produz de verdade | [F455](#f455) | 🔍 Em avaliação |

### 5.7 — Bots (M34)

> **Objetivo:** Os bots têm o nível medido no tamanho da partida, um deles opera vendido com saída programada, e a rede neural treinada diz se vale virar oponente.
>
> **Serve:** N8, N4, N10, N43
>
> **Progresso:** 0/3 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | — | 🔍 Em avaliação |
| 2 | [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | — | 🔍 Em avaliação |
| 3 | [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | — | 🔍 Em avaliação |

### 5.8 — Governo com ministérios (M35)

> **Objetivo:** O partido aliado ganha uma pasta e propõe as medidas dela, e o voto de cada região vale no Congresso o que vale na Câmara real.
>
> **Serve:** N34
>
> **Progresso:** 0/2 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F284**](#f284) | Feature | Ministério para o partido da base | — | ⏳ Pendente |
| 2 | [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | ⏳ Pendente |

---

## 🚦 Livre pra pegar

> Derivado do grafo de dependências: os itens que podem ser pegos agora, com toda dependência já ✅. A ordem segue o plano: primeiro os itens de cada versão (ou marco) na ordem dele, depois o resto pelo "Destrava", que é quantos itens em aberto esperam por aquele, direta ou indiretamente. 💤 (sem prioridade) e 🚫 não entram.

| ID | Tipo | Resumo | Marco | Destrava | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.3 · 1º | 2 | — | — | 🔍 |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.3 · 4º | 0 | Baixo | Bom | ⏳ |
| [**F395**](#f395) | Docs | README e docs revisados depois do jogo pela internet | M27 · 5.3 · 5º | 0 | Baixo | Bom | ⏳ |
| [**F455**](#f455) | Feature | Crédito privado: debêntures das empresas da bolsa | M31 · 5.4 · 1º | 1 | — | — | 🔍 |
| [**F453**](#f453) | Feature | Expansão Banco: fundar um banco, captar e emprestar | M32 · 5.5 · 1º | 0 | — | — | 🔍 |
| [**F483**](#f483) | Melhoria | Ícones das conquistas revisados, com desenho próprio | M32 · 5.5 · 2º | 0 | Médio | Bom | ⏳ |
| [**F397**](#f397) | Melhoria | Calibração dos bots no tamanho da partida | M34 · 5.7 · 1º | 0 | — | — | 🔍 |
| [**F396**](#f396) | Feature | Bot que opera vendido e com saída programada | M34 · 5.7 · 2º | 0 | — | — | 🔍 |
| [**F347**](#f347) | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | M34 · 5.7 · 3º | 0 | — | — | 🔍 |
| [**F284**](#f284) | Feature | Ministério para o partido da base | M35 · 5.8 · 1º | 0 | Alto | Médio | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | M35 · 5.8 · 2º | 0 | Médio | Médio | ⏳ |

---

## ⏳ Pendente

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Esforço | Risco | Valor | Custo-benefício |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F6** | Feature | Link de convite pela internet no lobby | N2 | — | M27 · 5.3 | [F5](#f5) | Médio | Médio | Alto | Bom |
| **F60** | Feature | Modo servidor dedicado (--headless) | — | — | M27 · 5.3 | — | Baixo | Baixo | Baixo | Bom |
| **F81** | Manutenção | CORS restrito à mesma origem | — | — | M27 · 5.3 | [F6](#f6) | Baixo | Médio | Baixo | Médio |
| **F176** | Feature | Cadeiras do Congresso por região | N34 | D19 | M35 · 5.8 | — | Médio | Médio | Médio | Médio |
| **F284** | Feature | Ministério para o partido da base | N34 | — | M35 · 5.8 | — | Alto | Médio | Médio | Médio |
| **F395** | Docs | README e docs revisados depois do jogo pela internet | N25 | — | M27 · 5.3 | — | Baixo | Baixo | Médio | Bom |
| **F483** | Melhoria | Ícones das conquistas revisados, com desenho próprio | N15 | — | M32 · 5.5 | — | Médio | Baixo | Médio | Bom |

<a id="f6"></a>
**F6 — Link de convite pela internet no lobby.** Origem: #77. Implementa o provider escolhido na F5 como subclasse de `TunnelProvider` (`start`/`stop`/`get_public_url`, a mesma interface do `lan_provider`), selecionável em `[server] provider` do TOML. O link copiável que o lobby já mostra para LAN passa a mostrar a URL pública quando o túnel está ativo. Abrir para a internet exige fechar antes a tomada do host: hoje ser host é ter o nickname do `config.toml`, e com o host desconectado qualquer jogador assume esse nickname por `/api/user/claim` e passa a poder parar a partida e apagar partidas salvas. O app gera um segredo a cada abertura e abre o navegador do host com ele; o servidor reconhece como host só a sessão que apresentou o segredo, e `/api/user/claim` recusa o nickname do host. O endereço de origem não distingue o host, porque num túnel o tráfego de fora costuma chegar ao servidor pela própria máquina. Gatilho: F5 concluída.
**Aceite:** um amigo fora da rede local entra na partida só abrindo o link, sem instalar nada; com o host desconectado, nenhum outro jogador consegue virar host.

<a id="f60"></a>
**F60 — Modo servidor dedicado (`--headless`).** O mesmo executável, sem o navegador: para rodar numa VPS ou num PC ligado direto, sem ninguém jogando nele. `--headless` na linha de comando, ou `[server] headless = true` no `config.toml`, pula o `webbrowser.open` do `main.py`, que hoje roda sempre que o app é o executável, e imprime no terminal os endereços para entrar (o da rede local e, com a F6, o do túnel). O administrador é quem entra com o apelido de `[host] nickname`, que é como o host é definido hoje (`routes/simulation.py`). Como a recuperação de login é por apelido, num servidor exposto à internet qualquer um que digite esse apelido viraria o host; por isso, no modo servidor, o `config.toml` ganha `[host] pin`, e o login com o apelido do host só passa com ele. Serve a quem quer deixar uma sala aberta para os amigos entrarem quando quiserem, sem depender de o host estar com o computador ligado jogando.

<a id="f81"></a>
**F81 — CORS restrito à mesma origem.** O backend libera CORS para qualquer origem com credenciais (`allow_origins=["*"]` e `allow_credentials=True` no FastAPI, `cors_allowed_origins="*"` no Socket.IO). Não é necessário: o front é servido pelo próprio backend e, no `pnpm dev`, chega pelo proxy do Vite. Hoje o que protege o jogador de um site malicioso aberto durante a partida é o cookie `client_id` com `SameSite=Lax`, que o navegador não manda em requisição de outro site; o CORS liberado só deixa outro site ler as rotas que não pedem identidade. (1) Sai o `CORSMiddleware` de `main.py`. (2) O Socket.IO fica com `cors_allowed_origins` na mesma origem, mais `http://localhost:5173` quando o modo debug estiver ligado: o proxy do Vite troca o `Host` (`changeOrigin: true`) mas mantém o `Origin` do Vite, e o Socket.IO recusaria a conexão em dev sem essa exceção. (3) Teste manual antes de fechar: jogo pelo `localhost`, por outro computador da LAN pelo IP e pelo `pnpm dev`. Gatilho: junto com o link de convite pela internet, quando o servidor passa a ficar exposto fora da LAN.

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

<a id="f395"></a>
**F395 — README e docs revisados depois do jogo pela internet.** Serve N25. Uma revisão geral do que apresenta o jogo, feita por último na versão, para mostrar o jogo pela internet e o servidor dedicado que a versão traz. A versão de Ensino já reescreve o README, regrava a demonstração e reorganiza a docs, mas sai antes do convite pela internet existir. Esta passada confere o README, a página inicial da docs, o Como usar (lobby, convite, servidor) e o Como jogar contra o jogo da versão, e atualiza o que ficou para trás: textos, capturas e a demonstração, se o lobby mudou o bastante para ela parecer antiga. Fica no fim da versão, depois de todos os outros itens.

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

---

## 🔍 Em avaliação

| ID | Tipo | Resumo | Serve | D# | Marco | Depende de | Falta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F5** | Spike | Spike: provider de túnel pela internet | N2 | — | M27 · 5.3 | — | Escolhe o provider da F6 |
| **F347** | Spike | Bot treinado por neuroevolução (NEAT e EvoX) | N8, N4 | D8, D16 | M34 · 5.7 | — | (a) A combinação: NEAT sozinho, EvoX sozinho numa rede de forma fixa, ou o NEAT acha a forma e o EvoX afina os pesos das melhores, comparados no mesmo número de backtests. (b) A nota: patrimônio final ou nota geral da partida. (c) Como a rede não decorar a série: treino num período, conferência em outro, e o futuro gerado como base de treino. (d) Que ordens a rede dá: lista fixa de ativos ou carteira genérica. |
| **F396** | Feature | Bot que opera vendido e com saída programada | N8, N43 | — | M34 · 5.7 | — | Escolher o sinal de alta e de baixa e quanto cada entrada arrisca |
| **F397** | Melhoria | Calibração dos bots no tamanho da partida | N8, N10 | — | M34 · 5.7 | — | Medir a rodada de 10 anos e decidir em que horizonte o nível dos bots se mede |
| **F453** | Feature | Expansão Banco: fundar um banco, captar e emprestar | N23, N41 | D29 | M32 · 5.5 | — | Escolher as decisões do mês, quem pega emprestado, como o banco começa e como os bancões do jogo entram no ranking |
| **F454** | Feature | Expansão Empresas: criar uma empresa que produz de verdade | N23, N41 | — | M33 · 5.6 | [F455](#f455) | Achar a menor versão que já é divertida: setores, decisões por trimestre e o que faz uma empresa vender mais que a outra |
| **F455** | Feature | Crédito privado: debêntures das empresas da bolsa | N41 | D29 | M31 · 5.4 | — | Escolher de onde sai a nota de risco, como funciona o calote e como tratá-lo no backtest e com empresas reais |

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

**Cor da expansão, decidida.** Grafite azulado (`#334155`), no molde das outras em `frontend/shared/lib/expansions.ts` e `frontend/index.css`. Fica longe do azul do app e das três expansões de hoje (Governo ferrugem, Gestoras verde-petróleo, Vida ameixa), inclusive para quem confunde vermelho com verde.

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

> Nenhum item neste status.

---

## 🚫 Descartado

> Nenhum item neste status.
