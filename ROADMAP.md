<!-- ARQUIVO GERADO POR scripts/roadmap.py (skill feature-roadmap) -- NÃO EDITAR À MÃO. -->

> ⚠️ **Este arquivo é gerado automaticamente — não edite manualmente.** Toda mudança (inserir/atualizar/concluir/descartar/remover um item, cadastrar ou atualizar uma necessidade/decisão/marco, o cabeçalho) passa por `scripts/roadmap.py` (ver `SKILL.md`); uma edição direta aqui é sobrescrita sem aviso na próxima regeneração.

# Roadmap do Simulador Financeiro

> Kanban do projeto, segue a metodologia da skill `feature-roadmap`. Companion: [DECISIONS.md](DECISIONS.md) — lá está o "porquê" (necessidades `N#` e decisões `D#`); aqui fica só o "o quê construir, em que ordem e em que estado está".
>
> **Regra de sincronização:** os dois documentos usam os mesmos IDs (`N#`, `D#`) e devem sempre concordar sobre a decisão vigente de cada item.
>
> **Arquivo morto:** [DECISIONS_ARCHIVE.md](DECISIONS_ARCHIVE.md) — itens encerrados saem dos dois documentos pra lá, inteiros. Consulta por ID.
>
> **Última mudança (2026-12-23):** Entraram na versão 5.2, em primeiro, as correções da data da próxima reunião do Copom e das parcelas do IPCA.

## Glossário

> Descrição completa de cada `N#`/`D#` em `DECISIONS.md`; `F#` é espelho do kanban abaixo. "Condiciona" é derivado dos cards: as `F#` que citam aquele `N#`/`D#`.

| ID | Tipo | Resumo | Marco | Condiciona (F#) | Esforço | Custo-benefício | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **N2** | — | Jogar com amigos pela internet sem que cada um instale uma VPN | — | [F5](#f5), [F6](#f6) | — | — | — |
| **N4** | — | Testar uma estratégia de investimento automática e ver como ela se sai | — | [F347](#f347), [F450](#f450) | — | — | — |
| **N8** | — | Jogar contra oponentes controlados pelo computador | — | [F347](#f347), [F396](#f396), [F397](#f397), [F449](#f449) | — | — | — |
| **N10** | — | Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo | — | [F397](#f397) | — | — | — |
| **N14** | — | Atualizar para uma versão nova sem perder as partidas salvas | — | [F56](#f56) | — | — | — |
| **N15** | — | Usar uma interface agradável e coerente, à altura de um jogo | — | [F451](#f451) | — | — | — |
| **N23** | — | Jogar com os amigos de outras formas além de cada um por si | — | [F446](#f446), [F447](#f447), [F448](#f448), [F449](#f449), [F452](#f452), [F453](#f453), [F454](#f454) | — | — | — |
| **N25** | — | Entender o que é o simulador e como se joga, sem ler um manual | — | [F395](#f395) | — | — | — |
| **N31** | — | Saber o que está movendo o mercado da partida, como quem lê o noticiário | — | [F451](#f451) | — | — | — |
| **N33** | — | Investir com dinheiro emprestado, pagando o juro do momento | — | [F445](#f445) | — | — | — |
| **N34** | — | Disputar o poder de mudar as regras da economia da partida | — | [F176](#f176), [F284](#f284) | — | — | — |
| **N41** | — | Aprender como a economia real funciona, jogando | — | [F452](#f452), [F453](#f453), [F454](#f454), [F455](#f455), [F456](#f456) | — | — | — |
| **N43** | — | Operar como numa corretora de verdade: proteger a posição e ganhar também na queda | — | [F396](#f396), [F445](#f445), [F456](#f456) | — | — | — |
| [**F5**](#f5) | Spike | Spike: provider de túnel pela internet | M27 · 5.3 | — | — | — | 🔍 |
| [**F6**](#f6) | Feature | Link de convite pela internet no lobby | M27 · 5.3 | — | Médio | Bom | ⏳ |
| [**F56**](#f56) | Feature | Novidades no app | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F60**](#f60) | Feature | Modo servidor dedicado (--headless) | M27 · 5.3 | — | Baixo | Bom | ⏳ |
| [**F81**](#f81) | Manutenção | CORS restrito à mesma origem | M27 · 5.3 | — | Baixo | Médio | ⏳ |
| [**F176**](#f176) | Feature | Cadeiras do Congresso por região | — | — | Médio | Médio | 💤 |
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
| [**F457**](#f457) | Correção | Data do Copom no passado e parcelas do IPCA que não fecham | M30 · 5.2 | — | Baixo | Bom | ⏳ |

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
| **D23** | — | A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia | — | [F452](#f452) | — | — | ✅ |
| **D24** | — | Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos | — | — | — | — | ✅ |
| **D25** | — | Uma versão maior junta todas as quebras e remove a retrocompatibilidade | — | — | — | — | ✅ |
| **D26** | — | O gerador sempre gera um futuro plausível | — | — | — | — | ✅ |
| **D27** | — | A dica lê o número, o Como jogar ensina o conceito | — | — | — | — | ✅ |
| **D28** | — | O ensino tem quatro camadas, e o que se ensina decide a camada | — | — | — | — | ✅ |
| **D29** | — | Cada conceito real é explicado com a fonte e a data-base | — | [F445](#f445), [F453](#f453), [F455](#f455) | — | — | ✅ |

</details>

---

## 🚀 Próximas versões

> O que entra em cada versão, na ordem de trabalho. Item arquivado conta como concluído.

### 5.2 — Gestora e mercado balanceados (M30)

> **Objetivo:** A cota oscila, a emissão tem um dinheiro finito para disputar, a taxa e a distribuição pesam na escolha do cotista, e a gestora ganha margem e venda a descoberto dentro de um limite.
>
> **Serve:** N23, N8, N4, N15
>
> **Progresso:** 0/8 concluídos

| # | ID | Tipo | Resumo | Depende de | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | [**F457**](#f457) | Correção | Data do Copom no passado e parcelas do IPCA que não fecham | — | ⏳ Pendente |
| 2 | [**F446**](#f446) | Melhoria | Cota de gestora que oscila todo dia | — | ⏳ Pendente |
| 3 | [**F447**](#f447) | Melhoria | Dinheiro dos investidores com limite na emissão de cotas | [F446](#f446) | 🔍 Em avaliação |
| 4 | [**F448**](#f448) | Melhoria | Taxa e distribuição que pesam na escolha do cotista | [F447](#f447) | 🔍 Em avaliação |
| 5 | [**F449**](#f449) | Melhoria | Bots compram cota de gestora pelas regras de escolha de ações | [F446](#f446) | 🔍 Em avaliação |
| 6 | [**F450**](#f450) | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | — | ⏳ Pendente |
| 7 | [**F451**](#f451) | Melhoria | Resultado da eleição e jornal sem disputar a tela | — | 🔍 Em avaliação |
| 8 | [**F445**](#f445) | Feature | Gestora que compra com margem e vende a descoberto | [F447](#f447) | 🔍 Em avaliação |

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
| [**F457**](#f457) | Correção | Data do Copom no passado e parcelas do IPCA que não fecham | M30 · 5.2 · 1º | 0 | Baixo | Bom | ⏳ |
| [**F446**](#f446) | Melhoria | Cota de gestora que oscila todo dia | M30 · 5.2 · 2º | 5 | Médio | Bom | ⏳ |
| [**F450**](#f450) | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | M30 · 5.2 · 6º | 0 | Baixo | Excelente | ⏳ |
| [**F451**](#f451) | Melhoria | Resultado da eleição e jornal sem disputar a tela | M30 · 5.2 · 7º | 0 | — | — | 🔍 |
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
| **F284** | Feature | Ministério para o partido da base | N34 | — | — | — | Alto | Médio | Médio | Médio |
| **F395** | Docs | README e docs revisados depois do jogo pela internet | N25 | — | M27 · 5.3 | — | Baixo | Baixo | Médio | Bom |
| **F446** | Melhoria | Cota de gestora que oscila todo dia | N23 | — | M30 · 5.2 | — | Médio | Médio | Alto | Bom |
| **F450** | Melhoria | Tesouro Selic na renda fixa automática e no rebalanceamento | N4 | — | M30 · 5.2 | — | Baixo | Baixo | Médio | Excelente |
| **F457** | Correção | Data do Copom no passado e parcelas do IPCA que não fecham | — | — | M30 · 5.2 | — | Baixo | Baixo | Médio | Bom |

<a id="f6"></a>
**F6 — Link de convite pela internet no lobby.** Origem: #77. Implementa o provider escolhido na F5 como subclasse de `TunnelProvider` (`start`/`stop`/`get_public_url`, a mesma interface do `lan_provider`), selecionável em `[server] provider` do TOML. O link copiável que o lobby já mostra para LAN passa a mostrar a URL pública quando o túnel está ativo. Abrir para a internet exige fechar antes a tomada do host: hoje ser host é ter o nickname do `config.toml`, e com o host desconectado qualquer jogador assume esse nickname por `/api/user/claim` e passa a poder parar a partida e apagar partidas salvas. O app gera um segredo a cada abertura e abre o navegador do host com ele; o servidor reconhece como host só a sessão que apresentou o segredo, e `/api/user/claim` recusa o nickname do host. O endereço de origem não distingue o host, porque num túnel o tráfego de fora costuma chegar ao servidor pela própria máquina. Gatilho: F5 concluída.
**Aceite:** um amigo fora da rede local entra na partida só abrindo o link, sem instalar nada; com o host desconectado, nenhum outro jogador consegue virar host.

<a id="f56"></a>
**F56 — Novidades no app.** Serve N14. Como as notas de patch de um jogo: o `CHANGELOG.md` da F51 vai junto no executável, o backend o serve com a versão, e o lobby mostra as novidades da versão atual. Na primeira abertura depois de atualizar, o card ou o selo de novidades fica em destaque até ser aberto (o navegador guarda a última versão vista); aberto, mostra "O que há de novo na versão X" e dá acesso ao histórico inteiro. O lugar exato no lobby, que já está cheio, sai de uma iteração no Claude Design antes de implementar.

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

<a id="f457"></a>
**F457 — Correções da 5.1.0: data do Copom no passado e parcelas do IPCA que não fecham.** Dois defeitos de tela vistos em 23/12/2026, numa partida com a expansão Governo. Os dois se resolvem só no front.

1. **Próxima reunião do Copom no passado.** Sintoma: com a Selic nas mãos do governo e presidente do computador, o cartão "Selic no Copom" mostra "Próxima reunião 14 fev · Hoje" em 01/07/2013. Causa: até o primeiro presidente de jogador tomar posse, `selic_by_government()` é falso e nenhuma reunião acontece, então `next_selic_meeting` devolve a primeira do mandato, já passada. Conserto: em `selic-card.tsx`, o indicador "Próxima reunião" aparece só com `by_government`; o texto do cartão já diz que quem decide até lá é o Banco Central.
2. **Parcelas do IPCA que não somam o total.** Sintoma: em "De onde vem o IPCA" as parcelas somam 6,31% e o total mostra 6,19%. Causa, pela leitura do código: `IpcaBreakdown` (`effects-card.tsx`) soma ao IPCA da história os pontos em vigor hoje, e o IPCA da partida é o acumulado de 12 meses, em que cada mês leva só a sua fração dos pontos que havia nele. Decidido em 23/12/2026: separar as duas leituras. As parcelas seguem sendo a pressão de hoje, iguais às da tabela acima; a tela mostra o IPCA atual e, à parte, quanto ele seria com essa pressão valendo o ano inteiro, com título e legenda dizendo isso.

**Aceite:** a data da próxima reunião nunca é anterior à data do jogo, e todo total apresentado como soma das parcelas é igual à soma delas.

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

> Nenhum item neste status.

---

## 🚫 Descartado

> Nenhum item neste status.
