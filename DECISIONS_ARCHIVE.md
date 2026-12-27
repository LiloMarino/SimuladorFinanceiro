<!-- MANTIDO POR scripts/roadmap.py (skill feature-roadmap) -- entradas chegam só pelo comando `archive`. -->

# Arquivo morto — Roadmap do Simulador Financeiro

> Itens encerrados que saíram de [DECISIONS.md](DECISIONS.md) e do roadmap pelo comando `archive`, com o bloco do porquê e o card do kanban como estavam: itens concluídos ou descartados, decisões substituídas, marcos entregues, necessidades que o usuário deu por atendidas. O argumento de cada descarte mora aqui: um item novo é procurado neste arquivo antes de ser proposto.

## Itens concluídos

### F1 · arquivado em 2026-10-17

*Kanban:* Decimal como string do backend ao frontend · feature · ✅ Concluído · atende N3 · decisões D3 · marco M1

**F1 — Decimal como string do backend ao frontend.** Origem: #86. O `BaseDTO` deixou de converter `Decimal` para `float`, e o Pydantic serializa como string; os DTOs de dinheiro, quantidade monetária e taxa (carteira, posições, renda fixa, simulação, indicadores, eventos realtime de caixa e execução) e os requests de valor passaram a `Decimal`. O motor guarda caixa e posições em `Decimal`; preço de ação continua `float` na origem (`StockPriceHistory` é `Double`) e vira `Decimal` pelo texto (`to_money`) onde entra no caixa ou num evento. No front, `displayMoney`/`displayPercent`/`displayMoneyCompact` formatam a string direto pelo `Intl` (lib `ES2023.Intl`), e os requests mandam a string digitada. A conta da tela de Carteira subiu para o backend: o `PortfolioDTO` traz totais, alocação e rentabilidade prontos, o histórico patrimonial virou `/api/portfolio/history`, e `portfolio_update` substitui a carteira a cada tick. Limitações: a pizza da carteira soma no front os itens visíveis (interação do gráfico); o compacto do eixo passou a usar o sufixo pt-BR ("mil", "mi").
**Aceite:** todo valor exibido bate com o `NUMERIC(20,6)` do banco em todas as casas que a tela mostra.

### F2 · arquivado em 2026-10-17

*Kanban:* Renda fixa com cálculo único no backend e retomada consistente · feature · ✅ Concluído · atende N3 · decisões D1, D2, D6 · marco M1

**F2 — Renda fixa com cálculo único no backend e retomada consistente.** Origem: #85. `features/fixed_income/accrual.py` é a única fórmula: taxa efetiva (prefixado = taxa; CDI = CDI × percentual; IPCA+/SELIC+ composto, `(1 + índice) × (1 + spread) − 1`), fator diário `(1 + taxa)^(1/252)`, tabela regressiva de IR e resgate arredondado ao centavo. O tick ao vivo (`accrue`, idempotente por dia), a reconstrução e a projeção aplicam a mesma sequência de multiplicações em `Decimal`. Ao carregar, as posições são reconstruídas dos eventos BUY/REDEEM (D1), e as de ações também, repetindo compras e vendas com a mesma `Position`. A retomada segue a D6, sem reaplicar o aporte do mês, e o caixa reconstruído passou a somar os aportes. As posições de renda fixa são indexadas pelo `asset_uuid`, não pelo nome. `GET /api/fixed-income/{uuid}/projection` alimenta a tela de detalhe, e o front parou de projetar juros. Limitações: os indicadores (CDI, IPCA, SELIC) ainda são constantes em `EconomicRepository`, então a projeção do pós-fixado só coincide com o realizado enquanto continuarem constantes; o IR de vários aportes no mesmo título usa a data do primeiro.
**Aceite:** um prefixado comprado e levado ao vencimento credita o mesmo valor, ao centavo, rodando direto ou pausando e retomando no meio — e esse valor é igual à projeção mostrada no dia da compra (coberto em `tests/test_fixed_income_accrual.py` e verificado ponta a ponta: projeção R$ 12.778,14, resgate R$ 12.778,14 após parar e retomar).

### F3 · arquivado em 2026-10-17

*Kanban:* Spike: banco embarcado no executável · feature · ✅ Concluído · atende N1 · decisões D4 · marco M2

**F3 — Spike: banco embarcado no executável.** Decidiu a D4: Postgres oficial embarcado no executável do Windows. A medição usou um harness descartável que roda a `Simulation` real com 10 jogadores e threads gravando em paralelo, como requisições HTTP, sobre o Postgres e o SQLite, com os preços do banco de desenvolvimento (19.919 linhas) e uma variante de 100 ações (664 mil linhas); mais um executável de teste com o servidor embarcado, o app completo empacotado com um pacote de Postgres embarcado e o zip oficial da EDB extraído, iniciado e parado sem instalação. Os números e os argumentos estão na D4. Limitações: sobrecarga e 100 ações têm uma repetição cada; o Postgres rodou com a configuração padrão; o tempo de abertura do app completo e a máquina limpa (runtime do Visual C++) não foram medidos e ficam para o aceite da F4.

### F4 · arquivado em 2026-10-17

*Kanban:* Executável sobe sem banco instalado · feature · ✅ Concluído · atende N1 · decisões D4 · marco M2 · depende de F3

**F4 — Executável sobe sem banco instalado.** Serve N1; condicionada pela D4. No Windows o executável leva o Postgres oficial e abre sem nenhum passo extra. `scripts/build_postgres.py` (`pnpm build:postgres`, rodado pelo release só no job do Windows) baixa o zip oficial com versão e SHA-256 fixados, extrai `postgres`, `initdb`, `pg_ctl`, as DLLs, `lib`, `share` e as licenças, e roda o `initdb` uma vez (UTF8, localidade `C.UTF-8` embutida, fuso America/Sao_Paulo), gerando `postgres.zip` e `cluster.zip`, que o `.spec` empacota em `backend/postgres`. `backend/core/embedded_postgres.py` cuida do ciclo de vida: `resolve_database_url()` devolve o `POSTGRES_DATABASE_URL` quando definida (o `.env` deixa de ser obrigatório e o servidor não sobe) ou sobe o embarcado; extrai binários e banco uma vez em `%LOCALAPPDATA%/SimuladorFinanceiro`, sobe o `postgres.exe` numa porta livre só em 127.0.0.1, sorteia a senha do superusuário na primeira abertura e passa a exigir `scram-sha-256`. O servidor fica preso ao processo do app por um Job Object, que o Windows encerra em qualquer queda, e o encerramento limpo roda no `atexit` e nos eventos de console (Ctrl+Break, fechar a janela, logoff, desligamento). `database.py` e `main.py` passaram a usar `resolve_database_url()`; Linux e macOS não embarcam nada e seguem com `POSTGRES_DATABASE_URL`. A página de instalação e o README foram reescritos, e o workflow `postgres-version.yml` compara toda segunda a versão fixada com a mais recente. Referência de desenho: o Karaoke Mugen, aplicativo desktop de código aberto, embarca o Postgres por padrão, aceita um externo por configuração, confere o runtime do Visual C++ e limpa servidor órfão. Medido no app completo: 112,1 MB (eram 60,4); primeira abertura numa máquina limpa simulada em cerca de 10 s; reabertura em 6,8 s, igual à do mesmo executável com banco externo; fechar o app à força não deixa servidor para trás. Limitações: a verificação foi num Windows que já tem Postgres instalado (o executável não o usa) e com o runtime do Visual C++ presente, então a máquina realmente limpa continua por testar; o fechamento pelo X da janela não foi exercitado, só Ctrl+Break; o macOS não embarca (a EDB tem o zip oficial e entra pelo mesmo caminho); uma versão principal nova do Postgres exige exportar e importar o banco.

**Aceite:** numa máquina Windows sem Postgres e sem `.env`, baixar o release e abrir o executável leva ao lobby sem nenhum passo extra, e a segunda abertura chega ao lobby sem rodar o `initdb`.

### F11 · arquivado em 2026-10-17

*Kanban:* Métricas de risco do desempenho · feature · ✅ Concluído · atende N5 · decisões D1, D2 · marco M5

**F11 — Métricas de risco do desempenho.** Origem: #5. O snapshot passou a ser diário (um por jogador por dia útil); `statistics_snapshot_update` continua saindo só na virada do mês, para a tela de Estatísticas não buscar o histórico inteiro a cada tick, e `snapshot_update` (merge por data na Carteira) sai todo dia. O `total_fixed` do snapshot vem das posições em memória do motor, como o `total_equity`, e a tabela `fixed_income_position`, que só existia para alimentá-lo, saiu do modelo. Medido em 100× com 4 jogadores: o tick foi de ~49 ms para ~64 ms (~4,5 ms por jogador). `features/statistics/risk.py` calcula em `Decimal`, a partir dos snapshots (D1) e no backend (D2), o retorno de cada dia descontado o aporte do dia, e sobre ele:
- **Drawdown máximo:** a maior queda a partir de um pico numa cota que só os rendimentos movem (como a cota de um fundo), então o aporte não disfarça a queda. Ex.: o patrimônio sobe a R$ 15.000 e cai a R$ 12.000 → 20%. Quanto menor, melhor; acima de ~30% é uma queda que a maioria das pessoas não aguenta sem vender.
- **Volatilidade anual:** desvio-padrão amostral dos retornos diários × √252. Ex.: ~1% ao ano é renda fixa; ~25% é uma carteira só de ações.
- **Índice de Sharpe:** (retorno anual − CDI anual) ÷ volatilidade anual, com o retorno anual e o CDI anual como a média diária × 252; o CDI de cada dia sai do mesmo fator diário da renda fixa. Ex.: retorno de 18%, CDI de 10%, volatilidade de 16% → 0,5. Abaixo de 0 perdeu para o CDI; perto de 1 é bom; acima de 2 é raro.

`RiskMetricsDTO` vem aninhado em cada jogador de `/api/statistics` e `/api/statistics/compare`; cada métrica é `null` enquanto a série é curta demais (drawdown a partir do 2º dia, volatilidade e Sharpe a partir do 3º; Sharpe também sem oscilação). Na tela de Estatísticas, o card "Risco da sua carteira" mostra as três com o número de dias da amostra, uma descrição curta ao lado e um tooltip com definição, exemplo e faixa boa/ruim; o ranking (e a comparação) ganhou as três colunas com o mesmo tooltip. O `FieldHint` do lobby virou `shared/components/info-hint.tsx`. Limitações: o CDI ainda é constante em `EconomicRepository`; save anterior tem só os pontos mensais antes da retomada, que entram como um "dia" de variação maior; com volatilidade perto de zero (só renda fixa) o Sharpe fica grande em módulo.
**Aceite:** numa série sintética com pico de R$ 15.000 e vale de R$ 12.000, a API retorna drawdown de 20,00% (coberto em `tests/test_statistics_risk.py`, junto com aporte que não esconde queda e volatilidade/Sharpe conferidos à mão).

### F12 · arquivado em 2026-10-17

*Kanban:* Comparação entre simulações · feature · ✅ Concluído · atende N6 · decisões D2 · marco M5

**F12 — Comparação entre simulações.** Origem: #84. O ranking subiu para o backend (D2): `features/statistics/ranking.py` calcula em `Decimal`, a partir do último snapshot de cada jogador, o capital aportado (saldo inicial + aportes), o retorno em R$ e em % e a posição, além da média da sala. `GET /api/statistics` passou a devolver esse relatório pronto (`PerformanceReportDTO`). `GET /api/statistics/compare?simulation_ids=…` devolve o mesmo relatório para várias simulações salvas, sem exigir partida ativa; `StatisticsRepository.get_players_history` recebe os ids e traz o nome de cada simulação. No front saíram `build-ranking.ts` e `build-match-summary.ts`. A tela de Estatísticas refaz a busca a cada `statistics_snapshot_update`. O gráfico de desempenho guarda a string original para o tooltip, que agora mostra os valores em R$. A tela `/compare-simulations` abre pelo botão "Comparar Simulações" do lobby: uma sidebar com checkbox por simulação salva, e o gráfico e o ranking com séries `Nick#Simulação`. O registro recusa `#` no nickname. Patrimônio zero passou a valer −100% de retorno. Limitação: o eixo X é a data, então simulações de períodos diferentes aparecem em trechos diferentes do eixo, não sobrepostas.
**Aceite:** marcar duas simulações salvas mostra `Lilo#Teste M1 103121` (2,18%) e `Lilo#Simulação #4` (0,00%) no gráfico e no ranking, com tooltip em R$.

### F13 · arquivado em 2026-10-17

*Kanban:* Impacto de preço de ordens grandes · feature · ✅ Concluído · atende N7 · decisões D1 · marco M10

**F13 — Impacto de preço de ordens grandes.** Origem: #59. Ligável por partida no lobby: `price_impact_enabled`, `price_impact_k` e `price_impact_decay_days` são colunas de `simulations` (padrões em `[simulation]` do TOML), então a partida retoma com a mesma configuração. `features/variable_income/price_impact.py` é a única fórmula: a quantidade líquida do dia por ativo (compras − vendas dos jogadores, de `event_equity`) gera impacto = k × √(quantidade ÷ volume médio dos últimos 20 pregões); o impacto vale cheio no pregão seguinte e decai por (1 − t/T)², com t = 0 nesse primeiro pregão, durando T pregões. O preço do dia é o OHLC histórico × (1 + soma dos impactos ativos), piso 0,01, no centavo. Agregar por dia faz o fatiamento de uma ordem em várias execuções não mudar nada, e compra e venda iguais entre jogadores se anulam. O impacto é derivado dos eventos (D1) a cada tick, depois de um flush que leva ao banco as ordens enviadas entre ticks, então retomar reconstrói os mesmos preços. Vale na lista de ativos, no detalhe e no histórico do gráfico (cada dia com o seu fator), no market maker e no matching, na carteira e no snapshot mensal, que passou a receber do motor o valor das ações. Padrões: k = 0,02 (próximo do mercado real), T = 20. Limitações: sem migração, banco anterior à F13 fica incompatível (nova release, novo save); o histórico do detalhe recalcula o fator de cada dia a cada abertura da tela.
**Aceite:** com k = 0,02, comprar 10% do volume médio desloca o preço do pregão seguinte em +0,63% e o desvio some depois de T pregões (coberto em `tests/test_price_impact.py`).

### F17 · arquivado em 2026-10-17

*Kanban:* Estatísticas em abas, como o relatório de fim de partida de um RTS · feature · ✅ Concluído · atende N5, N6 · decisões D2 · marco M7

**F17 — Estatísticas em abas, como o relatório de fim de partida de um RTS.** Serve N5 e N6. Inspiração: a tela de estatísticas do fim de partida do Age of Empires II. `GET /api/statistics` e `/api/statistics/compare` deram lugar a um endpoint por aba — `/api/statistics/{overview,returns,risk,composition,operations}?simulation_ids=…` —, todos sobre os snapshots diários da F11 e sem exigir partida ativa: a tela de Estatísticas passa o id da partida em andamento, a comparação passa os escolhidos, e o fechamento (F27) vai passar o da partida encerrada. O cálculo fica em `features/statistics/` (D2), montado por `report.py`: **Geral** (ranking e resumo da partida); **Rentabilidade** (patrimônio e retorno acumulado da cota dia a dia, com o CDI e o Ibovespa da F20 como linhas tracejadas, e uma tabela com capital aportado, retorno anual composto, meses acima do CDI e meses no positivo); **Risco** (curva de distância do pico, volatilidade em janela móvel de 63 pregões, dispersão risco × retorno e a tabela com drawdown, volatilidade, Sharpe, Sortino, maior tempo abaixo do pico, pior mês e a amostra); **Composição** (área empilhada de caixa, renda variável e renda fixa, e o recorte por setor da F30: exposição de cada jogador no último dia, número efetivo de setores — 1 ÷ Σ fração² — e lucro por setor, reconstruídos de `event_equity` a preço do dia com o fator de impacto); **Operações** (volume negociado por mês, compras, vendas, giro, o IR pago da F29 e o custo de impacto da F13 — executado menos histórico, com o sinal de quem paga —, para o qual `PriceImpact.factors_on` virou público). No front, `StatisticsReport` (`features/statistics/components/statistics-report/`) serve a partida e a comparação; cada aba busca os próprios dados quando abre, e cada métrica tem descrição curta e dica com definição, exemplo e leitura (`lib/metrics.ts`). O `PerformanceChart` virou o gráfico de linha genérico das abas. A aba Geral ganha a nota com a F18. Limitações: o Sortino de uma carteira parada em caixa fica muito negativo (perde para o CDI todo dia com oscilação quase nula); na comparação, simulações de períodos diferentes aparecem em trechos diferentes do eixo.
**Aceite:** numa partida de dois jogadores com impacto ligado, as cinco abas mostram as curvas por jogador com CDI e Ibovespa de referência, Lilo com 69,84% em Financeiro e número efetivo de 1,87, e a comparação abre o mesmo relatório com séries `Nick#Simulação` (cálculos cobertos em `tests/test_statistics_{risk,returns,sectors,operations}.py`).

### F18 · arquivado em 2026-10-17

*Kanban:* Pontuação geral (overall) · feature · ✅ Concluído · atende N9 · decisões D10 · marco M7

**F18 — Pontuação geral (overall).** Serve N9; segue a D10. Uma nota por jogador, decomposta por eixo e por métrica, na aba Geral da F17 e no ranking, que passou a ordenar por ela (quem ainda não tem nota vem depois, e o retorno desempata). `features/statistics/score.py` guarda as faixas como tabela de dados: cada métrica vira pontos numa reta entre o valor que vale 0 e o que vale 100, com chão 0 e sem teto; cada eixo é a média das suas métricas medidas, e a nota é a soma dos quatro. **Retorno:** retorno anual acima do CDI (−10 p.p. → 0, +10 p.p. → 100) e acima do Ibovespa (−15 → 0, +15 → 100). **Risco:** queda máxima (50% → 0, 0% → 100), volatilidade (40% → 0), maior tempo abaixo do pico (252 pregões → 0) e pior mês (−20% → 0). **Consistência:** fração dos meses acima do CDI e no positivo. **Eficiência:** Sharpe (−1 → 0, 2 → 100) e Sortino (−1 → 0, 3 → 100). A nota só aparece a partir de 63 pregões; antes, a aba Geral mostra quantos faltam. `ScoreDTO` vem em cada jogador de `/api/statistics/overview`, com o valor e os pontos de cada métrica, e o card "Nota" mostra cada eixo com uma barra e cada métrica como "queda máxima 13,65% → 72,7 pts". A página de estatísticas dos docs tem a fórmula em LaTeX (`remark-math` + `rehype-katex`, com o `$` simples desligado por causa do "R$"), a tabela de faixas e um exemplo completo. Limitação: risco e consistência param perto de 100 e retorno e eficiência não, então uma carteira parada em caixa fica com ~100, quase tudo do eixo Risco.
**Aceite:** na partida de teste, Lilo tem Retorno 58,3 + Risco 71,8 + Consistência 41,7 + Eficiência 40,4 = 212 e lidera o ranking; a soma dos eixos bate com o total (coberto em `tests/test_statistics_score.py`).

### F20 · arquivado em 2026-10-17

*Kanban:* Indicadores reais (CDI, SELIC, IPCA) do Banco Central · feature · ✅ Concluído · atende N11 · decisões D7 · marco M8 · dependência de F23

**F20 — Indicadores reais (CDI, SELIC, IPCA) do Banco Central.** Serve N11. As constantes do `EconomicRepository` saíram: as séries moram em `economic_indicator_history` (série, data, `NUMERIC`, origem — D7), com `fetch_log` registrando tentativa e sucesso, e as antigas `ipca_history`/`selic_history`, que nada lia, foram removidas na mesma migration; `stock_price_history` também ganhou a coluna de origem. A busca segue o desenho do [Finance Manager](https://github.com/LiloMarino/Finance-Manager): SGS do Banco Central (séries 12, 11 e 433) em janelas de até 10 anos, valor lido do texto direto para `Decimal`, e IBOV pelo yfinance (`^BVSP`) na mesma tabela. A primeira carga traz a série inteira; as seguintes recomeçam no dia 1 do mês do último valor; a inicialização dispara a busca numa thread, respeitando o intervalo de 6 horas, e falha mantém o que está no banco. Na renda fixa, o tick rende com a taxa do dia útil anterior (a taxa de um dia paga a noite até o próximo): CDI e SELIC viram o fator do dia direto, dia sem valor publicado dentro da série é feriado e não rende, o IPCA do mês se distribui pelos dias úteis do mês, e depois do último dado real vale o último valor conhecido. A projeção na compra congela o último valor conhecido. A taxa anual mostrada no card e usada pelas fábricas de títulos é a do dia composta por 252 dias úteis (IPCA: acumulado de 12 meses), e o Sharpe desconta o CDI diário real. A partida só é criada (ou carregada) quando CDI, SELIC e IPCA têm dado no dia de início. Resolve a limitação de CDI constante da F2 e da F11.
**Aceite:** um CDB 100% do CDI de 02/01/2020 a 31/12/2020 rende, antes do IR, o índice 1,02750141 que a Calculadora do Cidadão do Banco Central dá para o mesmo período (teste com o CDI real de 2020).

### F21 · arquivado em 2026-10-17

*Kanban:* Central de dados, fora da partida · feature · ✅ Concluído · atende N13, N3 · decisões D7 · marco M8 · dependência de F24

**F21 — Central de dados, fora da partida.** Serve N13 e N3. `/import-assets` virou a Central de dados, aberta pelo botão do lobby: além dos formulários de importação por yfinance e CSV, uma tabela com toda série da base — indicadores (F20) e ações — com início, fim do dado real, fim do dado gerado (D7, vazio até a F24) e uma barra de linha do tempo por série num eixo comum, com o trecho real e o gerado em cores diferentes. Cada série se atualiza pelo botão da linha (indicador ignora o intervalo de 6 horas) e "Atualizar todos" busca os indicadores e as ações desatualizadas. A cobertura vem de `GET /api/import-assets/coverage`, numa consulta agrupada no lugar do `/status` que fazia uma consulta por ação. A Central é só de fora da partida: o router de `/api/import-assets` responde 409 com partida ativa e o guard manda `/import-assets` para `/` durante o jogo. No lobby, o período é conferido contra a cobertura: indexador sem dado na data inicial bloqueia o botão de iniciar (o backend também recusa), e série cujo dado real termina antes da data final gera um aviso. Um `Alert` entrou no design system para os dois casos.

### F25 · arquivado em 2026-10-17

*Kanban:* Migrations com Alembic · feature · ✅ Concluído · atende N14, N1 · decisões D9 · marco M2

**F25 — Migrations com Alembic.** Origem: as mudanças de schema da F11 e da F13, que deixaram os bancos anteriores incompatíveis. O `create_all` saiu de `get_engine()`, e o `main.py` chama `migrate()` (`backend/core/migration.py`) antes de subir o uvicorn; `MigrationError` encerra o app com a mensagem no console (no executável, esperando um Enter). O Alembic é configurado no `pyproject.toml` (`[tool.alembic]`, com `ruff` nos hooks de escrita), `pnpm db:revision "<descrição>"` gera a revisão por autogenerate a partir dos models (D9), e o `sqlacodegen` saiu das dependências e do `.spec`. A primeira revisão (`243ae671fdc0`) é o schema atual; a v1.0.0 e bancos de desenvolvimento entre releases não migram. O `migrate` decide pelo estado do banco: vazio recebe todas as migrations; no head, nada; sem `alembic_version` e igual aos models (um banco do `create_all` atual), é marcado no head; sem `alembic_version` e diferente, é recusado; numa revisão anterior, as migrations rodam antes numa cópia (`<banco>_dryrun`, `CREATE DATABASE ... TEMPLATE`), que recusa o upgrade se alguma tabela perder linha ou célula preenchida, e depois um backup `<banco>_bkp_AAAAMMDD_HHMMSS` (ficam os 3 mais recentes) antecede o upgrade real. O `resource_path` acha `backend/migrations` em dev e no executável, que a empacota como dado. `tests/test_migrations.py` (Postgres do `.env`, banco descartável por teste, pulado sem servidor) confere que as migrations chegam exatamente no schema dos models, que toda revisão desce e sobe, o `stamp` do banco do `create_all` e a recusa do banco antigo. A página "Ciclo de desenvolvimento com banco de dados" dos docs foi reescrita para o ciclo novo, com o que o autogenerate não cobre (valor novo em `ENUM` nativo, `ENUM` no downgrade, `NOT NULL` em tabela com dado, rename). O banco local de desenvolvimento ficou preservado como `simulador_financeiro_pre_alembic`. Limitações: a cópia exige o banco sem outras conexões abertas (pgAdmin, DBeaver); a contagem de células não pega dado alterado sem ser apagado.
**Aceite:** com uma revisão de teste que adiciona coluna, um banco com 6.721 preços migra com backup e sem perder linha; uma que remove coluna com dado é recusada no ensaio e o banco fica intacto.

### F26 · arquivado em 2026-10-17

*Kanban:* Redesign visual · feature · ✅ Concluído · atende N15 · marco M12 · depende de F36 · dependência de F37

**F26 — Redesign visual.** Serve N15. O app inteiro no visual iterado no Claude Design, sobre os componentes da F36.

**Base.** Tokens só do tema claro em `frontend/index.css`: superfícies, texto, primária azul, pares de estado com fundo suave (sucesso, aviso, perigo, info), sidebar escura, velas e oito cores de gráfico validadas para daltonismo. O tema escuro ficou para a F37. As fontes IBM Plex Sans e Mono vão empacotadas via `@fontsource`, porque o executável roda sem internet; números em mono `tabular-nums`. As variantes novas no DS são: Button `dark`, `inverse`, `success`, `warning` e tamanhos de `xs` a `xl`; Badge e Alert por estado; ToggleGroup `segmented`; Tabs em trilho; Card `sm`/`lg` e `destructive`; Table com linhas `current`/`warning` e coluna `numeric`; Input `numeric`; Avatar até `2xl`; Sheet `lg`. Os estados compartilhados são o `ErrorState` (título, saída e a linha "Erro 500 · …") e os skeletons. O `ApiError` traz a mensagem em português por status.

**Shell.** Sidebar fixa em grupos (Mercado, Você, Ferramentas) com rodapé do jogador; topbar com data, pausa, velocidade segmentada e caixa; o loading avisa depois de 10 s e oferece tentar de novo; a 404 oferece uma saída só, conforme o contexto; os toasts agregam execuções seguidas e respeitam a preferência de entrada e saída.

**Telas, com o que cada uma pediu do backend.**
- Login: o conflito de nickname aparece no card, com "Sou eu, entrar".
- Lobby: status da simulação salva derivado (pausada ou terminada, a mesma regra do `SimulationLoader`, sem coluna nova), jogadores e vencedor; regras em Sheet com prévia da curva de impacto (`GET /api/simulation/price-impact-preview`).
- Central de dados: a importação devolve a série importada; `GET .../suggestion` sugere o setor.
- Carteira: o `PortfolioDTO` ganhou IR do mês com régua da isenção, setores efetivos, aportado e as frações.
- Renda variável:
  - Lista: tabela de mercado com sparkline e setor.
  - Detalhe: livro da sala e execuções lidas dos eventos (`GET .../trades`), além da boleta com prévia (`POST .../order-preview`: total, caixa depois, máximo, IR estimado).
- Renda fixa: tabela comparável pela taxa equivalente de hoje e boleta com projeção (caixa antes e depois).
- Estatísticas: colocação e distância do líder, eixo mais fraco, quadradinhos de meses, dispersão risco × retorno, mapa de calor de volume por mês e estilo de giro.
- Fim de partida: vencedor, pódio e destaques da sala (`GET /api/statistics/highlights`).
- Comparar: letra e cor por partida, "Você contra você", ranking ordenável, "Só você" e o eixo "desde o início" pelo número do pregão.
- Correlação (F32 refeita): ativos por setor, meia matriz, par fixado e destaques.
- Configurações: switches que voltam e explicam ao falhar; a exclusão só libera com o nickname digitado.
- Estratégias: página "Em desenvolvimento" com as três prévias.

**Limitações.**
- A lista do Comparar mostra o vencedor de cada partida, mas não "você em Nº", que exigiria o ranking completo de cada simulação salva.
- A variação do dia na renda variável continua intradiária, por causa do impacto de preço.
- "Encerrar" antes do fim continua salvando e saindo.

### F27 · arquivado em 2026-10-17

*Kanban:* Fechamento de partida: pódio e critério de vitória · feature · ✅ Concluído · atende N5, N6, N9 · decisões D8 · marco M7 · depende de F17, F18

**F27 — Fechamento de partida: pódio e critério de vitória.** Serve N5, N6 e N9; segue a D8. Quando a partida chega na data final ou o host encerra, o `simulation_ended` passou a levar o id da simulação, e o `SimulationProvider` leva todos para `/match-result/:id` no lugar do toast e do lobby: o título "Fim de partida", o pódio com os três primeiros e o valor que decidiu cada posição, o relatório da F17 sobre a partida inteira (com a classificação completa e a nota na aba Geral) e "Voltar ao lobby". A rota muda antes de o status da partida ser atualizado, porque o guard tira da tela de Estatísticas quem estiver lá com a partida inativa. O fim por data passou a fazer o mesmo que o `stop()`: o flush dos eventos do último dia e a liberação da simulação antes do aviso, então o fechamento lê a partida inteira. A mesma tela abre depois, para qualquer simulação salva, pelo "Ver resultado" da lista de simulações salvas do lobby, que agora abre para todos os jogadores (carregar continua só do host). **Critério de vitória:** como as condições de vitória do Civilization VI, o host escolhe no lobby entre nota geral (padrão, F18), rentabilidade, patrimônio final ou Sharpe; é a coluna `victory_criterion` de `simulations` (ENUM, migration com `server_default` para as partidas salvas) e ordena o ranking durante a partida e o pódio, com o retorno desempatando e quem ainda não tem o valor (a nota antes de 63 pregões, o Sharpe sem oscilação) no fim. Na comparação de simulações com critérios diferentes, vale a nota geral. É diferente da tela de comparação: a comparação põe resultados lado a lado, o pódio declara quem venceu. Limitação: quem entra pelo navegador com a partida já rodando cai no lobby até recarregar a página (comportamento anterior à F27).
**Aceite:** uma partida de quatro jogadores levada até a data final leva a aba aberta em Estatísticas para `/match-result/3`, com Lilo em 1º por 285 pts de nota; uma partida encerrada pelo host abre a mesma tela pelo "Ver resultado" (ranking por critério coberto em `tests/test_statistics_ranking.py`).

### F29 · arquivado em 2026-10-17

*Kanban:* IR na venda de renda variável · feature · ✅ Concluído · atende N7 · decisões D1 · marco M10

**F29 — IR na venda de renda variável.** Serve N7. `features/variable_income/income_tax.py` é o motor fiscal do [Finance Manager](https://github.com/LiloMarino/Finance-Manager) portado para os eventos de `event_equity`, recalculado das operações a cada consulta (D1). Todo mês, por jogador, o lucro das vendas sobre o preço médio fiscal vai para três conjuntos de compensação: comum (ação, ETF e BDR, 15%), day trade (20%) e FII (20%). Compra e venda do mesmo ativo no mesmo dia se pareiam como day trade, a 1ª compra com a 1ª venda, e só as sobras movem o preço médio, que por isso tem replay próprio, separado da posição do `Broker`. O ganho comum com ações é isento quando as vendas de ações do mês somam até R$ 20.000. O prejuízo de cada conjunto abate o lucro dos meses seguintes, e o imposto abaixo de R$ 10 soma ao do mês seguinte. No último dia útil do mês, o tick debita o DARF do mês anterior como evento `TAX` de `event_cashflow`. A retomada começa no dia seguinte ao último evento, então nenhum DARF sai duas vezes. O caixa pode ficar negativo, como uma dívida com a Receita. `stock` ganhou `asset_class` (ação, FII, ETF, BDR): na importação a classe é inferida pelo sufixo do código (31 a 35 e 39 viram BDR, 11 vira FII, o resto vira ação), e na Central de dados um seletor a corrige, porque ETFs e units também terminam em 11. A migration aplica a mesma regra às ações já importadas. A carteira mostra o card "Imposto de Renda", com o IR pago, o valor a pagar (o já apurado que não venceu, mais o mês corrente) e a regra explicada na dica. A aba Operações da F17 lê o mesmo evento `TAX` quando for feita. Limitações: a regra fiscal atual vale para qualquer período histórico simulado; o IRRF de 0,005% fica fora, porque é antecipação do mesmo imposto; e uma partida que termina antes do vencimento não debita o último mês, que fica só como "a pagar".
**Aceite:** vender R$ 30.000 em ações com R$ 5.000 de lucro num mês debita R$ 750 no mês seguinte; vender R$ 15.000 com lucro no mês não debita nada.

### F30 · arquivado em 2026-10-17

*Kanban:* Setores e segmentos · feature · ✅ Concluído · atende N16

**F30 — Setores e segmentos.** Serve N16. Mesmo modelo do [Finance Manager](https://github.com/LiloMarino/Finance-Manager): tabelas `sectors` (nome único) e `segments` (nome único dentro do setor), com `segment_id` anulável em `stock` (`ON DELETE SET NULL`). `StockRepository.classify` cria setor e segmento pelo nome na primeira vez e apaga o que fica sem nenhuma ação, então a lista de sugestões só tem o que está em uso. Na importação, enquanto a ação não tem classificação, o `sector` e a `industry` do `yf.Ticker().info` viram a sugestão: os 11 setores do yfinance chegam nos nomes da B3 (Financial Services → Financeiro), a indústria vira o segmento como veio; a classificação feita à mão não é trocada. Na Central de dados (F21), a coluna "Setor / Segmento" abre a janela Classificar, com as sugestões de `GET /api/import-assets/sectors` (`PUT`/`DELETE /stocks/{ticker}/segment`). A carteira ganhou o card "Renda Variável por Setor" (barras e tabela de valor e fração por setor e segmento, "Sem setor" para o que não foi classificado), calculado no backend em `backend/core/sectors.py` (`PortfolioDTO.sectors`); o motor lê a classificação uma vez por partida, porque a Central só abre com a partida parada. O recorte por setor das estatísticas entra na aba Composição da F17. "A estratégia enxerga o setor" ficou para a F7/F8: o dado está em `get_classification`, e o que a estratégia vê é decidido no spike. Limitação: o segmento sugerido vem em inglês (*Banks - Regional*) até ser editado.
**Aceite:** importar ITUB4 e VALE3 pelo yfinance as classifica em Financeiro · Banks - Regional e Materiais Básicos · Other Industrial Metals & Mining, e a PETR4 classificada à mão continua como estava (coberto em `tests/test_sectors.py`).

### F31 · arquivado em 2026-10-17

*Kanban:* Diagrama do banco sempre em dia · feature · ✅ Concluído · atende N17 · decisões D9

**F31 — Diagrama do banco sempre em dia.** Serve N17; segue a D9. Primeira versão do diagrama: um `erDiagram` em Mermaid por domínio, gerado dos models por `scripts/erd.py` e conferido por `tests/test_erd.py`, que falhava enquanto a página estivesse defasada. Substituída pela [F50](#f50): um diagrama só, navegável, gerado dentro do build dos docs.

### F32 · arquivado em 2026-10-17

*Kanban:* Ferramenta de correlação entre ativos · feature · ✅ Concluído · atende N18 · decisões D2

**F32 — Ferramenta de correlação entre ativos.** Serve N18; segue a D2.

**Onde abre.** Uma rota só, `/correlation`: na partida é o item "Correlação" da sidebar, e no lobby o card "Correlação entre ativos" a abre em tela cheia (`layouts/simulation-mode-layout.tsx` escolhe o layout pelo modo).

**Escolha dos ativos.** Até 20 tickers, agrupados por setor (`GET /api/correlation/assets` traz o setor de cada um). Há dois atalhos: "Minha carteira", na partida, e "Um de cada setor". A janela é de 6 meses, 1, 3 ou 5 anos.

**Cálculo.** `GET /api/correlation` (`features/correlation/correlation.py`) calcula a correlação de Pearson dos retornos diários de cada par com `statistics.correlation`. Cada par usa só os pregões em que os dois lados têm retorno. A resposta traz:
- a matriz completa, com o IBOV como última linha e coluna;
- os destaques entre os ativos escolhidos: o par mais parecido, o de menor correlação (o melhor para diversificar) e, na partida, a média entre as ações da carteira de quem pede.

**Par sem número.** Um par com menos de 63 pregões em comum (~3 meses) vem `null`, com `reason: insufficient_days`; um par com um lado parado na janela vem `null` com `constant_series`. O motivo aparece ao clicar no par. Fechamento inválido (NaN, zero) conta como dia sem pregão.

**Data final.** Na partida, a janela termina sempre na data da simulação, que aparece como selo. Fora dela, a data final é livre e começa no último pregão.

**Tela.**
- A matriz mostra só a metade de baixo, com o Ibovespa numa linha à parte: vermelho para positiva, azul para negativa.
- Clicar numa célula fixa o par no painel lateral, com o número, a leitura e os pregões em comum.
- A leitura segue as faixas: ≥ 0,7 andam muito juntos; 0,3 a 0,7 em parte; −0,3 a 0,3 quase independentes; ≤ −0,3 opostos.
- Se o novo cálculo falha, a matriz anterior fica na tela com um aviso e "Tentar de novo".
- Uma base sem preços leva à Central de dados.

A página "Correlação entre Ativos" dos docs explica a leitura.

**Fora da tela.** O CDI ficou de fora como referência: a taxa diária só muda quando o Copom mexe na Selic, então a correlação com ela fica perto de 0 e, numa janela com a Selic parada, nem existe. Quando a F23 existir, a mesma tela confere o gerador: o mesmo par medido num período histórico e num gerado.

### F35 · arquivado em 2026-10-17

*Kanban:* Dependências em dia · feature · ✅ Concluído · atende N15 · marco M12

**F35 — Dependências em dia.** Serve N15. Feito em dois passos, cada um fechado com `pnpm check`. (1) Versões menores: `pnpm update` no frontend e `uv lock --upgrade` no backend. (2) Versões maiores, uma por commit: Vite 8 com o `@vitejs/plugin-react` no lugar do `-swc`; ESLint 10 com `eslint-plugin-react-hooks` 7, cujas regras do React Compiler pediram ajustes (`useEffectEvent` no `useRealtime`, sem `setState` dentro de efeito); `globals`, `eslint-plugin-react-refresh` e `@types/node` atualizados. O TypeScript parou no 6: o `typescript-eslint` ainda não aceita o 7. O `framer-motion` saiu do projeto, porque o único uso era a página 404, refeita sem animação na F26. O Recharts 3 entrou na F36. Limitação: subir para o TypeScript 7 quando o `typescript-eslint` suportar.

### F36 · arquivado em 2026-10-17

*Kanban:* Interface padronizada no shadcn · feature · ✅ Concluído · atende N15 · decisões D11 · marco M12 · depende de F35

**F36 — Interface padronizada no shadcn.** Serve N15; decidiu a D11 pelo Base UI. O `components.json` está no preset `base-nova` (`@base-ui/react`), com o pacote `shadcn` importado no CSS (`@import "shadcn/tailwind.css"`, que traz as variantes `data-*` dos componentes). Os componentes de `shared/components/ui` foram recriados pela CLI, e os que faltavam entraram conforme as telas pediram: toggle-group, empty, avatar, field, radio-group, popover, progress, switch, input-group, textarea, sheet, skeleton e separator; o `form.tsx` saiu, sem uso. A CLI do registro grava `import ... from "cn"` e adiciona um pacote `cn` falso: o import é corrigido para `@/shared/lib/utils` a cada componente novo. Os `asChild` fora de `ui/` viraram a prop `render`; o Recharts foi para a versão 3. Aparência nova é sempre variante no componente, e o `@shadcn/lint` garante isso: `no-restyle` (só classes de layout por fora) e `no-raw-colors` (só tokens), que entraram como aviso durante a migração e terminaram como erro. Os 14 elementos feitos à mão viraram o componente equivalente na tela da F26 que os redesenhou.

### F38 · arquivado em 2026-10-17

*Kanban:* Mensagens do backend em português · feature · ✅ Concluído · atende N15

**F38 — Mensagens do backend em português.** Serve N15. O frontend mostra na tela a mensagem que o backend devolve, e parte delas ainda chega em inglês. Exemplos:
- os textos padrão das exceções HTTP em `backend/core/exceptions/http_exceptions.py` ("An upstream service failed to answer the request.");
- os erros 422 de validação do Pydantic ("Field required", "Input should be a valid integer");
- mensagens soltas de rotas e serviços.

**Plano.**
1. Traduzir os `detail` padrão de `http_exceptions.py`.
2. Registrar em `backend/routes/__init__.py` um handler de `RequestValidationError` que monta uma frase em português por tipo de erro do Pydantic (`missing`, `int_parsing`, `greater_than`...), com o nome do campo. O formato de erro que o frontend já lê continua o mesmo.
3. Varrer as rotas e os serviços (`grep` por `detail=` e pelos `raise` com texto) atrás do que sobrou em inglês.
4. Criar um teste que percorre as exceções padrão e confere que nenhum `detail` sai em inglês.

O `ApiError` do frontend já cai numa mensagem em português por status quando o backend não manda texto.

**Gatilho:** qualquer momento; não depende de outra feature.

### F39 · arquivado em 2026-10-17

*Kanban:* Cor exclusiva e sigla de duas letras por jogador · feature · ✅ Concluído · atende N20 · dependência de F42

**F39 — Cor exclusiva e sigla de duas letras por jogador.** Serve N20. Inspiração: o Age of Empires II, que dá uma cor própria a cada um dos 8 jogadores da partida; aqui a sala vai a 10. Antes, a cor do jogador nascia em dois lugares que não se falavam (um hash do apelido no lobby, no perfil, na sidebar e no livro de ofertas; a posição alfabética nas estatísticas) e a sigla era a primeira letra do apelido. Agora: (1) **a cor é do jogador na partida.** Enquanto está na sala ela vive na memória do servidor (`UserManager`); ao iniciar vira linha de `simulation_players` (`simulation_id`, `user_id`, `color`, chave composta, migration pela D9), que as Estatísticas e o fechamento leem, inclusive dias depois, sem partida ativa. As partidas salvas antes ganharam as linhas na própria migration. (2) **Dez jogadores, dez cores.** `--chart-9` (cinza) e `--chart-10` (marrom) entram na paleta do redesign. O teto da sala é o tamanho da paleta e o servidor recusa o 11º conectado (423, "a sala está cheia"). A conferência de daltonismo (lima × âmbar, verde-água × ciano) continua em aberto. (3) **Conflito é impedido, não detectado.** Ao entrar o jogador recebe a primeira cor livre; a troca é `PUT /api/simulation/players/me/color` e o servidor recusa com 409 se a cor já tem dono (vale o primeiro pedido, quem perdeu fica com a anterior); o evento `player_color` avisa a sala. No seletor "Sua cor" a cor ocupada aparece apagada com a sigla de quem a tem. (4) **A preferência mora no navegador** (`localStorage`): ao entrar o cliente pede a última cor escolhida e fica com a que recebeu se ela já tiver dono. (5) **Sigla sempre de duas letras**, calculada no front por `playerInitials` (acento e emoji contam inteiros) e desenhada pelo `PlayerAvatar` de `shared/`, que substituiu os sete `Avatar` com `charAt(0)`; a sigla sai do apelido, nunca do rótulo " · A". (6) **Uma fonte de cor só no front:** `stringToColor` e `playerColors` saíram; lobby, perfil, sidebar, livro de ofertas, ranking, pódio e gráficos leem a cor do payload. A comparação de simulações segue colorindo por partida (a letra e a cor da F17), com avatares neutros. (7) **Quem participa é quem está na sala ao iniciar**: só eles recebem o depósito inicial e snapshots (antes era toda conta do banco). Quem não participa de uma partida em andamento escolhe uma cor e entra pela F58. (8) **Continuar uma partida salva tem dois passos**: o host a seleciona (`PUT /api/simulation/selection`) e a sala inteira troca para as cores guardadas, travadas para quem já jogou e reservadas para os ausentes; depois clica em Continuar. Quem está na sala e nunca jogou a partida escolhe entre as cores que sobraram e entra com o depósito inicial na retomada. Os bots da F16 não existem ainda e contarão no mesmo teto.

### F43 · arquivado em 2026-10-17

*Kanban:* Spike: outros modos de jogo · feature · ✅ Concluído · atende N23 · marco M13

**F43 — Spike: outros modos de jogo.** Serve N23. Decidido com o usuário: entram a corrida à meta (F52) e o viver de renda (F53), além das equipes (F42). Ficaram de fora, por ora: eliminação (a cada trimestre o último sai, até sobrar um), cenário com objetivo (começar numa crise histórica com uma meta, como uma campanha de RTS) e todos contra o índice (a sala inteira numa equipe contra o CDI e o Ibovespa).

### F46 · arquivado em 2026-10-17

*Kanban:* Console do navegador no terminal do dev · feature · ✅ Concluído

**F46 — Console do navegador no terminal do dev.** O Vite 8 tem `server.forwardConsole`; em `frontend/vite.config.ts` ele está ligado com `{ unhandledErrors: true, logLevels: ["error", "warn"] }`. No `pnpm dev`, `console.error`, `console.warn`, exceção não tratada e promessa rejeitada sem tratamento aparecem no terminal do Vite como `[vite] (client) [console.error] ...`, as duas últimas com o trecho do código de origem; `console.log` fica de fora. Vale para o desenvolvimento, não para o executável. O ganho principal é para o agente de código, que lê o terminal mas não o console do navegador.

### F50 · arquivado em 2026-10-17

*Kanban:* Diagrama do banco navegável · feature · ✅ Concluído · atende N17 · decisões D9

**F50 — Diagrama do banco navegável.** Serve N17; segue a D9. A página "Diagrama do Banco de Dados" tem um diagrama só, com zoom, arraste, busca e os ENUMs numa tabela abaixo, no [ERD Editor](https://github.com/dineug/erd-editor) (`@dineug/erd-editor` 4.0, MIT) embutido como componente do Docusaurus. **100% gerado, sem passo manual:** `scripts/erd.py` lê o `Base.metadata` e escreve o DDL do Postgres (`CreateTable` do SQLAlchemy) em `docs/src/generated/schema.json` e a tabela dos ENUM em `docs/docs/desenvolvimento/_enums.md`; os dois rodam no `prestart`, `prebuild` e `pretypecheck` dos docs (`pnpm db:erd`) e no `deploy-docs.yml`, que ganhou `uv sync` e passou a disparar também por mudança em `backend/core/models/**`. Os arquivos gerados não são versionados, e o `tests/test_erd.py` saiu. O componente `DatabaseDiagram` (`BrowserOnly`) cria o `<erd-editor>`, carrega o DDL com `setSchemaSQL(..., { placement: 'auto' })`, enquadra o diagrama inteiro no zoom inicial e segue o tema claro/escuro do Docusaurus. O editor abre editável e nada é salvo: arrastar tabelas, reorganizar e esboçar uma modelagem ("e se fosse 1-N aqui?") valem só até recarregar, quando o diagrama volta ao schema dos models. **A escolha:** os dois visualizadores foram prototipados sobre o schema de hoje. O React Flow desenhava a notação do MySQL Workbench, mas as linhas se embaraçavam perto das tabelas de evento e foco numa tabela, layout automático e busca teriam de ser construídos. O ERD Editor traz isso pronto (foco numa tabela e nas vizinhas com `Alt+F`, *Auto Layout* por Force, Flow ou árvore, só as colunas de chave, busca por tabela e coluna), e a notação do Workbench foi dispensada: as chaves vêm coloridas (PK amarela, FK vermelha, PK que também é FK azul) e a obrigatoriedade aparece em texto. O modo somente leitura do editor trava também o arrasto, por isso ele não é usado. Limitação: o layout inicial ainda embaraça as linhas perto das tabelas de evento; *Auto Layout* → *Force* (`Ctrl+K`) as separa. O pacote pesa cerca de 11 MB, carregados só na página do diagrama.
**Aceite:** alterar um model e subir `pnpm start` nos docs mostra a mudança no diagrama sem rodar nada à mão.

### F51 · arquivado em 2026-10-17

*Kanban:* Versão única e changelog · feature · ✅ Concluído · atende N14 · decisões D12 · dependência de F56

**F51 — Versão única e changelog.** Serve N14; segue a D12. A versão estava em quatro lugares que não se falam: digitada à mão no `workflow_dispatch` do `release.yml`, `0.1.0` no `pyproject.toml`, `0.0.0` nos `package.json` do frontend e dos docs, e `1.0.0` fixo no `FastAPI(...)` do `main.py`; e não existia changelog (as notas da v1.0.0 eram a lista automática de PRs, com atualização de dependência do Dependabot, ilegível para quem joga). Agora: (1) **Uma fonte só** — a versão mora no `pyproject.toml` (2.0.0) e o `get_version()` (`backend/core/version.py`) a lê com `tomllib`; o `pyproject.toml` vai no executável (`datas` do `.spec`), já que o projeto não é um pacote instalável e não há `importlib.metadata`. `GET /api/version` a expõe, e o `FastAPI(version=...)` (e com ele o `openapi.json`) usa o mesmo valor. O campo `version` saiu dos `package.json` (pacotes privados). O `release.yml` não recebe mais a versão digitada: o job `validate` a lê do `pyproject.toml`, falha se a tag já existir e confere com os commits; a release sai com o título "vX.Y.Z (Acesso antecipado)" (D12), e o README ganhou o rótulo. (2) **A próxima versão sai dos commits** — o `git-cliff --bumped-version`, com a `cliff.toml` na raiz, calcula; testado em repositórios descartáveis com a config final: só `docs:`/`refactor:`/`fix:` dão correção (2.0.1), um `feat:` dá a menor (2.1.0), um `!` depois do tipo dá a maior (3.0.0), até em `docs!:` e `fix!:`, e commit sem tipo não move o número. Os commits anteriores à tag v1.0.0 (com emoji) ficam fora de conta. O `pnpm release` (`scripts/release.py`) calcula, grava a versão no `pyproject.toml` e no `uv.lock`, acrescenta a seção ao `CHANGELOG.md` e não commita: o diff é revisado e vai num `chore: Versão X`. Se o `pyproject.toml` já está acima do calculado (como na 2.0.0, que sobe de 1.0.0 por decisão da D12), o número fica; o workflow roda `scripts.release --check` e só recusa o `pyproject.toml` que ficou abaixo do pedido pelos commits, e escreve os dois números no resumo da execução. A tabela da D12 e a convenção de commit estão na página "Versionamento" dos docs e em `contribuindo.md`. (3) **`CHANGELOG.md` automático, sem LLM** — o `git-cliff` gera cada seção: `feat:` vira "Novidades", `fix:` vira "Correções", e `docs:`, `chore:`, `refactor:`, `build:` e `test:` ficam de fora; um commit com `!` aparece à parte em "Quebras". Cada seção diz se as partidas salvas e o `config.toml` continuam valendo. Só a seção da 2.0.0, que cobre tudo desde fevereiro, ganhou um resumo à mão no topo, com o aviso de que as partidas salvas da 1.0.0 não abrem. (4) **Onde aparece** — o `CHANGELOG.md` na raiz; a seção da versão vira a descrição da release no GitHub (`scripts.release --notes` a extrai do arquivo, para que o resumo à mão da 2.0.0 também vá); e a página "Novidades" dos docs, gerada no build por `scripts/changelog_page.py` (`pnpm db:changelog`, no `prestart`/`prebuild`/`pretypecheck` junto do `db:erd`, sem versionar a saída), que o `deploy-docs.yml` também dispara por mudança no `CHANGELOG.md`.
**Aceite:** `pnpm release` num repositório com commits novos sobe o número pelo tipo dos commits e acrescenta a seção ao `CHANGELOG.md`; o workflow de release publica a versão do `pyproject.toml` com as notas dessa seção e recusa a que ficou abaixo da pedida pelos commits; `GET /api/version` devolve a mesma versão no `pnpm dev` e no executável.

### F57 · arquivado em 2026-10-17

*Kanban:* Logs separados por assunto · feature · ✅ Concluído · atende N26

**F57 — Logs separados por assunto.** Serve N26. Hoje o `setup_logging` (`backend/core/logger.py`) manda tudo para o console e para um `app.log` só (rotativo, 10 MB por arquivo, 5 arquivos), então um erro fica no meio das linhas de uma partida inteira: o `app.log` de uma sessão de desenvolvimento tem 3.541 linhas, 12 delas de erro, e seis dessas são de uma única busca no yfinance por um ticker que não existe. Inspirado nos logs da Paradox, que guardam um arquivo por assunto e um `error.log` só com os erros. O plano: (1) **`error.log`** — só `ERROR` e `CRITICAL`, com o traceback completo que `logger.exception` já gera, rotativo como o `app.log`; ficam de fora dele as bibliotecas que tratam falha esperada como erro (o `yfinance` para ticker inexistente), por filtro de prefixo de logger; a linha continua no `app.log`, e o importador loga a própria mensagem de erro, que é a que entra no `error.log`. (2) **Um arquivo por área**, escolhido pelo prefixo do nome do logger e com o mesmo formato de linha: `simulation.log` (motor, ticks, ordens), `realtime.log` (Socket.IO e SSE), `import.log` (yfinance e BCB) e `database.log` (migrations e banco). Cada linha vai para o arquivo da área e para o `app.log`, que segue como o registro completo e cronológico. A tabela "arquivo → prefixos de logger" mora só em `logger.py`; área nova é uma linha. (3) **O uvicorn passa a escrever nos mesmos arquivos.** Hoje o `uvicorn.run` instala a configuração de log própria dele, com `propagate` desligado, então as mensagens do servidor (início, erro de protocolo do WebSocket) saem só no console e não existem no `app.log`. Com `log_config=None` os loggers dele sobem para o raiz e entram em `app.log` e `error.log`; o `uvicorn.access`, uma linha por requisição, fica em `WARNING` para não encher o arquivo. A F54 (modo debug) sobe o nível do `app.log` e dos arquivos por área para `DEBUG`, com o `error.log` seguindo só com erros, e a F45 manda as requisições lentas para um `slow.log` com uma linha a mais nessa tabela. **Aceite:** uma exceção provocada numa rota deixa o traceback no `error.log`, uma partida inteira sem falha o deixa vazio, e uma queda do WebSocket por erro de protocolo aparece no `app.log`.

### F58 · arquivado em 2026-10-17

*Kanban:* Entrar no meio da partida (hot-join) · feature · ✅ Concluído · atende N27 · depende de F39 · dependência de F61

**F58 — Entrar no meio da partida (hot-join).** Serve N27. Antes só participava quem estava na sala ao iniciar (F39): quem chegava depois, com conta nova ou antiga, era barrado com 423 "a partida já começou". Agora: (1) **A vaga é do participante, online ou não.** A partida em andamento tem no máximo 10 participantes (linhas de `simulation_players`, o teto da paleta); quem jogou e saiu continua dono da vaga e da cor, então uma partida de 10 com seis offline está cheia e o 11º leva 423 ("a partida já tem 10 jogadores, 6 deles offline"). (2) **Quem chega entra "pendente".** `register`, `claim` e `/session/me` deixam de barrar: a sessão volta com `pending_join` e o front manda para a tela `/join`, sem cor e fora de `UserManager._active_players`. (3) **`/join` mostra quem joga (online ou offline), as cores livres e o saldo inicial.** A lista vem de `GET /api/simulation/match-players`; a cor já marcada é a preferência do navegador, se estiver livre, senão a primeira livre. (4) **`POST /api/simulation/join` vale o primeiro pedido.** Sob o mesmo lock `UserManager.join_match` confere o teto e a cor (409 "X pegou essa cor antes") e grava a linha; `Simulation.add_player` deposita o `starting_cash` pelo `add_cash` do motor, datado do dia corrente, e cria o snapshot do dia. O jogador entra no ranking e nas estatísticas. O aporte mensal vale só dali em diante: o ranking por retorno é comparável, mas o por patrimônio absoluto reflete a data de chegada. (5) **Quem sai e volta mantém a cor da partida.** (6) **A mesma conta de vagas vale para a partida salva.** O lobby desenha os ausentes da partida selecionada (cartão tracejado com a cor reservada), marca "Novo" em quem nunca jogou, conta presentes mais ausentes no `N / 10` e mostra o aviso de quem entra com o saldo inicial. Partida que não comporta a sala (jogadores da partida mais novatos passando de 10) não é selecionável: o diálogo de partidas salvas desabilita o "Selecionar" e diz o motivo com os nomes (`room_overflow`), e o servidor recusa com 409 citando os mesmos nomes. Com espaço para os novatos, a seleção segue normal. Quem resolve o excesso hoje é o próprio jogador saindo da sala (F61).
**Aceite:** com a partida em andamento e vaga, um jogador novo escolhe uma cor livre, recebe o depósito inicial e aparece no ranking; com 10 participantes, online ou não, ele continua barrado; uma partida salva de 10 jogadores não é selecionável com um novato na sala, e uma de 8 é com dois.

### F62 · arquivado em 2026-10-17

*Kanban:* Uma migration inicial só para a 2.0.0 · feature · ✅ Concluído · atende N14 · decisões D9 · depende de F4

**F62 — Uma migration inicial só para a 2.0.0.** Serve N14; segue a D9. `backend/migrations/versions/` tinha sete arquivos, todos de outubro de 2026 (a inicial, os indicadores econômicos, a classe do ativo e o IR, setores e segmentos, o critério de vitória, a cor por jogador e o perfil do ativo), escritos durante o desenvolvimento. Nenhum executável publicado os conhecia: a v1.0.0 criava as tabelas com `create_all` e não guarda `alembic_version`. Condensá-los foi de graça, porque ninguém tinha um banco em revisão intermediária; depois da 2.0.0 nenhum banco de jogador pode ficar sem caminho de upgrade, e a cadeia passa a só crescer. Os sete arquivos saíram e entrou uma inicial só, gerada por `pnpm db:revision "create initial schema"` contra um banco vazio e revista à mão: sem os comentários do autogenerate e, no `downgrade`, com o drop explícito de cada `ENUM` nativo (nove), que o autogenerate não faz. O `tests/test_migrations.py` confere que a inicial chega no schema dos models e que sobe e desce; o teste do ensaio com backup, que dependia de haver uma revisão anterior à última, passou a acrescentar ao head real uma revisão só do teste (`add_column` em `stock`), por um `version_locations` extra. O banco de desenvolvimento apontava para uma revisão que deixou de existir e foi recriado do zero, assim como valem os bancos de teste de quem experimentou builds anteriores.
**Aceite:** um banco novo chega ao schema dos models só com a inicial, e `tests/test_migrations.py` passa.

### F63 · arquivado em 2026-10-17

*Kanban:* Sugestão de código ao digitar o ativo · feature · ✅ Concluído · atende N13 · marco M8

**F63 — Sugestão de código ao digitar o ativo.** Serve N13. Mesma ideia do [Finance Manager](https://github.com/LiloMarino/Finance-Manager): no campo "Código do ativo" do painel Adicionar ativo (fonte yFinance), a pessoa digita e a lista mostra os códigos válidos com o nome da empresa, em vez de descobrir o erro só depois de tentar importar. Backend: `GET /api/import-assets/tickers?q=` (no router da Central, que já responde 409 com partida ativa) chama `yf.Search(q, max_results=20, news_count=0, lists_count=0).quotes`; abaixo de 2 caracteres devolve `[]` sem consultar a fonte, e falha da fonte vira 503. O filtro é o da B3: bolsa `SAO`, símbolo terminado em `.SA` e código no formato `[A-Z0-9]{4}\d{1,2}` (PETR4, KNRI11); o `.SA` sai, repetidos saem e a ordem do Yahoo fica. Frontend: o campo vira o `TickerCombobox` (`Input` + `Command` do design system, sem `Popover`, para o foco ficar no campo), com debounce de 300 ms, `useQuery` com `staleTime: Infinity` por texto buscado e setas/Enter/Escape. A sugestão não restringe: o texto digitado continua valendo, então `BTC-USD` e o código tirado do nome do CSV seguem funcionando. A lista só aparece com a fonte yFinance; no CSV o campo fica como antes. Limitação: códigos de fora da B3 não aparecem na lista, só digitados à mão.

### F64 · arquivado em 2026-10-17

*Kanban:* Cache do perfil do ativo no yfinance · feature · ✅ Concluído · atende N13, N16 · decisões D9 · marco M8

**F64 — Cache do perfil do ativo no yfinance.** Serve N13 e N16; segue a D9. Antes, cada importação de ativo ainda sem classificação chamava `yf.Ticker(ticker).info` de novo, inclusive no "Atualizar todos", e o ativo que o yfinance devolve sem setor (ETF, cripto) era reconsultado toda vez. Agora a tabela `ticker_profile` (`ticker` como chave, `name`, `quote_type`, `sector`, `industry`, `fetched_at`), criada por migration do Alembic, guarda a resposta: `fetch_info` lê a linha antes da rede e só consulta o yfinance quando não há, gravando a resposta, inclusive a vazia, para o ETF sem setor não ser reconsultado. `infer_asset_class`, `suggest_segment` e o nome do ativo leem o perfil guardado. Sem expiração: setor e indústria quase não mudam, e a classificação feita à mão continua mandando sobre a sugestão. Se o yfinance falhar, nada é gravado e a importação segue sem sugestão. O botão "Atualizar perfil" na linha Classificar da Central refaz a consulta de um ativo (`POST /api/import-assets/stocks/{ticker}/profile/refresh`; falha da fonte vira 502) e recarrega a sugestão. A F63 não mostra setor ao lado da sugestão, então não lê desta tabela.

### F42 · arquivado em 2026-10-19

*Kanban:* Modo em equipes · feature · ✅ Concluído · atende N23 · marco M13

**F42 — Modo em equipes.** Serve N23. Cada um opera a própria carteira, mas o placar é da equipe: quem vence é a equipe, não a pessoa. O host escolhe nas Regras da partida, em "Modo de jogo", entre todos contra todos (o de hoje) e equipes; o modo é o `player_grouping` da `simulations` (enum nativo `INDIVIDUAL | TEAMS`, separado do critério de vitória, para a corrida à meta e o viver de renda se combinarem com equipes) e o nome das equipes, `team_naming` (`COLOR | NUMBER`: "Equipe Índigo" ou "Equipe 1"), também é regra da partida. Em equipes, cada jogador escolhe a equipe numa grade de 10 ao lado da cor; a equipe é um índice de 1 a 10 na coluna `team` da `simulation_players` (migration, D9, com `CHECK` de 1 a 10) e a cor dela vem de uma paleta própria de 10 tons escuros (`--team-N`), sempre em escudo, faixa, losango ou linha grossa, nunca na bolinha, que é do jogador. Ao ligar o modo todo mundo começa sem equipe e o Iniciar trava até todos terem uma e haver pelo menos duas (o servidor recusa também); o host tem "Distribuir quem falta", que põe cada um na equipe com menos gente. Equipes desiguais valem, com aviso: o valor da equipe em cada critério de vitória (F27) é a **média simples dos membros** (média da nota, do retorno, do Sharpe), para uma equipe de três não vencer uma de dois só por somar mais patrimônio. Quem não tem o valor no critério fica fora daquela média e a equipe mostra "2 de 3"; equipe de uma pessoa vale o valor dela; empate na média desempata pelo patrimônio médio. Numa partida salva, quem já jogou não troca de equipe; quem é novo, ou entra com a partida rodando, escolhe antes de entrar; voltar para todos contra todos apaga as equipes. As equipes moram em memória na sala (`UserManager`, sobrevivem à recarga da página) e passam para o banco ao iniciar; o evento `player_team` mantém todos em sincronia. No relatório, `features/statistics/teams.py` agrega por equipe (média em toda métrica; soma em volume, IR e negócios de Operações) e cada aba devolve `teams` ao lado de `players`: o Geral mostra o ranking por equipe com os membros abaixo (quanto cada um puxa a média), a nota da equipe em quatro eixos com a comparação de todas as equipes e os membros eixo a eixo; a Rentabilidade tem três visões do gráfico (Equipes, Jogadores, Dentro da equipe); o Risco ganha o losango da equipe com o tracejado dos membros; Composição e Operações agrupam por equipe. O fechamento (F27) ganha o pódio de equipes, a frase de vitória (e de desempate) e um cartão de "quem mais puxou" por equipe, com o consolo para quem puxou a própria equipe. Limitações: o Sharpe do app não tem trava de 63 pregões (só a nota tem), então um membro com poucos pregões já entra na média do Sharpe; a comparação entre partidas continua por jogador, sem equipes.

### F45 · arquivado em 2026-10-19

*Kanban:* Painel de desempenho · feature · ✅ Concluído · atende N24 · depende de F54

**F45 — Painel de desempenho.** Serve N24. Mede onde o tempo vai durante uma partida, para depois investigar só o ponto caro, sem serviço externo (o Sentry faz essa medição por rota, mas manda os dados para fora da máquina e é pago). Só funciona com o modo debug (F54) ligado: fora dele o coletor fica desligado, o middleware nem é instalado e a rota `/api/debug/*` responde 404. Um coletor em memória (`backend/core/metrics.py`) guarda, por item, as últimas 1.000 medições e calcula chamadas, tempo total, médio, p95 e máximo: (1) **HTTP** — `MetricsMiddleware` (ASGI puro) mede cada requisição pela rota declarada (`/api/stocks/{ticker}`, não o ticker) e devolve o tempo no cabeçalho `Server-Timing`; fora da conta ficam `/api/stream` (resposta infinita) e o próprio `/api/debug`; (2) **Socket.IO** — o tempo de cada handler recebido (`connect`, `disconnect`, `subscribe`) e, para os enviados, mensagens e bytes por segundo por evento, contados por destinatário dentro do `SocketBroker` e do `SSEBroker` (`stock_update:PETR4` e os demais tickers viram `stock_update:*`); (3) **motor** — quanto leva `next_tick()` para processar um dia, contra o tempo que cabe na velocidade (`1000 / velocidade` ms). Chamadas acima de 500 ms vão para o `slow.log`, pelo logger `backend.metrics` (linha em `AREA_LOGGERS`, F57). `GET /api/debug/metrics` e `POST /api/debug/metrics/reset` são **só do host** (`verify_host`): as medições são do servidor dele. A tela "Desempenho" (`features/performance`, variante A do canvas) atualiza a cada 2 s, com Pausar e Zerar medições: quatro cartões (ritmo do motor com a velocidade real quando atrasa, HTTP com o p95 geral e as rotas lentas, volume enviado ao navegador, onde mais vai tempo), a tabela de tempo com filtro por origem, busca, ordenação e "Mostrar todas", marcando **lenta** (p95 acima de 500 ms) e **trava às vezes** (p95 de 10 vezes a média ou mais), o tráfego por evento e o cartão do py-spy com o comando e o PID. O item "Desempenho" (selo "Debug") em Ferramentas só aparece com o debug ligado e para o host; a URL direta mostra como ligar o debug ou que só o host vê. Achado o ponto, a investigação segue com o `py-spy record --pid`, que gera o gráfico de chamas sem mudar código; a página "Investigando lentidão" dos docs ensina o caminho. Limitações: as medições somem ao reiniciar o app, um 500 tratado pelo servidor entra na conta mas fica sem `Server-Timing`, e o "p95 geral" do cartão HTTP é calculado sobre as janelas atuais de todas as rotas.

### F54 · arquivado em 2026-10-19

*Kanban:* Modo debug · feature · ✅ Concluído · atende N24 · dependência de F65

**F54 — Modo debug.** Serve N24. Um flag só, decidido ao subir o servidor: `[debug] enabled` no `config.toml` ou `--debug` na linha de comando (que liga mesmo com o arquivo desligado). **Vem desligado em todo lugar**, em desenvolvimento e no executável: "dev" e "executável" só dizem como o front é servido (Vite ou build), não são modos de debug, e não há botão na interface, mudar exige fechar e abrir o app. O backend o expõe em `GET /api/settings` (campo `debug`, somente leitura: o `PUT` não o grava e o valor do `config.toml` vale sobre qualquer coisa guardada). Ligado: (1) `TomlSettings.effective_logging_level()` força `DEBUG` no `app.log` e nos arquivos por área da F57, com `error.log` seguindo só em `ERROR`; `sqlalchemy`, `engineio`, `socketio`, `urllib3` e `asyncio` ficam em `INFO` (`NOISY_LOGGERS` em `logger.py`) para o DEBUG não afogar o arquivo; (2) o front carrega o TanStack Query Devtools pelo build de produção dele (`@tanstack/react-query-devtools/production`, em `lazy`), que funciona também no executável, e libera os `logger.debug`/`logger.log` do console. Desligado, o front é igual em dev e no executável: sem devtools e sem esses logs. O front lê o flag pelo hook `useDebugMode`, que a F45 usa para mostrar o painel e o item de menu; essas duas peças são da F45, não desta. Limitação: os logs do front anteriores à resposta de `/api/settings` se perdem; `warn` e `error` nunca são silenciados.

### F66 · arquivado em 2026-10-19

*Kanban:* Spike: reavaliar a manutenção do SSE · feature · ✅ Concluído · decisões D13

**F66 — Spike: reavaliar a manutenção do SSE.** Decidiu a D13: remover o SSE e dar ao Socket.IO o fallback de polling. O SSE não rodava (o front fixava o modo WebSocket e ligar `use_sse` desmontava o Socket.IO do servidor), não tinha teste e tinha defeitos no broker; o Quick Tunnel da Cloudflare, candidato da F5, não suporta SSE, e o polling do Socket.IO cobre o proxy que barra o WebSocket. Saíram o `SSEBroker`, a rota `/api/stream`, a `/api/update-subscription`, o `SSEClient`, o `use_sse` e a doc; o cliente passou a usar `transports: ["websocket", "polling"]`. Não foi testado em túnel real: a F5 confere se ao menos o polling atravessa cada candidato.

### F23 · arquivado em 2026-10-21

*Kanban:* Spike: gerador de séries sintéticas · feature · ✅ Concluído · atende N12 · decisões D7, D14 · marco M9 · dependência de F24, F28

**F23 — Spike: gerador de séries sintéticas.** Serve N12. Decidiu a D14 e completou a D7. A medição usou um harness descartável sobre o banco de desenvolvimento, com 37 ações e FIIs de 10 setores importados pelo importador oficial (2000–2026) e os indicadores reais, gerando 100 futuros de 5 anos por variante. Foram comparados o passeio aleatório, o bootstrap em blocos de 5, 20 e 60 dias e os blocos com biomas, pelos dias bruscos, pela memória da agitação, pela correlação dentro e entre setores, pela queda máxima anual, por um teste fora da amostra (2020–2024 gerado só com o histórico até 2019), pela temperatura de 0 a 3 e pela SELIC e pelo IPCA gerados. O gerador entrou como função pura em `backend/features/import_data/synthetic.py` (`SeriesGenerator`: histórico, data final, semente, temperatura, bioma inicial e ativos → linhas de preço e de indicador), sem ler nem gravar no banco, com testes em `tests/test_synthetic_series.py`; o `numpy` virou dependência direta. A cópia na troca para partidas salvas (D7) ficou desenhada e é da F24. Limitações: o GARCH não foi medido, porque o bootstrap passou em todos os critérios; a amostra tem 37 ativos; o teste fora da amostra cobre um período só (2020–2024).

### F52 · arquivado em 2026-10-21

*Kanban:* Modo corrida à meta · feature · ✅ Concluído · atende N23 · marco M13

**F52 — Modo corrida à meta.** Serve N23. Vence quem chega primeiro a um patrimônio-alvo, como a vitória por Maravilha do Age of Empires. **Tipo de partida:** em vez de um valor novo no critério de vitória, a partida ganhou um eixo próprio, o `ENUM` `game_type` (`CLASSIC`, `GOAL_RACE`, `FINANCIAL_INDEPENDENCE`) em `simulations`; os 4 critérios da F27 continuam e só valem na Clássica. No lobby, "Tipo de partida" são 3 cards entre "Modo de jogo" e o resto, e "Quem vence" some fora da Clássica. **Meta:** coluna `goal_net_worth`, escolhida pelo host com atalhos de 5×, 10× e 20× o saldo inicial (padrão 10×, `goal_multiple` no `config.toml`) e maior que o saldo inicial; as partidas salvas receberam 10× o saldo. **Fim:** depois dos snapshots do dia, `goal_reached` confere se alguém (ou, em equipes, a média do patrimônio dos membros) chegou; a partida encerra no pregão seguinte com `simulation_ended` e vai ao fechamento, e a partida salva terminada por meta aparece como terminada e não continua. **Ranking:** fora da Clássica o valor do critério é a fração da meta (patrimônio ÷ meta, 1 = chegou); ordenar por ela já dá as regras do card (dois no mesmo dia: o maior patrimônio; ninguém na meta: o mais perto), e em equipes a média das frações é o patrimônio médio ÷ meta. As Estatísticas mostram "% da meta" e "Falta para a meta", os gráficos de patrimônio ganham a linha da meta e o fechamento diz quem chegou primeiro ou que ninguém chegou. **Tempo real:** o evento `goal_progress_update` (meta e patrimônio de cada jogador) sai todo pregão e a rota `GET /api/simulation/goal-progress` dá o estado inicial; a topbar mostra a trilha com um marcador por jogador (um escudo por equipe) e a página "Meta" traz o progresso e a corrida de todos. A meta é em reais do dia, e o aporte mensal continua valendo.

### F53 · arquivado em 2026-10-21

*Kanban:* Modo viver de renda · feature · ✅ Concluído · atende N23 · marco M13 · depende de F52 · dependência de F69, F71

**F53 — Modo viver de renda.** Serve N23. Uma corrida à meta (F52) em que a meta é a independência financeira e o caminho tem a vida real no meio. **Tipo de partida:** o terceiro valor do `game_type`, `FINANCIAL_INDEPENDENCE`; o fim, o ranking por fração da meta e o fechamento são os da corrida. **Regras:** o host define no lobby o salário e a despesa mensal (padrões R$ 8 mil e R$ 5 mil no `config.toml`), a frequência dos imprevistos por ano (padrão 3), a taxa de retirada (padrão 4%, entre 1% e 10%, com a explicação da regra dos 4% e do estudo Trinity ao lado do campo) e se salário e despesa sobem pelo IPCA. Não há aporte: o salário entra no primeiro pregão do mês e a despesa sai no mesmo dia. **Meta:** 12 × a despesa ÷ a taxa de retirada (R$ 5 mil por mês a 4% dá R$ 1,5 milhão), maior que o saldo inicial. Com a correção ligada, salário, despesa e meta sobem uma vez por ano, no aniversário da partida, pelo IPCA acumulado dos 12 meses; o relatório guarda a meta em degraus (`goal_steps`) para a linha da meta nos gráficos, e a topbar avisa por 30 dias que a meta subiu. **Imprevistos:** um registro de tipos (`LIFE_EVENTS`), cada um com nome, efeito, peso no sorteio e múltiplo da despesa: conserto do carro (1 despesa), saúde (2 despesas) e demissão (o salário do mês seguinte não entra). O sorteio de cada pregão sai da semente da partida (`random_seed` em `simulations`) e da data, então todos recebem os mesmos imprevistos nos mesmos dias, inclusive ao continuar uma partida salva. **Caixa:** salário, despesa, imprevisto e juro do cheque especial são valores novos do `cashflow_event_type`, cada tipo com o próprio sinal; o imprevisto guarda a chave do tipo em `life_event_key`. Caixa negativo paga 8% ao mês de cheque especial (`overdraft_monthly_rate` no `config.toml`), composto por pregão, até ser coberto. Salário, despesa e imprevisto contam no capital aportado e o juro conta como perda. **Telas:** a página "Meta" ganha a vida financeira (salário, despesa, reserva em meses de despesa, juro do cheque especial, aviso de demissão) e o histórico com filtros por imprevisto, demissão e cheque especial, com o juro somado por mês; a topbar mostra o caixa e "Cheque especial" quando negativo; cada imprevisto e a entrada no negativo viram um aviso que leva ao histórico. **Desvios:** a reserva de emergência conta só o caixa, porque a renda fixa só volta no vencimento (fecha com a F71); o fechamento não diz quantos imprevistos cada um passou, o histórico não soma os juros pagos na partida, e a previsão de quando a meta chega fica fora em equipes. A meta pela renda passiva real, quando os proventos existirem (F22), segue em aberto.

### F65 · arquivado em 2026-10-21

*Kanban:* Rework dos loggings · feature · ✅ Concluído · atende N26

**F65 — Rework dos loggings.** Serve N26. Terminal e arquivos de log viraram destinos separados: o terminal do host é a tela de status do servidor, e os arquivos guardam o histórico. **Terminal:** só o bloco de abertura (banco, interfaces de rede, URL local, pasta de configurações e logs, modo debug), o que explica uma espera ou muda o banco (extração do PostgreSQL, migração) e todo aviso e erro, em uma linha curta; o traceback fica no `error.log`. Uma mensagem vai ao terminal quando leva `extra=TERMINAL`; o nível `INFO` deixou de decidir isso. **Níveis:** o raiz fica em `INFO`; o modo debug sobe só o `backend.*` para `DEBUG`, nos arquivos, e o terminal nunca mostra `DEBUG`. As bibliotecas (`sqlalchemy`, `engineio`, `socketio`, `urllib3`, `asyncio`) ficam em `WARNING` (`LIBRARY_LEVELS`, no lugar do `NOISY_LOGGERS`). O `logging_level` e o `[database] echo_sql` saíram do `config.toml` (as chaves antigas são ignoradas). **SQL:** só com `[debug] sql = true` junto do debug, e só no `database.log` (nível `INFO` do `sqlalchemy.engine`: consulta e parâmetros, sem as linhas de resultado). **Dica de firewall:** saiu do terminal e do `config.toml` (`show_firewall_hint`) e virou uma seção da página de multiplayer. **Logs revistos:** por dia, por ordem e por conexão de WebSocket viraram `DEBUG` com `%s`; os de ciclo da partida e de jogadores ficam em `INFO` só nos arquivos; mensagens em português; duplicatas unidas; `main.py` loga como `backend.main`. **`DEBUG` novos:** ordem recebida, cancelamento recebido e ordem casada, dia simulado, leitura do CSV e download por ticker. No front, o único `console.error` fora do `logger.ts` passou a usá-lo. A tabela de decisões log a log, os arquivos e o custo medido estão em `docs/docs/desenvolvimento/logs.md`. **Custo:** em micro-benchmark da escrita, uma linha `DEBUG` do app custa cerca de 84 µs e uma de SQL cerca de 57 µs; não pesou o bastante para o `QueueHandler`.

### F88 · arquivado em 2026-10-21

*Kanban:* Spike: indicadores gerados que reagem uns aos outros · feature · ✅ Concluído · atende N12 · decisões D14 · marco M9 · dependência de F24

**F88 — Spike: indicadores gerados que reagem uns aos outros.** Serve N12. Revisou a D14 na parte dos indicadores. O harness comparou, sobre o gerador da D14, a SELIC por uma regra fixa do Copom (alvo pela inflação de 12 meses, degraus por reunião) e o encaixe de nível (o próximo trecho sorteado entre os que começam com SELIC, IPCA de 12 meses e tendência do IPCA parecidos com o momento gerado), em 100 futuros de 10 anos, pelas reações entre IPCA, SELIC e Ibovespa, pelo juro real, pelos níveis e por um teste fora da amostra. O encaixe ficou perto do real em todas as relações; a regra do Copom saiu robótica (juro real nunca negativo) e desligou a SELIC da bolsa. O choque de inflação (−5 a +20 pontos) virou camada por cima dos mesmos trechos: inflação, SELIC pelo princípio de Taylor (1,5 vez) e bolsa pela reação histórica do Ibovespa à SELIC, porque, com o choque dentro do encaixe, a inflação contava em dobro e a bolsa sofria menos nos choques maiores. Entrou no `SeriesGenerator` (`inflation_shock`), com testes, e a metodologia foi documentada na página "Como o futuro é gerado" dos docs, com as referências de cada método. Limitações: o encaixe deixa os futuros mais estreitos (no teste fora da amostra, 23 de 36 séries dentro da faixa no retorno, contra 27 sem o encaixe), e o ciclo de juros de 2020–2022 fica fora de todos os futuros sem choque.

### F24 · arquivado em 2026-10-22

*Kanban:* Gerar dados futuros na Central de dados · feature · ✅ Concluído · atende N12 · decisões D7, D14 · marco M9

**F24 — Gerar dados futuros na Central de dados.** Serve N12; segue a D7 e a D14. (1) **Tela:** na Central (F21), o botão "Gerar dados futuros" abre um diálogo, com os controles à esquerda e a prévia à direita (desenho aprovado no canvas), que pede até quando gerar (cada série começa no dia útil seguinte ao seu último dado real), a semente, a temperatura (0 a 3, padrão 1), "começar em" (mercado de hoje, calmaria, normal ou crise, o `start_regime`) e o choque de inflação (−5 a +20 pontos, padrão 0, o `inflation_shock`). Temperatura e choque ganham descrição curta e dica com a leitura medida, como na página "Como o futuro é gerado" dos docs: temperatura 1 é o histórico como foi, 2 dá dois de cada três anos com queda acima de 30%, 3 é crise permanente; choque de +10 leva a inflação a uns 14% e a SELIC a 28%. O preview monta um `SeriesGenerator` uma vez e gera sem gravar poucos ativos a cada mudança de parâmetro (cerca de 0,1 s). (2) **Gravação:** os repositórios montam o `MarketHistory` (preços, segmento e setor de cada ativo e indicadores, só a origem real) e gravam o `GeneratedSeries` com origem "gerado"; indicador vira `Decimal` a partir do valor já arredondado; regerar troca o gerado comum, passando pela cópia na troca. A barra da linha do tempo já mostra o trecho gerado pelo `generated_end` da cobertura. (3) **Versão das séries (D7):** `stock_price_history` e `economic_indicator_history` ganham a coluna de versão na chave (a comum e a de cada partida), por migration (D9). As leituras do motor (`get_stocks_by_date`, `get_recent_closes`, `get_closes_on`, `get_stock_details` e o histórico de indicadores) passam a preferir a versão da partida. A cópia na troca: antes de trocar ou apagar gerado, cada partida salva cujo período, de `start_date` ao último dia simulado, cobre linhas geradas recebe a cópia delas na própria versão. (4) **Importador:** "Atualizar" troca o gerado pelo real à medida que o real chega. Hoje o `upsert_dataframe` incremental compara com a última data de qualquer origem, e um gerado no fim faria o real ser descartado: passa a comparar com a última data real e a trocar o gerado das datas que o real cobre. O `overwrite=True` apaga o histórico inteiro, gerado junto, e passa pela mesma troca. O upsert de indicador sobrescreve a origem no conflito, então a cópia na troca roda antes dele. O gerado que sobra depois do real continua do real antigo, com um salto no dia da emenda: a Central guarda até onde o real chegou e sugere "Gerar de novo" com os controles guardados, que emenda todas as séries a partir do real novo. (5) **Parâmetros do futuro gravado:** a semente, a temperatura, o "começar em" e o choque do futuro gravado ficam guardados; a Central mostra "semente 4821 · temperatura 1 · começo: hoje · choque 0" ao lado de "gerado até", e "Gerar de novo" abre o diálogo com esses valores. Não há "apagar o futuro gerado": gerar de novo substitui o anterior. Gatilho: livre; o gerador está pronto.

### F40 · arquivado em 2026-10-22

*Kanban:* Modo Especialista · feature · ✅ Concluído · atende N21 · decisões D2 · marco M13

**F40 — Modo Especialista.** Serve N21; segue a D2. Uma opção da partida no lobby, ao lado do critério de vitória, que tira as ajudas que decidem pelo jogador e o obriga a fazer as próprias contas. A filosofia é a do realismo de batalha do Total War e do Hardcore de Kingdom Come: Deliverance, que tiram da tela o que entrega a resposta. O que sai, pelo inventário de hoje: na renda fixa, a coluna e o card "Equivale hoje" (a taxa anual equivalente com CDI e IPCA do dia) e a ordenação por ela, que passa a ser por vencimento; no detalhe do título, a projeção "Quanto R$ X viram no vencimento", com o IR já descontado; e, quando existir, o "Resumo técnico" da F33 com a leitura compra/neutro/venda (os indicadores ficam). A pausa e a visão dos outros jogadores continuam como no modo normal. Guardado em `simulations` como uma coluna por ajuda (com o padrão "ligado"), por migration (D9); o lobby oferece os atalhos Normal e Especialista e mostra a lista para ajuste fino. O servidor omite os campos escondidos do DTO em vez de o front só não desenhá-los, porque no multiplayer quem abrir o DevTools veria a resposta.

### F41 · arquivado em 2026-10-22

*Kanban:* Conquistas · feature · ✅ Concluído · atende N22 · decisões D1 · marco M13

**F41 — Conquistas.** Serve N22; segue a D1. Um catálogo no código (`backend/features/achievements/catalog.py`): cada conquista tem código, nome, descrição, ícone (do `lucide-react`), categoria (Primeiros passos, Patrimônio, Mercado, Partida ou Secretas), se é secreta, e uma condição avaliada sobre os eventos e snapshots do jogador no fim de cada tick. As de meta numérica (R$ 1 milhão, 12 meses seguidos acima do CDI) trazem também uma regra de progresso, que devolve o valor atual e a meta. Exemplos: primeira compra de ação; primeiro R$ 1 milhão; bater o CDI 12 meses seguidos; atravessar uma queda de 30% do Ibovespa perdendo menos que ele; vencer uma sala cheia; vencer sem assistências (F40). A conquista desbloqueada vai para a tabela `achievements` (`user_id`, `code`, `simulation_id`, `unlocked_at`), por migration (D9), e chega ao jogador por um evento do Socket.IO que abre um toast rico, no estilo da Steam: ícone, nome e descrição, com `toast.custom` do sonner; várias no mesmo dia viram um toast só. Uma tela "Conquistas" mostra as do jogador em lista, das mais recentes para as mais antigas, com data real, partida e busca: desbloqueadas com data e partida, bloqueadas embaixo em cinza com a barra de progresso, e as secretas sem descrição até sair. Ao lado, um painel com o total, as três mais próximas de sair e o progresso por categoria. A tela fica na sidebar, em Você, e abre também no lobby, por um botão "Conquistas" no cabeçalho da sala, em rota própria sem a sidebar do jogo. As conquistas ficam no banco do host, como o resto do histórico: sem conta online, o jogador que entra na sala de outro host começa lá do zero.

### F47 · arquivado em 2026-10-22

*Kanban:* Gravação automática de demonstrações · feature · ✅ Concluído · atende N25 · marco M14

**F47 — Gravação automática de demonstrações.** Serve N25. `pnpm demo` (`scripts/demo/`) sobe o backend numa pasta de trabalho com o `config.toml` da demo. O banco-base (`POSTGRES_DEMO_DATABASE_URL` no `.env`) guarda cinco ações fixas, importadas dos CSVs de `scripts/demo/data/` (baixados uma vez com `pnpm demo fetch-data`), e os indicadores, que só são buscados no Banco Central quando faltam. Cada gravação roda numa cópia do banco-base, apagada no fim, e por isso sai sempre do mesmo estado. O roteiro percorre em Playwright o lobby, a compra de ação, a renda fixa, o avanço do tempo, as estatísticas e o fechamento. A gravação é o screencast do DevTools em 2× (e não o `recordVideo`, de bitrate baixo e sem o instante de cada quadro), com um cursor desenhado na página, porque o Chromium headless grava sem cursor. O zoom automático segue a ideia do Recordly: o roteiro anota onde e quando clica, e a câmera aproxima antes da ação, segura enquanto as ações seguem perto e afasta depois. Cada cena vira um GIF do `gifski` com até 10 MB, a partir de um MP4 intermediário que fica em `build/demo/`; as screenshots saem em `docs/static/demo/screens/`. As imagens não entram no `main`: `pnpm demo publish` as põe no branch `demo`, que guarda só a última publicação (um commit sem pai, com force-push), e o deploy dos docs as busca de lá; o `gh-pages` também passou a guardar só o último deploy. O link de convite é trocado por um IP de rede local fictício, para não expor o da máquina que grava. Os títulos de renda fixa são sorteados por partida, então essa cena muda um pouco a cada gravação.

### F48 · arquivado em 2026-10-22

*Kanban:* README e docs que mostram o produto · feature · ✅ Concluído · atende N25 · marco M14 · depende de F47

**F48 — README e docs que mostram o produto.** Serve N25. O README abre com um GIF do jogo rodando e, logo abaixo, o que ele faz, cada item com uma imagem ou um GIF curto da F47 (renda variável, renda fixa, estatísticas, multiplayer), o download e o link dos docs; a parte de desenvolvimento desce para o fim. Nos docs, uma página "Tour" com os GIFs das cenas, e as páginas de "Como usar" com as screenshots novas. As imagens moram no branch `demo`: o README aponta para os arquivos de lá (`github.com/<repo>/raw/demo/gifs/<cena>.gif`) e os docs usam `/demo/...`, que o deploy copia do branch. Junto, uma revisão do que está desatualizado em README e docs, página por página, contra o app de hoje. Feito com a skill de documentação (`engineering:documentation`).

### F70 · arquivado em 2026-10-22

*Kanban:* O que cada jogador está fazendo na sala · feature · ✅ Concluído · atende N29

**F70 — O que cada jogador está fazendo na sala.** Serve N29. Inspiração: a presença rica da Steam e dos jogos online ("Navegando nos menus", "No lobby"). **Onde aparece:** no lugar do selo "Online" do cartão de cada jogador no lobby, mantendo a bolinha verde e trocando só o texto; a lista da tela `/join` usa o mesmo selo para quem está na sala. O "Host" virou um selo ao lado do nome (como o "Novo"), e a linha de status do host mostra só a atividade. **Textos curtos** (cabem nos ~86 px do cartão no lobby em equipes), com a frase inteira numa dica ao passar o mouse: `/lobby` → "No lobby", `/import-assets` → "Na Central" ("Na Central de dados"), `/compare-simulations` → "Comparando" ("Comparando simulações"), `/match-result/:id` → "No resultado" ("Vendo o resultado de uma partida"), `/settings` → "Configurando" ("Nas configurações"); toda rota fora do mapa cai em "Nos menus" ("Navegando nos menus"). Tela nova ganha atividade própria acrescentando uma entrada no mapa único em `shared/lib/player-activity.ts`. **Mecanismo:** a cada troca de rota o cliente manda o evento `presence` pelo Socket.IO com a chave da tela; com a aba escondida (`visibilitychange`) manda `away` e o selo vira "Ausente", em amarelo e com a bolinha parada. O servidor guarda a chave em memória no `UserManager`, uma por aba aberta (com duas abas, a que está à vista ganha da ausente e, entre as à vista, vale a que avisou por último; fechar uma aba devolve o selo às que restam), devolve a atividade no payload dos jogadores da sala e avisa a sala pelo evento `player_activity`, sem banco e sem migration. **Durante a partida** a tela fica de fora: dizer quem está na renda variável ou num ticker entrega a jogada aos adversários. O cliente manda `null` ("Online") enquanto a partida roda, mas o "Ausente" vale: na `/join`, que só existe com partida rodando, o selo é Online, Ausente ou Offline. Quem jogou a partida salva e está fora da sala segue "Offline". Gatilho: quando houver mais telas fora da partida para a atividade dizer algo além de "No lobby".

### F73 · arquivado em 2026-10-22

*Kanban:* Mapeamento único entre as regras da partida e o formulário do lobby · feature · ✅ Concluído · dependência de F89

**F73 — Mapeamento único entre as regras da partida e o formulário do lobby.** As regras da partida viram valores do formulário em três lugares (`defaultValues` e o painel "Ver regras" em `lobby-match.tsx`, e o `form.reset` do `useRealtimeSyncSimulationForm`) e voltam para o corpo da API em dois (`createSimulationBody` em `lobby-match.tsx` e o `payload` do mesmo hook). As cópias já divergem: dinheiro sai por `formatMoney(toCentsString(...))` num lugar e por `displayMoney(...)` em outro, e o corpo da criação não passa por `toCentsString` enquanto o da sincronização passa. Cada campo novo de regra precisa ser lembrado nos cinco, e a regra que volta com o nome da partida anterior foi um erro desse tipo. (1) `features/lobby/lib/simulation-form.ts` com `toFormValues(settings)`, que recebe o tipo da API (`SimulationSettingsData`) e devolve `SimulationFormValues`, e `toSettingsBody(values)`, que devolve `CreateSimulationRequest`. Os dois tipos vêm da API e do schema do formulário, então um campo novo que falte numa das funções vira erro do `tsc`. (2) Os cinco lugares passam a chamar as duas funções; o `as TForm` do hook sai. (3) A ordem de chaves que o descarte de duplicata do hook compara por JSON passa a ser a da função. Se o Vitest da feature de testes de cálculo já existir, um teste de ida e volta (`toSettingsBody(toFormValues(x))` igual a `x`) fecha o contrato. Gatilho: a próxima regra de partida nova, ou qualquer mexida no lobby.

### F74 · arquivado em 2026-10-22

*Kanban:* Testes da conexão em tempo real e do loop da partida · feature · ✅ Concluído · dependência de F75

**F74 — Testes da conexão em tempo real e do loop da partida.** Os módulos do multiplayer são os menos cobertos do backend: `ws_handlers.py` 21%, `simulation_loop.py` 30%, `simulation_loader.py` 30% e `simulation.py` 45% (o total é 80%). A saída do jogador ao fechar uma de duas abas foi corrigida justamente na desconexão de `ws_handlers.py`, sem teste que a cobrisse. (1) **Conexão:** testes de `register_ws_handlers` com um `AsyncServer` dublê, chamando `connect`, `disconnect` e `subscribe` direto: recusa sem cookie, cookie `client_id` que não é UUID (hoje estoura `ValueError`; passa a recusar a conexão com aviso no log), duas abas do mesmo cliente com uma fechando (o jogador fica) e a última fechando (`UserManager.unregister`). (2) **Loop:** testes do `SimulationLoopController` com um `Simulation` dublê de tick instantâneo: start, pausa, retomada, velocidade, fim natural da partida (evento `simulation_ended`, flush e simulação liberada) e exceção no meio do tick. (3) **Carga:** `simulation_loader` com o banco de teste, carregando uma partida salva e conferindo jogadores, carteira e data. Gatilho: a próxima mudança em sala, abas ou loop; junto com a correção do encerramento do loop, que precisa desses testes para provar a corrida.

### F76 · arquivado em 2026-10-22

*Kanban:* Testes das contas feitas no frontend · feature · ✅ Concluído · atende N3

**F76 — Testes das contas feitas no frontend.** Serve N3. Parte dos números da tela é calculada no navegador e não tem teste nenhum: o frontend não tem runner configurado. O escopo é só função pura de cálculo, sem teste de componente, de tela ou ponta a ponta. (1) **Runner:** Vitest como dependência de desenvolvimento, sem configuração própria (reaproveita o `vite.config.ts` e o alias `@`), script `test` no `frontend/package.json` e entrada no `pnpm run check` da raiz. (2) **Alvos:** `shared/lib/goal.ts` (fração e restante até a meta, projeção da data da meta, classificação de jogadores e equipes), `shared/lib/financial-independence.ts` (meta de independência e múltiplo de despesa anual pela taxa de retirada), `features/performance/lib/stats.ts`, `features/statistics/lib/criterion.ts`, `features/correlation/lib/correlation.ts`, `features/goal/lib/life-history.ts` e os formatadores de `shared/lib/utils/display.ts`, que são a última etapa de todo número na tela (vírgula decimal, milhar, sinal, porcentagem). (3) **Casos:** valores calculados à mão, como nos testes do backend, mais as bordas: patrimônio zero, meta já batida, histórico de um ponto só, taxa de retirada nos limites de 1% e 10%. Arquivo de teste ao lado do arquivo testado (`goal.test.ts`). Gatilho: a próxima feature que mexa numa dessas contas.

### F77 · arquivado em 2026-10-22

*Kanban:* Dependências em dia, com o TypeScript 7 · feature · ✅ Concluído · decisões D15

**F77 — Dependências em dia, com o TypeScript 7.** Segue a D15. Quatro passos, um commit cada, todos fechados com `pnpm run check`. (1) **Versões menores:** `pnpm update` no frontend e `uv lock --upgrade` no backend; o FastAPI foi de 0.143 a 0.159 sem mudar o `docs/openapi.json`. (2) **`@hookform/resolvers` 6:** só o resolver do Effect quebrou; o `zodResolver` do login, da importação e do lobby seguiu igual. (3) **oxlint no lugar do ESLint:** `frontend/.oxlintrc.json` com as regras do React Compiler nativas, o `@shadcn/lint` como `jsPlugin` e as regras que olham os tipos; as promises disparadas sem esperar ganharam `void`. (4) **TypeScript 7:** o `tsc` caiu de 30,7 s para 6,5 s; o `openapi-typescript` usa a API do 6 pelo `frontend/.pnpmfile.cjs`. Fica: o hook sai quando o `openapi-typescript` aceitar o 7, e as regras que olham os tipos deixaram 7 avisos para revisar (spread de `style` em `avatar` e `progress`, template literal em `chart`, union duplicada em `team-score` e `String(d)` em `composition-tab`).

### F78 · arquivado em 2026-10-22

*Kanban:* Release só sai com o check passando · feature · ✅ Concluído

**F78 — Release só sai com o check passando.** O `release.yml` valida a versão e monta o executável nos três sistemas sem rodar teste nem lint; o único workflow que roda `pnpm run check` é o `dependabot-check.yml`, e sem banco, então os testes que precisam do PostgreSQL são pulados lá. A validação fica no release, não em cada push. (1) O job de check do `dependabot-check.yml` vira um workflow reutilizável, `check.yml` com `on: workflow_call`, chamado pelo `dependabot-check.yml` e pelo `release.yml`, para os dois rodarem a mesma coisa. (2) O job ganha um serviço `postgres` (a imagem oficial já sobe em UTF-8) e `POSTGRES_DATABASE_URL` apontando para ele, para os testes de banco rodarem. (3) No `release.yml`, o job `build` passa a ter `needs: [validate, check]`: check vermelho, nenhum executável é montado nem publicado. Gatilho: antes do próximo release.

### F79 · arquivado em 2026-10-22

*Kanban:* Tipos do frontend que vêm da API · feature · ✅ Concluído

**F79 — Tipos do frontend que vêm da API.** Dois lugares do front escrevem à mão um tipo que a API já define, e o `tsc` não acusa quando a API muda. (1) `features/portfolio/components/networth-chart.tsx` declara um `Point` com `date`, `cash`, `fixed`, `equity`, `total` e `provided` e converte para ele os campos de `PortfolioHistoryPoint` (`snapshot_date`, `total_cash`, `total_networth`…). O gráfico passa a ler `PortfolioHistoryPoint` direto (só o `goal`, que não vem do ponto, fica como campo calculado ao lado), e o mapeamento sai. (2) `features/variable-income/pages/variable-income.tsx` escreve o filtro como `"ALL" | "HELD" | "STOCK" | "FII" | "ETF"`, sem o `BDR` que o `AssetClass` da API tem: BDR só aparece em "Todos". O tipo vira `"ALL" | "HELD" | AssetClass`, e os botões saem de um `Record<AssetClass, string>` com o rótulo de cada classe, que obriga um rótulo para toda classe nova. O `LCI_LCA` da renda fixa é agrupamento de tela intencional e fica. Gatilho: a próxima mexida na carteira ou na renda variável.

### F82 · arquivado em 2026-10-22

*Kanban:* Repetições pequenas do frontend · feature · ✅ Concluído

**F82 — Repetições pequenas do frontend.** Seis repetições pequenas do frontend viraram uma definição cada. (1) `displayIsoDate` em `shared/lib/utils/display.ts` substitui o `formatIso` de cinco arquivos (`future-form.tsx` também tinha a cópia). (2) `niceTicks` mora em `shared/lib/chart-scale.ts` e o gráfico de patrimônio a usa no lugar do `niceScale`; as constantes de altura ficam em cada gráfico, porque os valores são diferentes. (3) `PodiumSteps` (`match-result/podium-steps.tsx`) guarda os degraus e o layout; `podium.tsx` e `team-podium.tsx` trazem só o conteúdo da coluna. (4) `AXIS_SCALE` está em `features/statistics/lib/metrics.ts`. (5) `Player` e `Team` (do relatório de visão geral) e `RiskPlayer`, `ReturnsPlayer`, `OperationsPlayer`, `CompositionPlayer` (um por aba, pois cada DTO tem formato próprio) estão em `types/api.ts`. (6) O hook de context virou `useNotificationPreferences`.

### F83 · arquivado em 2026-10-22

*Kanban:* Proxy do Vite na porta do config.toml · feature · ✅ Concluído

**F83 — Proxy do Vite na porta do config.toml.** O proxy de `/api` e `/socket.io` em `frontend/vite.config.ts` aponta para `localhost:8000` fixo, enquanto o backend sobe na porta de `[server] port` do `config.toml`. Mudando a porta, o `pnpm dev` perde o backend sem erro claro. O `vite.config.ts` passa a ler `../config.toml` com o `smol-toml` (dependência de desenvolvimento) e usa `server.port`, com 8000 quando o arquivo não existe, que é o mesmo padrão do backend. Gatilho: a qualquer momento; é uma mudança de um arquivo.

### F84 · arquivado em 2026-10-22

*Kanban:* Dependências do backend num sentido só · feature · ✅ Concluído

**F84 — Dependências do backend num sentido só.** Dois pontos do backend importam nos dois sentidos. (1) **Simulação e estatísticas:** `features/simulation/goal.py` usa o `mean` de `features/statistics/teams.py`, e `features/statistics/report.py` usa o `goal_on` e o `goal_steps` de `simulation/goal.py`. As contas de meta são estatística da partida: `goal.py` passa para `features/statistics/`, e a simulação (`simulation.py`, que usa `goal_on` e `goal_reached`) importa de lá. A simulação já depende das estatísticas pelo relatório, então tudo fica num sentido só. (2) **Core e renda variável:** `core/dto/order.py` e `core/dto/position.py` importam as entidades de `features/variable_income` para converter entidade em DTO. A conversão passa para a entidade (`Order.to_dto()`, `Position.to_dto()`), e o `core/dto` deixa de conhecer a feature. Fora do escopo: os imports dentro de métodos do `UserManager` para emitir eventos de tempo real, que só se desfazem mudando quem emite. Na implementação, o `LifeBudget` foi para `core/life_budget.py`, porque o `goal.py` depende dele e continuaria apontando para a simulação. Os enums de ordem foram para `core/enum`, e o `MARKET_CLIENT_ID` virou constante de `entities/order.py`, para o `Order.to_dto()` não fechar ciclo com o `market_liquidity.py`.

### F85 · arquivado em 2026-10-22

*Kanban:* Importar duas ações da mesma empresa · feature · ✅ Concluído · atende N13

**F85 — Importar duas ações da mesma empresa.** Serve N13. A importação de PETR3 depois da PETR4 caía com `UniqueViolation` em `stock_name_key`: o yfinance dá o mesmo nome às duas ("Petróleo Brasileiro S.A. - Petrobras") e o `upsert_dataframe` cria o ativo com esse nome. Feito: uma migration (D9) removeu o `UniqueConstraint("name", name="stock_name_key")` de `stock`, mantendo o `ticker` único; nenhum código busca ação pelo nome. Teste em `tests/test_ticker_profile.py`: importar dois tickers com o mesmo nome cria os dois.

### F86 · arquivado em 2026-10-22

*Kanban:* Sugestão de ticker que a importação aceita · feature · ✅ Concluído · atende N13

**F86 — Sugestão de ticker que a importação aceita.** Serve N13. A busca do yfinance sugeria `PETR4`, o combobox preenchia esse valor e a importação baixava `PETR4`, que o yfinance responde com 404 (ele só conhece `PETR4.SA`). Feito, no caminho do Finance Manager: a base guarda o código da B3 sem o `.SA` (o mesmo formato do CSV e da demonstração) e o sufixo entra só na chamada ao yfinance. `bare_ticker` tira o `.SA` digitado na entrada das rotas de importação (`PETR4.SA` vira `PETR4`), e `yfinance_symbol` o acrescenta em `from_yfinance`, no lote e no perfil quando o código tem o formato da B3; `BTC-USD`, `AAPL` e `^BVSP` seguem como estão. Uma migration de dados tirou o `.SA` dos ativos que já estavam gravados com ele, em `stock` e `ticker_profile`, e para sem mesclar quando o código já existe com e sem o sufixo. A doc de importação passou a mostrar os códigos sem `.SA`. Testes em `tests/test_import_ticker.py` e `tests/test_migrations.py`.

### F98 · arquivado em 2026-10-22

*Kanban:* Excluir partida salva · feature · ✅ Concluído · atende N35

**F98 — Excluir partida salva.** Serve N35. No diálogo "Simulações salvas" do lobby, cada partida ganha um botão de excluir, só para o host, com confirmação num `AlertDialog` que diz o nome, o período e quantos jogadores ela tem, e avisa que não dá para desfazer. O backend ganha `DELETE /api/simulation/{id}` com `HostVerified`, que recusa (409) a partida ativa e a selecionada no lobby. A maior parte dos dados sai em cascata, pelas chaves estrangeiras com `ondelete="CASCADE"` que apontam para `simulations`; a cópia congelada das séries da partida (as linhas com a versão igual ao id dela) não tem chave estrangeira e é apagada explicitamente na mesma transação. Depois da exclusão, um evento do Socket.IO avisa a sala para atualizar a lista. Gatilho: a lista de partidas salvas ficar difícil de usar.

### F80 · arquivado em 2026-10-22

*Kanban:* Cotações do dia numa consulta só · feature · ✅ Concluído

**F80 — Cotações do dia numa consulta só.** Implementada sobre a revisão 16eaa880, posterior à versão 2.1.0. `get_stocks_by_date` e `get_recent_closes` executam uma consulta cada, com JOIN LATERAL, corte temporal e ORDER BY price_date DESC LIMIT por ativo; a consulta externa reordena o minigráfico cronologicamente e o outer join mantém listas vazias. O filtro seen_by é aplicado antes do limite: respeita a versão explícita ou ativa, prefere a cópia congelada e usa a comum nos dias sem cópia, sem misturar partidas. A chave primária atual (stock_id, price_date, version) atende as buscas; não foi necessária migration ou índice duplicado. A consulta da última importação recebeu LIMIT 1 e preservou o filtro de origem real/versão comum. CandleDTO.from_prices centraliza as variações na lista e no detalhe sem mudar a API. O motor reutiliza nomes/classes por instância e o mercado usa sua classificação em cache; uma nova instância recarrega os metadados, e os preços continuam sem cache. LATERAL foi escolhido no lugar de DISTINCT ON/row_number para permitir buscas curtas pelo índice sem numerar todo o histórico. Ensaio local de 21/10/2026, Windows, Python 3.14.2, SQLAlchemy 2.1.4 e PostgreSQL 18.6: 50 ativos e 300.000 preços da versão comum, aquecimento e cinco repetições. Medianas: cotação de 51 consultas/1.821,949 ms para 1/3,287 ms; últimos 30 fechamentos de 51/28,155 ms para 1/4,462 ms. Resultados completos iguais aos da revisão de base; EXPLAIN ANALYZE confirmou busca reversa no índice do histórico e 1/30 linhas devolvidas por ativo. São 19 testes acrescentados: contagem constante com 1/50 ativos, datas sem pregão, corte temporal, janela vazia, valores zero, detalhe/mercado, catálogo e versões comum/congeladas/ativa. Suíte atual: 589 passaram e 3 testes do pacote embarcado foram pulados por falta dos arquivos empacotados; frontend: 74 testes passaram. Ruff do jogo, pyright, eslint, TypeScript e conferência do OpenAPI passaram. O check geral ainda encontra violações preexistentes em .plugin-build, trabalho separado preservado. A medição está em docs/docs/desenvolvimento/cotacoes-em-lote.md. Limitações: os tempos não medem o tick inteiro e a quantidade de cópias pode mudar o custo da filtragem; snapshots, apuração e notificações seguem com custos próprios.

### F112 · arquivado em 2026-10-22

*Kanban:* Ordenação em todas as tabelas de dados · feature · ✅ Concluído · atende N36

**F112 — Ordenação em todas as tabelas de dados.** Cabeçalhos com alternância crescente/decrescente em mercado, renda fixa, carteira, book, rankings, relatórios, exposição setorial, métricas da nota, histórico, séries, correlação, desempenho, tráfego e tabelas de ajuda. Comparadores sobre valores originais, textos em português, ausentes no fim e empates estáveis, sem alterar o cache. Escolha mantida nas atualizações enquanto a tabela está montada; membros acompanham a equipe, e a colocação oficial é preservada. Histórico ordenado no servidor antes da paginação, com coluna/direção na chave do cache; matriz mantém os índices originais dos pares ao ordenar os dois eixos. Cobertura: 627 testes de backend aprovados, 3 pulados, 102 de frontend aprovados, TypeScript, ESLint, pyright, Ruff do jogo e build; validação no navegador com dados de teste nos componentes reais. Frontend validado em cópia isolada com dependências anteriormente aprovadas, pois a instalação das versões mais recentes está incompleta; o check geral permanece bloqueado pelas violações preexistentes de .plugin-build. Evidências e limites em docs/docs/desenvolvimento/ordenacao-tabelas.md.

### F7 · arquivado em 2026-10-23

*Kanban:* Spike: estratégia Python escrita pelo usuário · feature · ✅ Concluído · atende N4 · decisões D5, D16 · marco M4

**F7 — Spike: estratégia Python escrita pelo usuário.** Mediu os dois lugares em que o código do usuário rodaria (D5), e com os números a escolha ficou na D16: o host roda só as estratégias do app, e quem quer uma estratégia própria usa um bot pela API. A medição usou quatro harnesses descartáveis: um executável de teste com o mesmo conjunto de módulos do app, que carrega um `.py` solto e tenta importar 45 módulos; um benchmark dos três jeitos de cortar uma estratégia travada (thread com exceção injetada, `sys.monitoring` e processo filho), com laço Python, laço em C e `sleep`; uma segunda instância do app, num banco descartável com o mercado sintético dos testes, operada por um bot em Python que só usa as rotas HTTP e o Socket.IO; e o mesmo bot com 80 ms de atraso simulado. Os números e os argumentos estão na D5. Limitações: o mercado sintético tem 4 ativos e 2 jogadores, então o tick a ×100 (36 a 44 ms) é bem mais rápido que o do mercado real; a rede remota foi simulada com atraso fixo, sem túnel de verdade; o processo filho foi medido fora do motor da simulação, com mensagens de exemplo.

### F8 · arquivado em 2026-10-23

*Kanban:* Modo automático: estratégia do jogador roda a cada tick · feature · ✅ Concluído · atende N4 · decisões D16, D8 · marco M4 · depende de F7 · dependência de F10, F110, F111

**F8 — Modo automático: estratégia do jogador roda a cada tick.** Origem: #2, #12, #14. Segue a D16 (as estratégias são classes do app) e a D8. Plano:
1. **Estratégia por jogador.** `SimulationEngine.set_strategy` deixa de guardar uma estratégia só para o motor e passa a `client_id` → estratégia, com a `ManualStrategy` (já é no-op) como padrão. Cada tick chama a estratégia de cada jogador antes do flush de eventos. Uma exceção na estratégia não derruba o tick: o motor a captura, devolve o jogador ao manual e registra o motivo, com o traceback, no log da estratégia.
2. **Classe base com contexto.** `next(ctx)` recebe a data, o caixa, as posições de renda variável e fixa, as ofertas de renda fixa do dia, as cotações com setor e segmento (`repository.stock.get_classification`), os indicadores do dia (CDI, Selic, IPCA) e o histórico OHLCV de um ativo como `DataFrame` do pandas, lido do banco na versão de séries da partida (o `MarketData` só guarda 30 candles). As ações são comprar e vender a mercado ou a limite, cancelar uma ordem aberta e aplicar em renda fixa; viram as mesmas chamadas que a interface faz (`matching_engine.submit`, `fixed_broker.buy`) em nome do jogador. O contexto é um retrato do dia em dados simples, montado pelo motor antes de chamar a estratégia.
3. **Registro das estratégias.** Cada estratégia do app declara nome, descrição, grupo (referência ou tática) e parâmetros (tipo, padrão e faixa); a página e a escolha de bot da F16 leem esse registro. As táticas que operam ações têm o parâmetro "ações que ela opera", uma lista editável que já vem com as 10 maiores do Ibovespa.
4. **Manual ou automático, um de cada vez.** Uma estratégia por jogador (combinar duas é a F110). Com o automático ligado, a boleta fica travada: para operar à mão, o jogador volta ao manual. A troca pede confirmação, que diz quantas ordens abertas do lado que sai serão canceladas, e as cancela. Estratégia ligada e parâmetro alterado valem a partir do próximo dia da partida.
5. **Página de Estratégias real.** Hoje é um mock que retorna 501. Passa a listar as estratégias registradas, separadas em referências e táticas, editar os parâmetros e alternar Manual | Automático, com três blocos para entender a estratégia: o painel "desde que ligou" (ordens emitidas, quanto o patrimônio andou e o Ibovespa no mesmo período); o gráfico do sinal, que mostra o que a estratégia olha (ex.: o preço com as médias de 50 e 200 dias) e se redesenha quando um parâmetro muda, antes de salvar; e o log das ordens, cada uma com o motivo em português, na mesma linha do tempo de ligar, desligar e erro.
6. **Log gravado.** Hoje só as execuções viram histórico. As ordens da estratégia, com o motivo, e as trocas de modo ganham tabela própria (migração), guardada pela partida toda e paginada na tela.
7. **Privado e no menu lateral.** Os outros jogadores não ficam sabendo do automático. Fora da página, ele aparece só em Estratégias no menu lateral (Ligada ou Desligada) e nos toasts: um por ordem em 1× e 2×, um resumo do dia em 4× ou mais. Erro na estratégia: toast com a causa e ponto vermelho em Estratégias até o jogador abrir a página, onde o traceback fica em "Detalhes técnicos".
8. **Retomada.** A estratégia ativa de cada jogador e os parâmetros dela ficam gravados na partida (migração) e voltam na retomada; o estado interno da estratégia não volta, ela deriva o que precisa do contexto, que tem o histórico.

Gatilho: a F7 está concluída; pode começar.

### F9 · arquivado em 2026-10-23

*Kanban:* Estratégias prontas de exemplo · feature · ✅ Concluído · atende N4 · marco M4 · depende de F8

**F9 — Estratégias prontas de exemplo.** Serve N4. Cinco estratégias simples e conhecidas, subclasses da classe base, com parâmetros editáveis na tela. Duas famílias: **referências**, para responder se uma estratégia bate o "não fazer nada", e **táticas**, para jogar no automático e como bots (F16) sem escrever código, como exemplo comentado para o guia da F10 e como teste da própria classe base.

- **Referências.** Comprar e segurar (BOVA11, ou a ação mais negociada se a partida não o tem) e rebalanceamento por meta, como o rebalanceamento do [Finance Manager](https://github.com/LiloMarino/Finance-Manager): 60% em ações e 40% em renda fixa de liquidez diária, com limite de 5 p.p. por item; o aporte vai para o lado abaixo da meta.
- **Táticas.** IFR (compra ao cruzar abaixo do nível de compra, vende ao cruzar acima do de venda), rompimento com volume (compra ao passar a máxima dos últimos dias com volume acima da média, vende abaixo da mínima de saída) e momentum de 12 meses (as 3 de maior retorno, trocadas no 1º pregão do mês).
- **Bloco "O que ela olha".** Generalizado para cada estratégia: gráfico com 2º painel e faixas para o IFR, canal de máxima e mínima no rompimento, ranking em tabela no momentum e barras de atual × meta no rebalanceamento. A dica do termo técnico de cada estratégia vem do servidor.

Gatilho: F8 concluída.

### F16 · arquivado em 2026-10-23

*Kanban:* Bots na sala · feature · ✅ Concluído · atende N8 · decisões D8 · marco M6 · depende de F8 · dependência de F19

**F16 — Bots na sala.** Serve N8; segue a D8. O bot é um jogador sem socket: um registro em `users` marcado como bot, com carteira própria, e o motor chama o `next()` da estratégia dele a cada tick, como faz com a de um humano no automático. O host adiciona, configura e remove bots só no lobby, pela primeira vaga livre ("+ Adicionar bot"): um diálogo largo com as estratégias do app (referências e táticas) à esquerda e, à direita, o nome (da lista temática da estratégia, com sorteio e "<estratégia> #2" quando a lista acaba), a cor (a próxima livre, trocável), a equipe no modo em equipes e os parâmetros, com o exemplo em reais. Remover mostra um aviso com "Desfazer". O bot ocupa uma das 10 vagas e uma cor da paleta, e sai da sala na largada para morar só na partida; com uma partida salva escolhida, os bots dela entram travados, nas cores e equipes salvas. Recebe o aporte, o salário, as despesas e os imprevistos como qualquer jogador. Nas estatísticas entra no ranking e na nota como qualquer jogador, com o filtro "Todos | Só pessoas" (cada pessoa mantém a posição geral) e o cartão do bot ao passar o mouse no nome: quem o adicionou, a estratégia e os parâmetros. O log das ordens, com o porquê de cada uma, fica fechado durante a partida e abre para todos no fim. Bot em 1º não dá a ninguém as conquistas de vencer. Os apelidos de pessoas continuam únicos; o nome de um bot só precisa ser único na sala.

### F71 · arquivado em 2026-10-23

*Kanban:* Renda fixa com liquidez diária · feature · ✅ Concluído · atende N23

**F71 — Renda fixa com liquidez diária.** Serve N23. Títulos marcados com liquidez diária são resgatados em qualquer pregão, pelo valor corrigido até o dia: o dinheiro volta ao caixa no mesmo pregão. O IOF dos primeiros 30 dias entrou (96% do rendimento no 1º dia, caindo até 3% no 29º, zero a partir do 30º) e o IR regressivo incide sobre o que sobra depois dele. A reserva de emergência da página Meta passou a contar caixa + liquidez diária, e o aviso de cheque especial ganhou um botão que resgata o título que cobre a dívida. As estratégias ganharam a ação de resgate. O catálogo ganhou bancos reais, um CDB fixo de 100% do CDI sempre aberto e uma oferta rara acima de 100% do CDI com teto por jogador, que sai do catálogo quando o mês vira (quem já aplicou segue resgatando). A boleta ganhou a aba Resgatar com cotação ao vivo, e a Carteira mostra a tag de liquidez diária, o quanto é resgatável hoje e o botão Resgatar.

### F75 · arquivado em 2026-10-23

*Kanban:* Encerramento do loop sem thread viva nem simulação presa · feature · ✅ Concluído

**F75 — Encerramento do loop sem thread viva nem simulação presa.** Dois caminhos deixam o estado da partida inconsistente. (1) O `stop()` de `simulation_loop.py` espera a thread por 5 s e, se ela não terminar, só loga e segue: marca STOPPED, roda `EventManager.flush()` e `SimulationManager.clear_simulation()` enquanto a thread ainda pode processar um tick, gravando eventos de uma simulação que já foi liberada. (2) Uma exceção no loop cai no `finally`, que só muda o estado para STOPPED: a simulação continua registrada no `SimulationManager` sem loop rodando, e o `stop()` seguinte recusa com "Nenhuma simulação está em execução". Plano: o encerramento passa a ter um dono só, a própria thread: o `stop()` sinaliza e espera, e o flush e a liberação rodam no `finally` do loop, o mesmo caminho do fim natural da partida, que já faz isso. Se o join estourar o tempo, o `stop()` devolve erro em vez de liberar por cima. A exceção no tick também notifica os clientes (`simulation_ended` com motivo de erro), para a tela não ficar congelada. `pause()` e `unpause()` passam a usar o mesmo `_lock` de start e stop. Teste: o tick dublê que bloqueia além do tempo e o que lança exceção, nos testes do loop. Depende dos testes do loop para reproduzir os dois casos. Gatilho: junto com os testes do loop.

### F94 · arquivado em 2026-10-23

*Kanban:* Crédito · feature · ✅ Concluído · atende N33 · decisões D1 · dependência de F111

**F94 — Crédito.** Serve N33; segue a D1. Uma tela "Crédito" na partida, no grupo Você do menu lateral, no molde dos empréstimos do Capitalism Lab. O crédito existe em toda partida, sem chave nas regras.
1. **Patrimônio é sempre o líquido.** Em todo lugar (ranking, estatísticas, nota geral, fechamento), patrimônio passa a ser carteira menos dívida; sem dívida, o número não muda. A quebra ativos − dívida aparece na Carteira e só para quem deve.
2. **Nota de risco** em 8 níveis (AAA, AA, A, BBB, BB, B, CCC e D), recalculada todo mês a partir de 100 pontos: alavancagem (dívida ÷ patrimônio) vale 40, menos 4 a cada 10%; volatilidade da carteira vale 30, zero a partir de 45% ao ano; histórico de pagamento vale 30, menos 10 por parcela atrasada nos últimos 12 meses. A tela mostra a nota e o peso de cada parte, e um card de sugestões, separado e mais abaixo, diz o que a subiria (ex.: quanto quitar para chegar ao nível seguinte e quanto isso economiza).
3. **Oferta:** valor e prazo (6 a 60 meses), com o juro travado na contratação em SELIC do dia mais um spread por nota (+3, +4, +5, +6,5, +8, +10 e +13 pontos ao ano; D não recebe crédito novo) e um limite da dívida total em % do patrimônio (100, 80, 60, 45, 30, 20 e 10%). Esses números são o ponto de partida, ficam num lugar só do código e se calibram jogando. O jogador pode ter vários empréstimos até o limite, cada um com o seu juro travado: se a nota cair, só os próximos ficam mais caros. Antes de assinar, a tela mostra quanto se paga de juro no prazo todo e quanto a carteira precisa render ao ano para o empréstimo valer a pena. **Regra que impede dinheiro infinito:** o juro mais barato fica sempre acima da renda fixa mais cara oferecida no dia; ela vive só no código, porque com esses spreads quase nunca age.
4. **Parcelas** mensais fixas (Tabela Price), debitadas do caixa todo mês no dia da contratação. Quitação antecipada, total ou parcial (diminuindo o prazo ou a parcela), com abatimento proporcional dos juros, como garante o Código de Defesa do Consumidor (art. 52, § 2º).
5. **Sem caixa na data:** a parcela fica em atraso (fora do cheque especial), com multa de 2% (o teto do mesmo art. 52) e juro de mora de 1% ao mês, cobrado por dia; a nota cai e novos empréstimos ficam mais caros ou bloqueados. A partida não pausa: alguns dias antes do vencimento, se o caixa não cobre a parcela, um toast avisa e Crédito ganha um ponto no menu lateral. Nada é vendido à força: pagar o atraso é decisão do jogador.
6. **O que a sala vê.** O ranking mostra o patrimônio (em vermelho se negativo) e o selo "Negativado" em quem tem parcela atrasada; a dívida e a alavancagem de cada jogador ficam em Estatísticas › Risco.
7. **Eventos novos** (contratação, parcela paga, parcela em atraso, amortização, quitação), para a dívida se reconstruir numa retomada.

Estratégias e bots não pegam crédito (F111); quem está no automático paga normalmente as parcelas do que contratou à mão. Gatilho: livre; vem antes das expansões.

### F114 · arquivado em 2026-10-23

*Kanban:* Gráfico de ações que acompanha o preço · feature · ✅ Concluído · atende N19

**F114 — Gráfico de ações que acompanha o preço.** Serve N19. No `stock-chart.tsx` as duas séries (linha e velas) nascem com `priceScale().applyOptions({ autoScale: false })`, então a faixa de preços visível fica presa à do primeiro desenho; quando a partida avança e o preço sobe, ele passa da borda de cima e sai da área plotada. Plano: (1) tirar o `autoScale: false` das duas séries, deixando a escala vertical seguir o que está visível no período escolhido, com `scaleMargins` para o preço não encostar na borda; (2) quando a pessoa arrasta o eixo de preço à mão, a biblioteca desliga a escala automática, e o botão "Ir pro dia de hoje" a religa (`autoScale: true`) junto com o `scrollToRealTime()`; (3) conferir que os dias novos da partida entram na série sem refazer o gráfico, já que o efeito só recria nas trocas de tipo, período e ativo. Gatilho: o preço sair da área em qualquer ativo que sobe durante a partida.
**Aceite:** numa partida com o preço de um ativo subindo dia após dia, o preço fica dentro da área do gráfico em todos os períodos, sem mexer em nada.

### F115 · arquivado em 2026-10-23

*Kanban:* Estatísticas dizem que atualizam por mês e quando é a próxima · feature · ✅ Concluído · atende N38 · decisões D2

**F115 — Estatísticas dizem que atualizam por mês e quando é a próxima.** Serve N38; segue a D2. A tela de Estatísticas só busca o histórico de novo na virada do mês da partida (o evento `statistics_snapshot_update`, que `_create_daily_snapshots` emite só quando o mês muda), e nada na tela conta isso: os números ficam parados por semanas de jogo e parece que travaram. Plano: (1) o backend devolve, junto das estatísticas, a data da próxima virada do mês da partida, pela mesma regra que dispara o evento (cálculo de data no backend, como manda a D2); (2) o cabeçalho do relatório mostra "Atualizadas uma vez por mês de jogo · próxima atualização em X dias" (dias da partida, não do relógio), com uma dica explicando que as métricas fecham no mês porque risco e nota precisam de uma série de retornos mensais; (3) sem partida em andamento (pausada ou encerrada), o texto some. Gatilho: a dúvida de "por que não muda?" voltar.

### F116 · arquivado em 2026-10-23

*Kanban:* Gráfico da nota ao longo da partida · feature · ✅ Concluído · atende N9 · decisões D2, D10

**F116 — Gráfico da nota ao longo da partida.** Serve N9; segue a D10 e a D2. A nota geral era um número só, calculado sobre o último snapshot, e não dava para ver se o jogador vinha melhorando nem quando alguém passou alguém. Plano: (1) o backend calcula a nota (a mesma função da D10, sem versão paralela) sobre o histórico cortado no último snapshot de cada mês e no último dia, e devolve a série `data → nota total` de cada jogador, e de cada equipe como a média dos membros com nota, numa rota própria (`/api/statistics/score-history`); (2) a série começa no primeiro mês em que a nota existe, porque as métricas de risco ficam sem valor enquanto a série de retornos é curta; (3) na aba Geral, logo abaixo do ranking, um gráfico de linha no estilo dos outros, com uma linha por jogador (ou por equipe, na partida em equipes); você em destaque; com várias partidas comparadas, o gráfico não aparece. Decidido em 23/out: só a nota total, sem as linhas dos eixos. Gatilho: qualquer momento; a nota já existe, falta só a história dela.
**Aceite:** o último ponto da série é igual à nota geral mostrada hoje, para cada jogador.

### F117 · arquivado em 2026-10-23

*Kanban:* Atalhos de valor da renda fixa somam ao campo · feature · ✅ Concluído · atende N15

**F117 — Atalhos de valor da renda fixa somam ao campo.** Serve N15. Na boleta (`investment-ticket.tsx`), os atalhos "R$ 1 mil", "R$ 5 mil" e "R$ 10 mil" chamam `fill`, que troca o valor do campo; clicar duas vezes em "R$ 10 mil" deixa R$ 10 mil, e o esperado é R$ 20 mil. Plano: `fill` soma o atalho ao valor já digitado (`amount`, que já sai do texto normalizado) e reformata com `formatMoney(toCentsString(...))`; como o atalho deixa de recomeçar o valor, entra um botão "Limpar" ao lado, que zera o campo. O aviso de saldo insuficiente (`overCash`) continua valendo sobre a soma. Gatilho: qualquer momento, é um ajuste pequeno.

### F19 · arquivado em 2026-10-25

*Kanban:* Modo backtest: partida só de estratégias, sem interação · feature · ✅ Concluído · atende N4, N10 · decisões D8 · marco M6 · dependência de F28

**F19 — Modo backtest: partida só de estratégias, sem interação.** Serve N4 e N10; segue a D8. No lobby, "Rodar backtest" escolhe período, capital inicial, aporte e as estratégias participantes; cada estratégia vira um bot (F16) e a partida roda sem `sleep` entre ticks e sem eventos de socket por tick, mandando o progresso a cada N dias para a tela animar o gráfico. Ao fim, a partida fica salva como qualquer outra e abre no relatório da F17, já comparando as estratégias.

**Mercado isolado (padrão) ou compartilhado.** O backtest existe para comparar estratégias da forma mais justa e realista possível, então por padrão cada bot opera num mercado só dele: o impacto de preço da F13 é calculado a partir das ordens daquele jogador, e não da soma da sala, e o livro de ordens e a liquidez do market maker são separados por jogador. Todos veem o mesmo histórico, e só as próprias ordens movem o preço que cada um vê. Uma opção no lobby troca para mercado compartilhado, em que um interfere no preço do outro — o comportamento normal de uma partida multiplayer, que continua compartilhada sempre.

Referência de custo: o tick leva hoje ~50–100 ms (medido na F11), então 10 anos (~2.520 pregões) levam de 2 a 4 minutos — daí a animação. Medir onde vai o tempo do tick e tirar do caminho do backtest o que só serve à tela ao vivo (broadcast, snapshot por tick) faz parte. Gatilho: F16 concluída.
**Aceite:** duas estratégias idênticas, em mercado isolado e com a F13 ligada, terminam com o mesmo patrimônio.

### F33 · arquivado em 2026-10-25

*Kanban:* Indicadores técnicos · feature · ✅ Concluído · atende N19, N4 · decisões D2 · marco M11 · dependência de F34

**F33 — Indicadores técnicos.** Serve N19 e N4; segue a D2. `backend/features/technical_analysis/indicators.py` calcula, sobre o histórico de preço e volume, funções puras em pandas com parâmetros editáveis: médias móveis simples e exponencial (MMS, MME), Bandas de Bollinger (20 pregões, 2 desvios), IFR (14, faixas 70 e 30), MACD (12, 26, 9), estocástico (14, 3), ATR (14) e OBV. Implementação própria, sem TA-Lib, com teste de cada função contra valores calculados à mão; as estratégias de IFR, médias e rompimento importam dali, para decidir pelo mesmo número da tela. `POST /api/variable-income/{asset}/indicators` devolve as séries alinhadas às datas do preço, cortadas na data da partida, e o resumo do dia. No gráfico, médias (até 4) e Bollinger viram linhas sobre o preço, e volume, IFR, MACD, estocástico, ATR e OBV ganham painéis próprios. O botão "Indicadores" abre o seletor, que liga, desliga e edita cada um, com dica do que mede e como ler; as escolhas ficam salvas por jogador no campo `indicators` de `/api/settings` e valem para todas as ações. A legenda e os rótulos dos painéis acompanham a mira, e um X ou a engrenagem no hover desliga ou edita sem abrir o seletor. Embaixo do gráfico, o "Resumo técnico" lê os 7 indicadores com lado (o ATR aparece como "Sem lado"), ligados ou não, com os parâmetros do seletor: cada linha traz o valor, a leitura e o porquê, e o ponteiro mostra a nota (compras − vendas) ÷ indicadores lidos, em cinco faixas de Venda forte a Compra forte. Com pouco histórico, o resumo espera a maioria ter valor e diz a partir de qual pregão aparece. A página "Análise técnica" dos docs explica cada indicador.

### F49 · arquivado em 2026-10-25

*Kanban:* Spike: animação dos tópicos do tutorial · feature · ✅ Concluído · atende N25 · decisões D17 · marco M14

**F49 — Spike: animação dos tópicos do tutorial.** Fez o tópico "comprar uma ação" da janela "Como jogar" (F126) dos três jeitos — vídeo gravado pelo Playwright, animação em código com o `motion` e Remotion — e mediu tamanho no executável, nitidez, fidelidade e custo de manter. Com os números, a escolha ficou na D17: os tópicos se animam em código com o `motion`, e o vídeo e o Remotion ficam descartados para esse uso.

### F68 · arquivado em 2026-10-25

*Kanban:* Dica de firewall no lobby · feature · ✅ Concluído

**F68 — Dica de firewall no lobby.** Quando o link do lobby abre no computador do host mas não abre no dos amigos, o motivo costuma ser o firewall do Windows, e a orientação hoje só existe na página de multiplayer dos docs. Plano: no `frontend/features/lobby/components/lobby-header.tsx`, abaixo do link copiável, uma linha curta "Amigos não conseguem entrar?" que leva à seção "Amigos não conseguem entrar?" da página de multiplayer (o link do site de docs, em nova aba). Sem rota nova e sem estado: é texto estático com link. A tela do lobby é desenhada no canvas, então a linha entra primeiro lá (estado do lobby com a dica) e só depois no código.

### F87 · arquivado em 2026-10-25

*Kanban:* Erros de dado do yfinance na base · feature · ✅ Concluído · atende N3

**F87 — Erros de dado do yfinance na base.** Serve N3. Um dia é erro quando o fechamento se afasta mais de 50% do último pregão bom e, em até 5 pregões, volta ao nível de antes; o trecho vira interpolação linear entre o último pregão bom e o primeiro que volta, com abertura, máxima e mínima iguais ao fechamento e volume zero, e o dia fica marcado. Salto que não volta (B3SA3 −66% em 2011) e trecho no fim da série ficam como vieram; cripto fica de fora, porque pico que volta no dia seguinte é mercado. A importação aplica a correção usando o último fechamento guardado como âncora, e a Central de dados ganhou a chave "Corrigir ao importar" (ligada por padrão), o botão "Corrigir erros de dado" para a base já importada e o selo de dias corrigidos por ativo. O limiar foi medido em 15 ativos da B3: 50% e 70% pegam o CMIG4 sem marcar nenhum pregão legítimo, e 30% marca altas reais do MGLU3. O preço do dia corrigido é inventado, e a troca é essa: o erro deixa de aparecer na partida como se fosse mercado. A correção sobrescreve o preço original.

### F89 · arquivado em 2026-10-25

*Kanban:* Presets de partida · feature · ✅ Concluído · atende N30 · dependência de F90

**F89 — Presets de partida.** Serve N30. No lobby, o host salva as regras de agora com um nome ("Salvar como preset") e carrega um preset com um clique, no seletor do topo de "Editar regras". Entram período (as datas), saldo, aporte, modo de jogo (inclusive o modo em equipes), tipo de partida e suas regras, quem vence, assistências (Modo Especialista) e impacto de preço; não entram o nome da partida, quem está em cada equipe e o futuro gerado, que segue na Central de dados. Os presets moram numa tabela própria (nome único sem diferenciar maiúsculas, até 60 letras; configuração em JSON validada pelo mesmo DTO das regras da partida), por migration (D9), com rotas para listar, salvar, sobrescrever, renomear, apagar e carregar. Vêm prontos e não se renomeiam nem se apagam "Iniciante", "Clássico" e "Realista", semeados na migration. Carregar aplica na hora, sem confirmação, e avisa a sala pelo tempo real; preset que traz um campo que a versão atual não conhece ignora o campo, e o que falta vem do padrão, com um aviso ao host dos grupos que vieram do padrão. O servidor guarda qual preset está aplicado e o que mudou desde que foi carregado, então o seletor e o card da nova partida mostram o selo "modificado" para todos, e o host escolhe entre "Salvar alterações" (só em preset dele) e "Salvar como novo". Com uma partida salva selecionada o seletor fica desabilitado e salvar como preset continua.

### F95 · arquivado em 2026-10-25

*Kanban:* Expansão Governo & Política: partidos, eleição e impostos · feature · ✅ Concluído · atende N34, N23 · dependência de F106, F107, F128, F129, F130

**F95 — Expansão "Governo & Política": partidos, eleição e impostos.** Ligado à N34 e à N23. Mesmo molde da expansão "Gestoras" (F44): ligável por partida na aba "Expansões" do lobby, com nome, emblema e card próprios. Inspiração: a expansão de cidades do Capitalism Lab, em que o empresário funda um partido e disputa a prefeitura. Só liga em partida de pelo menos 5 anos, o tempo de uma campanha e um mandato. O card da aba Expansões traz duas opções: **qual ranking decide** a partida (o individual ou o de partidos) e a **dificuldade do computador** (fácil, médio ou difícil). (1) **Partidos:** só se concorre por partido; quem quer concorrer sozinho funda um partido de um filiado. O partido tem nome, sigla e cor (como o emblema da gestora, para não se confundir com jogador) e um **fundador**, que escolhe o candidato e o vice entre os filiados; o vice convidado aceita ou recusa. Cada filiado escolhe a **contribuição mensal** (pode ser zero), que sai do caixa dele e não volta, e a **verba de campanha** do partido é a soma das contribuições; a promessa da régua é a do partido. O jogador fica em um partido por vez; sair é livre e a contribuição para na hora; se quem sai é o candidato ou o vice, a vaga abre e o fundador indica outro filiado. O fundador pode **expulsar** um filiado, e a expulsão sai no feed da partida. Os candidatos do computador vêm de partidos do computador, com sigla e cor (cinza e tracejado nas telas). (2) **Rankings:** o ranking individual e o **ranking de partidos** aparecem lado a lado; o patrimônio do partido é a soma dos patrimônios dos filiados, e a opção do card diz qual dos dois decide a partida. O ganho de governar chega a cada um só pela própria carteira (imposto menor no que ele tem, setor isento que ele carrega), sem caixa do partido para repartir. (3) **Eleição:** a candidatura abre um ano antes. Concorrem os partidos de jogadores que inscrevem chapa e partidos do computador, que **só completam as vagas** quando há menos de 3 chapas. A verba vira apoio aos poucos e com retorno decrescente (dobrar a verba não dobra o voto), e por isso começar cedo pesa. Verba, contribuições e promessa são **públicas**, e o que cada filiado contribui **sai do patrimônio** dele no ranking. Uma pesquisa de intenção de voto mostra a corrida num gráfico ao longo dos meses, com a cor e a sigla de cada partido. Se ninguém passar de 50%, há **segundo turno 3 semanas depois** (1º turno em 7 de outubro, 2º em 28): os eleitores de quem ficou de fora vão para o finalista com a promessa mais parecida na régua. Entre os turnos, um jogador de partido eliminado pode **doar verba a um finalista**, a favor ou contra quem lidera; a doação é pública e sai do patrimônio dele. **Computador:** a verba mensal dele é 0,5, 1 ou 1,5 vez a média dos jogadores (fácil, médio ou difícil), e a promessa dele vai para a faixa mais vazia da régua. Mandato de 4 anos, com uma reeleição. (4) **Impostos por setor:** o governo mexe nos impostos que o jogo já cobra (os 15% e 20% da renda variável, a isenção de vendas de ações até R$ 20 mil, a tabela regressiva da renda fixa, a isenção de LCI e LCA) e pode taxar ou isentar um setor ou segmento, que todo ativo já tem: "isentar o IR de energia", "taxar bancos em mais 5 pontos". Imposto vale em qualquer período, porque não mexe em preço. (5) **Ritmo das medidas:** o presidente propõe a qualquer momento e a medida entra numa **fila do Congresso, pública desde a proposta**, sem pausar a partida. O Congresso vota a fila no fechamento do mês, com chance de passar igual à aprovação do governo (40% de aprovação, 40% de chance); o presidente pode retirar uma medida antes do voto, e a rejeitada pode voltar à fila. A aprovada só vale **90 dias depois**, como a noventena, para os outros terem tempo de reagir. (6) **Aprovação:** uma métrica sempre à vista, com o histórico num gráfico, que começa em 50% na posse e se move pelos fatores: inflação na meta soma 4 pontos e cada ponto de inflação acima da meta tira 3; a bolsa nos últimos 12 meses soma ou tira 1 ponto a cada 5% de alta ou queda (até 6 pontos); imposto novo tira de 1 a 5 pontos quando passa a valer, efeito que some em 6 meses; corte de imposto soma de 1 a 3; e a promessa descumprida tira 3 pontos por faixa de distância na régua. **Régua de 1 a 5:** corte geral de imposto é 1, isenção setorial 2, taxar um setor 4 e imposto geral novo 5 (o gasto público da F106 fica entre 4 e 5); a marca do governo é a média das medidas aprovadas, e a distância dela até a promessa da campanha é a que pesa. Aprovação baixa perde a reeleição e, abaixo de um piso por meses seguidos, leva a **impeachment**: assume o **vice**; sem vice, um governo neutro do computador, sem medidas novas, até a próxima eleição. No impeachment, a medida já aprovada segue os 90 dias, a fila não votada some e a carteira de quem saiu volta a operar. (7) **O presidente e a própria carteira:** ele **vence pelo patrimônio**, como todos, e tem a **carteira congelada**: não compra nem vende enquanto governa, porque sabe da medida antes de todos. Governar a favor da carteira congelada é o jeito de ele ganhar governando, e faz parte do jogo: quem vai assumir monta a carteira antes da posse, por isso a carteira congelada do presidente é pública, para a sala ler o interesse dele e se posicionar contra ou junto. Com a expansão Gestoras ligada, o que acontece com a gestora do presidente na posse está na F44. (8) **SELIC:** o Banco Central segue autônomo, como no Brasil desde 2021, e a SELIC reage à inflação como no gerador; a opção de pô-la nas mãos do governo é a F97. **Nas features seguintes:** o gasto público e a inflação, o efeito das medidas por cima das séries (F106), e os perfis de público na eleição (F107). **Decidido em 24/out:** o impeachment vem com a aprovação abaixo de 25% por 3 meses seguidos. A verba vira apoio pela raiz quadrada do gasto de cada mês, acumulada mês a mês, e a intenção de voto é a fatia de cada partido no apoio somado: R$ 10 mil por mês durante 4 meses dão 400 de apoio, e os mesmos R$ 40 mil num mês só dão 200. A expansão liga em qualquer tipo de partida de pelo menos 5 anos, e com ela ligada surge a **vitória política**, exclusiva da expansão e com o emblema dela: vence o partido com a maior soma de patrimônio dos filiados. O padrão continua sendo a vitória financeira, e por isso a escolha do ranking que decide sai do card da aba Expansões e vira um quarto tipo de partida, "Política", ao lado de Clássica, Corrida à meta e Viver de renda, só com a expansão ligada e no modo individual, porque os partidos já são os times; fora dela, o ranking de partidos aparece só como informação.

### F108 · arquivado em 2026-10-25

*Kanban:* Bot pela API: guia e exemplo · feature · ✅ Concluído · atende N4 · decisões D16 · marco M4

**F108 — Bot pela API: guia e exemplo.** Serve N4; segue a D16. A página "Bot pela API" (grupo "Como Usar" do Docusaurus) percorre o caminho de um bot: cookie em `/api/session/init`, nickname em `/api/user/register` (e `/api/user/claim` para voltar ao mesmo jogador), espera da partida por `pending_join` em `/api/session/me`, entrada em `/api/simulation/join` com uma cor da paleta, assinatura de `simulation_update` no Socket.IO e, a cada tick, a leitura do mercado e da carteira e as ordens de ações e de renda fixa. Traz o bot completo de exemplo em Python (`requests` + `python-socketio`), que segue o cruzamento de médias 50/200 das estratégias prontas e também está para download, e as limitações: o bot fica fora do backtest, e com o tick mais rápido que a reação dele as ordens caem dias depois (números na D5). O exemplo rodou de ponta a ponta contra uma segunda instância do app: entrou na partida, recebeu os ticks e executou compras e vendas. As rotas de hoje bastaram, sem rota nova. A página embute o código do exemplo, e um teste confere que as duas cópias são iguais.

### F113 · arquivado em 2026-10-25

*Kanban:* Classe de ativo cripto com quantidade fracionária · feature · ✅ Concluído · atende N37 · decisões D3 · dependência de F127

**F113 — Classe de ativo cripto com quantidade fracionária.** Serve N37; segue a D3. Hoje a quantidade é inteira da ordem ao banco (`equity_event.quantity` é `Integer`, e `quantity` é `int` nos DTOs de ordem, de prévia e de evento, no motor e no `max_quantity` da prévia), então um ativo de preço alto como o bitcoin só se compra em unidades inteiras. Plano: (1) **Classe nova:** `CRYPTO` no `AssetClass`, escolhível na tela de importação (que já troca a classe de um ativo) e valendo para `BTC-USD` e afins, que o importador já aceita. (2) **Quantidade decimal:** a coluna vira `NUMERIC(20,8)` por migration (oito casas, a precisão do satoshi) e os DTOs passam a `Decimal`, serializado em string (D3); ação, FII, ETF e BDR continuam aceitando só inteiro, e a validação da ordem recusa fração fora de `CRYPTO`. (3) **Motor:** compra, venda, preço médio, `max_quantity` da prévia (arredondado para baixo nas oito casas) e o impacto de preço passam a operar em `Decimal`. (4) **Imposto:** `income_tax` ganha a categoria cripto, com regra própria a conferir na implementação. (5) **Telas:** o campo de quantidade da ordem aceita vírgula quando o ativo é cripto, e a quantidade da carteira e do histórico exibe as casas necessárias. Gatilho: o uso pedir bitcoin na carteira, ou a F22 e a F100 mexerem em quantidade e proventos, já que convém migrar a coluna uma vez só.

### F118 · arquivado em 2026-10-25

*Kanban:* Lembrar a última configuração da partida · feature · ✅ Concluído · atende N30 · decisões D9

**F118 — Lembrar a última configuração da partida.** Serve N30; segue a D9. As regras pendentes moram em memória no `SettingsManager`, que nasce dos padrões do `config.toml` (início em 2000-01-01, por exemplo) a cada abertura do app, então o período, o capital, o aporte e o resto voltam ao padrão toda vez e o host refaz tudo. Plano: o lugar é o banco, porque as regras são do servidor do host (o formulário do lobby é semeado por elas) e o banco embarcado sobrevive entre aberturas. (1) Migration (D9) com uma tabela de uma linha só, `last_simulation_settings`, com a configuração em JSON validada pelo mesmo DTO das regras; (2) o `SettingsManager.update` grava essa linha quando as regras mudam, e o `get` a lê no lugar do `config.toml` quando existe, caindo nos padrões do arquivo se estiver vazia ou se um campo novo faltar; (3) o `config.toml` continua sendo o padrão de fábrica, e uma opção "Restaurar padrões" no formulário apaga a linha. O nome da partida não entra (é gerado a cada uma). A F89 (presets) pode ler a mesma linha como o preset "Última partida". Gatilho: o uso do lobby pedindo para não remontar as regras.
**Aceite:** mudar o início para 2012, fechar e abrir o app, e o formulário abre com 2012.

### F119 · arquivado em 2026-10-25

*Kanban:* Seletor de período da partida com linha do tempo · feature · ✅ Concluído · atende N15, N30

**F119 — Seletor de período da partida com linha do tempo.** Serve N15 e N30. O início e o fim da partida saíram dos dois `DateField` soltos para um bloco "Período" no `rules-sheet.tsx`: a duração no cabeçalho ("6 anos e 7 meses"), atalhos em dois grupos ("Até hoje": 5 anos, 10 anos, 20 anos e Tudo; "Pra frente": 5 anos e 10 anos), uma linha do tempo de 1993 a 2040 pintada pelo dado que a base tem (sem dado, dado real, futuro gerado e repete o último valor) com o marcador de hoje, duas alças e uma barra que move o período inteiro mantendo a duração, e os campos Início e Fim com o botão "Hoje" e o calendário com "Hoje", o dia de hoje em destaque e o futuro em violeta. A escolha vale na hora, sem botão de aplicar; alças e barra andam em meses inteiros (início no dia 1, fim no último dia do mês) e param no primeiro dia com dado e em 31/12/2040, com um aviso na linha. Atalho que começaria antes do primeiro dia com dado de um indicador fica desligado com o motivo. O aviso de cobertura (`CoverageAlerts`) continua abaixo, e a data digitada mantém o aviso. A matemática mora em `lobby/lib/period.ts`, com testes.

### F121 · arquivado em 2026-10-25

*Kanban:* Comprar tudo a mercado sem estourar o caixa · feature · ✅ Concluído · atende N15 · decisões D3

**F121 — Comprar tudo a mercado sem estourar o caixa.** Serve N15; segue a D3. A boleta de renda variável calcula o "Máx" com o caixa e o preço da prévia (`preview_order`: o melhor preço de venda do book, ou o último fechamento), mas a ordem a mercado só é conferida na execução, contra o preço do momento (`_validate_market_order` em `broker.py`). Com o jogo rodando, o preço anda entre o clique e a execução, e a quantidade que cabia na prévia volta como "Saldo insuficiente". Plano: (1) **Ordem a mercado por valor:** a boleta ganha o modo "por valor" e o botão "Tudo" (o caixa inteiro); o DTO da ordem aceita `amount` (Decimal em string) no lugar da quantidade, e o motor calcula a quantidade na execução com o preço que valeu, arredondando para baixo (inteiro, e oito casas para cripto); nunca estoura. (2) **Quantidade que se ajusta:** na compra a mercado por quantidade, o valor enviado vale como teto: se o preço subiu até a execução, o motor compra a maior quantidade que ainda cabe no caixa em vez de recusar, e só recusa se nem uma unidade couber. (3) A boleta mostra a quantidade como estimada antes do envio, e a executada no retorno e no histórico. O desenho do modo "por valor" e de como a boleta mostra a quantidade comprada sai do canvas antes do código. Gatilho: livre.
**Aceite:** com o preço subindo 5% entre o clique em "Tudo" e a execução, a compra executa sem "Saldo insuficiente" e deixa no caixa menos que o preço de uma unidade.

### F124 · arquivado em 2026-10-25

*Kanban:* Voltar o quadrado da marca no cabeçalho da sala · feature · ✅ Concluído · atende N15

**F124 — Voltar o quadrado da marca no cabeçalho da sala.** Serve N15. No lobby, o `BrandMark` ao lado de "Sala de ..." (`lobby-header.tsx`) virou a rosca de três fatias na troca da marca do app; antes era um quadrado arredondado azul com o ícone de barras crescentes (`ChartNoAxesColumnIncreasing`, traço 2,4). Plano: o `BrandMark` ganha a variante `square`, que traz de volta o quadrado azul (`bg-primary text-primary-foreground`, cantos arredondados e ícone proporcionais a cada tamanho, como era no commit anterior à troca) ao lado da variante `logo`, que continua sendo a rosca e o padrão; só o cabeçalho do lobby usa `square`, e a barra lateral, a tela de carregamento e o login mantêm a rosca. Gatilho: qualquer momento, é um ajuste pequeno.

### F10 · arquivado em 2026-10-26

*Kanban:* Guia de como escrever uma estratégia · feature · ✅ Concluído · atende N4 · marco M4

**F10 — Guia de como escrever uma estratégia.** Origem: #49. Página no Docusaurus (grupo "Desenvolvimento"): como acrescentar uma estratégia ao app, com a classe base, o contexto que ela recebe a cada tick, como declarar nome e parâmetros e onde registrá-la para aparecer na página de Estratégias, nos bots e no backtest; uma das estratégias da F9 comentada linha a linha; e os limites (uma exceção devolve o jogador ao manual, o estado interno não volta na retomada). Quem não quer mexer no código do app tem o bot pela API (F108). Gatilho: F8 concluída — a API da classe base só fica estável depois dela.

### F96 · arquivado em 2026-10-26

*Kanban:* Dicas de análise técnica · feature · ✅ Concluído · atende N19 · marco M11 · depende de F126 · dependência de F131

**F96 — Dicas de análise técnica.** Serve N19. Aprender análise técnica jogando: o gráfico de velas aponta e explica o que um trader enxergaria. É ajuda, então o modo Especialista (F40) a desliga, como as outras, com um interruptor próprio (Esconder dicas de análise técnica). (1) Padrões de vela: 11 padrões clássicos detectados por regras fixas (martelo, martelo invertido, enforcado, estrela cadente, doji, engolfo de alta e de baixa, estrela da manhã e da tarde, três soldados brancos e três corvos negros). Marcador com o nome sobre a vela, faixa atrás dos padrões de várias velas, interruptor "Padrões de vela" no topo do gráfico, lista recolhível dos padrões do período e card "E se ele acertou?" ao passar o mouse, com o desenho animado do padrão, o contorno dos 5 pregões seguintes e a taxa de acerto (só com 10 ocorrências ou mais). (2) Indicadores (F33): legendas "Sobrecomprado"/"Sobrevendido" no IFR e círculo com frase nos cruzamentos do MACD e das médias móveis. (3) Desafio da vela: quando surge um padrão com lado, o jogo pergunta "sobe ou desce?" e confere no fechamento do 5º pregão, com placar, cartão no fim da partida e as conquistas Primeira leitura e Leitor de velas. O preset Realista passou a esconder as dicas, para o rótulo Especialista continuar valendo.

### F125 · arquivado em 2026-10-26

*Kanban:* Revisão das regras de lint e da checagem de tipos · feature · ✅ Concluído

**F125 — Revisão das regras de lint e da checagem de tipos.** Cada candidata foi medida rodando a ferramenta no código atual e julgada regra a regra, não pela categoria inteira: fica o que aponta bug, código morto ou risco de segurança; saem reescrita de estilo e falso positivo. Toda regra ligada é erro, porque o pyright e o oxlint saem com código 0 em aviso e o aviso se acumularia.

**Ruff.** `ERA` (código comentado, 0 achados). `DTZ` (data sem fuso): o app grava `datetime.now(UTC)` e o banco usa `DateTime(timezone=True)`, então misturar data com e sem fuso é bug; os 5 `noqa` são de data local do app. `PLE` (erros que o Python só mostra ao executar, 0). `PLW` menos `PLW0603` (os `global` são caches de módulo) e `PLW0108` (o lambda do `monkeypatch` adia a busca do nome): pegou 2 `subprocess.run` sem `check` e uma variável de `for` reescrita. `S` (segurança) menos `S311` (o `random` é do jogo, não de criptografia), `S603` e `S607` (os `subprocess` chamam comandos fixos): os 15 achados eram de propósito (SQL montado nas migrations, `urlopen` do BCB, bind em `0.0.0.0` para a rede local) e levam `noqa` com o motivo. `LOG` (2 `logger.exception` fora de `except`, que podem sair sem traceback). `PGH` (11 `# type: ignore` sem código, que escondem erro novo na mesma linha). `FAST` (6: `Annotated` nas dependências e `response_model` redundante). `BLE` (4 `except Exception`, todos de propósito: erro de estratégia de terceiro devolve o jogador ao manual). Do `PT`, só a `PT011` (2 `pytest.raises` sem `match`, que passam pelo motivo errado). O lint também roda `ruff format --check` (os recortes de código dos guias em Markdown ficam fora).

**Asserts.** O executável é empacotado com `optimize=2`, que apaga docstrings e `assert`. Os 45 `assert` do backend viraram `required()` (`backend/core/utils`), que levanta erro também no executável, ou `if`/`raise` explícito onde a checagem não é de `None` (tipo de parâmetro de estratégia, quantidade zero numa ordem). A `S101` vale no backend e libera `tests/` e `scripts/`.

**pyright.** Modo `standard`. `reportUnusedFunction` e `reportUnnecessaryComparison` são erro. `reportUnnecessaryTypeIgnoreComment` (9 dos 11 `# type: ignore` sem código e 19 dos com código estavam mortos) e `reportDeprecated` (`Iterator` trocado por `Generator` nos `@contextmanager`) estão ligados. Ficam fora `reportUnnecessaryIsInstance` (1 achado, validação de fronteira em `base_strategy.py`) e `reportUnnecessaryCast` (3, casts do pandas, cuja inferência muda com a ordem em que o pyright avalia os arquivos).

**oxlint e tsc.** A categoria `correctness` inteira e o `exhaustive-deps` são erro, e `only-export-components`, `incompatible-library` e `unsupported-syntax` também. Ligadas: as `no-unsafe-assignment`, `-argument`, `-member-access`, `-return` e `-call` (`any` vazando de `JSON.parse` e do zod; os componentes do shadcn em `shared/components/ui` e o `.pnpmfile.cjs` ficam fora); `no-deprecated` (o `Cell` do Recharts virou o `fill` da fatia); `no-unnecessary-type-assertion`, `-type-arguments`, `-type-conversion` e `-template-expression` (código morto, com autofix); `switch-exhaustiveness-check` com `considerDefaultExhaustiveForUnions` (`switch` sem `default` que esquece um caso da união é erro). No `tsc`, `noImplicitReturns` garante que todo caminho de uma função com retorno retorna.

**Medidas e deixadas de fora.** Ruff `C4`, `RET`, `PIE`, `FBT`, `FURB157`, `SLF`, `INP` e `PLR` são estilo e refatoração. `ARG` (18 no backend) é quase toda assinatura exigida (handler do FastAPI, método base de estratégia, `lifespan`); os dois parâmetros mortos de verdade, em funções privadas do governo, saíram. No oxlint: `pedantic` (`prefer-readonly-parameter-types` 2.332, `no-confusing-void-expression` 490, `strict-boolean-expressions` 428), `no-unsafe-type-assertion` (141), `eqeqeq` (o `== null` é idioma), `no-unstable-nested-components` (17, funções de render do Recharts e do `toast`), `prefer-nullish-coalescing` (11, todos `||` de propósito), `no-unmodified-loop-condition` (o `setDate` muda a data dentro do laço), `style-prop-object` (o `style` textual do aviso do tutorial), `exhaustive-effect-dependencies` (o `id` no array é de propósito), `no-accumulating-spread` (listas de rótulos pequenas) e `jsx-no-constructed-context-values` (os providers ficam na raiz e o valor muda com o dado de todo jeito).

**Formatação.** O frontend é formatado pelo oxfmt (`frontend/.oxfmtrc.json`, 120 colunas: é a largura que menos mexe no código existente, 214 arquivos contra 470 com 100 e 317 com 140). O `check` do frontend roda `oxfmt --check` e o `pnpm format` da raiz formata backend e frontend. O `frontend/.gitattributes` fixa LF na cópia local, porque o oxfmt não aceita fim de linha automático e o Windows faz checkout em CRLF.

O que ficou para depois tem card próprio: tipos mais rígidos no frontend ([F135](#f135)), código e dependências sem uso ([F136](#f136)), acessibilidade ([F137](#f137)) e o piloto do strict do pyright ([F138](#f138)).

### F126 · arquivado em 2026-10-26

*Kanban:* Janela "Como jogar" · feature · ✅ Concluído · atende N25 · decisões D17 · marco M14 · dependência de F132, F133, F131, F158

**F126 — Janela "Como jogar".** Serve N25. Tutorial no molde das Dicas e truques do Factorio, com cada tópico animado em código com o `motion` (D17). **Entregue:** a janela (lista de tópicos à esquerda, tópico à direita com ilustração, passos e dica, "Próximo" no rodapé), o palco reutilizável (componentes reais do app com contextos de exemplo, um `fetch` de exemplo só para a prévia de ordem, cursor e destaque que medem o DOM) e três tópicos no grupo "Renda variável": "Comprar uma ação" e "Ordem a mercado e limitada" (passo a passo animado) e "Alavancagem" (conceito, ilustração numérica; é o destino do "Saiba mais" da dica de alavancagem em Crédito). Tópico novo entra no registro `features/tutorial/lib/topics.ts` com id, grupo, texto e ilustração. **Nunca abre sozinha:** abre pelo botão do lobby, ao lado de Conquistas, e por um acesso na partida que o jogador escolhe em Configurações (aba na borda, padrão; item no menu; botão na topbar; desligado). **Aviso pelo contexto:** o primeiro tópico não visto da tela avisa uma vez, ancorado no acesso escolhido. "Visto" é abrir o tópico; o navegador guarda o que foi visto e avisado. **Tempo:** com um só jogador humano (bots não contam) e o tempo andando, abrir pausa e fechar retoma só se a janela pausou; com mais gente o tempo segue e o cabeçalho avisa. Se a animação não carrega, fica a imagem parada com "Tentar de novo". Com movimento reduzido a animação nasce pausada. O estado "depois de atualizar" não foi desenhado: as Novidades (F56) ainda não existem. Os demais tópicos saem nas F132 e F133.

### F142 · arquivado em 2026-10-26

*Kanban:* Banco da 3.0: regras em JSON, conquistas preservadas e migrations por versão · feature · ✅ Concluído · decisões D18

**F142 — Banco da 3.0: regras em JSON, conquistas preservadas e migrations por versão.** Entregue com a D18. **Regras da partida:** as 24 colunas de regra de `simulations` viraram um campo JSON `rules`, no mesmo formato do preset e das últimas regras; a leitura é estrita e passa por um decodificador só, que serve a lista de salvas, as estatísticas e a troca das séries geradas. Regra nova é um campo do DTO com valor padrão, sem migration. **Conquistas:** sobrevivem à exclusão da partida em que saíram (a chave vira `SET NULL`), e a tela mostra "Partida excluída". **Migrations:** a inicial é o banco da 2.3 e a da 3.0 junta tudo o que veio depois; quem está na 2.3 atualiza sem perder nada, e da 2.0 à 2.2 o app recusa e manda abrir uma vez na 2.3. **Trava de dado perdido:** conta cada valor do primeiro nível de um JSONB como uma célula. Conferido com o `pg_dump --schema-only` da cadeia antiga contra o da nova, nos dois pontos (2.3 e 3.0), e com uma partida criada pela 2.3 aberta na 3.0.

### F146 · arquivado em 2026-10-26

*Kanban:* Bots "saindo" ao iniciar a partida · feature · ✅ Concluído · atende N8 · marco M16

**F146 — Bots "saindo" ao iniciar a partida.** Serve N8. A liberação dos bots no início da partida (`release_bots`) deixou de emitir a saída de cada um; o aviso "saiu da sala" só vem de `remove_bot` e da troca para uma partida salva. O front refaz a lista de jogadores ao receber o início da partida (`SimulationProvider`). Testes em `tests/test_bots.py`: nenhuma saída ao iniciar com bot na sala, e a saída continua saindo ao remover o bot.

### F148 · arquivado em 2026-10-26

*Kanban:* Empréstimo que não se deixa pagar com o jogador negativado · feature · ✅ Concluído · atende N33 · marco M16

**F148 — Empréstimo que não se deixa pagar com o jogador negativado.** Serve N33. A alavancagem (dívida ÷ patrimônio líquido) passou a ser nula quando o patrimônio é zero ou negativo, em todo lugar que a calcula: `leverage` devolve nulo (sem limite) e `leverage_points` pontua zero nesse caso. Isso tirou o `Infinity` que quebrava a simulação de empréstimo, o resumo da nota e o fechamento mensal. No DTO, `leverage_before` e `leverage_after` da simulação e o `value` da alavancagem na nota ficaram nulos, e a tela mostra "—". Testes em `tests/test_credit_book.py` (simulação e resumo com patrimônio zero e negativo) e `tests/test_credit_rating.py`. Em aberto: refazer o pagamento na partida salva do playtest para confirmar que a recusa vinha desse erro; no código, o valor do botão e a conferência de caixa (`_require_cash`) usam o mesmo caixa e as mesmas cobranças do dia.

### F147 · arquivado em 2026-10-26

*Kanban:* Nome do presidente eleito aparecendo como null · feature · ✅ Concluído · atende N34 · marco M16

**F147 — Nome do presidente eleito aparecendo como null.** Serve N34. O aviso da posse lia um campo que o servidor não enviava e mostrava "null toma posse". O evento da posse agora leva a sigla e o nome do presidente (apelido do jogador ou nome do candidato do computador), e a posse e o resultado do turno mostram "O candidato do ABC" quando a chapa não tem candidato.

### F144 · arquivado em 2026-10-26

*Kanban:* Ajustes de layout do playtest · feature · ✅ Concluído · atende N15, N34 · marco M16

**F144 — Ajustes de layout do playtest.** Serve N15 e N34. (1) Aba Expansões do lobby: o card do Governo ocupa a largura da aba (o grid externo deixou as duas colunas) e as regras internas se dividem em duas colunas só a partir de `lg` (`expansion-fields.tsx`). (2) Sigla do partido: o teto subiu de 5 para 8 letras no DTO (`PARTY_ABBR_PATTERN`), no `government_book.py`, no formulário de fundação (padrão, `maxLength` e textos), na descrição da rota e na página Governo da docs; `openapi.json` e os tipos regenerados. Os lugares que mostram a sigla (selo `PartyMark`, pesquisa, resultado do turno, ranking, topbar do governo) já têm o selo sem encolher e o resto da linha quebra ou trunca, então nenhum pedia ajuste. Teste em `tests/test_government_book.py`: sigla de 8 letras aceita; 1 e 9 recusadas. (3) Rentabilidade por jogador: a raiz da aba (`returns-tab.tsx`) passou a `grid-cols-1`, coluna `minmax(0,1fr)`, de modo que o conteúdo largo deixa de alargar a página e a tabela rola dentro do próprio card. Em aberto: conferir com uma partida longa e uma sigla de 8 letras rodando no app; nesta sessão a checagem foi só por código, `tsc` e testes.

### F149 · arquivado em 2026-10-26

*Kanban:* Desligar o automático na própria boleta · feature · ✅ Concluído · atende N4, N15 · marco M16

**F149 — Desligar o automático na própria boleta.** Serve N4 e N15. O aviso das boletas travadas ganhou o botão "Desligar o automático", que chama a mesma mutation da página de Estratégias (movida para shared/hooks/mutations) e destrava a boleta no lugar, mantendo ativo, lado, quantidade e preço; o link "Ir para Estratégias" continua. Vale para a boleta da renda variável e as da renda fixa. Sem confirmação: as ordens abertas são canceladas ao desligar, como na página de Estratégias.

### F155 · arquivado em 2026-10-26

*Kanban:* Filtro "Na carteira" na renda fixa · feature · ✅ Concluído · atende N15 · marco M16

**F155 — Filtro "Na carteira" na renda fixa.** Serve N15. Entregue: o filtro "Na carteira · N" (contagem dos títulos da lista que o jogador tem) ao lado dos filtros de liquidez e isenção; com ele ligado, cada título mostra o valor aplicado.

### F150 · arquivado em 2026-10-26

*Kanban:* Aviso de abertura da campanha · feature · ✅ Concluído · atende N34 · marco M17

**F150 — Aviso de abertura da campanha.** Serve N34. Entregue: no dia em que a campanha abre (inclusive quando já abre no primeiro dia da partida) a partida pausa para todos e um diálogo conta a data do 1º turno e o dia em que as chapas fecham, com atalhos para Fundar partido e Filiar-se (quem não tem partido) ou Contribuição (quem tem), que abrem a página da eleição já com o diálogo certo. Dois lembretes sem pausa, como toast: 7 dias antes de as chapas fecharem e na véspera do 1º turno (o último dia útil antes da votação). Os avisos são eventos em tempo real; a retomada de uma partida não repete a abertura. Teste novo garante que a contribuição de campanha não é cobrada antes da campanha, entre os turnos nem depois do resultado. Fora: cada aviso virar entrada da caixa de entrada, que ainda não existe.

### F156 · arquivado em 2026-10-26

*Kanban:* Estatísticas rápidas em partida longa · feature · ✅ Concluído · atende N40, N38 · marco M16

**F156 — Estatísticas rápidas em partida longa.** Serve N40 e N38. Entregue: medido numa partida sintética de 10 anos com 4 jogadores, a leitura dos snapshots leva ~0,5 s e o cálculo das abas fica entre 0,4 s e 0,9 s cada; o gargalo era a nota ao longo da partida, que recalculava a nota de cada mês desde o início (~16 s). Agora as abas Geral, Rentabilidade, Risco, Nota, Composição e Operações da partida em andamento são montadas uma vez por mês e servidas do guardado até a próxima virada; o guardado sai também quando a meta sobe pelo IPCA e quando entra jogador, e vive no objeto da partida, então a retomada começa vazia. A nota de cada mês já fechado é guardada à parte e a virada calcula só o mês novo (de ~16 s para ~0,7 s). Numa simulação só com mais de um ano, as séries dos gráficos trazem o fechamento de cada semana (até cinco anos) ou de cada mês; entre simulações e no backtest continua um ponto por pregão. Fora: a primeira abertura da nota depois de retomar uma partida longa ainda calcula todos os meses uma vez (~16 s em 10 anos); o fechamento e a comparação não usam o guardado; conferência com o painel de desempenho no app rodando.

### F145 · arquivado em 2026-10-26

*Kanban:* Convite de vice para qualquer jogador · feature · ✅ Concluído · atende N34 · marco M17

**F145 — Convite de vice para qualquer jogador.** Serve N34. Entregue: o vice pode ser qualquer jogador humano da sala, de outro partido ou sem partido, e continua filiado ao próprio partido (soma para ele no ranking). Ficam bloqueados quem já é vice (convidado ou aceito) de outra chapa, quem é candidato de alguma chapa e os bots; o servidor recusa com o motivo, e quem é vice de outra chapa também não concorre pelo próprio partido. Na montagem da chapa o Select do vice lista todos os jogadores com o partido de cada um, e os bloqueados aparecem desabilitados com o motivo ("já é vice do ABC", "candidato pelo XYZ"). O convite abre sozinho, em qualquer página, na tela de quem foi indicado (Socket.IO), reaproveitando o diálogo de convite, com aceitar e recusar; quem convida vê o convite pendente na chapa e recebe um aviso com a resposta. No impeachment assume o vice enquanto ele estiver na partida, sem exigir filiação. O painel da eleição ganhou o convite de vice de quem vê (de qualquer partido) e a lista de jogadores para a fundadora; o diálogo foi registrado no canvas. Fora: conferência no app rodando.

### F61 · arquivado em 2026-10-26

*Kanban:* Host remove jogador da sala · feature · ✅ Concluído · atende N28

**F61 — Host remove jogador da sala.** Cartão de cada pessoa no lobby ganhou o menu ⋯ (só para o host, nunca no próprio host nem nos bots) com "Remover da sala", que pede confirmação. A remoção só vale no lobby: com partida em andamento a rota recusa, então participante offline da partida salva segue dono da vaga e da cor e nada é apagado de simulation_players. A pessoa sai pelo mesmo caminho do logout, a vaga e a cor ficam livres na hora, e a página dela recebe o aviso "O host te removeu da sala" e encerra a sessão, como no botão Sair. A conta continua: o mesmo apelido pode entrar de novo se houver vaga.

### F67 · arquivado em 2026-10-26

*Kanban:* Abrir a pasta de configurações · feature · ✅ Concluído

**F67 — Abrir a pasta de configurações.** Nas configurações, o host ganhou o cartão "Pastas do app", com os botões "Abrir pasta de configurações" (config.toml e .env) e "Abrir pasta de logs", e o caminho de cada pasta sempre à vista, com botão Copiar. A rota POST /api/settings/open-folder só atende o host e só requisição vinda do próprio computador (127.0.0.1 ou ::1); abre a pasta no Explorer, Finder ou xdg-open, sem shell. Sem janela para abrir (servidor dedicado, Linux sem xdg-open), a rota responde 409 com o caminho no aviso. Um aviso fixo diz que db e postgres são do banco e não devem ser editados. Os caminhos vêm de GET /api/settings/folders, também só para o host.

### F122 · arquivado em 2026-10-26

*Kanban:* Novas conquistas para as features recentes e antigas · feature · ✅ Concluído · atende N22 · decisões D1

**F122 — Novas conquistas para as features recentes e antigas.** Oito conquistas novas entraram no catálogo (agora são 30): "Dentro da isenção" (fechar um mês com ganho em ações isento, abaixo do limite, e sem imposto), "Day trader" (comprar e vender o mesmo ativo no mesmo dia, fora a cripto), "Em todo setor" (ações de cinco setores ao mesmo tempo, com barra de progresso), "Mexeu o mercado" (uma ordem sua deslocar o preço em 0,5% ou mais, só com o impacto de preço ligado), "Sem muletas" (vencer no modo Especialista, com pelo menos mais um jogador), "Time vencedor" (vencer uma partida em equipes), "Além do horizonte" (jogar um dia depois do último com dado real) e "Nota de craque" (250 pontos na nota geral, com barra de progresso em pontos). Cada uma é uma linha em catalog.py; as medidas novas estão em metrics.py, e o avaliador recebe do motor da partida a apuração mensal do IR. A apuração do IR ganhou o ganho isento só de ações, para separar da cripto. A meta da nota de craque (250) vem do exemplo da documentação (212 é uma partida boa) e não foi calibrada com as partidas jogadas. Ficou de fora "Ordem com paciência" (primeira ordem limite executada): o evento de ordem não guarda se veio de ordem limite. Vale daqui para a frente que cada feature nova que mexe no jogo traga as próprias conquistas no mesmo trabalho (crédito, proventos, bots e estratégias automáticas, por exemplo).

### F134 · arquivado em 2026-10-26

*Kanban:* Acabamentos das telas · feature · ✅ Concluído · atende N15

**F134 — Acabamentos das telas.** Acabamentos das telas aplicados: melhor da sala em verde na aba Geral, cor do caixa e manchete da partida solo nas estatísticas; total de juros pagos no histórico de vida (campo novo na página do histórico); título do lobby com o nome da partida; selo do modo na tela de entrada; Expansões no preset; legenda de dias sem dado no calendário; estados de carregando e erro nas assistências; frase de leitura e células sem dado na correlação; régua de 0 a 100 na dica do IFR e do Estocástico; cartão do desafio da vela em cinza; e outros ajustes locais. Ficaram de fora: o aviso de imprevistos no fim da partida de independência (pede um campo novo no relatório), o clique no interruptor do Especialista com Personalizado ligado e a conferência no app rodando.

### F91 · arquivado em 2026-10-26

*Kanban:* Caixa de entrada e resumo do mês · feature · ✅ Concluído · atende N32 · marco M15 · dependência de F92

**F91 — Caixa de entrada e resumo do mês.** Caixa de entrada pronta: envelope na barra da partida com o número de não lidas, painel lateral com as entradas por data, aviso curto de entrada nova com Abrir e a tabela `inbox_entries` (jogador ou sala, data do jogo, tipo, conteúdo em JSONB, lida), preenchida pela simulação na virada do mês e entregue pelo Socket.IO. O resumo do mês traz patrimônio no início e no fim, rentabilidade ao lado do CDI e do Ibovespa, melhor e pior ação pelo resultado em reais, IR pago, aportes e a posição no ranking da aba Geral com quanto ela andou; a retrospectiva do ano chega na virada do ano com as barras mês a mês, o melhor mês e a maior queda, montada a partir dos resumos guardados. Ficaram de fora: o resumo do último mês quando a partida acaba antes da virada; proventos, que só aparecem quando há e hoje ficam em zero porque o jogo ainda não registra dividendos; e a conferência no app rodando. A leitura das entradas da sala inteira é uma marca só para todos, e o noticiário vai precisar dela por jogador.

### F136 · arquivado em 2026-10-26

*Kanban:* Código e dependências sem uso · feature · ✅ Concluído

**F136 — Código e dependências sem uso.** Entregue: Knip no frontend (`frontend/knip.json`, ignorando `shared/components/ui` e o arquivo gerado da API) e deptry no backend (`[tool.deptry]` no `pyproject.toml`), os dois dentro do `pnpm run check`. Apagado o que era morto: `base-card.tsx`, tipos e constantes sem uso (`types/api.ts`, `types/events.ts`, `metrics.ts`), `displayMonthYear`, `MAX_TEAMS`, `isOpenOn`, `ApiError`; os exports que só o próprio arquivo usa deixaram de ser exportados. Dependências: saíram `psycopg-pool`, `python-dotenv` (o pydantic-settings já o traz) e `@types/js-cookie`; `starlette` passou a ser declarada, pois o backend a importa direto. Os scripts `fta` chamam o binário direto, sem `npx`.

### F137 · arquivado em 2026-10-26

*Kanban:* Acessibilidade das telas · feature · ✅ Concluído

**F137 — Acessibilidade das telas.** Entregue: plugin `jsx-a11y` do oxlint ligado em `frontend/.oxlintrc.json`, como erro, dentro do `pnpm run check`. Dos 42 achados (o card contava 49): corrigidos o `<option>` vazio da lista de segmentos, a célula vazia da matriz de correlação (`aria-hidden`) e os dois seletores `role="combobox"` (setor e "Ver nota de"), que agora apontam com `aria-controls` para a lista que abrem. Três falsos positivos ficaram com desativação pontual e comentário: o botão de `render` do cartão do bot, a área de soltar do CSV e a lista de sugestões do ticker. Regras ajustadas: `label-has-associated-control` reconhece `Input` e `Switch`; `prefer-tag-over-role` desligada (os `role` de `img`, `status`, `radio`, `group`, `combobox` e `heading` são o padrão ARIA correto em `svg`, `div` e botões do shadcn); `no-autofocus` desligada (o único uso é o foco no primeiro campo do diálogo recém-aberto); as regras de clique e rótulo desligadas só em `shared/components/ui`.

### F138 · arquivado em 2026-10-26

*Kanban:* Piloto do modo strict do pyright · feature · ✅ Concluído

**F138 — Piloto do modo strict do pyright.** Concluído: `backend/config`, `backend/routes` e `main.py` estão em `strict` no `pyrightconfig.json`, com 0 achados. Eram 14, todos corrigidos em poucos minutos: dois nomes privados importados fora do módulo (`load_env_settings` e `load_toml_settings` viraram públicos), `dict` sem parâmetros de tipo (`dict[str, Any]`, `dict[str, str | None]`), o mapa `AVAILABLE_PROVIDERS` tipado como `dict[str, type[TunnelProvider]]`, o acesso a `TunnelManager._provider` no `main.py` trocado por `TunnelManager.start_tunnel()` e o stub ausente do `socketio` com um `pyright: ignore` pontual. Custo por achado: baixo, cerca de 20 segundos cada, sem mudar comportamento. O resto do projeto em `strict` dá 3.615 achados: cerca de 2.400 em `tests/` (os maiores: crédito 351, estratégias 318, séries sintéticas 219, governo 213), cerca de 1.100 em `backend/features` e `backend/core` (importação de dados 200, estatísticas 130, realtime 45, análise técnica 70) e 100 em `scripts/`. Próximo passo, se quiser seguir: pastas sem pandas primeiro (`backend/features/government`, `credit`, `inbox`, `achievements`, `strategy`), uma por commit; `tests/` por último.

### F135 · arquivado em 2026-10-26

*Kanban:* Tipos mais rígidos no frontend · feature · ✅ Concluído

**F135 — Tipos mais rígidos no frontend.** Ligadas as três checagens, uma por commit: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes` e a regra `typescript/no-unnecessary-condition` do oxlint. Antes delas, o schema da API passou a marcar como obrigatório todo campo com valor padrão nas respostas (`json_schema_serialization_defaults_required`), então o tipo gerado do front deixou de oferecer campos opcionais à toa. Nas props dos componentes próprios, o opcional que recebe `undefined` escrito ficou como `prop?: T | undefined`; nas props de bibliotecas, o valor ausente sai por spread condicional.

### F92 · arquivado em 2026-10-31

*Kanban:* Noticiário da partida · feature · ✅ Concluído · atende N31 · decisões D7 · marco M15 · depende de F161 · dependência de F167, F93

**F92 — Noticiário da partida.** O noticiário (`features/newsroom/`) lê o pregão no tick e entrega manchetes ao jornal da partida pelo mesmo `news.publish` da política; sem LLM e sem internet, e a lista de regras vale para o futuro gerado e para a história real. Regra nova é só mais um item da lista em `Newsroom`. Economia: o Copom sobe ou baixa a SELIC (compara o nível anual com o do pregão anterior, com o tamanho e o novo nível), o IPCA do mês que fechou sai no primeiro pregão do mês seguinte (acima ou abaixo do anterior, com o acumulado em 12 meses) e o Ibovespa no recorde (no máximo um a cada 30 dias) ou na maior queda do ano (a partir de 2% no dia). Empresas: movimento forte no dia (acima de 5% contra o fechamento anterior, só ações, FIIs e BDRs) com a causa sorteada de um banco por setor e direção, e máxima de 52 semanas; cada regra põe no máximo 3 ativos por pregão, os de maior movimento, e a notícia sai depois do movimento, sem dar vantagem. A frase varia por sorteio com semente fixa na partida e no dia: o mesmo fato sai com a mesma frase. História: 14 marcos curados à mão em `history.py` (crise de 2008, Joesley Day, Covid-19, entre outros), que só saem em período real; um marco que cai no fim de semana sai no pregão seguinte. Os seis tipos entram no registro de tipos (seções Economia, Empresas e História, com os níveis padrão do board de Configurações do jornal) e a configuração ganha, nos tipos de empresas, o filtro "Só ativos da minha carteira": a manchete que não cita ativo da carteira do jogador fica de fora da janela, do cartão e do histórico dele. Fora: proventos anunciados (esperam a F22) e os marcadores no gráfico de preço (F167); "Copom manteve a SELIC" também fica de fora, porque as séries não guardam as datas das reuniões, só as mudanças.

### F106 · arquivado em 2026-10-31

*Kanban:* Governo & Política: medidas de gasto público · feature · ✅ Concluído · atende N34 · decisões D19, D14 · marco M19 · depende de F128, F107 · dependência de F97

**F106 — Governo & Política: medidas de gasto público.** As quatro medidas (`WELFARE_SPENDING`, `SERVANT_RAISE`, `RETIREE_RAISE`, `PUBLIC_WORKS`) seguem a fila, a votação e o prazo de 90 dias dos impostos; o gasto em vigor mora em `features/government/spending.py` e entra no orçamento (F128) como a fatia de cada categoria (auxílio, servidores, aposentadorias e obras, mais o resto do gasto, que não muda). O passo máximo por medida (0,5 ponto do PIB no auxílio e nas obras, 3 pontos nos reajustes) e o piso de 0% dos reajustes são validados em `government_book.py`. O efeito mora em `features/government/spending_effects.py`, função pura das medidas aprovadas, por isso a retomada de uma partida o reconstrói igual dos eventos (`tests/test_spending_effects.py`): nasce na vigência, sobe em linha reta por 6 meses e cai pela metade a cada 12; cada passo soma 0,25 ponto de IPCA no auxílio, 0,20 nos servidores, 0,25 nas aposentadorias e 0,15 nas obras, e o corte inverte o sinal. A SELIC reage com 1,5 vez a inflação a mais, o CDI sobe junto, e a bolsa cai 2,9% por ponto de SELIC ao longo do trimestre, mais nas ações de beta alto (fator em `price_impact.py`). A leitura do IPCA, da SELIC, do CDI e do Ibovespa passa por uma sobreposição em `repository.economic.get_history`, e a série guardada continua disponível para a linha tracejada do painel da economia. As obras somam 0,6 ponto de crescimento por passo.

No front: terceira opção «Gasto público» no diálogo de nova medida, em blocos; cartão «Gasto público» na aba Contas, abaixo de Impostos; coluna «Na inflação» e soma na fila; promessas com as quatro medidas; no painel da economia, a série guardada tracejada, o Ibovespa no lugar da dívida ÷ PIB no topo e o cartão «Efeitos das medidas de gasto». Reação por grupo: o auxílio avança Justiça social e recua Estabilidade, com o agrado direto de quem recebe.

Ficou de fora: a conferência de propor, votar e ver o efeito no app rodando: no banco de teste só a página da economia sem medidas foi vista, porque propor exige ganhar a eleição e virar presidente (cabe na partida guiada antes da release); a fase «cheio» (as fases são esperando valer, chegando, caindo e sumiu); estados de carregando e erro próprios do cartão de efeitos e da estimativa da medida (valem os da página); a frase «IPCA no pico de X para Y» na soma da fila; as dicas dos termos em coluna ao lado do diálogo (são tooltips). As demais diferenças do desenho estão na nota laranja da linha no canvas.

### F107 · arquivado em 2026-10-31

*Kanban:* Grupos de eleitores, com apoio e rejeição por partido · feature · ✅ Concluído · atende N34 · decisões D19 · marco M17 · dependência de F164

**F107 — Grupos de eleitores, com apoio e rejeição por partido.** Serve N34; a fundação do rework do governo, pelo modelo da D19. (1) **Seis grupos já na 3.1,** com um peso inicial no eleitorado: investidores 8%, empreendedores 12%, trabalhadores com carteira 35%, servidores 10%, aposentados 20% e quem depende de auxílio 15%. Cada grupo tem uma posição em cada valor (item 2) e lê três resultados do governo: a inflação contra a meta (pesa em todos, mais em aposentados, auxílio e carteira), a SELIC (alta agrada aposentados, porque a renda fixa rende mais, e irrita empreendedores e trabalhadores, porque o crédito encarece) e o Ibovespa (pesa para investidores e empreendedores). O emprego entra quando o orçamento trouxer o PIB (F128). Na 3.1, servidores e auxílio reagem à inflação, ao juro e ao ganho de capital taxado; as medidas próprias deles chegam com os gastos (F106). (2) **Seis valores,** que são as bandeiras e os eixos do radar: Mercado livre (imposto baixo na bolsa e na renda fixa), Justiça social (taxar o ganho de capital; auxílio na 3.2), Estabilidade (inflação na meta; conta pública na 3.2), Desenvolvimento (isentar setores; obras na 3.2), Proteção ao poupador (renda fixa e LCI/LCA isentas) e Serviço público (reajuste do servidor, que só ganha medida na 3.2). Cada tipo de medida tem uma tabela fixa dos valores que avança ou recua: cortar o imposto do day trade avança Mercado livre e recua Justiça social. (3) **Identidade do partido:** na fundação, o partido escolhe 3 valores; Mercado livre e Justiça social se excluem. Os valores dão a afinidade inicial com cada grupo, que é a proximidade entre o que o grupo quer e o perfil do partido; depois, o radar se move com as promessas, as medidas aprovadas e, na 3.2, os votos da bancada. A régua de promessa de 1 a 5 (`Party.promise`, `PROMISE_BANDS`, a régua em `measures.py`, `promise-ruler.tsx` e `promise-picker.tsx`) sai e dá lugar ao perfil por valor, com migration. Os partidos do computador nascem com 3 valores fixos cada, distintos entre si. (4) **Apoio e rejeição** de cada partido em cada grupo, de 0 a 100. O apoio sobe e desce com a campanha, as promessas e o governo. A rejeição sobe com promessa descumprida e com mês de governo reprovado pelo grupo, e não cai com o tempo: cai só com reparação, que é promessa cumprida ao grupo (cai muito), mês de governo do partido aprovado pelo grupo (cai pouco) e evento de campanha com o grupo (cai pouco, com um limite por campanha; é o caminho da oposição, que na 3.1 não vota nada). (5) **Voto:** em cada grupo, o saldo de cada partido é afinidade + campanha + promessas − rejeição; a fatia de cada partido no grupo é proporcional ao saldo positivo, e uma parte do grupo fica indecisa; o total é a soma dos grupos pelo peso. Substitui o `points` único de `Party` e o `intention` de `election.py`. (6) **Pesquisa com margem de erro:** a pesquisa mensal mostra a intenção de voto por grupo e no total com a margem ("48%, com margem de 3 pontos para mais ou para menos": o número real está entre 45% e 51%), sorteada pela semente da partida. A margem é uma regra da sala, na aba da expansão no lobby, ligada por padrão; desligada, a pesquisa mostra o número exato. **Protótipo:** os pesos dos grupos, a posição de cada grupo em cada valor, a tabela de medida para valor, quanto cada resultado mexe, o tamanho de cada reparação e a fatia de indecisos se calibram no protótipo de calibração dos grupos. **Gatilho:** depois do protótipo, com os números dele. **Canvas:** fundação do partido com a escolha dos 3 valores; radar do perfil do partido; apoio e rejeição do partido em cada grupo; pesquisa por grupo com a margem de erro; regra da margem na aba da expansão no lobby. **Decidido no canvas em 27 e 28/out:** (a) **Quem vê o quê:** apoio e rejeição exatos só do próprio partido (os filiados); dos adversários, só a pesquisa, com margem. O radar e as bandeiras de todos os partidos são públicos, inclusive os do computador. (b) **A margem cresce nos grupos menores,** porque poucos eleitores dão um número mais incerto: ±3 pontos no total, ±5 nos trabalhadores com carteira, ±7 nos aposentados e ±11 nos investidores (±7 quer dizer que 40% de intenção entre os aposentados está, de fato, entre 33% e 47%). (c) **Partido fundado antes da mudança:** o fundador escolhe as 3 bandeiras; até lá, o perfil é neutro. (d) **Eleitorado:** tabela e cartões são um interruptor no mesmo card, com os cartões por padrão. (e) **Onde mora:** a página Eleição tem as abas Corrida (pública: pesquisa, partidos, mandato e ranking) e Campanha do partido (só filiados: ações, eleitorado, histórico e meu partido); quem não é filiado vê só a Corrida, sem a barra de abas. **Calibrado no protótipo de 28/out** (`scripts/election_prototype.py`; 1.000 eleições por pergunta): (1) os pesos ficam como estão. (2) Posição de cada grupo, de −1 (rejeita) a +1 (quer), na ordem Mercado livre, Justiça social, Estabilidade, Desenvolvimento, Proteção ao poupador e Serviço público: investidores +1, −1, +0,5, +0,3, +0,5, −0,5; empreendedores +0,8, −0,5, +0,3, +1, 0, −0,5; trabalhadores com carteira −0,2, +0,5, +0,6, +0,5, +0,2, 0; servidores −0,6, +0,4, +0,3, 0, +0,2, +1; aposentados 0, +0,2, +1, −0,2, +1, +0,3; auxílio −0,8, +1, +0,5, +0,2, −0,3, +0,3. (3) Afinidade = 20 + 12 × a soma das posições do grupo nos 3 valores do partido, nunca abaixo de 0 (fica entre 0 e cerca de 48; Mercado livre, Estabilidade e Poupador dão 44 com os investidores). (4) Medida para valor, por passo (passo de referência entre parênteses), e o aumento é o inverso do corte: cortar o IR do ganho comum (5 pontos) Mercado +1, Justiça −1, Desenvolvimento +0,3; cortar o day trade (10 pontos) Mercado +1, Justiça −0,5; subir a isenção das vendas (R$ 20 mil) Mercado +0,5, Justiça −0,5, Poupador +0,5; cortar o IR da renda fixa (5 pontos) Mercado +0,5, Justiça −0,5, Poupador +1; taxar LCI e LCA (15%) Justiça +0,5, Desenvolvimento −0,3, Poupador −1; isentar setor Mercado +0,3, Justiça −0,5, Desenvolvimento +1; taxar setor (5 pontos) o inverso da isenção. A reação de um grupo à medida é a soma de posição × efeito, vezes os passos. (5) Indecisos: saldo fixo de 15 em cada grupo, que entra na divisão como um partido a mais (com dois partidos de saldo 30 e 25, 21% do grupo fica indeciso). As reparações estão nas notas da aprovação (mês aprovado), das ações (evento) e das promessas (cumprida). **Implementado em 28/out:** o modelo dos grupos mora num módulo próprio do backend (voto, apoio, afinidade e pesquisa com margem por grupo, com testes); o fundador escolhe 3 bandeiras ao fundar, e o partido antigo ganha o aviso para escolher; a eleição tem as abas Corrida e Campanha do partido, com o eleitorado em cartões ou tabela, os partidos na disputa com radar e a comparação com um grupo, e a pesquisa com a faixa da margem, empate técnico e indecisos; o lobby tem a chave da margem de erro, ligada por padrão. Fica para os cards seguintes: a rejeição segue em 0 até as promessas cobradas e a aprovação pelos grupos trazerem as causas.

### F120 · arquivado em 2026-10-31

*Kanban:* Repensar a evolução do patrimônio e a distribuição dos investimentos na carteira · feature · ✅ Concluído · atende N15

**F120 — Repensar a evolução do patrimônio e a distribuição dos investimentos na carteira.** Serve N15. A Carteira mostra a evolução do patrimônio e a distribuição em dois cards empilhados, pelo design aprovado no canvas. O gráfico traz o patrimônio de hoje e o ganho sobre o aportado no cabeçalho, o período (6M, 1A e Tudo, os períodos maiores que a partida ficam desligados) e dois modos: Ganho, com o aportado em cinza e verde ou vermelho entre as duas linhas, a dívida em faixa abaixo do zero e a meta da corrida; e Por classe, um painel por classe com a própria escala. O tooltip abre do lado que tem espaço e traz o patrimônio por classe, a dívida, o aportado e o ganho; o vazio, o carregando e o erro do histórico têm cada um o seu estado. A distribuição é um anel por classe com o caixa em cinza, a lista das classes, a dívida e o patrimônio no rodapé e os 8 maiores ativos de qualquer classe mais "Outros"; a fatia e a linha da classe se acendem juntas. Os gráficos parecidos (composição das Estatísticas e linha de desempenho) seguem o mesmo visual na migração da F72.

### F127 · arquivado em 2026-10-31

*Kanban:* Estratégias e bots operam cripto em fração · feature · ✅ Concluído · atende N4, N37 · decisões D3

**F127 — Estratégias e bots operam cripto em fração.** O contexto da estratégia ganhou a cotação com a classe fracionária e `affordable(ticker, dinheiro)`, que usa a mesma conta da boleta (módulo `variable_income/quantity.py`). Comprar e segurar, rebalanceamento, momentum, RSI, médias móveis e rompimento compram em fração (até oito casas) na cripto e em inteiro nas demais; `whole_shares` ganhou a variante fracionária. O texto do registro mostra a quantidade sem zeros à direita.

### F128 · arquivado em 2026-10-31

*Kanban:* Orçamento do governo, dívida pública e prêmio de risco · feature · ✅ Concluído · atende N34 · decisões D19, D14 · marco M19 · depende de F107 · dependência de F97, F165

**F128 — Orçamento do governo, dívida pública e prêmio de risco.** O orçamento mora em `features/government/budget.py` (receita pela alíquota com elasticidade, gasto, juros, resultado e dívida, calculados por mês a partir do estado da partida, sem tabela de estado) e o crescimento e o desemprego em `features/economy/growth.py`; `budget_panel.py` monta os DTOs. Receita de cada imposto = base × (alíquota ÷ referência)^(1 − elasticidade), mais a parte fixa; o resultado é o primário (receita − gasto) menos os juros da dívida (dívida × (SELIC + prêmio anterior)); a dívida sobe com o déficit e é diluída pelo PIB nominal (IPCA e crescimento). O prêmio de risco é 2 × (e^(0,02 × pontos acima de 50% do PIB) − 1) pontos, sem teto, e entra só nos títulos novos do Tesouro, gravado no ativo (`risk_premium`); o título comprado mantém a taxa. Crescimento: alvo de 2% − 0,4 × (juro real − 5%) + 5 × (Ibovespa em 12 meses − 5%), andando um quarto do caminho por mês; desemprego pela lei de Okun, entre 4% e 18%. A regra de sala "Conta inicial do governo" (Jogável ou Realista, `initial_account`) define a dívida e o déficit de partida (a realista usa a tabela anual do ano de início, e fora das tabelas vale o ano mais próximo). A aprovação e os eleitores leem o desemprego e o prêmio (`READINGS`). Rotas `GET /api/government/budget` e `/initial-account`, a prévia de medida e a fila com `budget_effect` e `queue_budget`, e o painel da economia com PIB, desemprego e dívida. Migration `c7f2a9d4b1e8` (coluna `risk_premium`) escrita à mão. Front: página Governo em abas Mandato, Contas e Congresso (`?tab=`), aba Contas com "A conta do país", "De onde vem a receita", "Dívida e prêmio de risco" e "Quem lê a conta"; bloco "Efeito no orçamento, estimado" no diálogo de medida; coluna "No orçamento" na fila; painel da economia com seis números e os cartões de crescimento, desemprego e dívida ÷ PIB; renda fixa com a faixa do prêmio, a etiqueta "inclui X de prêmio" e "comprado em <mês>, com prêmio de X"; "Conta inicial do governo" no lobby. Os testes com banco e a conferência da migration em Postgres ficaram para quando houver banco de teste. Diferenças do desenho estão na nota do canvas.

### F129 · arquivado em 2026-10-31

*Kanban:* Aprovação do governo pelos grupos de eleitores · feature · ✅ Concluído · atende N34 · decisões D19 · marco M17 · depende de F107

**F129 — Aprovação do governo pelos grupos de eleitores.** Serve N34; troca os fatores soltos de `approval.py` pelo modelo de grupos (D19, F107). (1) **Satisfação por grupo:** todo último dia útil do mês, os resultados (inflação contra a meta, SELIC e Ibovespa, pelo que cada grupo lê) e as medidas vigentes dão um alvo de 0 a 100 para cada grupo, e a satisfação anda um terço do caminho até ele: com alvo 70 e satisfação 40, fica 50, depois 57 e depois 61. O governo bom sobe até o alvo e para ali; o ruim desce até o alvo e para. Cada fator é simétrico em torno de um ponto neutro (o governo ganha tanto quanto perde), o que corrige a aprovação que só caía. (2) **Aprovação** é a média das satisfações, pesada pelo tamanho de cada grupo. (3) **Medidas:** o efeito de uma medida no alvo dos grupos é cheio quando ela passa a valer e cai pela metade em 6 meses, para quem gostou e para quem odiou; o rastro duradouro fica no radar do partido (F107). Substitui o corte que somava sem decair e o `FADE_DAYS` de 180 dias. (4) **Posse:** cada grupo começa satisfeito na proporção em que votou no presidente no turno que decidiu a eleição; quem ganhou com 54% começa perto de 54%. (5) **Memória:** todo mês, grupo com satisfação acima de 50 conta como mês aprovado (sobe o apoio ao partido do presidente e do vice e repara a rejeição, F107), e abaixo de 50 como mês reprovado (tira apoio e soma rejeição). O protótipo pode abrir uma faixa neutra no meio. (6) **Impeachment automático,** até o Congresso de bancadas (F153) passar a votá-lo: nenhum impeachment nos primeiros 12 meses do mandato; depois, cai quem fechar 6 meses seguidos abaixo de 25% (hoje são 3 meses, sem carência, em `approval.py` e `government_book.py:614`). **Protótipo:** o ponto neutro e a força de cada fator por grupo, o efeito de cada medida, o terço de passo, o piso de 25% e o quanto cada mês aprovado ou reprovado mexe em apoio e rejeição. **Gatilho:** depois da F107. **Canvas:** aprovação por grupo no card de aprovação, com o gráfico ao longo do mandato; alvo e direção de cada grupo (subindo ou caindo); aviso de risco de impeachment com a contagem de meses abaixo do piso e o fim da carência. **Decidido no canvas em 27 e 28/out:** (a) **Quem vê o quê:** a satisfação e o alvo de cada grupo são públicos e exatos para todos, porque decidem o impeachment; a contagem dos meses abaixo do piso também é pública no card, e o alerta vermelho e a pendência só aparecem para o presidente. (b) **Carência:** os meses abaixo do piso no 1º ano não contam; a contagem começa no 13º mês, então o impeachment mais cedo é no 18º. (c) **Faixa neutra de 45 a 55** no item 5: satisfação acima de 55 conta mês aprovado, abaixo de 45 conta mês reprovado, e entre as duas o mês não mexe em apoio nem em rejeição (com satisfação 52, o mês passa em branco). (d) **Tela:** aprovação por grupo no card de hoje, com a linha Geral no topo e o grupo selecionável: clicar num grupo troca o gráfico para a aprovação dele. **Calibrado no protótipo de 28/out** (1.000 mandatos por cenário): alvo = 50 + inflação + SELIC + Ibovespa + medidas, entre 0 e 100. Inflação, por ponto abaixo de meta + 1,5 (até 5 pontos para cada lado): investidores 2, empreendedores 2, carteira 3,5, servidores 3, aposentados 4, auxílio 4. SELIC, por ponto acima de 10% (até 6): investidores +0,5, empreendedores −2, carteira −1,5, servidores 0, aposentados +1,5, auxílio −0,5. Ibovespa, por 10% de alta acima de 5% em 12 meses (até 3 passos): investidores 8, empreendedores 4, carteira 1, aposentados 1, servidores e auxílio 0. Medida: 6 × passos × reação do grupo, meia-vida de 6 meses. O terço de passo, a faixa de 45 a 55, o piso de 25%, os 6 meses e a carência de 12 ficam. Mês aprovado: +1 de apoio ao partido do presidente (cai pela metade em 3 meses, como o de campanha) e −0,25 de rejeição; reprovado: −1 de apoio e +0,5 de rejeição. Resultado: governo bom termina com mediana de 57% (8 em 10 entre 51% e 63%), médio 51%, ruim 28%; impeachment em 0 de 1.000 no bom e no médio e em 337 de 1.000 no ruim, por volta do 31º mês.

### F130 · arquivado em 2026-10-31

*Kanban:* Ações de campanha: a eleição deixa de ser só dinheiro · feature · ✅ Concluído · atende N34 · decisões D19 · marco M17 · depende de F107

**F130 — Ações de campanha: a eleição deixa de ser só dinheiro.** Serve N34; a campanha passa a ter escolhas e sorte, sobre o modelo de grupos (D19, F107). (1) **Verba mensal de base:** a contribuição de cada filiado continua sendo cobrada no 1º dia útil de cada mês da campanha e vira apoio espalhado por todos os grupos pelo peso de cada um, com retorno decrescente (hoje é a raiz quadrada ÷ 64 num eleitorado de 100). A divisão da verba entre a campanha presidencial e a do Congresso chega com a F153. (2) **Ações avulsas:** qualquer filiado dispara uma ação e paga na hora, do caixa da própria carteira, como na doação; o partido não tem caixa. O preço de cada ação é fixo em reais e segue a chave "corrigir pela inflação" da partida: ligada, sobe pelo IPCA a cada aniversário, como o salário e a meta (o fator sai de `life_budget.py` para um lugar compartilhado). (3) **As quatro ações e o dado:** cada ação rola um d20, sorteado pela semente da partida e mostrado na tela. A tabela base: 1, desastre, perde o dobro do ganho normal; 2 a 6, fraco, metade; 7 a 14, normal; 15 a 19, bom, 1,5 vez; 20, viralizou, 3 vezes. **TV** (cara, todos os grupos pelo peso) rola com vantagem: dois dados, vale o maior, então o desastre sai 1 vez em 400. **Evento com um grupo** (preço médio) rola um d20 normal e também repara um pouco da rejeição do partido naquele grupo, até um limite por campanha (F107). **Comício** (barato, um grupo) rola normal com os extremos dobrados: o desastre perde 4 vezes o ganho e o viral rende 6. **Ataque ao rival** (preço médio, um grupo e um partido rival): na faixa normal, tira do rival o ganho normal naquele grupo; no 1, o tiro sai pela culatra: o grupo passa a rejeitar quem atacou, em 2 vezes o ganho normal (+10 de rejeição no exemplo de ganho normal 5, confirmado em 28/out), e o apoio de quem atacou e o do rival não mudam. Nas outras ações o desastre só tira apoio, sem somar rejeição. (4) **Retorno decrescente:** a mesma ação no mesmo grupo rende metade a cada repetição no mês (100%, 50%, 25%) e zera no mês seguinte; espalhar entre grupos rende mais do que insistir num só. (5) **Duração:** todo apoio de campanha, da verba e das ações, cai pela metade em 3 meses; no dia da eleição pesam sobretudo os últimos meses, o que abre espaço para a virada. Afinidade e promessas não caem com isso. (6) **Partidos do computador:** a verba segue a média dos partidos de jogadores vezes 0,5, 1 ou 1,5 pela dificuldade, gasta por regra: eventos nos grupos de maior afinidade e TV quando a verba cobre o preço; atacam só na dificuldade difícil. (7) **Notícia:** desastre e viral saem no jornal com uma manchete ("Candidato se envolve em polêmica no comício com aposentados"), assim como a abertura da campanha e o fechamento das chapas, quando o jornal (F161) existir. **Protótipo:** o preço de cada ação, o ganho normal de cada uma, a curva da verba de base e se o dado mexe o bastante para virar uma eleição sem decidir sozinho. **Gatilho:** depois da F107. Depois, ações por região com o mapa (F164). **Canvas:** painel de ações da campanha (ação, grupo, rival, preço e quantas vezes já foi feita no mês); rolagem do d20 com o resultado e o efeito no grupo; histórico de ações do partido na campanha; manchete de desastre e de viral no jornal. **Decidido no canvas em 27 e 28/out:** (a) **Quem vê o quê:** só o próprio partido vê as suas ações, o dado e o efeito; os outros percebem pela pesquisa e pelo jornal. Todo ataque sai no jornal, e não só o desastre e o viral; o atacado vê o efeito no histórico, sem o dado. (b) **Retorno decrescente por partido:** o 2º evento com aposentados no mês rende 50%, seja de qual filiado for. (c) **Sem limite de ações:** o preço e o retorno decrescente bastam. As ações valem até a véspera do 1º turno; entre os turnos, valem as regras do 2º turno (F151). (d) **Reparação:** o desastre não repara rejeição; as outras faixas reparam. (e) **Ataque:** fraco, normal, bom e viral tiram do rival 0,5, 1, 1,5 e 3 vezes o ganho normal (2,5, 5, 7,5 e 15 no exemplo de ganho normal 5); os valores em pontos seguem exemplos até o protótipo. (f) **Tela:** as ações moram na aba Campanha do partido da página Eleição, em passos que mudam com a ação (TV 1 etapa, comício 2, ataque 3), com o resumo do dado sempre à vista. O diálogo do dado mostra a tabela de faixas antes de pagar, sem a trilha de 1 a 20, e o número tirado aparece dentro do hexágono. **Calibrado no protótipo de 28/out** (verba de referência de R$ 10 mil por mês por partido; 1.000 eleições por pergunta): a verba de base fica na curva de hoje, raiz de R$ ÷ 64 pontos por mês em cada grupo. TV R$ 6.000, ganho normal 0,75 em todos os grupos; evento R$ 2.500, ganho normal 1,5 e repara 1 de rejeição, até 6 por campanha no grupo; comício R$ 800, ganho normal 0,5; ataque R$ 2.500, tira 1,5 do rival (no 1, +3 de rejeição para quem atacou). Os ganhos de 5 dos exemplos deixavam o dinheiro e o dado fortes demais (2× de verba vencia 78% e o dado trocava o vencedor em 23%, em 100 eleições). Com os calibrados: o mais rico com 2× a verba do segundo vence 62% (1,5× 51%, 5× 93%, 10× 99%); trocar só a semente do dado muda o vencedor em 8,5%; o líder da pesquisa 3 meses antes do 1º turno perde em 20,5%.
 **Entregue:** a aba Campanha da página Eleição ganhou o cartão de ações (quatro ações, passos por ação, resumo do dado), o diálogo do d20 com a tabela de faixas, as últimas ações do partido, a verba de base e o histórico com filtros; o dado, o retorno decrescente, o decaimento e os efeitos vivem no registro de eventos do governo. **Fica para o jornal (F161):** a manchete de desastre e de viral, que hoje aparece só no diálogo do dado e no aviso em tempo real.

### F143 · arquivado em 2026-10-31

*Kanban:* Preparação de cada jogador no lobby · feature · ✅ Concluído · atende N39, N34 · decisões D19

**F143 — Preparação de cada jogador no lobby.** Serve N39 e N34. O lobby prepara a partida pelas mãos do host; o que é de cada jogador só se fazia depois do início, com o relógio andando. Agora cada jogador tem o card "Minha preparação", com a expansão Governo & Política ligada numa partida nova. **Meu partido:** a identidade do partido (nome, sigla, cor e as 3 bandeiras) fica salva no perfil, no molde dos presets do host; o histórico do partido (D19) recomeça a cada partida. **O card:** fundar o Meu partido (com candidato e vice), entrar no partido que outro jogador preparou ou nada; o convidado para vice aceita ou recusa no próprio card. **Aplicação:** a preparação vive em memória na sala e vira um evento do livro do governo ao iniciar, então sobrevive a salvar e retomar antes da campanha; na abertura da campanha o partido nasce com contribuição zero, os filiados entram, a chapa é montada e o vice aceito vale. **Conflitos:** sigla, nome ou cor repetidos entre preparados, ou com os partidos do computador, avisam no lobby e bloqueiam o Iniciar do host. **Padrões:** quem não está na sala quando a partida começa não tem a preparação aplicada; o vice vale só para a partida; bots não têm preparação; com partida salva selecionada ou a expansão desligada o card fica travado.

### F151 · arquivado em 2026-10-31

*Kanban:* Segundo turno com disputa · feature · ✅ Concluído · atende N34 · decisões D19 · marco M17 · depende de F130, F152

**F151 — Segundo turno com disputa.** Serve N34. No playtest, o 2º turno repetiu o 1º sem chance de virada: entre os turnos não havia cobrança, os votos dos eliminados iam inteiros para o finalista de promessa mais próxima (`runoff` em `election.py`) e o único movimento era a doação de quem foi eliminado. (1) **Transferência grupo a grupo:** no dia seguinte ao 1º turno, os votos de cada eliminado se dividem, em cada grupo, pela afinidade do grupo com cada finalista (D19, F107). Uma parte fica indecisa, e essa parte cresce quando o grupo gosta pouco dos dois: aposentados com afinidade baixa com ambos deixam metade dos votos do eliminado indecisa, e investidores próximos de um finalista transferem 90%. (2) **Declaração de apoio:** o líder do partido eliminado declara apoio a um finalista ou neutralidade. Os grupos que confiam no eliminado (afinidade alta e rejeição baixa) seguem a indicação com parte dos votos indecisos. O partido do computador eliminado declara por regra, para o finalista de valores mais próximos. A declaração sai no jornal. A doação a um finalista continua. (3) **Campanha de 2º turno:** as ações avulsas (F130) valem entre os turnos, cada finalista pode fazer uma contribuição única de 2º turno, paga na hora e convertida como a verba mensal, e pode acrescentar 1 promessa (até 4 no total, F152); retirar promessa não é permitido. (4) **No dia do 2º turno,** os indecisos que sobraram se abstêm, e o vencedor sai dos votos válidos. A duração de 21 dias fica; volta à mesa se, jogando, ficar curta para a virada. O debate sorteado fica de fora. **Protótipo:** a curva da fração indecisa pela afinidade, quanto do apoio declarado os grupos seguem e se uma virada acontece numa fração razoável das eleições. **Gatilho:** depois da F130 e da F152. **Canvas:** resultado do 1º turno com a transferência por grupo (quanto foi para cada finalista e quanto ficou indeciso); painel do 2º turno com os indecisos por grupo, as ações, a contribuição única e a promessa extra; declaração de apoio do eliminado; resultado do 2º turno com a abstenção. **Decidido no canvas em 27 e 28/out:** (a) **Quem vê o quê:** a transferência grupo a grupo é pública como pesquisa, com a margem de cada grupo; o número exato só sai no resultado do 2º turno. (b) **Declaração:** o líder do eliminado declara uma vez, até a véspera, sem volta; sem declarar, conta como neutro. Quanto mais tarde, menos indecisos sobram para seguir. (c) **Contribuição de 2º turno:** uma por filiado do finalista; a soma vira apoio pela raiz, como a verba mensal (dobrar o dinheiro não dobra o apoio). (d) **Ações no 2º turno:** o ganho de uma ação sai primeiro dos indecisos do grupo; quando eles acabam, tira do rival. No ataque, o que o rival perde vira indeciso no grupo: os dois disputam, e quem sobrar no dia do 2º turno não vota. A repetição de ação no grupo zera no dia seguinte ao 1º turno, e tudo volta a render 100%. (e) **Pesquisa semanal entre os turnos,** porque a mensal só sairia depois da votação. (f) **Tela:** o 2º turno é um estado da página Eleição, nas abas Corrida e Campanha do partido, e não tem painel próprio (no lugar do painel do 2º turno da linha Canvas). **Calibrado no protótipo de 28/out:** a fração que fica indecisa na transferência é 1 ÷ (1 + (afinidade somada com os dois finalistas, descontada a rejeição, ÷ 20)²): somada 20 deixa metade indecisa, 60 deixa 1 em 10. A declaração leva até 50% dos indecisos vindos do eliminado, vezes a confiança no eliminado ((afinidade − rejeição) ÷ 50, entre 0 e 1). A contribuição única de 2º turno entra pela raiz da verba de base. Em 994 eleições com 2º turno, o 1º colocado do 1º turno perdeu o 2º em 15%, com abstenção média de 13%. Afrouxar a transferência (metade indecisa só com afinidade somada 30) não subiu a virada e subiu o peso do dado para 12%. **Entregue:** entre os turnos, os votos de cada partido eliminado se dividem em cada grupo de eleitores entre os dois finalistas e os indecisos (a fração indecisa é 1 dividido por 1 mais o quadrado de, afinidade somada com os dois finalistas descontada a rejeição, dividida por 20), na pesquisa semanal do 2º turno, pública e com a margem de cada grupo, a partir do dia seguinte ao 1º turno. O líder do eliminado declara apoio a um finalista ou neutralidade, uma vez e sem volta, e os grupos seguem com até metade dos indecisos vindos do eliminado, vezes a confiança no partido; o eliminado do computador declara pelos valores mais próximos. Os finalistas fazem as ações avulsas com o dado, em que o ganho sai primeiro dos indecisos do grupo e depois do rival, cada filiado de finalista faz uma contribuição única convertida pela raiz como a verba mensal, e a chapa acrescenta promessas até 4, sem retirar; o finalista do computador contribui com metade da verba e faz um evento por semana. No dia do 2º turno os indecisos que sobraram se abstêm e o vencedor sai dos votos dados. A tela é um estado da página Eleição: a aba Corrida traz a pesquisa e as tabelas de para onde foram os votos, a aba Campanha traz as ações com os indecisos, e o resultado do 2º turno mostra a votação por grupo e quem não votou. Os eventos novos entram no estado político por migração, e a doação a um finalista passa a somar na disputa. **Ficou de fora:** a queda do ganho do 2º turno com o tempo, o gráfico de linha do histórico da pesquisa semanal, a curva "quanto fica indeciso", o cartão "como o partido virou" e as manchetes do jornal (esperam o jornal); a transferência e os indecisos da campanha aparecem exatos, sem a margem da pesquisa. **Decidido na implementação:** o líder do partido é o fundador; a contribuição única reaproveita o tipo de caixa da doação de campanha.

### F152 · arquivado em 2026-10-31

*Kanban:* Promessas de campanha cobradas no mandato · feature · ✅ Concluído · atende N34 · decisões D19 · marco M17 · depende de F107

**F152 — Promessas de campanha cobradas no mandato.** Serve N34; substitui a régua de promessa por faixas, pelo modelo de grupos (D19, F107). (1) **O que se promete:** a chapa promete até 3 medidas da lista das que o governo pode propor: as de imposto, que já existem, e as de gasto quando a F106 chegar, na 3.2. Medida com valor leva um alvo ("day trade a 10%", hoje em 20%); medida de setor é sim ou não ("isentar o setor elétrico"). A promessa aparece no jornal ("Fulano prometeu isentar o setor elétrico"), na pesquisa, no resultado e na tela do governo, e move o radar do partido nos valores da medida. (2) **Na campanha:** a promessa rende apoio nos grupos que querem a medida e tira dos que não querem, na medida da posição de cada grupo no valor; quanto maior o passo prometido, mais rende e mais pesa se falhar. Num grupo, ela rende multiplicada por (1 − rejeição ÷ 100): com 40 de rejeição entre os aposentados, a promessa feita a eles rende 60%. Quem traiu promete de novo e rende menos onde traiu. (3) **No mandato:** no fim do mandato vale o que estiver em vigor. Chegou ao alvo, cumprida; parte do caminho, cumprida na proporção (de 20% para 15% numa promessa de 10% é metade); nada, descumprida. Cumprida sobe a lealdade e repara a rejeição dos grupos que queriam a medida (F107); descumprida soma rejeição neles, na mesma proporção. A tela do governo mostra cada promessa como cumprida, em andamento (com a fração do caminho) ou descumprida. (4) **Impeachment:** o vice que assume herda as promessas da chapa e é cobrado no fim do mandato; sem vice, o mandato acaba no impeachment e o que não foi cumprido vira rejeição. A cobrança fica sempre com o partido da chapa. (5) Os partidos do computador prometem por regra, com medidas dos próprios valores. **Protótipo:** quanto a promessa rende por grupo e por tamanho do passo, e quanto vale a lealdade e a rejeição de uma promessa cumprida ou quebrada. **Gatilho:** depois da F107. **Canvas:** escolha das promessas na chapa (medida, alvo e o rendimento esperado em cada grupo, já descontado pela rejeição); promessas da chapa na pesquisa e no resultado; promessas na tela do governo com o estado de cada uma; balanço do fim do mandato, com o que cada promessa deixou de lealdade e de rejeição em cada grupo. **Decidido no canvas em 27/out:** (a) **Desde o anúncio:** a promessa rende desde o anúncio. Depois dele, trocar, retirar ou baixar o alvo soma rejeição em quem queria; acrescentar até 3 e subir o alvo não custam. (b) **Cumprida soma afinidade,** a parte do apoio que não cai: é o que o item 3 chama de lealdade, sem nenhum número novo por grupo. (c) **Direção contrária pesa mais que não fazer nada:** de 20% para 25% numa promessa de 10% o governo andou meio caminho para trás (−50% do caminho), e a rejeição sai 1,5 vez a cheia. (d) **Reeleição:** com as chapas fechadas, metade do efeito do que estiver em vigor já pesa no voto; o balanço de 31 dez fecha a outra metade. (e) **Quem perdeu:** as promessas de quem perdeu ficam no histórico do partido, sem efeito. (f) **Tela:** a escolha é um diálogo, uma promessa por vez. **Calibrado no protótipo de 28/out:** a promessa rende 4 × passos × reação do grupo à medida, vezes (1 − rejeição ÷ 100) onde rende. Cumprida soma 3 de afinidade e repara 8 de rejeição por passo e unidade de reação, nos grupos que queriam, na proporção do caminho; descumprida soma 8 de rejeição, e na direção contrária 1,5 vez. Em 1.000 eleições seguintes com 2 promessas de 1 passo e verba igual: quem não prometeu vence 35%; cumpriu, 41% (49% com o balanço inteiro); metade do caminho, 33%; nada, 22% (10%); o contrário, 17% (4,5%). Trair custa mais do que cumprir rende, de propósito.
 **Entregue:** a chapa promete até 3 medidas num diálogo da aba Campanha do partido (uma por vez: medida, alvo com controle deslizante e o "hoje", valores que a medida move, tabela por grupo com o rendimento já descontado pela rejeição e o que soma se descumprir, total pelo peso dos grupos e o custo de voltar atrás antes do clique); a lista vale desde o anúncio e trava quando as chapas fecham. A promessa aparece como selo, com o dia do anúncio, nos perfis dos partidos (inclusive o histórico das eleições que passaram) e em "Seu partido"; os partidos do computador prometem por regra, até 2 medidas dos próprios valores, e não são cobrados. No Governo, o cartão das promessas mostra cada uma como cumprida, em andamento (com a fração do caminho), sem andar ou na direção contrária, a última votação que conta, o "se o mandato acabasse hoje" (só para os filiados) e o aviso de que metade já pesa na reeleição; os impostos ganham a etiqueta "prometido" e a fila, "cumpre a promessa". O balanço sai em 31 de dezembro (ou no impeachment sem vice; o vice herda as promessas) e fica num diálogo com o estado de cada promessa para a sala e a matriz de afinidade e rejeição por grupo só para os filiados; o aviso em tempo real abre o balanço. Tudo vive no registro de eventos do governo e se reconstrói no replay. **Escolhas:** o radar do partido não se move no anúncio (o diálogo mostra quais valores a medida avança ou recua, e o radar se move quando a medida é aprovada, como já era); a metade que pesa na reeleição é creditada uma vez, no primeiro dia depois de as chapas fecharem, e o balanço de 31 dez soma só o que falta; a promessa de setor é só a isenção; voltar atrás custa metade da rejeição de descumprir. **Fica para o jornal (F161):** as manchetes do anúncio, da volta atrás e da cobrança, que hoje aparecem só como aviso em tempo real. Promessas de gasto chegam com a F106.

### F153 · arquivado em 2026-10-31

*Kanban:* Congresso eleito, com bancadas orientadas pelo líder · feature · ✅ Concluído · atende N34 · decisões D19 · marco M19 · depende de F107, F130

**F153 — Congresso eleito, com bancadas orientadas pelo líder.** Serve N34. Hoje o Congresso é um sorteio: cada medida passa se um número de 0 a 100 sai abaixo da aprovação (`congress.py`). (1) **Casa de 101 cadeiras,** uma só (sem Senado), eleita junto com o presidente e mostrada como um hemiciclo de bolinhas na cor de cada partido. A medida passa com 51 votos Sim. A casa é eleita no 1º turno, e antes da 1ª eleição as 101 cadeiras são dos três partidos do computador, pelo eleitorado inicial; o partido de jogador entra na 1ª eleição que disputar. (2) **Eleição própria:** os votos de Congresso saem do mesmo modelo de grupos (D19, F107), pesando mais a afinidade de longo prazo e o histórico do partido do que a campanha, e com a verba de Congresso que o partido separou da presidencial: a contribuição mensal ganha a divisão entre as duas campanhas (F130), e cada filiado divide a própria contribuição entre a presidência e o Congresso. Os votos viram cadeiras de forma proporcional, com barreira de 5% (quem fica abaixo não elege ninguém), pelo método D'Hondt: os votos de cada partido são divididos por 1, 2, 3 e assim por diante, e as maiores divisões levam as cadeiras; quem tem 30% dos votos leva cerca de 31 cadeiras. Um partido com histórico bom e pouco dinheiro elege bancada sem ganhar a presidência, e o presidente pode governar com a oposição em maioria. (3) **Partidos do computador permanentes:** os três existem sempre na casa, com perfil próprio por grupo e valores fixos, mesmo quando não lançam candidato; um deles faz o papel do "centrão", que vende apoio (F154): a UPR. (4) **Líder orienta a bancada:** o líder é o fundador (se ele sair, o filiado mais antigo). Em cada medida, ele define o voto da bancada (Sim ou Não); uma orientação padrão vale quando ele não escolhe: uma regra Sim ou Não por valor, que só o líder muda e que nasce com Sim nos três valores do partido; a medida que puxa para mais de um valor segue o que ela puxa mais. A votação sem orientação vira pendência no jornal (F161). Quem perdeu a presidência continua jogando. Os partidos do computador orientam pelos próprios valores. A orientação de cada bancada é pública assim que o líder escolhe, e a fila mostra o placar previsto em faixa, do Sim com todos os que podem desobedecer votando contra até o Sim sem nenhum. O voto da bancada move o perfil do partido, como aprovar uma medida. (5) **Desobediência:** quanto mais a medida contraria os grupos que votaram no partido, mais deputados votam contra a orientação, até um terço da bancada, num sorteio pela semente da partida. (6) **Impeachment votado:** a régua da F129 (sem impeachment nos primeiros 12 meses, depois 6 meses seguidos abaixo de 25%) deixa de derrubar sozinha e passa a abrir o pedido; o pedido abre no 6º mês seguido abaixo de 25% e a casa vota no dia de votação do mês seguinte; o presidente cai com 68 das 101 cadeiras, dois terços como no Brasil, e sem os 68 a contagem recomeça do zero. Depois do impeachment, assume o vice; sem vice, governa o partido do computador com mais cadeiras, propondo medidas pelos grupos dele. No impeachment, a orientação padrão é pelos eleitores: Sim quando a satisfação deles com o governo está abaixo de 25%, e os partidos do computador seguem a mesma regra. Filiados como deputados individuais, com salário e eleição por estado, ficam para depois, se a bancada se mostrar divertida. **Protótipo:** quanto a eleição de Congresso pesa histórico contra campanha, e a curva da desobediência. **Gatilho:** depois da F107 e da F130. **Canvas:** a aba Congresso do Governo, pública para toda a sala, com o hemiciclo da casa, com a maioria e os dois terços marcados; resultado da eleição do Congresso (cadeiras de cada partido, ganhas e perdidas); votação de uma medida, com a orientação de cada bancada, o placar e quem desobedeceu; orientação padrão por valor na tela do partido; divisão da verba entre presidência e Congresso no diálogo de contribuição; votação do impeachment, com o pedido aberto no topo do Governo e da casa; no resultado do 1º turno, a casa eleita ao lado da presidência, com o aviso de quem ficou abaixo de 5% e a explicação de como os votos viram cadeiras, e a pesquisa com a aba Congresso e as cadeiras previstas; na votação, o líder vê antes de escolher o placar, a desobediência na própria bancada e o movimento do perfil, e depois o placar real com quem votou contra e a causa. **Calibrado no protótipo de 29/out** (1.000 partidas sintéticas com os 3 partidos do computador e 1 ou 2 de jogador, verba de Congresso entre 20% e 50% da total): (1) força de cada partido na casa, por grupo = afinidade (a mesma da presidência) + 1,5 × (lealdade − rejeição) + 0,5 × apoio da campanha de Congresso; votos = força ÷ (indecisos + soma das forças), pesados pelos grupos; D'Hondt com barreira de 5%. O histórico vale mais que a verba: com +3 de lealdade em todos os grupos, o partido elege 26 cadeiras, contra 25 com o dobro da verba e 24 na referência; com pouca verba e histórico bom, ainda 26; com +5 de rejeição, 19. O presidente tem em mediana 26% dos votos e 27 cadeiras (8 em 10 entre 22 e 32), com correlação 0,68 entre votos e cadeiras; nenhum partido elegeu maioria sozinho, e a oposição tem maioria em 24% de 1.000 mandatos. (2) Desobediência: contrariedade = quanto os eleitores da bancada querem o voto oposto ao orientado (a reação deles à medida, pesada pela composição da bancada, na escala das posições); fração que vota contra = 1/3 × contrariedade, cheia em 1, sorteada deputado a deputado. Média de 2,5 deputados contra a orientação por votação. (3) A orientação padrão fica como está. Sem acordo, passam 71% de 5.995 propostas do presidente: 29% de 1.457 com a oposição em maioria e 84% de 4.538 sem ela. (4) Impeachment votado: a contrariedade no pedido é (25 − satisfação dos eleitores) ÷ 25. O governo ruim cai em 78% de 1.000 mandatos, contra 91% pela régua automática; bom, médio e fraco nunca caem.

### F154 · arquivado em 2026-10-31

*Kanban:* Negociar apoio com as bancadas, por emendas · feature · ✅ Concluído · atende N34 · decisões D19 · marco M19 · depende de F153, F128

**F154 — Negociar apoio com as bancadas, por emendas.** Serve N34. Com o Congresso de bancadas (F153), o governo monta maioria pagando emendas: verba do orçamento (F128) destinada à base do partido aliado, que entra como gasto e agrada os grupos desse partido (D19). (1) **Apoio por prazo:** o aliado entra na base por 6 meses, renováveis, e o líder dele orienta Sim em tudo o que o governo propuser, em troca de uma emenda mensal. A desobediência da bancada (F153) continua valendo. Um mês antes do fim, o governo recebe o aviso para propor de novo, pelo preço do dia; sem proposta, o acordo acaba sem quebra. O acordo vale até a posse do novo Congresso e acaba ali sem quebra. O aliado de jogador ganha só o apoio dos grupos dele: nenhum dinheiro entra no caixa de ninguém. (2) **Preço por cadeira:** cada cadeira custa uma fração fixa do PIB, cobrada por mês (valor inicial: 0,01% do PIB por ano por cadeira, a confirmar no protótipo), e o centrão cobra 1,5 vez isso. O partido de jogador recebe a proposta num aviso de aceitar ou recusar, no mesmo molde do convite de vice (F145), com o valor e o prazo; ele tem 15 dias para responder, e sem resposta conta como recusa. O partido do computador responde pelo perfil: o centrão aceita quase sempre, e os outros só quando os valores do governo combinam com os deles, no pregão seguinte. A tela mostra a previsão em palavras (deve aceitar, deve recusar, quase sempre aceita), sem número. Depois de uma recusa, nova proposta ao mesmo partido só em 30 dias. Com um pedido de impeachment aberto, nenhum acordo novo até o resultado; os que existem seguem valendo. (3) **Quebra:** se o governo para de pagar, os grupos do aliado, que recebiam a emenda, somam rejeição ao partido do presidente; se o aliado orienta Não durante o prazo, os grupos do governo somam rejeição ao aliado. Nos dois casos o acordo acaba e sai no jornal (F161). Romper é um botão nos dois lados (o governo rompe, o aliado de jogador sai da base), com o custo e a base que sobra à vista antes do clique: é a mesma quebra de parar de pagar ou de orientar Não. Valores iniciais: +8 de rejeição na quebra e cerca de +1 de apoio por mês de acordo, a confirmar no protótipo. Acordos, valores e prazos são públicos, como o orçamento; quem não governa os vê sem os botões. Como a rejeição só cai com reparação (F107), trair a base cobra na eleição seguinte. **Protótipo:** o preço por cadeira e o tamanho da rejeição na quebra. **Gatilho:** depois da F153 e da F128. **Canvas:** proposta de acordo do governo clicando no hemiciclo, que é o seletor (cheia: na base; anel: entra com a proposta; clara: fora), com o partido escolhido, o preço e os efeitos, a descrição e a dica de emenda, o custo de romper antes de propor e o botão com o valor; aviso de proposta para o partido de jogador; a base do governo no hemiciclo, num cartão Base no Congresso entre o cabeçalho e o orçamento (folga sobre a maioria, total das emendas, desobediência e a tabela dos acordos com prazo e como orientou), e as emendas no orçamento como linha própria na conta do mês; aviso e manchete de quebra de acordo. **Calibrado no protótipo de 29/out** (1.000 partidas): (1) preço por cadeira 0,005% do PIB por ano, metade do valor inicial, e o centrão cobra 1,5 vez isso. A base mais barata até 51 cadeiras mais 5 de folga sai em mediana por 0,20% do PIB por ano (8 em 10 entre 0,13% e 0,29%), contra 0,33% de uma medida de gasto média; em 9% de 1.000 partidas os partidos que aceitam não somam 51. Com a base, passam 99% das propostas, inclusive com a oposição em maioria. (2) No protótipo, o partido do computador aceita com ao menos 2 bandeiras em comum com o governo, o centrão sempre, e o de jogador metade das vezes. (3) A emenda entra como gasto e não soma inflação. (4) Apoio do acordo +1 por mês nos grupos do aliado, que cai pela metade em 3 meses como o de campanha e se estabiliza perto de +4,8. (5) Quebra: +8 de rejeição, cheia no grupo em que o aliado é mais forte e proporcional nos outros. Na eleição seguinte, com verbas iguais, o partido do presidente cai de 24,5% para 23,1% dos votos no 1º turno, e a chance de vencer de 67% para 32% de 1.000.

**Entregue:** o card Base no Congresso na aba Contas do Governo (hemiciclo da base, folga sobre a maioria, total das emendas, desobediência e a tabela dos acordos com prazo e como a bancada orientou, pública, com os botões só para quem governa), o diálogo Negociar apoio com o hemiciclo como seletor (cheia, anel, clara), a previsão em palavras, o custo na dívida e na base antes de propor, o convite ao líder do partido de jogador (abre sozinho em qualquer página e fica como pendência e aviso fixo), a resposta do computador no pregão seguinte, o prazo de 15 dias e a espera de 30 dias depois da recusa, o preço de 0,005% do PIB por ano por cadeira (centrão 1,5 vez), o acordo de 6 meses que acaba sem quebra na posse do novo Congresso, o aviso de renovação um mês antes, a quebra nos dois lados com o custo à vista (+8 de rejeição pelos grupos mais fortes, cheia no mais forte), o selo de acordo e a confirmação de orientar Não na votação, a linha de emendas na conta do mês, as manchetes e os avisos de resposta, quebra e fim. Os acordos são eventos do estado político, refeitos na retomada, e a emenda do mês é gasto avaliado pelo dia anterior, para o fechamento do orçamento ser o mesmo ao vivo e na retomada. **Conferência:** pytest (36 testes novos), vitest e o check completo; a migration subiu no banco de teste e o app iniciou, mas a tela da base não foi conferida rodando porque ela só aparece depois da primeira posse.

### F160 · arquivado em 2026-10-31

*Kanban:* Imprevistos no fim da partida de independência · feature · ✅ Concluído · atende N15

**F160 — Imprevistos no fim da partida de independência.** Serve N15. O fim da partida no modo viver de renda ficou sem a frase "passou por N imprevistos", porque o relatório da partida não tinha esse número. Implementado: o backend conta os imprevistos de cada jogador a partir dos eventos de caixa da partida (a demissão tem categoria própria no histórico e fica fora da conta) e manda o total no campo `unexpected_count` de cada jogador do relatório de visão geral; `pnpm openapi` regenerou o tipo. O topo do fim de partida (`match-result/match-hero.tsx`) mostra "Você passou por N imprevistos" na partida de viver de renda com imprevistos ligados (quem só assiste vê a frase do líder). Teste: a contagem por jogador sobre eventos gravados no banco e o campo no ranking.

### F161 · arquivado em 2026-10-31

*Kanban:* Jornal da partida: notificações configuráveis por tipo · feature · ✅ Concluído · atende N31, N32 · marco M15

**F161 — Jornal da partida: notificações configuráveis por tipo.** Serve N31 e N32; retrabalho da F91. A caixa de entrada saiu como um e-mail (envelope com contagem de não lidas, painel lateral, marca de lida), e não é o que o jogo pede: com o tempo correndo, notícia é passageira. O modelo vem do OpenTTD (notícia grande em janela, pequena na faixa, e cada tipo configurável) e do Victoria 3 (cada tipo escolhe se aparece, fica só no registro ou some, e só o que é global pausa). Decidido no canvas em 27/out: (1) **Régua:** no jornal entra só o que pareceria notícia num jornal de verdade: economia, empresas, política (calendário da eleição, resultado, posse, medidas propostas, votadas e em vigor, vida dos partidos) e marcos históricos. O que é do jogador continua toast, com liga/desliga por tipo: ordens (manuais, a limite e do automático), jogador entrou ou saiu, parcelas pagas, empréstimo quitado, nota de risco, imprevisto, resposta do vice e resumo do mês. A resposta a um clique é toast e não se configura. O que pede ação é pendência, feature própria (F166). (2) **Como aparece**, escolha de cada jogador: o cartão do jornal num canto (embaixo à esquerda, o padrão; embaixo à direita; em cima à esquerda) ou a faixa de manchetes abaixo da topbar; os toasts ficam embaixo, no lado oposto (com a faixa, embaixo à direita). Em cima à direita fica de fora, porque divide a borda com a aba do tutorial. Várias manchetes no mesmo pregão: sobe a mais importante, com "+N neste pregão", sem fila. (3) **Configuração por tipo**, num registro único de tipos (categoria, texto, padrão): Janela, Jornal, Só no histórico ou Desligado. Janela abre a manchete no centro sem pausar e sem escurecer o fundo, fecha sozinha em 8 s, no máximo uma por pregão; no padrão fica para poucos tipos, e serve a quem quer ênfase numa categoria. Resultado de turno e impeachment ficam presos na janela com pausa. Em empresas, o filtro "só ativos da minha carteira". (4) **Histórico** da partida inteira, salvo com ela, por data, sem "lida" e sem contagem, com busca, filtro por seção e "só minha carteira". Ele mora numa página própria, com o item Jornal no menu lateral, sob Mercado; "Abrir o jornal" no cartão e o selo recolhido levam para ela. (5) **A caixa de entrada sai:** resumo do mês e retrospectiva viram toast com Abrir, e os passados ficam numa aba Resumos em Estatísticas. (6) **Multiplayer:** a configuração é de cada jogador e nunca pausa a sala. (7) **Ficam como estão,** fora do jornal e da configuração: aviso de que o host removeu o jogador, erro no servidor, conquista e aviso do backtest. O histórico em página própria foi escolhido no canvas em 28/out. **Entregue:** a caixa de entrada saiu e o jornal entrou. Um registro único de tipos de notificação (7 tipos de manchete em 4 seções e 9 tipos de aviso pessoal) manda no que o jogador vê: cada tipo de manchete tem nível Janela, Jornal, Só no histórico ou Desligado, e cada aviso pessoal liga e desliga. A manchete nova chega pronta pelo tempo real: a de nível Janela abre no centro da tela sem pausar e fecha em 8 s (a segunda espera a primeira; a terceira vira só cartão), a de nível Jornal vira cartão de papel num canto (ou uma faixa de 40 px sob a topbar) e recolhe num selo depois de cerca de 6 s; numa rajada no mesmo pregão aparece só a mais importante, com "+N neste pregão". Os avisos ficam embaixo, no lado oposto ao do cartão. A página Jornal, sob Mercado, guarda o histórico da partida inteira, com busca, abas por seção, "Só minha carteira" e os estados vazio, carregando, erro e filtro sem resultado. Em Configurações há o cartão Jornal (nível por tipo, com Restaurar padrão), a escolha da posição em quatro cartões de esboço e o cartão Avisos (um interruptor por tipo). O resumo do mês e a retrospectiva do ano viraram a aba Resumos de Estatísticas, com o toast "Resumo de <mês>" e o botão Abrir. Os toasts políticos que viraram manchete saíram do aviso. **Ficou de fora:** a opção "Só ativos da minha carteira" por tipo na configuração do jornal (o contrato de configurações não tem o campo; a página do jornal já filtra pela carteira); a aba Resumos não tem board no canvas. **Decidido na implementação:** a janela aceita uma fila de duas; a faixa mostra a última manchete elegível, apagada, depois do tempo do cartão; o aviso do ataque entre outros partidos saiu e o ataque ao partido do jogador segue como aviso.

### F162 · arquivado em 2026-10-31

*Kanban:* Sinal de partida pausada e destaque da velocidade máxima · feature · ✅ Concluído · atende N15 · marco M16

**F162 — Sinal de partida pausada e destaque da velocidade máxima.** Serve N15. A eleição e o impeachment pausam a partida para todos, e a única pista era o botão da barra da partida trocar de pausa para play. Implementado: (1) **Motivo da pausa:** o estado da simulação guarda o motivo (pausado pelo host, campanha aberta, resultado do 1º turno, resultado do 2º turno, impeachment), preenchido por quem pausa; o calendário do governo devolve o motivo em vez de um sim/não, e ele chega ao front junto da velocidade (rota de estado e evento de velocidade). (2) **Partida pausada:** a área da data ganha um selo âmbar "Pausado" com o motivo ("Pausado: resultado do 1º turno") e pulsação lenta (desligada para quem pede menos movimento), e o título da aba do navegador ganha "⏸" na frente. (3) **Velocidade máxima:** o segmento do x100 ganha ícone de raio e o tom azul das informações, e a data ganha fundo azul suave enquanto ele está ligado. Os tons saem dos tokens do tema, com variante nova no selo (tamanho de estado e pulsação) e no controle segmentado (nível máximo). Os estados entraram no canvas.

### F163 · arquivado em 2026-10-31

*Kanban:* Painel da economia: SELIC e IPCA ao longo da partida · feature · ✅ Concluído · atende N34 · marco M17

**F163 — Painel da economia: SELIC e IPCA ao longo da partida.** Serve N34. A SELIC e o IPCA já existiam no jogo, mas só apareciam como o número do dia: ninguém via a SELIC subindo em resposta à inflação, nem o efeito de uma medida meses depois. Implementado: (1) **Página nova Economia,** no menu em Mercado, para todas as partidas (não depende da expansão), com a introdução, três números no topo e o gráfico. (2) **Números de hoje,** cada um com descrição em reais e dica de como ler: a SELIC é o juro básico (10% ao ano quer dizer que R$ 100 parados nela viram R$ 110 em um ano), com a última mudança do Copom; o IPCA em 12 meses é a inflação oficial (5% quer dizer que o que custava R$ 100 custa R$ 105), com a meta do ano; o juro real é a SELIC menos o IPCA (10% − 4% = 6%) e fica vermelho quando é negativo. (3) **Gráfico "Juros e inflação":** SELIC e IPCA no mesmo gráfico de linha, desde o início da partida ou nos últimos 12 meses, com a meta de inflação do ano tracejada, a faixa de tolerância em volta dela (±1,5 ponto desde 2017, ±2 de 2005 a 2016 e ±2,5 em 2003 e 2004) e um ponto em cada dia em que a SELIC mudou de nível; a dica mostra os quatro números do dia e a mudança do Copom, e há uma tabela com os mesmos dados. (4) **Só o que o jogador já conhece:** a rota `/api/economy` devolve um ponto por mês e um por mudança da SELIC, até a data da partida, e a página se renova a cada 15 segundos. As mudanças do Copom saem dos degraus da SELIC (a partir de 0,1 ponto), igual na história real e no futuro gerado, já que a SELIC gerada copia as variações históricas; as reuniões em que o Copom manteve a taxa não aparecem. A meta e a tolerância ficam em `core/indicators.py`, de onde a aprovação do governo também lê a meta. É a base para as métricas que chegam com o orçamento (F128): PIB, desemprego e dívida ÷ PIB entram no mesmo painel, pelo board do canvas, quando existirem.

### F166 · arquivado em 2026-10-31

*Kanban:* Pendências da partida: o que pede ação fica à vista até ser resolvido · feature · ✅ Concluído · atende N15 · marco M15

**F166 — Pendências da partida.** Separada do jornal da partida (F161) em 27/out: notícia é passageira, e o que pede ação fica à vista até ser resolvido, como os alertas do Victoria 3. Tipos: parcela em atraso, caixa que não cobre a próxima parcela, caixa negativo, estratégia desligada por erro, risco de impeachment (só o presidente), convite de vice e campanha aberta sem filiação; a votação sem orientação do líder (F153) entra quando existir. Cada uma traz a ação que a resolve e some quando a condição acaba. Ao nascer, sobe um toast uma vez; depois ela fica no lugar dela. Campanha aberta e convite de vice deixam de abrir diálogo sozinhos: clicar na pendência abre o mesmo diálogo de hoje. Pendência não se desliga. Lugar na tela, escolhido no canvas em 28/out (janela ao lado): Pendências é uma linha no topo do menu lateral, com a contagem (vermelha se alguma é grave); clicar abre a lista numa janela ao lado, com a ação de cada pendência, que fecha fora dela ou no Esc, sem pausar o jogo. As graves vêm primeiro, e a janela rola por dentro se a lista passar da tela. A topbar fica fora, por falta de espaço no pior caso. **Entregue:** Pendências é uma linha no topo do menu lateral, com a contagem (vermelha se alguma é grave, âmbar se são só avisos) e sem aparecer quando não há nenhuma. Clicar abre a lista numa janela ao lado, com a ação de cada pendência; ela fecha fora ou no Esc, sem pausar o jogo, e rola por dentro. A lista é calculada no servidor a cada consulta (nada fica guardado) e some item a item quando a condição acaba; ela se renova com os eventos de caixa, parcela, estratégia e governo e depois de qualquer ação do jogador. Os sete tipos entraram: parcela em atraso e caixa negativo (graves), risco de impeachment, caixa que não cobre a próxima parcela, estratégia desligada por erro, convite de vice e campanha aberta sem filiação (avisos). Ao nascer, sobe um toast "Nova pendência" uma vez, com a ação; os toasts de atraso, de parcela sem caixa e de estratégia desligada saíram. Pagar leva ao pagamento da parcela, e religar, à estratégia. Campanha aberta e convite de vice não abrem mais diálogo sozinhos: a ação leva à Eleição e abre o mesmo diálogo (o da campanha ganhou lugar na página, com as datas e os atalhos). A barra lateral ganhou o selo vermelho para a contagem grave. **Ficou de fora:** a linha verde "resolvida" que ficaria 2 s na lista e o aviso "Role para ver mais N" do desenho; a votação sem orientação do líder, que entra com o Congresso. **Decidido na implementação:** o risco de impeachment aparece para o presidente com a aprovação até 10 pontos acima do piso ou com fechamentos seguidos abaixo dele, e só depois do período de carência; a estratégia desligada por erro fica na lista até o jogador ligar uma estratégia de novo; a abertura da campanha continua pausando a sala, embora o diálogo não abra mais sozinho.

### F168 · arquivado em 2026-10-31

*Kanban:* Desafio da vela no lobby · feature · ✅ Concluído · atende N19, N23

**F168 — Desafio da vela no lobby.** Serve N19 e N23. O "sobe ou desce?" deixa a partida e vira um minijogo do lobby, no estilo das Atividades do Discord: todos respondem a mesma pergunta ao mesmo tempo, com placar ao vivo, enquanto o host configura e os outros entram. Na partida, o desafio disputava atenção com ordens e eventos, a pergunta passava sem ser vista e o resultado só saía 5 pregões depois; no lobby o tempo está parado e o resultado sai na hora.

(1) **Sai da partida:** a faixa "sobe ou desce?" (`challenge-strip.tsx`), o placar e o cartão "Desafio da vela" do resultado (`candle-challenge-card.tsx`, `useCandleChallengeRanking`), com as rotas e o acerto no tick (`settle`) que só existiam para eles. Ficam os marcadores de padrão, o card "E se ele acertou?" e a lista de padrões. O texto das Assistências e da página de análise técnica perde o desafio.

(2) **Pergunta:** um recorte aleatório de qualquer período e ativo da base, de umas 30 velas, que termina num padrão com lado (o doji fica fora), detectado pelas mesmas regras de `technical_analysis/patterns.py`. O sorteio equilibra padrões de alta e de baixa. A tela esconde o ativo, a data e a escala de preço (eixo em % a partir da primeira vela), então o recorte não diz nada sobre a partida que vai começar.

(3) **Rodada:** a pergunta fica aberta ~8 s; ao fechar, as 5 velas seguintes entram animadas no gráfico, o acerto de cada um aparece e o ativo e a data são revelados ("Era PETR4, março de 2015"). Preço igual ao do padrão anula a pergunta, como hoje. Segue a próxima. O servidor sorteia e cronometra a rodada e a transmite pelo tempo real que o lobby já usa (`realtime_broker`); quem entra no meio joga a partir da próxima; o host iniciar a partida descarta a rodada em andamento. O placar é da sessão do lobby.

(4) **Sozinho:** no lobby solo o minijogo continua, como treino contra o próprio recorde.

(5) **Conquistas:** Primeira leitura (1 acerto) e Leitor de velas (10 acertos) passam a contar os acertos do lobby; a métrica `candle_challenge_hits` deixa de ser por partida e soma o total do jogador, incluindo as respostas já gravadas em partidas, então quem já tem acertos não perde o progresso. Conquista desbloqueada continua desbloqueada.

(6) **Fora das assistências:** não é ajuda dentro da partida, então não some no modo Especialista nem com "Esconder dicas de análise técnica".

Decidido no canvas em 30/out: a tela é a variante B, uma janela de atividade por cima do lobby que minimiza num cartão no canto; 1 ponto por acerto, rodada de 10 perguntas com pódio e vitória dividida no empate, qualquer jogador começa e os outros recebem o convite, quem entra no meio assiste e joga da próxima, os votos só aparecem na revelação e, sozinho na sala, o recorde é a maior sequência de acertos. **Entregue:** o desafio saiu da partida (faixa, cartão do resultado, rotas e conferência no tick) e virou o minijogo do lobby. O servidor sorteia a pergunta (30 velas de um ativo e uma época da base, terminando num padrão com lado, equilibrando alta e baixa, com o eixo em % sem ativo nem data), cronometra a rodada numa thread (8 s de pergunta, 5 s de revelação) e a transmite pelo tempo real. A janela tem gráfico com a faixa "próximos 5", dica do padrão, cronômetro que fica vermelho nos 2 s finais, teclas ↑ e ↓, placar sem o lado de cada um até a revelação, pódio, tabela pergunta a pergunta, cartão minimizado onde dá para responder, convite, "Assistindo" para quem entrou no meio e estados de carregando e de erro. O host é avisado ao lado do botão de iniciar quando há um desafio rolando, e iniciar a partida descarta a rodada sem vencedor. Os acertos totais e o recorde ficam gravados por jogador (os acertos antigos de partidas foram somados na migração), e Primeira leitura e Leitor de velas contam esse total, com desbloqueio no lobby. **Ficou de fora:** a recusa do convite não é guardada no servidor: quem diz "Agora não" só deixa de ver o convite nesta rodada, na própria tela. **Decidido na implementação:** o texto da barra da janela diz "Minimize para configurar a partida" em vez de "o lobby segue atrás", porque a janela cobre o lobby; as vitórias da sala ficam só na memória do servidor.

### F178 · arquivado em 2026-10-31

*Kanban:* Conferência visual de tudo o que mudou desde a 3.0 · feature · ✅ Concluído · atende N15

**F178 — Conferência visual de tudo o que mudou desde a 3.0.** Serve N15. A última conferência em tela foi na 3.0; da 3.1 à 3.3 as features saíram conferidas por teste e `tsc`, e o app aberto mostra overflow, texto pequeno e cartões desalinhados. Só o visual: o comportamento o jogador pega jogando, e bug de backend entra só se for óbvio na passada. (1) **Roteiro:** um subagente Haiku lista, do `git diff --name-only v3.0.0 HEAD -- frontend` (uns 290 componentes: 94 no governo, 40 compartilhados, 25 nas estatísticas, 15 no desafio de velas, 14 no lobby, 11 no noticiário e o resto espalhado) e dos cards ✅ desde a 3.0, cada tela e o estado final dela, na ordem de uma partida: lobby, mercado, carteira, renda fixa, crédito, estatísticas, economia, jornal e pendências, campanha, 1º e 2º turnos, Congresso, contas do governo, conquistas, Como jogar e configurações. Estado intermediário que não existe mais (a votação antes do Congresso, por exemplo) fica de fora: confere-se o estado de hoje. (2) **Passada:** o app no banco de teste, com a expansão do governo e a corrida pela meta ligadas (o pior caso da topbar), aberto pelo `chrome-devtools` em 1366×768 e 1920×1080, com a captura de cada tela e estado do roteiro; a partida chega aos estados pelo x100 ou por uma partida salva do banco de teste. (3) **O que se olha em cada tela:** elemento passando da borda do cartão ou rolagem horizontal; texto cortado sem dica; texto abaixo de 12 px; contraste baixo (texto colorido claro sobre branco); cartões irmãos desalinhados ou de alturas que não batem; espaço vazio grande; peça feita à mão no lugar do componente do design system. (4) **Entrega:** a lista de achados por tela, com a captura e o problema, como artifact; o usuário prioriza. Correção pequena e óbvia sai como `fix:` (cada uma um patch da 3.2.1); a que pede outro desenho vai para o canvas. Primeiro achado, no cartão "Partidos na disputa" da Eleição em três colunas: o selo "Computador" passa da borda, o nome do partido corta ("Movimento N…"), as promessas passam da largura do cartão, os rótulos do radar cortam nas bordas ("erviço público", "Estabilidade"), o radar muda de tamanho e de altura de um cartão para o outro conforme o número de bandeiras, os rótulos do radar são pequenos e claros demais, e a legenda mostra "Na fundação", uma linha que não aparece quando o perfil não mudou.

**Aceite:** toda tela do roteiro, em 1366×768, sem rolagem horizontal nem elemento passando da borda, e sem texto abaixo de 12 px.

**Entregue:**
- o roteiro de 199 linhas de tela × estado;
- a passada em 1366 e 1920 no banco de teste, com a lista de achados por tela e as capturas;
- uma passada complementar dos estados de carregando, erro e vazio.

Os consertos pequenos saíram como `fix:`, um por conserto:
- o enum do 2º turno;
- o crescimento do PIB;
- 22 consertos de tela;
- 11 decisões de jogo e de texto.

O que pede outro desenho ganhou card próprio:
- o retrato no canvas (F180);
- as regras visuais do conjunto (F181), que herdam o aceite desta;
- a Eleição (F182);
- o Como jogar (F183);
- a topbar (F179);
- a preparação do lobby (F174).

### F157 · arquivado em 2026-11-04

*Kanban:* Velocidade x100 que quase não acelera · Performance · ✅ Concluído · atende N40, N24 · marco M20

**F157 — Velocidade x100 que quase não acelera.** Serve N40 e N24. No playtest, o x100 andou quase como o x1: o loop dormia `1 / velocidade` depois de um dia que levava de 0,6 a 0,95 s. Entregue: medida por etapa do dia no modo debug, espera pela cadência (descontando a duração do dia, com folga mínima para a tela pegar o lock), snapshots do dia numa consulta só e fechamento do crédito lendo só a janela da nota. Numa partida de 8 jogadores o dia caiu para 130 a 170 ms e o x100 anda de 6 a 7 dias/s. O agrupamento das emissões ficou de fora: a 4 dias/s o navegador recebeu 13 mensagens/s sem engasgar.

### F169 · arquivado em 2026-11-04

*Kanban:* Contribuição de campanha salva no perfil · Feature · ✅ Concluído · atende N34, N39 · marco M20

**F169 — Contribuição de campanha salva no perfil.** Serve N34 e N39. A contribuição mensal de cada filiado fica salva no perfil do jogador (`Users.settings`, chave própria, ao lado do Meu partido), e vale para quem funda e para quem se filia: o partido em que ele entra começa a cobrá-la quando a campanha abre, em vez de começar com zero. Quem nunca salvou continua com zero. A cobrança mensal já pula quem não tem caixa (`government_book.py`, coleta do 1º dia útil); o que muda é que **o mês pulado abre uma pendência** ("sua contribuição de R$ X não foi paga em março, por falta de caixa"), resolvida quando a contribuição seguinte é paga ou quando o jogador muda o valor. Mudar a contribuição dentro da partida também grava o valor no perfil. O campo da preparação mora na tela redesenhada (F174).

### F170 · arquivado em 2026-11-04

*Kanban:* Parâmetros das estratégias salvos no perfil · Feature · ✅ Concluído · atende N39 · marco M20

**F170 — Parâmetros das estratégias salvos no perfil.** Serve N39. Quem ajusta uma estratégia do modo automático (os dias das médias, o ativo, a divisão do rebalanceamento) precisa lembrar e redigitar os valores a cada partida. Os parâmetros passam a ficar no perfil, por estratégia (`Users.settings`, chave `strategy_params`: `{chave_da_estratégia: {parâmetro: valor}}`), por dois caminhos: (1) **o último valor usado**: ao ligar o automático numa partida, os parâmetros escolhidos se gravam no perfil daquela estratégia; (2) **a preparação**: a aba Estratégias da tela redesenhada (F174) lista as estratégias com os parâmetros de cada uma, para ajustar antes de jogar. Ao ligar o automático, o formulário nasce com os valores do perfil, ou com o padrão da estratégia onde o jogador não salvou nada. A validação é a mesma dos bots do lobby (`validate` da estratégia: tipo, mínimo e máximo); o ticker salvo que não existe na partida cai no padrão da estratégia, com aviso no formulário. O automático continua sendo ligado pelo jogador dentro da partida, que nasce pausada no 1º dia.

### F173 · arquivado em 2026-11-04

*Kanban:* Partido desde o 1º dia · Feature · ✅ Concluído · atende N39, N34 · decisões D19 · marco M20 · dependência de F175

**F173 — Partido desde o 1º dia.** Serve N39 e N34; condicionada pela D19. Hoje fundar e filiar-se só abrem com a campanha, um ano antes do 1º turno (`_ensure_campaign_open` em `government_book.py`), e a preparação do lobby espera a abertura para virar partido. Como no Brasil, onde o partido existe o tempo todo e o que tem prazo é a filiação de quem concorre, a regra passa a ser: **fundar, filiar-se e sair ficam livres desde o 1º dia**; a **filiação para concorrer** fecha 6 meses antes do 1º turno (Lei 9.504/97, art. 9): quem entra depois disso é filiado, mas não pode ser candidato nem vice naquela eleição; a **chapa, as ações de campanha e a cobrança da contribuição** continuam só na janela da campanha (a cobrança mensal pula os meses antes da abertura). **A preparação do lobby é aplicada no 1º dia da partida**, e não mais na abertura da campanha: os partidos preparados nascem com os filiados, e a chapa e o vice preparados ficam guardados no partido até a campanha abrir. Entre os turnos, filiação e saída continuam travadas. Partido de jogador fundado no meio do mandato não tem cadeira até a eleição seguinte. A preparação ainda não saiu em versão, então não há partida salva com o evento antigo para manter. Gatilho: antes do redesenho da preparação (F174), que mostra os partidos já existentes.

### F174 · arquivado em 2026-11-04

*Kanban:* Preparação do lobby redesenhada · Melhoria · ✅ Concluído · atende N39, N34 · marco M20

**F174 — Preparação do lobby redesenhada.** Serve N39 e N34; retrabalho da F143. O card "Minha preparação" ficou ruim na tela, e a preparação vai crescer (partido, parâmetros das estratégias, gestora), o que um card no lobby não comporta. A rodada no canvas foi feita e o usuário escolheu em 03/11 a **variante A: um dialog largo com abas** (Partido, Estratégias e, com a expansão, Gestora), aberto por um botão "Minha preparação" no cabeçalho do lobby, ao lado de Copiar link e Sair. A variante dos partidos à vista no lobby polui a sala e foi descartada; o desenho da sala do host, que redesenhava só o card, também. O desenho já mostra a contribuição salva no perfil (F169), os parâmetros das estratégias (F170) e o partido que existe desde o 1º dia (F173), que vêm juntos na 3.3.

**Decidido em 03/11:**
- a aba Gestora vale, por já nascer pronta para a expansão;
- a aba Estratégias segue a tela dos bots: ícones por estratégia e seções separadas como lá; o selo "ajustada" sai (estilo e minúsculas) e a indicação de parâmetro alterado usa o padrão visual dos bots;
- os cartões do dialog levam os ícones e o estilo dos que já existem no app.

**Decidido em 03/11 (2ª rodada):**
- entrar num partido é direto, sem pedido nem aprovação do fundador;
- os partidos do computador não aparecem no "Entrar": ali só os partidos preparados na sala;
- o partido, os membros e a chapa confirmada são públicos na sala; o convite de vice pendente só aparece para quem convidou e para quem foi convidado, e o host vê só a contagem;
- convite de vice ainda sem resposta quando a partida começa entra nela como convite comum;
- a última escolha volta marcada na próxima sala: "Fundar" volta como Fundar, e "Entrar" volta como Sem partido, porque o partido de outro jogador pode não estar na sala nova.

### F180 · arquivado em 2026-11-04

*Kanban:* Retrato no canvas das telas que mudaram desde a 3.0 · Manutenção · ✅ Concluído · atende N15 · marco M20

**F180 — Retrato no canvas das telas que mudaram desde a 3.0.** Serve N15. Da 3.1 à 3.3, cada tela foi desenhada sozinha no canvas e implementada sem conferência na tela. Juntas, elas quebram a topbar, fazem tabelas rolarem de lado e desalinham cartões (conferência visual, F178). Os boards do governo e da eleição mostram o desenho aprovado de cada feature isolada, não o app de hoje. Esta feature põe no canvas o app como ele está, para as rodadas de redesenho (F179, F181, F182, F183) comentarem sobre o conjunto e para comparar o que foi aprovado com o que foi implementado.

(1) **Limpeza.** As linhas das features implementadas até a 3.0 vão para uma página nova do Arquivo, mudando só a página do board. Ficam no canvas:
- as linhas das features ainda não implementadas, inclusive as variantes à espera de escolha;
- as linhas do governo e da eleição, até o retrato substituí-las;
- um board de identidade visual, de onde a skill `design-canvas` copia o `<helmet>` (fonte, cores e classes) para os boards novos.

(2) **Retrato.** Uma captura em 1920 de largura, a janela que o jogo usa (navegador maximizado num monitor 1920×1080), de cada tela e estado que mudou desde a 3.0, seguindo o roteiro da conferência visual (199 linhas de tela × estado). As capturas são tiradas depois dos consertos do hotfix, no banco de teste, com o governo e a corrida ligados. Cada captura vira um board de imagem do lado do antes, com uma linha por área: lobby, mercado e carteira, crédito, estatísticas, eleição, governo, jornal, Como jogar e configurações. É imagem, e não réplica em HTML: a réplica seria uma terceira versão da tela, cara de fazer e com as próprias divergências.

(3) **Post-its.**
- Ao lado da captura, os achados da conferência que ficaram para o canvas.
- Onde a tela difere do board aprovado da feature, o post-it "implementado diferente do aprovado", com a diferença. A comparação é texto contra texto: a spec do board (`extract_spec.py`) contra a árvore da tela no devtools, por um Haiku por área, com a captura para o layout.

(4) **Notas.** O canvas comporta 200 notas, e a limpeza libera as das linhas arquivadas.

**Como roda:** sessão Sonnet, sem decisão de design: o que pede escolha vira post-it para as rodadas de redesenho. Pede, na mesma sessão, o app rodando com o `chrome-devtools` e escrita no canvas original. Sem escrita no original, a sessão para e avisa.

Na mesma passada, a sessão confere os estados que o playtest não provocou (lista no fim da F184).

**Aceite:** toda tela do roteiro que mudou desde a 3.0 tem captura no canvas, e o canvas fica com até 185 notas.

### F181 · arquivado em 2026-11-04

*Kanban:* Tabelas que cabem na tela e texto legível · Melhoria · ✅ Concluído · atende N15 · marco M20

**F181 — Tabelas que cabem na tela e texto legível.** Serve N15. A conferência visual (F178) e o playtest acharam problemas que se repetem pelo app inteiro; nesta rodada o usuário confirmou que a **rolagem lateral dentro de tabela é um problema** em várias telas. Sem rodada no canvas: a regra é uma só e o aceite é objetivo.

**Regra das tabelas:** em 1920 de largura nenhuma tabela rola de lado; em 1366 vale só que nada passe da borda. Rolagem lateral fica permitida apenas para uma tabela que é larga por natureza (matriz de correlação entre muitos ativos), e nunca para resumo ou lista. Para caber, a tabela esconde a coluna secundária (a informação vai para o hover), junta duas colunas numa (valor e variação) ou quebra o texto em duas linhas, nessa ordem de preferência. A mudança vai no `shared/components/ui/table.tsx` quando for comum e na tela quando for específica.

**Telas com rolagem lateral hoje** (Gasto público, a votação do Congresso, a Central de dados e o Backtest vão nos cards próprios, com desenho aprovado: F190, F204, F214 e F215):
- Renda fixa, lista (`features/fixed-income/pages/fixed-income.tsx`);
- Estatísticas: Rentabilidade (`statistics-report/returns-tab.tsx`) e "Quando cada um negociou" (`operations-tab.tsx`, wrapper com `overflow-x-auto` na linha 291);
- Comparar partidas (F210);

**Texto e contraste:** 125 usos de texto abaixo de 12 px viram 12 px, e os rótulos com contraste de 3,4 a 3,6 para 1 sobem para 4,5 para 1 (o mínimo da recomendação de acessibilidade WCAG AA para texto comum); a mudança é nos tokens do design system (`index.css`) e nas classes `text-[10px]` e `text-[11px]`, por substituição em lote.

**Fora deste card:** eixos de gráfico (o Recharts decide), largura máxima da página e o preenchimento de vazios, que ninguém apontou como problema, e a paleta de cores (F212).

**Aceite:** as telas acima em 1920 de largura sem rolagem lateral e sem texto abaixo de 12 px.

### F182 · arquivado em 2026-11-04

*Kanban:* Eleição: corrida entre partidos redesenhada · Melhoria · ✅ Concluído · atende N15, N34 · marco M20

**F182 — Eleição: corrida entre partidos redesenhada.** Serve N15 e N34. A página (`features/government/pages/election.tsx`) empilha telas de features desenhadas separadamente e, na conferência visual e no playtest de 31/out, quebrou em vários pontos: o Ranking sobrepõe outro cartão e o texto dele sai desalinhado, o "Partidos na disputa" tem o selo "Computador" passando da borda, o nome do partido cortado, as promessas fora da largura, o radar de tamanho diferente entre cartões e rótulos pequenos demais, e a legenda mostra "Na fundação" mesmo quando o perfil não mudou. O desenho foi aprovado no canvas em 03/11 (board da corrida, com os ajustes abaixo).

**O que existe:** `party-profiles-card.tsx` (bloco "Partidos na disputa", com o radar de `profile-radar.tsx`), a tabela "Partidos", `ranking-card.tsx`, a faixa por grupo do `electorate-card.tsx` e, no diálogo de fundar partido (`found-party-dialog.tsx`), o bloco "Como o eleitorado recebe" de `flags-picker.tsx`.

**O que muda:**
- **Um bloco só por partido** em `party-profiles-card.tsx`: cada card ganha chapa, filiados, verba por mês e gasto, e a tabela "Partidos" sai porque passa a repetir o card. O selo "Computador" vai para a linha do nome, que não trunca mais.
- **Badges das bandeiras com o mini-ícone** que o app já usa nelas; o badge "chapa padrão" sai.
- **Radar** (`profile-radar.tsx`) com rótulos de pelo menos 12 px, dentro do painel e do mesmo tamanho em todos os cartões; a legenda "Na fundação" só aparece quando o perfil mudou.
- **Ranking da partida** (`ranking-card.tsx`) na largura toda, com "Individual" e "Patrimônio do partido" em colunas iguais, sem sobrepor a coluna vizinha.
- **Faixa por grupo** com cabeçalho: UPR, MNV, PTD e Margem. A Margem ganha dica: quanto a pesquisa pode errar para mais ou para menos (31% com margem de 3 pontos quer dizer entre 28% e 34%).
- **Diálogo de fundar partido:** só o bloco "Como o eleitorado recebe" muda (rótulos do radar dentro do cartão, nomes dos grupos sem corte, texto de pelo menos 12 px); o resto do diálogo fica como está.

**Não muda:** os dados, a ordem das seções e o gráfico da série.

**Aceite:** a Eleição em 1920 de largura, nas três fases (campanha, entre os turnos e resultado), sem elemento passando da borda nem rolagem lateral, e o Ranking sem sobrepor nada.

### F184 · arquivado em 2026-11-04

*Kanban:* Correções da 3.3 · Correção · ✅ Concluído · marco M20

**F184 — Correções da 3.3.** Lote dos consertos achados desde a 3.2. Tudo em main, em `fix:`. Primeiro lote, 37 commits:
- **Eleição e Governo:** a leitura dos eventos do 2º turno, que quebrava o resumo do mês, as estatísticas e as conquistas; a pesquisa do 1º turno ao lado da do 2º; a tabela de transferência do 2º turno (estimativa chamada de exata, partes que não somavam o total); a cor dos partidos do computador; a chapa do fundador sem vice; os diálogos de promessas e da votação; a data da posse; os cartões de pesquisa, eleitorado e promessas.
- **Economia e crédito:** o crescimento do PIB, que derrubava partidas longas; a nota de crédito, que ignorava parcela vencida; a alavancagem sem patrimônio; os pontos da nota de risco; o tooltip das séries da Economia.
- **Estados de erro e carregamento:** a tela de resultado, o jornal e o cartão do desafio da vela, que ficavam no esqueleto ou sumiam; a mensagem de erro das páginas de Governo, Eleição, Economia e Crédito; o ranking velho das Estatísticas; o diálogo do resultado do turno depois de recarregar.
- **Textos e corte:** plurais e concordâncias (compras e vendas, promessas, pontos, prêmio de risco); nomes cortados sem dica no lobby, nos partidos e nas estatísticas; a faixa do dia da renda variável; a janela do desafio da vela acima de 768 px; o painel final do desafio, que comemorava com 0 acertos; o relatório final; a coluna Quando das ordens abertas; a janela de notícias com a partida pausada.

Segundo lote, triado do playtest de 31/out e conferido em tela com o banco de teste:
- **Estatísticas e backtest:** o tooltip do backtest que diz "cdi contributed"; clicar no Ibovespa durante o backtest não desenha o gráfico; no Comparar, o cartão Risco cola a nota e a coluna Pts na borda direita (a tabela é mais larga que o cartão), e o mesmo cartão aparece nas outras telas de nota; o retorno das Estatísticas (2,27%) diferente do da Carteira e da Evolução (1,06% e 1,1% sobre o aportado) na mesma data: conferir se é métrica diferente ou dado de outra data, e, se for métrica, dizer qual no rótulo.
- **Partido e eleição:** encerrar a conta e entrar de novo com o mesmo nome deixa a página do partido dizendo "Você não está em nenhum partido" com o resto da tela como filiado; o partido fundado por outra conta no diário dela, que não deu para reproduzir: com duas contas na mesma sala o fundador aparece na faixa do Diário e no jornal na hora; selecionar as bancadas em "Selecionar apoio" faz o diálogo piscar.
- **Governo:** o diálogo de nova medida passa da altura da tela em todos os tipos de medida, e o seletor "Mudança" tem um vão à direita de "Isentar", como se faltasse uma terceira opção; o botão "Sair da base" e o botão do alerta de erro ficam soltos dentro do alerta: o `Alert` do design system ganha o lugar da ação, em vez de cada tela encaixar o botão.
- **Visual:** na barra lateral, os selos de Pendências, Conquistas, Eleição, Debug e estratégia desligada ficam descentrados na vertical, e o ponto da Eleição sai oval; os números do jornal na fonte serifada descem da linha (algarismos de estilo antigo: `font-variant-numeric: lining-nums`); "Restaurar padrão" é menor que "Ligar esta estratégia" (`strategy-detail.tsx`, `size="sm"` contra o tamanho padrão); o "i" de Padrões de vela não abre a dica (o gatilho é um svg solto, sem elemento que receba o foco).
- **Gerador de futuro:** o campo "até quando" aceita qualquer ano e dispara a prévia a cada dígito (21000 por engano): o campo virou seletor de ano, com teto de 30 anos além do último dado real, e o backend recusa o que passar disso.

Ficam para a sessão do retrato (F180), que roda o app com o devtools, os estados que não deu para provocar no playtest: Crédito com parcela atrasada, o esqueleto e o erro do cartão do desafio da vela (forçados bloqueando a requisição) e o diálogo do resultado numa pausa real.

### F185 · arquivado em 2026-11-04

*Kanban:* Dia da partida que fica mais lento ao longo da partida · Performance · ✅ Concluído · atende N40, N24 · marco M20

**F185 — Dia da partida que fica mais lento ao longo da partida.** Serve N40 e N24. No playtest de 31/out o passo "Processar um dia" subiu de 576 ms de mediana no primeiro terço da sessão para 757 e 940 ms nos seguintes, e no backtest de 10 anos com 5 bots a previsão de tempo não caía com o progresso.

A medição apontou o fator de impacto de preço no histórico que os bots pedem: a cada pedido, o fator de cada dia da janela era refeito de todos os fluxos de ordens desde o começo da partida. O fator de um dia passado passou a ser calculado uma vez e guardado, só com as ordens ainda dentro do decaimento; um teste confere que ele sai igual ao recálculo completo. O snapshot do dia passou a gravar só o balanço (ações, renda fixa, dívida), sem montar a carteira da tela, que segue saindo só para quem está conectado.

Em `pnpm profile:match --days 1000 --bots 7`, três rodadas: o dia no fim da partida caiu de 190–201 ms para 89–95 ms de mediana, a razão fim ÷ início de 1,51–1,65 para 1,07–1,13, e os 1.000 dias de ~163 s para ~93 s. O que ainda cresce é o envio da carteira (imposto refeito sobre todas as operações e duas somas no banco), medido com os 8 jogadores tratados como conectados; na partida real só os humanos recebem. A previsão do backtest de 10 anos passou a cair, conferida na tela.

**Aceite:** a mediana do dia depois de 1.000 dias fica a até 10% da mediana dos primeiros 50, e a previsão do backtest de 10 anos com 5 bots cai de forma contínua até o fim.

### F186 · arquivado em 2026-11-04

*Kanban:* Estatísticas lentas numa partida longa · Performance · ✅ Concluído · atende N38, N24 · marco M20

**F186 — Estatísticas lentas numa partida longa.**
Na partida longa de 10 anos e 8 jogadores, as abas caíram de 1 a 24 s para 0,3 a 0,85 s: nota ao longo da partida numa passada só, volume médio do impacto numa consulta por ativo, leitura do histórico só com as colunas usadas e cada consulta planejada com os valores dela. Cinco abas ficam entre 0,65 e 0,85 s, acima dos 500 ms, aceitas. Sem leitura dupla em produção: o par de pedidos na tela é o StrictMode do dev, e a aba já montada no mês volta do servidor em 5 a 11 ms.

### F187 · arquivado em 2026-11-04

*Kanban:* Um log por boot do servidor · Manutenção · ✅ Concluído · atende N26 · marco M20

**F187 — Um log por boot do servidor.** Serve N26. Cada arquivo da pasta de logs tinha o próprio `RotatingFileHandler`, de 10 MB com 5 cópias, e as sessões se emendavam no mesmo arquivo: achar o log de um playtest era procurar pelo horário.

Agora a pasta segue a estrutura do Victoria 3. `app.log` é o boot atual, `app.1.log` é o boot anterior, e assim até `app.5.log`. O mesmo vale para `error`, `database`, `import`, `realtime`, `simulation` e `slow`. No boot, antes de abrir cada arquivo, o logger empurra a fila uma casa e descarta o mais antigo (`_shift_previous_boots` em `backend/core/logger.py`). Não há mais rotação por tamanho: cada arquivo guarda um boot inteiro. A primeira linha de cada arquivo diz a versão, se o modo debug está ligado e a hora do boot, no mesmo formato das outras linhas. O giro roda uma vez, no único processo do servidor, que sobe com `reload=False`.

A pasta que as Configurações abrem e os nomes dos arquivos atuais continuam os mesmos. Para conferir, os testes do logger fazem dois e oito boots seguidos numa pasta temporária, e dois boots do app contra o banco de teste deixaram `app.1.log` com o primeiro boot inteiro.

### F188 · arquivado em 2026-11-04

*Kanban:* Eventos do Socket.IO no modo debug, com contagem acumulada, tamanho e atraso · Melhoria · ✅ Concluído · atende N24 · marco M20

**F188 — Eventos do Socket.IO no modo debug, com contagem acumulada, tamanho e atraso.** Serve N24. O cartão "O que vai para o navegador" do painel de desempenho mostrava só uma janela de 10 s, que esvaziava com a partida pausada (não era bug: a janela andava sem emissões), e a aba Socket.IO da tabela de tempo tem só os 4 eventos que o navegador manda. Um evento pesado sumia antes de ser visto, e o custo dos eventos enviados ficava escondido em "Processar um dia".

**O que mudou:** o coletor (`backend/core/metrics.py`) guarda, por evento enviado e desde o boot ou o último "Zerar medições", os envios, os envios sem ninguém inscrito, o total de bytes, o tamanho típico (mediana) e o p95 sobre os últimos 1.000 envios, o atraso p95 na fila de saída (do `notify` à entrega ao socket, medido no `ws_broker`) e a hora do último envio; a janela de 10 s continua como "Agora". O bloco que publica o fim do dia virou a medição "Publicar o dia", dentro de "Processar um dia" e fora da soma da fatia. A tela tem uma tabela única, ordenável, com as colunas "Agora" e "Desde que zerou" e a dica de cada coluna; pausado, a linha fica e o "Agora" mostra "—". O primeiro uso já mostrou `stock_update:*` e `order_book_snapshot:*` com 100% dos envios sem ninguém.

### F189 · arquivado em 2026-11-04

*Kanban:* Retoques de interface do playtest de outubro · Melhoria · ✅ Concluído · atende N15, N21 · marco M20

**F189 — Retoques de interface do playtest de outubro.** Serve N15 e N21. Mudanças pequenas, sem rodada no canvas, que o playtest de 31/out pediu:
- **Log das ordens do bot** num drawer lateral, como as configurações do lobby, no lugar do cartão que abre embaixo da listagem e obriga a rolar a página; o cartão de hoje se adapta à largura do drawer, o "Ver mais" continua no `useInfiniteQuery` que já existe (`useBotLog`, `useStrategyLog`) e fechar o drawer fecha o log.
- **Seletor do vice** com o avatar e o nome de cada jogador, como no resto do app.
- **Filtro "Na carteira"** na renda variável, igual ao da renda fixa.
- **Período do backtest** com o mesmo seletor de intervalo da sala.
- **Correlação** sem a ordenação pelos cabeçalhos (`correlation-matrix.tsx:74`): a matriz fica na ordem em que os ativos foram escolhidos.
- **Selos "a sala vê" e "a sala vê na fila"** saem; fica só o "a sala não vê", com ícone, como na estratégia.
- **"Quem tem esses ativos"** sai do diálogo de nova medida: a mesa não aponta quem a medida machuca, e quem quiser saber descobre olhando os outros jogadores (N21).
- **Curvas internas fora da tela:** o gráfico do prêmio de risco pela dívida e o da escala do investimento da eleição saem das telas; a explicação passa para o tópico de conceito do Como jogar, quando houver.
- **Configurações** com os cartões reordenados: a zona de perigo por último, e o Como jogar ao lado da configuração irmã e no mesmo layout dela.
- **Aviso de atualização das Estatísticas** (`update-notice.tsx`) também com a partida pausada, dizendo a data da última atualização; a contagem até a próxima aparece só com a partida andando.

Cada item sai num commit `feat:` próprio.

### F190 · arquivado em 2026-11-04

*Kanban:* Contas do governo redesenhadas · Melhoria · ✅ Concluído · atende N15, N34 · marco M20

**F190 — Contas do governo redesenhadas.** Serve N15 e N34. No playtest de 31/out, a página do Governo confundiu: muita informação, o painel das contas misturado com o Congresso e as medidas, os gráficos de barra da conta do país difíceis de ler e o Gasto público rolando de lado. O que funcionou e serve de molde: a explicação "inclui 2,3 de prêmio", com a soma que monta a taxa de hoje. O desenho foi aprovado no canvas em 03/11 (board "governo-contas").

**O que existe:** a aba "Contas" (`features/government/components/accounts-tab.tsx`) monta `taxes-card.tsx` (Impostos), `revenue-card.tsx` (De onde vem a receita), `spending-card.tsx` (Gasto público), `budget-card.tsx` (A conta do país), `debt-premium-card.tsx` (Dívida e prêmio de risco) e `budget-readers-card.tsx` (Quem lê a conta).

**O que muda:**
- **Uma coluna só**, na ordem da conta: Base, A conta do país, o que Entra, o que Sai, e a Dívida.
- **Impostos e receita viram uma tabela só** (`taxes-card.tsx` absorve `revenue-card.tsx`): alíquota de hoje, padrão (a regra de antes da expansão) e quanto arrecada, lado a lado. A isenção de R$ 20 mil vira nota na linha "Ações · vendas com lucro".
- **Gasto público** (`spending-card.tsx`) na largura toda, sem rolagem lateral, com o nome da medida numa linha e a descrição embaixo.
- **Dívida:** o título e o texto de "prêmio de risco" saem, porque descreviam um gráfico que já foi removido; o eixo do gráfico continua o automático do Recharts.
- **"Quem lê a conta"** (`budget-readers-card.tsx`) não aparece no desenho e sai da aba.

**Aceite:** a aba "Contas" em 1920 de largura sem rolagem lateral e sem cartão que repita número de outro.

### F203 · arquivado em 2026-11-04

*Kanban:* Eleição: aba da campanha reorganizada · Melhoria · ✅ Concluído · atende N15, N34 · marco M20

**F203 — Eleição: aba da campanha reorganizada.** Serve N15 e N34. Na aba "Campanha do {sigla}" (`features/government/components/campaign-section.tsx`), o playtest e a conferência de 02/11 acharam a tela confusa: a mesma informação mora em mais de um lugar (Eleitorado, Últimas ações e Histórico, Verba de base). O desenho foi aprovado no canvas em 03/11, com uma ressalva: o cartão "Ações de campanha" (`campaign-actions-card.tsx`) fica exatamente como está, porque já foi bem desenhado e não é o problema da página.

**O que muda** (cada coisa num lugar só):
- **Pesquisa no grupo:** o passo 2 das ações ganha a coluna "Pesquisa no grupo" (por exemplo, PTD 0% com margem de 11 pontos), que mostra também o líder do grupo; o Eleitorado (`electorate-card.tsx`) sobe para logo abaixo das ações, onde a escolha acontece.
- **Últimas ações e Histórico** (`campaign-recent-card.tsx`, `campaign-history-card.tsx`) viram um cartão só, com um único estado vazio; o "Histórico ›" rola até esse bloco.
- **Verba de base** (`campaign-base-card.tsx`) entra no cartão "Seu partido", com um botão "Mudar". "Seu partido" ocupa a largura toda em três colunas: verba e filiados, promessas e bandeiras, orientação da bancada.
- **Ícones:** os ícones dos grupos (Investidores e os demais), das ações (Comício e as outras) e das bandeiras ficam como estão hoje no app. O board é um esboço sem eles; na implementação a referência é a tela atual.

**Aceite:** a aba em 1920 de largura, com a campanha aberta e sem campanha, e sem informação repetida entre cartões.

### F204 · arquivado em 2026-11-04

*Kanban:* Congresso: votação com placar e casa eleita · Melhoria · ✅ Concluído · atende N15, N34 · marco M20

**F204 — Congresso: votação com placar e casa eleita.** Serve N15 e N34. Na aba "Congresso" do Governo (`features/government/components/congress-tab.tsx`), a tabela da votação (`vote-table.tsx`, usada pelo `vote-dialog.tsx`) rola de lado e não mostra o placar da medida em andamento; e a conferência de 02/11 achou duas coisas do desenho aprovado que o app não tem: o acesso a "Como a casa foi eleita" e a "Ver votações anteriores". O desenho da votação foi aprovado no canvas em 03/11.

**O que muda:**
- **Faixa de placar** no topo da votação: "30 Sim" numa barra de 0 a 101, com a marca dos 51 votos Sim necessários para passar (maioria fixa de 51 em 101 cadeiras, `house.py:21-24`).
- **Tabela sem rolagem lateral** (`vote-table.tsx`): a orientação vira selo Sim/Não com quem orientou embaixo, e a explicação de "Pode desobedecer" vira uma linha abaixo do número.
- **Legenda** com as cores reais do hemiciclo (escura = Sim, cinza claro = Não), e o hemiciclo (`hemicycle.tsx`) ganha a linha tracejada dos 51 votos.
- **"Como a casa foi eleita ›"** na `house-card.tsx`, levando ao bloco da casa eleita (`elected-house.tsx`), e **"Ver votações anteriores"** no `vote-history-card.tsx`.

**Aceite:** a aba "Congresso" e o diálogo de votação em 1920 de largura, sem rolagem lateral, com o placar visível enquanto a votação está aberta.

### F205 · arquivado em 2026-11-04

*Kanban:* Jornal igual ao desenho aprovado, com histórico paginado · Melhoria · ✅ Concluído · atende N15, N31 · marco M20

**F205 — Jornal igual ao desenho aprovado, com histórico paginado.** Serve N15 e N31. A página do jornal (`features/news/pages/journal.tsx`, com `journal-paper.tsx` e `journal-entries.tsx`) ficou longe do desenho aprovado, e o usuário concorda que o aprovado era mais bonito. Ela também carregava o histórico inteiro de uma vez, sem paginação.

**O que mudou** (regras decididas em 02/11 e 03/11):
- **"Hoje" virou edição de jornal:** uma manchete grande, a de maior variação do dia (duplicata do mesmo ativo no dia vira uma só), e três menores em colunas. A variação passou a ser gravada na manchete (`change_pct`, anulável).
- **Dias anteriores** viraram linhas compactas (editoria, título, resumo, chip).
- **Histórico em rolagem contínua, um mês por página:** `useInfiniteQuery` em que cada página é um mês, aberto no mês atual; ao chegar ao fim da lista, o mês anterior carrega sozinho. A coluna da direita é o arquivo da partida: clicar num mês recomeça a lista dele, e "Voltar a hoje" restaura a abertura. "Hoje" e o arquivo ficam fixos; só a lista rola. `GET /api/news` recebe o mês.
- O chip da carteira ganhou o texto "na carteira".

**Aceite:** a página do jornal numa partida longa abre sem carregar o histórico inteiro, e a edição de "Hoje" bate com o board aprovado, rolar até o fim carrega o mês anterior sem clique e clicar num mês do arquivo salta direto para ele.

**Conferido na tela (03/11):** abre com uma requisição só (o mês atual); rolar até o fim carrega o mês anterior sem clique; o salto pelo arquivo e o "Voltar a hoje" funcionam; a busca sem resultado percorre os meses até o primeiro da partida. Ficou de fora a contagem "N manchetes em M pregões" do cabeçalho, que pede um endpoint de total.

### F206 · arquivado em 2026-11-04

*Kanban:* Carteira: percentuais com base, alturas iguais e meta na escala · Melhoria · ✅ Concluído · atende N15 · marco M20

**F206 — Carteira: percentuais com base, alturas iguais e meta na escala.** Serve N15. Na conferência de 02/11 o usuário aprovou três melhorias da carteira (`features/portfolio/`), e a quarta é um desvio do desenho aprovado:
- **Cada percentual diz a sua base:** "% dos ativos" nos blocos de distribuição (`allocation-donut.tsx`, `sector-allocation-card.tsx`) e "% do investido" na coluna da tabela de posições (`positions-card.tsx`). Setor sem linha repetida, só o ramo.
- **Setor e imposto de renda com a mesma altura** (`sector-allocation-card.tsx` e `income-tax-card.tsx`).
- **Meta no gráfico:** a linha da meta (`networth-gain-chart.tsx:35`, hoje sempre na escala do eixo) só entra na escala quando o patrimônio passa de uns 10% dela; abaixo disso, o eixo acompanha o patrimônio e a meta vira um selo acima do gráfico ("abaixo da escala, você está em 0%"). Nada além disso muda no gráfico.
- **Carteira vazia:** a mensagem "O gráfico começa no próximo pregão" que o desenho aprovado tem e o app não (`networth-chart.tsx`, componente `Empty`).

**Aceite:** a carteira com patrimônio de 7% da meta mostra o gráfico em escala útil, e os cartões de setor e imposto de renda saem com a mesma altura.

### F207 · arquivado em 2026-11-04

*Kanban:* Placar da vela com os votos de cada jogador · Correção · ✅ Concluído · atende N15, N22 · marco M20

**F207 — Placar da vela com os votos de cada jogador.** Serve N15 e N22. A conferência de 02/11 comparou o desafio da vela com o desenho aprovado, e o usuário confirmou que faltam o placar com os votos e a posição do jogador. O que o código mostra hoje: `scoreboard.tsx` só entra na janela (`challenge-window.tsx:94`) fora da sala solo e mostra contadores ("N disseram sobe", "N disseram desce") e o ✓/✗ de acerto; o backend já manda a direção de cada voto (`ChallengeVoteDTO`, em `core/dto/candle_challenge.py`), que a tela não usa; e o "Você 2º" só existe no dock minimizado (`challenge-dock.tsx:61`) e no fim (`final-panel.tsx:91`).

**O que muda:**
- Na revelação (`reveal-panel.tsx` e `scoreboard.tsx`), cada jogador aparece com o lado em que votou (sobe ou desce) ao lado do ✓/✗, como no desenho aprovado; o texto de `scoreboard.tsx:56` ("✓ e ✗ ao lado de cada nome") passa a dizer o que a tela mostra.
- Na pergunta, o placar continua mostrando só quem já respondeu (sem revelar o lado).
- A posição do jogador ("Você 2º") aparece no cabeçalho da janela (`challenge-header.tsx`) nas duas fases, e não só no dock.
- A legenda da linha do gráfico (`candle-chart.tsx`) segue o desenho aprovado.
- Passo de conferência antes de codar: abrir o desafio numa sala com dois jogadores e confirmar se o placar aparece também na pergunta e na revelação (nas capturas de 02/11 ele não apareceu, e a sala solo o esconde de propósito).

**Aceite:** numa sala com dois jogadores, a revelação mostra o voto de cada um e a posição do jogador aparece nas duas fases.

### F208 · arquivado em 2026-11-04

*Kanban:* Empréstimo: o custo inteiro antes de assinar · Melhoria · ✅ Concluído · atende N15, N33 · marco M20

**F208 — Empréstimo: o custo inteiro antes de assinar.** Serve N15 e N33. Na simulação de empréstimo (`features/credit/components/loan-offer-card.tsx`), quem decide não vê o que a assinatura muda na dívida e na nota. O usuário aprovou em 03/11 o desenho do canvas, pequeno, para sair junto da 3.3.

**O que muda:**
- Um bloco **"Se você assinar"** no resultado, com hoje e depois: dívida, parcelas por mês, alavancagem (dívida dividida pelo patrimônio) e sobra do limite.
- A comparação entre o juro e o rendimento vira um aviso amarelo com os dois números lado a lado.
- A barra do limite engrossa e diz quanto sobra.
- Os textos da escada de notas (`risk-rating-card.tsx`) sobem para 12 px, e os botões Amortizar e Quitar (`loans-table.tsx`) ganham 32 px de altura.
- Decidido em 02/11: empréstimo novo com parcela em atraso continua liberado (a tela só avisa o atraso e o estado "bloqueado" da proposta sai); o bloco projeta só a alavancagem depois do empréstimo.

**Aceite:** a simulação mostra a alavancagem de depois sem o jogador fazer conta.

### F209 · arquivado em 2026-11-04

*Kanban:* Crédito em atraso: valor do diálogo, nota do mês e aviso no topo · Melhoria · ✅ Concluído · atende N33, N15 · marco M20

**F209 — Crédito em atraso: valor do diálogo, nota do mês e aviso no topo.** Serve N33 e N15. Na conferência de 02/11 o usuário estranhou a tela de atraso: o jogador tinha caixa e a parcela não foi descontada, e os valores do diálogo pareciam divergir (botão "Pagar" em R$ 1.565,60 contra R$ 45,60 de multa e mora). O código mostra o seguinte:
- **O débito automático só olha o caixa no dia do vencimento** (`credit_book.py:494-531`, `_settle_due`): se o caixa cobre a parcela naquele dia, ela é descontada; se não cobre, a parcela vira atraso e nada é vendido, nem o cheque especial entra. Caixa que chega depois do vencimento não paga a parcela sozinho; só o botão "Pagar" paga.
- **O botão e a linha "Total" usam o mesmo número** (`overdue_charges` em `price.py:131`, somado em `pay-overdue-dialog.tsx:34`); o servidor recalcula no dia do pagamento (`credit_book.py:699`). Com o diálogo aberto e o dia do jogo avançando, o valor na tela fica velho até recarregar, e a multa e a mora do dia novo não são as mostradas.
- **A alavancagem de 0,0% na nota** vem do fechamento do mês (`overview.py:238`, `close_rating`): um empréstimo contratado neste mês só entra na nota quando o mês fecha, enquanto o resumo do topo (`credit-summary.tsx`) usa o valor ao vivo.

**O que fazer:**
1. Reproduzir no banco de teste: empréstimo com parcela vencida sem caixa, depois com caixa; abrir o diálogo, avançar o dia e comparar o "Total" com o valor cobrado. Escrever um teste do backend para o valor cobrado no dia seguinte e do front para o diálogo recarregar o valor a cada dia (`pay-overdue-dialog.tsx`), e corrigir o que o teste mostrar (`fix:`).
2. A nota mostra, ao lado da alavancagem, que ela é a do último fechamento ("fechamento de <mês>"), e o texto "muda no fim do mês" fica visível quando há empréstimo novo (`risk-rating-card.tsx`).
3. Aviso do desenho aprovado em 03/11 (`feat:`): um aviso vermelho no topo da página diz qual parcela atrasou, há quanto tempo e quanto já custou de multa, e traz o botão Pagar; o cartão de parcelas do topo soma o atraso; a lista Pagamentos abre com a parcela atrasada; o mês atrasado no histórico ganha rótulo vermelho além da cor.

**Aceite:** o valor do botão "Pagar" é o mesmo cobrado, em qualquer dia, e a página de crédito com parcela em atraso mostra o aviso no topo.

### F210 · arquivado em 2026-11-04

*Kanban:* Comparar partidas: eixos em grade e Risco inteiro · Melhoria · ✅ Concluído · atende N6, N15 · marco M20

**F210 — Comparar partidas: eixos em grade e Risco inteiro.** Serve N6 e N15. A página de comparação (`features/statistics/pages/compare-simulations.tsx`) tem o cartão de nota por eixo (`statistics-report/player-score-card.tsx`) estreito demais: o "0" do cartão Risco continua colado na borda em 1920 de largura, mesmo depois da correção de 02/11, e o ranking corta a coluna Pregões. O usuário aprovou em 03/11 o desenho do canvas.

**O que muda:**
- Título e explicação da nota em linha inteira; os seletores de jogador numa linha própria abaixo (o título vira "Nota de <jogador>" ao escolher outro).
- Os eixos numa grade 2×2 de uns 500 px cada, onde cada métrica cabe numa linha; isso resolve o Risco, que no layout de 4 colunas não tem espaço.
- O ranking tira a barra de retorno e fica com o número colorido, o que libera espaço para mostrar Pregões (dias de pregão jogados) sem corte.
- Nada mais muda de ordem.

**Aceite:** a comparação em 1920 de largura sem valor colado na borda nem coluna cortada.

### F212 · arquivado em 2026-11-04

*Kanban:* Paleta de cores de jogadores e partidos · Melhoria · ✅ Concluído · atende N20, N15 · marco M20

**F212 — Paleta de cores de jogadores e partidos.**
Serve N20 e N15. As 13 cores saíram de um script que maximiza a menor distância CIEDE2000 entre cada par na visão normal e nas simulações de protanopia, deuteranopia e tritanopia, com 3:1 de contraste sobre o fundo claro, sigla legível (4,5:1) em branco ou tinta e sem vermelho nem verde puros. O par mais parecido passou de 4,5 a 8,5 para 17,2 na visão normal, 11,0 na protanopia, 11,2 na deuteranopia e 8,6 na tritanopia. Dez são dos jogadores (`chart-1` a `chart-10`, cada uma no lugar da antiga mais parecida) e três dos partidos do computador (UPR cinza, ACI petróleo, MNV oliva). O partido de jogador escolhe entre as dez cores de jogador, já marcada a de quem funda quando está livre, e a sigla do partido usa o texto da cor de jogador de mesmo hex. O ranking de partidos das Estatísticas ainda manda o cinza `#7d879b` para todo partido do computador.

### F213 · arquivado em 2026-11-04

*Kanban:* Pendências: consequência inteira e Pagar em destaque · Melhoria · ✅ Concluído · atende N15 · marco M20

**F213 — Pendências: consequência inteira e Pagar em destaque.** Serve N15. A lista de pendências (popover da barra lateral, `features/pending/components/pending-menu-item.tsx`, com `pending-row.tsx` por item) corta a consequência de cada item, a gravidade só se distingue pela cor da borda e a dica tem texto pequeno e apagado. O desenho da lista foi aprovado no canvas em 03/11.

**O que muda:**
- **Consequência inteira em linha própria** (`pending-row.tsx`): o texto de "quando some" e o detalhe deixam de ser cortados e ganham uma linha cada.
- **Gravidade também em texto:** o item grave leva a palavra "Grave", além da borda vermelha, para quem não distingue as cores.
- **Dica em 12 px com contraste:** a legenda ("Vermelha quando já custa dinheiro, âmbar quando ainda dá tempo.") sobe para o rodapé da lista, com cor de texto legível.
- **Pagar como botão principal** da linha; a ação de cada item (rótulo de `pendingTarget`) usa a variante principal do botão.
- **Lista de 400 px de largura** (o popover hoje tem `w-80`, 320 px).

**Aceite:** o popover em 1920 de largura, com uma pendência grave e uma leve, sem texto cortado e com a gravidade legível sem depender da cor.

### F214 · arquivado em 2026-11-04

*Kanban:* Central de dados: tabela que cabe no cartão · Melhoria · ✅ Concluído · atende N15 · marco M20

**F214 — Central de dados: tabela que cabe no cartão.** Serve N15. A tabela de séries da Central de dados (`features/import-assets/components/series-table.tsx`, página `import-assets.tsx`) rola de lado e deixa o botão de atualizar azul em todas as linhas, o que apaga a ação em massa. O desenho foi aprovado no canvas em 03/11.

**O que muda:**
- **Sem rolagem lateral:** as colunas Série, Setor · segmento, Dados reais até, Situação e Ações cabem no cartão em 1920 de largura; texto longo termina em reticências e mostra o conteúdo inteiro no hover.
- **Linha de cerca de 62 px** (hoje a altura varia com o conteúdo).
- **"Atualizar" por linha em contorno**; o azul cheio fica só na ação em massa "Atualizar desatualizadas (n)" do cabeçalho do cartão.
- **Selo "Parou em …"** (o `Badge` de aviso da coluna Situação) mantido e alinhado à coluna, sem quebrar a linha.

**Aceite:** a página `/import-assets` em 1920 de largura sem rolagem lateral e com uma única ação em azul cheio.

### F215 · arquivado em 2026-11-04

*Kanban:* Backtest: formulário do período sem estouro · Melhoria · ✅ Concluído · atende N15 · marco M20

**F215 — Backtest: formulário do período sem estouro.** Serve N15. No formulário do backtest em modo lista (`features/backtest/components/backtest-form.tsx`), a coluna do período e dinheiro (`period-card.tsx`, com o `period-picker.tsx` compartilhado) estoura: os atalhos e as datas passam da borda. O usuário viu o estouro ao testar o backtest em 03/11. O desenho foi aprovado no canvas em 03/11.

**O que muda:**
- **Coluna do período com 440 px** (hoje `grid-cols-[360px_minmax(0,1fr)]`), as estratégias (`participant-list.tsx`) ocupam o resto.
- **Atalhos em duas linhas** no `period-picker.tsx` (hoje `grid-cols-[4fr_2fr]`), e **datas Início e Fim lado a lado**.
- **Campos inteiros:** nome, saldo inicial e aporte mensal cabem sem corte.
- O seletor de período é compartilhado: a mudança vale também para onde ele é usado.

**Aceite:** `/backtest/new` em modo lista, em 1920 de largura, sem texto cortado nem rolagem lateral na coluna do período.

### F97 · arquivado em 2026-11-07

*Kanban:* SELIC nas mãos do governo · Feature · ✅ Concluído · atende N34 · decisões D19, D14, D20 · marco M21

**F97 — SELIC nas mãos do governo.** Ligado à N34; uma opção da expansão "Governo & Política" (F95), no lugar do Banco Central autônomo, que continua sendo o padrão. (1) **Ritmo do Copom:** o governo decide a SELIC em reuniões a cada 45 dias, como o Copom, que se reúne 8 vezes por ano desde 2006; entre reuniões ela não muda. (2) **Teto por reunião, pelo que aconteceu de verdade.** Das 150 mudanças da meta da SELIC entre 2000 e outubro de 2026 (série do Banco Central): 34 foram de 0,25 ponto, 67 de 0,5, 19 de 0,75, 19 de 1, 7 de 1,5, uma de 2, uma de 2,5 e duas de 3; desde 2006, nunca passou de 1,5. O teto vem do IPCA de 12 meses: 0,75 ponto em tempo normal (80% das mudanças reais), 1,5 com o IPCA acima do teto da meta (a meta mais a tolerância de 1,5 ponto), como em 2021 e 2022, e 3 com o IPCA acima de 15%, o que só aconteceu em 2002 e 2003. (3) **O efeito vem do juro real, contínuo e sem faixa morta.** Juro real é a SELIC menos o IPCA de 12 meses; o juro neutro, que nem aquece nem esfria, é 5%, perto da estimativa do Banco Central. A distância até o neutro age pelo mecanismo de efeito por cima das séries da F106: cada ponto abaixo do neutro, mantido por um ano, sobe o IPCA em uns 0,3 ponto ao longo dos 4 trimestres seguintes, com o pico no 2º e no 3º (o modelo Samba do Banco Central), e cada ponto acima o derruba na mesma medida. Abaixo do neutro o crescimento aquece na hora; acima, esfria e a bolsa cai pelo coeficiente da D14. Como o efeito é contínuo, nenhuma faixa de juro sai de graça. Os limites de 2% e 7% de juro real servem só para os avisos e para a reação dos grupos (D19): abaixo de 2%, aposentados e quem vive de investimento perdem apoio; acima de 7%, quem trabalha e empreende. (4) **Credibilidade.** Cada reunião que deixa o juro real abaixo do neutro com o IPCA acima da meta gasta credibilidade; cada reunião que aperta devolve um pouco, devagar. Com pouca credibilidade a inflação reage mais rápido ao juro baixo, porque o mercado já espera que ela suba, e o prêmio de risco dos títulos (F128) sobe: o governo que usou a SELIC para ganhar a eleição herda uma inflação que não cede. A tela mostra a credibilidade com uma dica do que ela mede e do que a move. O 0,3 é ordem de grandeza dos modelos semiestruturais e se calibra no playtest; não se mede no histórico do banco, porque a SELIC reage à inflação e a regressão direta sai com o sinal trocado. Fontes: [Relatório de Inflação de junho de 2013, box do Samba](https://www.bcb.gov.br/content/ri/relatorioinflacao/201306/RELINF201306-ri201306b6p.pdf); [um modelo semiestrutural simples](https://coolassessor.substack.com/p/um-modelo-semiestrutural-simples); [Blog do IBRE sobre o efeito da SELIC](https://blogdoibre.fgv.br/posts/deve-o-bc-reduzir-selic-replica-jose-julio-senna).

**Entregue em 05/11.** Decidido com a Lilo na implementação: (1) o efeito na inflação mede o desvio da história, 0,3 × (juro real da história − juro real da partida), como o crescimento (D20); o neutro de 5% fica para a credibilidade, os avisos e os grupos. (2) O efeito vale nos dois modos: no Banco Central autônomo, a reação de 1,5 ponto de SELIC por ponto de IPCA passa a trazer a inflação de volta. (3) Os grupos reagem ao juro real com a faixa de 2% a 7% em toda partida, no lugar do fator da SELIC nominal contra 10%. (4) A reunião não pausa o jogo: o presidente marca a decisão antes, ela vale do dia seguinte à reunião, uma pendência avisa nos 7 dias anteriores sem decisão, sem decisão a SELIC fica, e o presidente do computador decide como o Banco Central autônomo, dentro do teto. Até o primeiro presidente de jogador tomar posse, o Banco Central decide como na história. A credibilidade perde 4 por ponto de juro real abaixo do neutro (até 20 por reunião) com o IPCA acima da meta e ganha 3 a cada alta; em 0, soma 2 pontos ao prêmio da dívida e dobra o efeito, que chega mais cedo. A janela da reunião parte da SELIC efetiva guardada (13,65% com a meta em 13,75%) e vai nos passos de 0,25 dentro do teto. Card do governo na aba Contas e escolha no lobby; retrato do card no canvas. Fica para o playtest: calibrar o 0,3, a perda de credibilidade e a faixa dos grupos; e mostrar a escolha da SELIC no resumo do lobby.

### F165 · arquivado em 2026-11-07

*Kanban:* Tela do Tesouro: títulos pelo risco do governo · Feature · ✅ Concluído · atende N34 · marco M21

**F165 — Tela do Tesouro: títulos pelo risco do governo.** Serve N34. Com o prêmio de risco (F128), a taxa dos títulos conta a história do governo: sobe quando a dívida cresce. Hoje o Tesouro sai misturado na vitrine mensal da renda fixa, sorteado como os títulos dos bancos e com o prêmio somado à taxa (`fixed_income/factory/__init__.py`). (1) **O Tesouro sai da renda fixa e ganha item próprio** no menu Mercado, logo abaixo de Renda fixa; a renda fixa fica com CDB, LCI e LCA, no sorteio de hoje, e aponta para o Tesouro. (2) **Catálogo fixo, como o Tesouro Direto:** seis títulos sempre à venda, numa escada de prazos: um Selic de uns 3 anos, dois Prefixados (uns 3 e uns 7 anos) e três IPCA+ (uns 5, 10 e 20 anos), com vencimento em datas fixas (Selic em 1º de março, Prefixado em 1º de janeiro, IPCA+ em 15 de maio). No fechamento do ano, o título cujo prazo caiu abaixo do piso do degrau sai da vitrine e entra o seguinte da escada (ex.: o Prefixado 2029 dá lugar ao Prefixado 2032); quem comprou segue com ele na carteira. Quem quer reinvestir no mesmo título o acha por anos. (3) **Taxa revista todo mês, sem sorteio**, no fechamento, junto com o prêmio: Selic = SELIC + 0,10 + prêmio; Prefixado = SELIC − 1 + 0,15 por ano de prazo + prêmio; IPCA+ = IPCA + (SELIC − IPCA + 0,10 por ano de prazo + prêmio). Quem compra trava a taxa do dia; duas compras do mesmo título em meses diferentes são duas posições. (4) **A tela mostra** os títulos à venda, com a taxa aberta em "taxa base + prêmio de risco do país" e a compra dali mesmo; a taxa de cada tipo ao longo da partida, em "equivale hoje" (% ao ano, com o IPCA de 12 meses no IPCA+), com a dívida pública ÷ PIB no mesmo eixo de tempo; e o termômetro do risco: o prêmio atual, a dívida ÷ PIB e quanto falta para a próxima faixa. As faixas são só de leitura, a fórmula do prêmio segue contínua: Sem prêmio (até 50% do PIB), Moderado (50% a 80%), Alto (80% a 100%) e Crítico (acima de 100%); a dica da dívida ÷ PIB passa a usar as mesmas faixas. Cada métrica tem uma descrição curta e uma dica com a definição e como ler. Para o gráfico, o backend guarda a taxa de cada título e o prêmio em cada fechamento de mês. (5) Sem a expansão Governo & Política, a tela existe com a taxa base, sem prêmio e sem termômetro. A marcação a mercado (F177) se faz junto: o desenho das duas está no canvas, na linha do Tesouro.

### F177 · arquivado em 2026-11-07

*Kanban:* Marcação a mercado do Tesouro · Feature · ✅ Concluído · atende N34 · marco M21

**F177 — Marcação a mercado do Tesouro.** Serve N34; feita junto com a tela do Tesouro (F165), no mesmo desenho do canvas. Na vida real, quem compra um Prefixado e vê as taxas subirem perde dinheiro se vender antes do vencimento: um título de 12% ao ano vale menos quando o mercado paga 15%, porque ninguém paga o mesmo preço por 12% podendo ter 15%. Os títulos do Tesouro ganham resgate antes do vencimento, em qualquer dia, inteiro ou em parte: o Selic pelo valor acumulado, o Prefixado e o IPCA+ pelo preço de hoje, o valor no vencimento trazido a valor presente pela taxa de hoje do mesmo título (o catálogo da F165 é fixo, então o título vendido é o mesmo que está à venda). O Tesouro recompra pela mesma taxa em que vende, sem diferença; o ganho ou a perda vem só da taxa ter mudado desde a compra. IR regressivo sobre o ganho, como no vencimento; com perda, sem IR. Como a taxa muda no fechamento do mês, o preço anda todo dia pelo tempo e salta no fechamento. A tela do Tesouro lista os títulos do jogador com a taxa da compra, a de hoje, o valor de hoje, a marcação e o valor no vencimento, e a venda mostra o que se recebe hoje ao lado do que se receberia esperando; a carteira mostra o ganho ou a perda da marcação ao lado do rendimento. O risco do governo fica palpável para quem investe, e o presidente com Prefixado na carteira perde com a própria gastança. Mexe na renda fixa toda (`liquidity.py`, `fixed_broker.redeem`), que hoje só resgata antes do vencimento o que tem liquidez diária.

### F191 · arquivado em 2026-11-07

*Kanban:* Economia interligada: bolsa, PIB, IPCA, SELIC, desemprego e dívida · Feature · ✅ Concluído · atende N34 · decisões D20 · marco M21 · dependência de F194

**F191 — Economia interligada: bolsa, PIB, IPCA, SELIC, desemprego e dívida.** Serve N34; condicionado por D20. A economia da partida passou a ser a história mais o desvio que o governo causa. Cada fechamento de mês calcula a partida e a história lado a lado (`government/linked_economy.py`, o `LinkedEconomy`, chamado no tick antes dos preços do dia), e as ligações saem da diferença entre as duas (`economy/links.py`):
- **Curva de Phillips:** cada ponto de desemprego abaixo da história soma 0,35 ponto ao IPCA.
- **Risco fiscal:** cada ponto de prêmio acima da história soma 0,5 ponto ao IPCA, pesa na bolsa como um ponto de SELIC (−2,9%) e encarece o crédito na mesma medida.
- **PIB → bolsa e arrecadação:** cada 1% de PIB acima da história levanta a bolsa em 2,5% (pelo beta) e soma 0,06 ponto do PIB de receita.
- **Ciclo fiscal:** o seguro-desemprego custa 0,05% do PIB por ponto de desemprego acima da história, e o impulso fiscal (a piora do primário sem obras em 12 meses) soma metade ao crescimento.

O overlay das séries (`economy/layer.py`, `EconomyLayer`) soma os pontos do gasto e das ligações, e a reação do Banco Central (1,5 vez a inflação somada) virou a função única `central_bank_reaction`, que a SELIC do governo vai trocar. Cada mês fechado vale a partir do dia 1 do mês seguinte.

O crescimento do PIB e o desemprego viraram séries baixadas do SGS (PIB do IBGE em 4 trimestres e desocupação da PNAD Contínua), na Central de dados, e são a história da partida; o modelo cobre só onde não há dado. A dívida paga taxa mista (45% na SELIC do dia, 55% na média de 36 meses do que os títulos travaram) e o prêmio segue sem teto. O juro do mês passou a incidir sobre a dívida anterior. A dívida ÷ PIB reproduzida com a série da partida fecha: o resultado é nominal, e a razão anda pelo juro menos a inflação e o crescimento. O que a subia com SELIC baixa era o prêmio cobrado sobre a dívida inteira, que a taxa mista corrige. O painel agora abre a variação em juro, crescimento, inflação e primário.

Na tela de Economia, o cartão de efeitos lista medidas e ligações; o do crescimento mostra a série do IBGE mais as quatro parcelas (juro real, bolsa, obras, impulso); o do desemprego, a história mais o que a partida somou; o da dívida, a taxa média e de onde veio a variação de 12 meses. A seção "A economia interligada" do guia do governo explica tudo. O peso da bolsa no crescimento era 0,05 mesmo: o "5" do registro antigo era erro de digitação.

Limitação: as linhas das ligações no painel foram conferidas em teste automatizado, mas não numa partida com medidas aprovadas no app. O banco principal precisa da migration e de baixar as duas séries novas na Central de dados.

### F192 · arquivado em 2026-11-07

*Kanban:* Gerador de futuro: inflação por regime e horizonte em anos · Melhoria · ✅ Concluído · atende N12 · marco M21

**F192 — Gerador de futuro: inflação por regime e horizonte em anos.** Serve N12. O choque de inflação, que era um pulso no começo do futuro, virou dois controles: o nível (de −5 a +20 pontos, permanente: a SELIC sobe 1,5× na subida e assenta em 1×) e os surtos (frequência de 0 a 5 por década e intensidade de 2 a 20 pontos, sorteados por ano a partir da semente). O "Começar em" saiu. O "até quando" virou escolha de ano, com teto de 30 anos: a prévia de 30 anos leva 0,41 s, abaixo do 1 s que pediria um aviso, então não há aviso.

A prévia ganhou o crescimento do PIB e o desemprego, calculados mês a mês pelo modelo de `economy/growth.py` a partir da SELIC, do IPCA e da bolsa gerados, sem gravar nada. Na Central, o PIB e o desemprego aparecem com uma cor e uma legenda próprias, "calculado na partida", no trecho depois do dado real.

Decidido na revisão, em 06/11: no nível, a bolsa reage ao juro real (a SELIC acima da inflação somada), e não à SELIC inteira, e todo ativo recebe a inflação do nível no nominal, qualquer que seja o beta. Com +10, o Ibovespa descontada a inflação fica 13% abaixo do futuro sem nível no sexto mês e volta em uns 4 anos; em 10 anos a bolsa real fica parecida em qualquer nível. O alvo do crescimento do PIB passou a descontar a inflação da bolsa, como já descontava do juro, na partida e na prévia: com +10, o PIB cai na transição e, depois de 10 anos, fica a menos de 0,5 ponto do PIB sem nível. O tempo do nível e dos surtos conta os pregões do calendário gerado (260,9 por ano), para que um ano deles seja um ano do IPCA mensal. Fica para o playtest: arrastar o slider do nível no navegador e ver a prévia reagir.

### F196 · arquivado em 2026-11-07

*Kanban:* Evolução do patrimônio por tipo de renda variável · Melhoria · ✅ Concluído · atende N16

**F196 — Evolução do patrimônio por tipo de renda variável.** Serve N16. Hoje a evolução do patrimônio (`portfolio/components/networth-chart.tsx`) tem as visões "Ganho" e "Por classe", que separa renda fixa, renda variável e caixa, um painel por classe. O playtest de 31/out pediu ver a renda variável aberta por tipo.

**O que muda:** uma visão "Por tipo", ao lado de "Por classe", com um painel por tipo de renda variável (Ações, FII, ETF, BDR e Cripto) no mesmo estilo dos painéis de hoje; o tipo que a carteira nunca teve não ganha painel. O backend soma a série da carteira pelo tipo do ativo, que já está no cadastro, no mesmo endpoint da visão por classe. Sem rodada no canvas: o layout é o da visão por classe.

### F216 · arquivado em 2026-11-07

*Kanban:* Pontas soltas das features entregues · Correção · ✅ Concluído · atende N15, N34 · marco M21

**F216 — Pontas soltas das features entregues.** Serve N15 e N34. Perguntas que ficaram abertas em features já concluídas e arquivadas, decididas uma a uma em 05/nov. Três viram conserto aqui. (1) **Governo do computador eleito:** o partido do computador que vence a eleição toma posse sem presidente (`state.py`, `pending_term` com `president_id` nulo), e `caretaker()` em `government_book.py` só reconhece o computador que assume por impeachment sem vice (`term.succession`); o mandato eleito passa quatro anos sem medida. O conserto é `caretaker()` (e com ele `governs()` e `_propose_as_caretaker`) valer para todo mandato de partido do computador sem presidente, eleito ou herdado; teste de que o computador eleito propõe com a fila vazia. (2) **Parcela com o jogador negativado:** reproduzir no app de teste (banco de teste, backend 8100 e Vite 5273) a parcela que vence sem caixa, o selo "Negativado", a pendência de atraso e o pagamento por ela, conferindo caixa, multa, juros de atraso e a pendência que some; o backend já tem os testes em `test_credit_book.py`, e o bug que aparecer na tela é consertado aqui. (3) **Logs do bot e da estratégia:** `bot-log-sheet.tsx` e `strategy-log.tsx` trocam o texto fixo "A conexão com a partida caiu…" pela mensagem de erro do servidor, como nas páginas do governo. Ficam assim, decididas: o artigo masculino antes da sigla do partido ("ao ACI"), que é o uso comum para sigla; o erro único por página em Governo, Eleição e Economia, que leem o painel numa consulta só; as cinco peças do board da Campanha que o app não tem (passo "Rival" desabilitado, tabela "Comício: extremos dobrados", cartões de reparação, "O que a manchete conta" e do partido do computador), e o board deixa de ser referência para elas; as manchetes novas como estão escritas; o clique no interruptor do Especialista com o Personalizado ativo, que segue aplicando direto; e a meta de 250 pontos da nota de craque. Os marcadores de notícia no gráfico de preço, que não têm board, ficam na F167. Gatilho: a 3.4, na posição do plano.

### F217 · arquivado em 2026-11-07

*Kanban:* Correções da 3.4 · Correção · ✅ Concluído · atende N15 · marco M21

**F217 — Correções da 3.4.** Lote dos consertos achados no playtest de 04/11, em main, em `fix:`:
- (1) **Log das ordens do bot** (`statistics-report/bot-log-sheet.tsx`): o painel tem 520 px e a tabela não quebra linha (`whitespace-nowrap` em `ui/table.tsx`), então rola na horizontal. Alargar o painel e deixar as colunas de texto quebrarem; a comparação com uma partida de versão antiga pelo navegador mostra como era.
- (2) **Radar na aba Partido da preparação** (`preparation/party-found-tab.tsx`): o mesmo `ProfileRadar` da tela de fundar partido no jogo (`flags-picker.tsx`).
- (3) **Pendências sempre na barra lateral** (`pending-menu-item.tsx`): o item aparece também sem pendência, e o clique abre "Sem pendências".
- (4) **Selo de pausa só "Pausado"** (`layouts/partial/topbar.tsx`), com o motivo numa dica ao passar o mouse.
- (5) **Jornal rola a página inteira** (`journal-paper.tsx`): a lista deixa de ter rolagem própria, e o "Arquivo da partida" fica fixo na lateral como navegação.
- (6) **Estratégias repetem a ordem:** o comprar e segurar, e outras, tenta comprar todo dia que tem caixa para uma cota (`buy_and_hold.py`), e cada recusa vira uma linha de erro no log (`runner._execute`). Reproduzir, achar o motivo da recusa e fazer as estratégias esperarem em vez de repetir.
- (7) **Selects de jogador e partido com avatar e marca**, na lista e no valor escolhido: candidato e vice em `ticket-dialog.tsx` e `party-found-tab.tsx`, com `PlayerOption` e `PartyMark`.

### F218 · arquivado em 2026-11-07

*Kanban:* Textos que explicam o óbvio ou o sistema por dentro · Melhoria · ✅ Concluído · atende N15 · marco M21

**F218 — Textos que explicam o óbvio ou o sistema por dentro.** Serve N15. Cortados os textos das telas que o jogador vê e aprovou no app: o card de novo empréstimo, o card do partido, as telas de eleição e orientação do partido e a tela de governo antes da posse. Os diálogos e as telas que a varredura listou e não foram revisados no app ficaram como estão, sem corte.

### F219 · arquivado em 2026-11-07

*Kanban:* Terminal do backend sem o aviso do pandas do yfinance · Correção · ✅ Concluído · atende N26 · marco M21

**F219 — Terminal do backend sem o aviso do pandas do yfinance.** Serve N26. Achado no playtest de 05/11: o yfinance, ao baixar as séries, disparava `Pandas4Warning` (o parâmetro `inplace` em `DataFrame.drop`, `rename` e `sort_index`) a cada download, e o aviso entupia o terminal do backend. A 1.8.0, que não usa mais `inplace`, exige o curl-cffi 0.17, que trava toda requisição até o timeout; o yfinance ficou na 1.7.0, com o curl-cffi limitado abaixo da 0.17, e o aviso é filtrado só quando vem do código do yfinance, no `main.py`.

### F222 · arquivado em 2026-11-07

*Kanban:* Resgate automático de renda fixa para cobrir despesas · Feature · ✅ Concluído · atende N34 · marco M21

**F222 — Resgate automático de renda fixa para cobrir despesas.** Serve N34; vem junto com a tela do Tesouro (F165) e a marcação a mercado (F177). Hoje o caixa que não cobre a despesa do mês, o imposto de renda ou a parcela do empréstimo vira cheque especial ou parcela atrasada, mesmo com dinheiro parado na renda fixa. A regra nova põe uma porta só para os débitos automáticos, `SimulationEngine.cover_before_debit(client, needed, kind)`: se o caixa é menor que o necessário, ela vende títulos antes de debitar, na ordem (1) liquidez diária e Tesouro Selic, da menor taxa para a maior, e (2) só com a opção ligada, Prefixado e IPCA+, do que perde menos (ou ganha mais) para o que perde mais na marcação. Se não der para cobrir tudo, cobre o que dá; a venda é ação do sistema e não passa por `_ensure_can_operate`. Passam pela porta: despesa mensal e imprevisto do viver de renda, DARF, parcela de empréstimo (antes do teste de caixa, para a parcela não atrasar com saldo em renda fixa) e a contribuição mensal automática da campanha; o juro do cheque especial fica de fora, porque é consequência de não ter coberto. Cada resgate vira um toast para o jogador (`ToastType.AUTO_REDEEM`): "Resgatado R$ X de <título> para cobrir <despesa>". A opção `cover_with_treasury` (desligada por padrão) mora nas preferências do usuário, com o interruptor no cabeçalho de "Seus títulos" da tela do Tesouro. `overdraft_cover` e a ação de cobertura do card de vida saem; o card passa a mostrar uma linha dizendo se a cobertura está ligada, com link para o Tesouro.

**Aceite:** ordem de resgate coberta por teste; opção desligada não vende Prefixado nem IPCA+; cobertura parcial; parcela de empréstimo coberta antes de atrasar; toast emitido; testes em `tests/test_auto_cover.py`.

### F223 · arquivado em 2026-11-07

*Kanban:* Credibilidade do Banco Central medida contra a história · Correção · ✅ Concluído · atende N34 · decisões D20 · marco M21

**F223 — Credibilidade do Banco Central medida contra a história.** Serve N34; condicionado por D20. **Sintoma:** na partida com a SELIC nas mãos do governo, um presidente que marca exatamente a SELIC da história em toda reunião perde credibilidade sem ter feito nada diferente. Simulada de 2001 a 2025, ela cai para 32 em 2012–2013, fica presa perto de 55 de 2016 a 2018, zera em dezembro de 2019 e fica em 0 até 2021. Com 0, a dívida paga 2 pontos de prêmio a mais, o que soma cerca de 1 ponto ao IPCA pelo risco fiscal, tira cerca de 5,8% da bolsa no trimestre e dobra o efeito do juro real na inflação. Com o Banco Central autônomo, a mesma janela fica em 100. **Reproduzir:** aplicar `next_credibility` às reuniões de `meeting_days` de 2001 a 2025, com a SELIC e o IPCA guardados. **Causa** (`next_credibility` em `backend/features/economy/monetary.py`, chamada por `_hold_selic_meeting` no `government_book.py`): (1) compara o juro real com o neutro fixo de 5%, e não com o juro real da história no mesmo dia, e cobra de novo o que a série real já contém, contra a D20; (2) só devolve credibilidade com alta da SELIC, e entregar a inflação na meta nunca a reconstrói (em 2016–2018 o IPCA caiu de 10,7% para 2,5% e a credibilidade não voltou); (3) dispara com o IPCA acima da meta, e não acima da meta mais a tolerância (em dezembro de 2019, 4,31% contra a meta de 4,25%, dentro da tolerância de 1,5 ponto, tirou 15,8 pontos). **Conserto:** (1) a reunião tira credibilidade quando o juro real da partida fica abaixo do da história (SELIC e IPCA guardados no dia) e o IPCA em 12 meses da partida passa da meta mais a tolerância: 4 pontos por ponto abaixo da história, até 20; (2) devolve 3 quando sobe a SELIC ou quando o juro real da partida fica igual ou acima do da história; (3) `_hold_selic_meeting` passa o juro real da história e a `inflation_tolerance` do dia. Os testes da credibilidade e o trecho da credibilidade em `docs/docs/como-usar/governo.md` mudam junto. **Aceite:** um presidente que copia a SELIC da história de 2001 a 2025 termina toda reunião com credibilidade 100. **Gatilho:** agora, antes do release da 3.4.

### F224 · arquivado em 2026-11-07

*Kanban:* Primário que estabiliza a dívida no painel da Economia · Feature · ✅ Concluído · atende N34, N41 · decisões D20 · marco M21

**F224 — Primário que estabiliza a dívida no painel da Economia.** Serve N34 e N41; condicionado por D20. Hoje o painel da Economia mostra a dívida/PIB, a taxa média que ela paga e o que a moveu nos últimos meses (juros, crescimento, inflação e primário, em `debt_summary` de `backend/features/economy/panel.py`), mas não diz quanto superávit seguraria a dívida parada. O jogador passa a ver, ao lado do resultado primário, o **primário que estabiliza a dívida**: o superávit, em % do PIB, que mantém a dívida/PIB no mesmo lugar. A conta é s = d × (r − g) / (1 + g), com d a dívida/PIB, r a taxa nominal média que a dívida paga (a mista, que `budget.debt_rate` já calcula) e g o crescimento nominal do PIB em 12 meses (o crescimento real da partida mais o IPCA). Exemplo: dívida de 80% do PIB, taxa de 12% e PIB nominal crescendo 8% pedem 0,8 × 0,04 / 1,08 ≈ 3,0% do PIB de superávit; com um primário de 1%, a dívida sobe cerca de 2 pontos do PIB por ano. A linha mostra os dois números e a diferença em palavras ("faltam 2,0 pontos do PIB de superávit para a dívida parar de subir"), com o número da história ao lado, que é a régua da D20. A dica traz a definição, o exemplo e o que é bom e ruim: primário acima do que estabiliza faz a dívida cair; abaixo, ela sobe, e com r acima de g sobe sozinha, que é a espiral da dívida. **Mecanismo:** função pura `stabilizing_primary(debt, rate, nominal_growth)` em `backend/features/economy/`, no molde da de `backend/domain/debt.py` do [EconomicStatistics](https://github.com/LiloMarino/EconomicStatistics); o `DebtSummaryDTO` ganha o primário que estabiliza da partida e o da história, e o `pnpm openapi` regenera os tipos do front. **Gatilho:** depois da credibilidade medida contra a história, antes do release da 3.4.

### F228 · arquivado em 2026-11-07

*Kanban:* Gasto do governo contado uma vez só na inflação · Correção · ✅ Concluído · atende N34 · decisões D20 · marco M21

**F228 — Gasto do governo contado uma vez só na inflação.** Serve N34; condicionado por D20. Uma medida de gasto chega à inflação por dois caminhos. O direto é `INFLATION_PER_STEP` em `backend/features/government/spending_effects.py`: cada passo de auxílio ou de reajuste de aposentado soma 0,25 ponto ao IPCA de 12 meses, o de servidor 0,20 e o de obras 0,15. O indireto passa pelo resto da economia. O gasto piora o primário, e o impulso fiscal (`IMPULSE` em `backend/features/economy/links.py`) empurra o PIB. As obras ainda somam PIB direto, por `GROWTH_PER_STEP`. O PIB maior baixa o desemprego pela lei de Okun (`OKUN` em `growth.py`), e o desemprego abaixo do normal soma inflação pela curva de Phillips (`PHILLIPS` em `links.py`). Se o passo direto foi pensado como o efeito inteiro, o indireto conta o mesmo gasto duas vezes. A estimativa, sem medição, é de 10 a 20% a mais. **Mecanismo:** script de CLI no molde de `.claude/trabalho/economia/calibrate.py`, sobre o banco de teste. Ele roda a mesma partida com e sem o caminho indireto (com o impulso e o PIB das obras zerados) para um passo de cada medida e mede, mês a mês por 36 meses, quanto de IPCA cada caminho soma. Se o indireto passar de 20% do direto no pico, `INFLATION_PER_STEP` é descontado até o total voltar ao valor de hoje, e o teste da medida passa a conferir o total. Abaixo disso, fica como está e entra como simplificação na página da docs sobre gasto e inflação. **Aceite:** a medição registrada com o número de cada medida, e o IPCA somado por um passo, pelos dois caminhos juntos, dentro de 10% do valor de `INFLATION_PER_STEP`. **Gatilho:** depois do primário que estabiliza a dívida, antes da calibragem da partida longa. **Medição:** `.claude/trabalho/economia/measure_f228.py`, sobre o banco de teste, um passo de cada medida vigente em janeiro, 36 meses, com e sem o impulso fiscal e o PIB das obras (o `MacroCourse` com os dois zerados); quatro partidas (2006, 2011, 2016 e 2021) deram o mesmo resultado dentro de meio ponto percentual. No mês em que o efeito direto enche (o 6º), o indireto soma ao IPCA 0,009 ponto no auxílio (3,5% dos 0,249 do direto), 0,002 nos servidores (0,9% de 0,199), 0,004 nos aposentados (1,7% de 0,249) e 0,013 nas obras (8,8% de 0,149). A soma dos dois caminhos no pico fica em 102,4% a 103,1% de `INFLATION_PER_STEP` no auxílio, 99,9% a 100,5% nos servidores, 100,7% a 101,3% nos aposentados e 107,3% a 108,5% nas obras, todas dentro dos 10% do aceite. Aos 24 meses o direto caiu a cerca de um terço do pico e o indireto, que chega devagar pelo desemprego, ficou em 0,033 no auxílio (0,083 de direto), 0,012 nos servidores (0,067), 0,029 nos aposentados (0,083) e 0,090 nas obras (0,050); nas obras ele ainda sobe aos 36 meses (0,113), porque o PIB a mais deixa o desemprego abaixo da história sem voltar. **Decisão:** o indireto fica abaixo dos 20% do direto no pico, então `INFLATION_PER_STEP` não muda e o número do passo vale como o efeito total; o indireto tardio das obras vai para a calibragem da partida longa. A simplificação entrou no trecho do gasto de `docs/docs/como-usar/governo.md`.

### F229 · arquivado em 2026-11-07

*Kanban:* Calibragem da economia numa partida de 10 anos · Spike · ✅ Concluído · atende N34 · decisões D20 · marco M21

**F229 — Calibragem da economia numa partida de 10 anos.** Serve N34; condicionado por D20. Mediu a partida longa com um presidente jogando, de jan/2001 a dez/2010, sobre o banco de teste, com os scripts `calibrate10.py`, `analyze10.py` e `report10.py` em `.claude/trabalho/economia/`. Cinco presidentes roteirizados rodaram, cada um com a SELIC do presidente e com o Banco Central autônomo: o que copia a história, o gastador, o gastador que corrige, o austero e o alternado. **Rodada 1:** achou dois defeitos, que viraram correções na 3.4: o desemprego da partida que nunca voltava ao normal e o teto da SELIC do presidente preso à inflação. **Rodada 2, depois das correções:**
- **Quem copia a história:** fica a até 0,2 ponto da série real no IPCA, no desemprego e no prêmio, e a 0,12 ponto da SELIC em todas as 80 reuniões. A dívida termina 1,2 ponto do PIB acima, por arredondamentos que se somam em 10 anos.
- **Gastador:** inflação +11 pontos e credibilidade a zero. A dívida cai pelo imposto inflacionário.
- **Gastador que corrige:** o IPCA volta à história em 19 meses e a credibilidade volta a 100 em 44 meses.
- **Austero:** o desemprego volta a menos de 1 ponto em 44 meses. A dívida sobe porque o roteiro também sobe a SELIC; com o Banco Central autônomo, tudo anda na direção certa.
- **Gastador com Banco Central autônomo:** entra na espiral da dívida, a consequência de um rombo permanente.

O único ponto implausível é o gastador que nunca para, que cresce no teto do jogo com um rombo de 22,7% do PIB. Ele virou o card do crescimento que sente o rombo do governo. O relatório completo está em `.claude/trabalho/economia/calibragem-10-anos.md`.

### F230 · arquivado em 2026-11-07

*Kanban:* Desemprego da partida volta devagar ao normal da época · Correção · ✅ Concluído · atende N34 · decisões D20 · marco M21

**F230 — Desemprego da partida volta devagar ao normal da época.** Serve N34; condicionado por D20. Hoje, em `next_month` de `backend/features/economy/growth.py`, o desvio do desemprego só muda pela lei de Okun: cada ponto de crescimento acima da história baixa o desemprego em 0,5 ponto por ano. Nada fecha esse desvio, então ele fica para sempre. Na calibragem de 10 anos, um presidente austero deixou o desemprego 5,5 pontos acima da história sem volta, mesmo com o PIB crescendo igual ao da história. As obras, pelo mesmo motivo, deixam o desemprego baixo por anos e seguem somando inflação pela curva de Phillips (0,092 ponto de IPCA aos 24 meses contra 0,050 do efeito direto). Na economia real o desemprego volta à taxa natural, a que sobra sem a economia aquecida nem em recessão, e no jogo a história faz esse papel (D20). No Brasil a volta foi lenta: de 13,7% em 2017 para perto de 9% em 2022. O que o jogador fez continua na dívida, na folha, na credibilidade e na bolsa; só o desvio do desemprego se fecha. **Mecanismo:** o desvio do mês passa a ser o do mês anterior vezes um fator de volta, menos o termo de Okun de hoje. A constante `UNEMPLOYMENT_HALF_LIFE_MONTHS` em `growth.py` começa em 24 meses, ajustada por CLI para que um desvio de 5 pontos caia abaixo de 1 ponto em cerca de 5 anos. O teste da partida longa em `tests/` confere a volta. Na mesma entrega, a medição do gasto pelos dois caminhos da inflação roda de novo para as obras (os scripts estão em `.claude/trabalho/economia/measure_f228.py`). A frase de `docs/docs/como-usar/governo.md` sobre o indireto das obras "seguir crescendo" sai, e o parágrafo da economia interligada ganha a volta do desemprego. **Aceite:** austero com SELIC do presidente, depois de parar, com o desvio do desemprego abaixo de 1 ponto em até 5 anos; IPCA somado pelas obras, nos dois caminhos, dentro de 20% do passo aos 24 meses. **Medição:** `UNEMPLOYMENT_HALF_LIFE_MONTHS` ficou em 36 meses, não nos 24 do plano: com 24 o desemprego voltava tão depressa que as obras somavam 0,116 de IPCA aos 24 meses (77% do passo de 0,15, fora dos 20% do aceite); com 36 somam 0,123 e 0,121 (partidas de 2006 e de 2016, 82% e 81% do passo), e com 48 o austero deixaria 1,5 ponto de desvio no quinto ano. O austero com SELIC do presidente (`.claude/trabalho/economia/calibrate10.py`, 2001 a 2010) chegou a 3,1 pontos de desemprego acima da história em jan/2005, quando parou, e ficou em 2,6 pontos um ano depois, 1,6 três anos depois e 0,94 cinco anos depois (antes não voltava: +5,5 no fim). Nas obras, aos 24 meses, o direto é 0,050 e o indireto 0,073 (2006) e 0,071 (2016), contra 0,090 antes; aos 36 meses a soma é 0,083 e 0,099 (antes o indireto ainda subia). No pico (6º mês) os demais gastos seguem como na medição anterior: o indireto soma 3,4% do direto no auxílio, 0,8% nos servidores, 1,6% nos aposentados e 8,5% nas obras. **Decisão:** a meia-vida de 36 meses é a menor que fecha os dois aceites; um desvio isolado de 5 pontos leva cerca de 7 anos para cair abaixo de 1 ponto, mais lento que a estimativa do plano, mas o desvio que um mandato realmente deixa (3 pontos no austero) fecha em 5. A frase do indireto das obras que seguia crescendo saiu de `docs/docs/como-usar/governo.md`, e o parágrafo da economia interligada ganhou a volta do desemprego.

### F231 · arquivado em 2026-11-07

*Kanban:* SELIC do presidente livre até 3 pontos por reunião · Melhoria · ✅ Concluído · atende N34 · decisões D20 · marco M21

**F231 — SELIC do presidente livre até 3 pontos por reunião.** Serve N34; condicionado por D20. Hoje, com a SELIC nas mãos do governo, cada reunião move no máximo 0,75 ponto, ou 1,5 com o IPCA acima do teto da meta e 3 com ele acima de 15% (`meeting_cap` em `backend/features/economy/monetary.py`). Essa é a regra de um Banco Central de verdade, imposta a um presidente que tirou a autonomia dele. Ela também impede copiar a história: o Copom real subiu 3 pontos em out/2002, com o IPCA perto de 8%, e cortou 1,5 em 2009, dentro da meta. Na calibragem de 10 anos, quem copiou a história ficou até 4,4 pontos de SELIC longe dela. A SELIC passa a ser estratégia do presidente: o limite vira um teto fixo de 3 pontos por reunião, para cima e para baixo, a maior alta do Copom desde 1999, sem depender da inflação. O custo de "meter o louco" vem do mercado e não da regra: a credibilidade já cobra de quem segura o juro real abaixo da história, e o mercado que reage à surpresa (4.3) cobrará de quem surpreende. **Mecanismo:** a janela da reunião é a SELIC guardada mais ou menos `PRESIDENT_CAP = Decimal("0.03")` (3 pontos, em passos de 0,25) e sempre inclui a SELIC da história no dia (passo mais próximo), por mais que ela tenha andado desde a reunião anterior: o piso é o menor entre a SELIC menos 3 pontos e a da história, o teto é o maior entre a SELIC mais 3 pontos e a da história, sem passar de zero. `cap_window` e `within_cap` em `backend/features/economy/monetary.py` recebem a SELIC da história como argumento; `meeting_cap` e as constantes `NORMAL_CAP`, `TOLERANCE_CAP`, `CRISIS_CAP` e `CRISIS_INFLATION` saem; `selic_cap` e `selic_history` em `backend/features/government/government_book.py` alimentam a janela do `set_selic` e do bot presidente, e o cartão monetário (`MonetaryDTO`) ganha `history_selic` para o controle da tela. O passo de 0,25 ponto e o calendário de 8 reuniões ficam. Os testes do teto passam a conferir a janela de 3 pontos com qualquer IPCA e o alcance da história, e a seção "O teto por reunião" de `docs/docs/como-usar/governo.md` (e a frase das fontes) é reescrita. O Banco Central autônomo não muda. **Aceite:** o presidente que copia a história fica dentro de 0,25 ponto da SELIC real em todas as reuniões de 2001 a 2010. **Medição:** só com o teto de 3 pontos, 2 das 80 reuniões ficavam fora de 0,25 (dez/2002, com a história 0,9 ponto abaixo da janela, e set/2003, 1,41 ponto), porque a história andou mais de 3 pontos entre duas reuniões; com a história sempre dentro da janela, as 80 reuniões de 2001 a 2010 ficam dentro de 0,25 ponto, com o maior desvio em 0,12 ponto (ago/2004, 16,00% contra 15,88%), a diferença do arredondamento ao passo de 0,25.

### F164 · arquivado em 2026-11-07

*Kanban:* Mapa do Brasil por região e por estado · Feature · ✅ Concluído · atende N34 · decisões D19 · marco M23 · dependência de F176

**F164 — Mapa do Brasil por região e por estado.** Serve N34. Uma página Mapa no menu, logo abaixo de Eleição, com o Brasil dividido por região ou por estado e visto por lentes, no molde dos mapas do Victoria 3: quem lidera, desempenho de um partido, variação desde a pesquisa anterior, rejeição de um partido, aprovação do presidente e onde vive cada grupo de eleitores (degradê, um grupo por vez). As lentes ficam num painel fixo à esquerda, com Região | Estado no topo; à direita, o lugar escolhido (intenção com a variação, quem vota ali) e a lista dos estados, que é a alternativa acessível ao mapa. O mesmo componente volta pequeno na Corrida, no card de aprovação do Governo e no dialog do resultado do turno, cada um com "Abrir no mapa". Pelo modelo da D19 um lugar é uma mistura de grupos de eleitores, então o voto e a aprovação por lugar saem do modelo sem mudá-lo. Cada um dos 27 estados tem a sua mistura, de dados públicos por UF: beneficiários do Bolsa Família (quem depende de auxílio), benefícios do INSS (aposentados), PNAD Contínua do IBGE (trabalhadores formais e servidores) e investidores da B3 (quem vive de investimento), com a fonte de quem empreende escolhida na implementação e citada no código. A região é a soma dos estados dela, pesada pelo eleitorado do TSE de 2022 (Sudeste 42,6%, Nordeste 27,1%, Sul 14,7%, Norte 8,1%, Centro-Oeste 7,5%). As misturas moram ao lado de `voters.WEIGHTS`, e a soma pesada fecha os pesos nacionais. A pesquisa mensal sai também por estado, cada um com a margem do tamanho da amostra (São Paulo ±3, Acre ±12); quando a diferença entre o 1º e o 2º cabe na margem, o lugar fica listrado nas duas cores (empate técnico). O mapa mostra só a pesquisa atual, com a variação desde a anterior; entre os turnos, só os dois finalistas. O resultado sai de uma vez, sem animação, e a frase diz o melhor e o pior lugar do partido em % dos votos válidos. Quem vence continua sendo o voto do país, e o Congresso continua nacional. O mapa vem sempre com Governo & Política, sem opção própria no lobby. O design aprovado está no canvas, com as lentes, os usos pequenos e os estados. O upgrade seguinte são as cadeiras por região (F176), que entram como mais uma lente, e, se valer, ações de campanha por região ("comício no Nordeste") na F130.

### F175 · arquivado em 2026-11-07

*Kanban:* Federações partidárias · Feature · ✅ Concluído · atende N34 · decisões D19 · marco M23

**F175 — Federações partidárias.** Serve N34. Na regra real (Lei 14.208/2021), dois ou mais partidos se unem e agem como um só por no mínimo 4 anos; a federação é diferente da chapa com vice de outro partido, que já existe e vale só para a eleição. Aqui: (1) **Formação:** um partido propõe a outro, no molde do convite de vice (`election.vice_blocker`, `government_book.answer_vice`), e a federação tem só 2 partidos. Num partido de jogadores, o fundador propõe e responde, e os filiados veem o aviso. Os partidos do computador também propõem (os abaixo da barreira, ao parceiro de bandeiras mais próximas) e respondem por regra; a proposta ao jogador chega no topo da Eleição e em Pendências. A proposta vale até 6 meses antes do 1º turno, o mesmo prazo da filiação para concorrer (F173), e cada partido tem uma proposta aberta por vez. (2) **Um partido só, por um mandato:** a federação dura até o fim do mandato que vem depois da eleição em que se formou. Nela há uma chapa presidencial, com o candidato que a proposta nomeia e o vice de qualquer partido federado; uma lista no Congresso, com os votos somados para a barreira de 5% e para o D'Hondt de `house.distribute`, e as cadeiras da federação repartidas entre os partidos dela pelo D'Hondt sobre o voto de cada um; e uma orientação, a do partido com mais cadeiras (sem cadeira ou com empate, a do partido que propôs). O parceiro pode desobedecer, com o custo normal da desobediência. As promessas da chapa são as do partido do candidato; as do parceiro saem sem custo no dia em que a federação se forma. Cada partido continua com a sua verba e as próprias ações de campanha, todas pela mesma chapa. (3) **O preço:** o partido pequeno escapa da barreira, mas perde o próprio candidato; os dois ficam presos pelo mandato e herdam, enquanto durar a federação, metade da rejeição que cada grupo de eleitores (D19) tem pelo parceiro. Sair antes do prazo desfaz a federação e impede quem saiu de se federar na eleição seguinte. (4) **Tela:** o design está no canvas: o botão de propor no cartão do seu partido e o dialog com o custo antes do clique (ganho na lista, chapa, orientação, promessas que saem, prazo e rejeição herdada por grupo, em números), o dialog de quem recebe, a federação como uma linha na pesquisa e um cartão em Partidos na disputa, o colchete das cadeiras dela no hemiciclo com a tabela da barreira, as manchetes de formada e desfeita no jornal, e os estados (proposta enviada, recusada, prazo encerrado, saída antes do prazo, desfeita, expansão desligada).

### F195 · arquivado em 2026-11-07

*Kanban:* Acordo de base até o fim do mandato · Feature · ✅ Concluído · atende N34 · marco M23

**F195 — Acordo de base até o fim do mandato.** Serve N34. Hoje o apoio de cada bancada vale 6 meses (`deals.TERM_MONTHS`) e se renova à mão; no playtest de 31/out isso virou tarefa repetida. A regra nova troca o prazo curto por uma negociação por mandato que um governo fraco perde:
- (1) **Duração:** o acordo vale até a véspera da posse seguinte (`term_end`). O preço é o de hoje (`SEAT_PRICE` por cadeira, 1,5 vez no centrão), pago por mês enquanto o acordo durar. O card da base perde o aviso "O acordo com o X acaba em…" e o "Propor de novo", e a coluna "Prazo" mostra o fim do mandato.
- (2) **Cobrança com o governo fraco:** quando o fechamento do mês deixa a aprovação abaixo de 35 (`FLOOR + RISK_MARGIN`, o mesmo ponto em que as Pendências mostram o risco de impeachment), cada bancada da base cobra 50% a mais. A cobrança fica 15 dias nas Pendências (`ANSWER_DAYS`) e no card da base: aceitar mantém o acordo, com o preço novo, até o fim do mandato; recusar ou deixar vencer tira a bancada da base sem contar como quebra do governo (sem a rejeição de `BREAK_REJECTION`).
- (3) **Uma cobrança por queda:** a bancada volta a cobrar só depois que a aprovação fechar um mês acima de 45 e cair de novo abaixo de 35, para a cobrança não virar a tarefa repetida que este card tira.
- (4) **Voltar à base:** a bancada que saiu pode ser chamada pela proposta de hoje; com a aprovação abaixo de 35, o preço da proposta já vem com os 50%.
- (5) **Jornal:** manchete quando uma bancada deixa a base por causa da aprovação ("O PP deixa a base do governo").
- (6) **Partida salva:** acordo já assinado vale até a data dele; os novos valem até o fim do mandato. O governo do computador continua sem negociar.

As constantes novas (o limite, os 50% e a volta acima de 45) moram em `deals.py`, ao lado das de hoje.

**Aceite:** um mandato inteiro sem renovar acordo; uma queda abaixo de 35 gera uma cobrança por bancada, uma vez só até a aprovação passar de 45; recusar tira a bancada sem a rejeição da quebra; testes em `tests/test_deals.py` e `tests/test_deals_book.py`.

### F22 · arquivado em 2026-11-08

*Kanban:* Preço bruto, desdobramentos e dividendos na partida · Feature · ✅ Concluído · atende N3, N7 · decisões D1, D3, D7, D12 · marco M22

**F22 — Preço bruto, desdobramentos e dividendos na partida.** Serve N3 e N7; segue a D1, a D3, a D7 e a D12. A importação do Yahoo Finance passou a `auto_adjust=False, actions=True`, e `features/import_data/corporate_events.py` reconstrói o preço bruto: cada pregão e cada dividendo é multiplicado pelo produto das razões dos desdobramentos com data ex posterior, e o volume é dividido por ele. Como toda atualização baixa o histórico inteiro, o bruto de um dia antigo não muda, e uma atualização depois de um 2:1 novo não cria queda de 50%. Desdobramentos e dividendos moram na tabela `stock_corporate_event` (data ex, tipo, razão ou valor por cota, origem e versão, no formato das séries da D7), com o repositório `corporate_event`; o congelar, o apagar e a troca do futuro gerado cobrem os eventos junto das séries. Na partida, `Simulation.next_tick` aplica os eventos da data ex antes de atualizar o mercado: o desdobramento muda a quantidade pela razão como evento `SPLIT` (o custo total fica, e o preço médio acompanha), a fração que sobra numa classe sem fração vira `FRACTION_SELL` ao close do dia (a cripto guarda a fração), as ordens abertas do ativo são canceladas e o dividendo entra no caixa como `DIVIDEND` com o ativo de origem (`event_cashflow.stock_id`), valor por cota vezes a quantidade da abertura, truncado ao centavo. O replay, as estatísticas, os setores, o imposto de renda e as conquistas leem `SPLIT` como mais quantidade e `FRACTION_SELL` como venda. O gerador do futuro calibra pelo retorno total (preço corrigido por desdobramento mais dividendos) e escreve o dividendo sintético na mesma tabela, com origem gerada e a mesma semente: o rendimento é a média dos últimos anos reais, com variação sorteada, nos meses do histórico; quem ficou 2 anos sem pagar continua sem pagar; a cripto não paga; e cada data ex gerada tira do preço o valor pago. Como não há banco anterior a converter, a migration é a da linha recomeçada da 4.0 mais a dos eventos, sem marca de série bruta. A F100 lê o `PlayerCorporateActions` que `apply_corporate_events` devolve.

### F100 · arquivado em 2026-11-08

*Kanban:* Proventos na carteira e nas telas · Feature · ✅ Concluído · atende N3, N7 · decisões D3 · marco M22 · dependência de F105

**F100 — Proventos na carteira e nas telas.** Serve N3 e N7; segue a D3. Continua a F22, que guarda os dividendos de cada ativo, reais e gerados, e os credita no caixa na data ex com o ativo de origem; aqui o provento passa a aparecer no jogo. O provento cai no caixa e nunca reinveste sozinho: o que fazer com o dinheiro é do jogador. As telas passam antes pelo canvas. Plano: (1) **Carteira:** o total de proventos recebidos aparece no resumo e, em cada posição, o rendimento (proventos dos últimos 12 meses sobre o valor da posição hoje), em Decimal (D3), com a dica do que ele mede e de como ler. (2) **Detalhe do ativo:** a tela do ativo ganha o histórico de proventos (data ex, valor por cota, total recebido pelo jogador). (3) **Estatísticas e fechamento:** o que entrou como provento soma ao relatório da partida e à decomposição do retorno. (4) **IR:** dividendo e rendimento de FII são isentos para pessoa física, e a regra do simulador trata todo provento como isento; o `yfinance` não separa o JCP (juros sobre capital próprio, com 15% retidos na fonte) do dividendo, e essa simplificação entra escrita na página de impostos dos docs. Gatilho: F22 concluída; sai com ela na 4.0 e destrava os rendimentos mensais da gestora (F105).
**Aceite:** num ativo que pagou dividendos, o total recebido na carteira bate com a soma dos créditos no caixa na data ex, e o rendimento da posição bate com a conta feita à mão.

### F220 · arquivado em 2026-11-08

*Kanban:* Jornal: voltar para hoje e edição destacada no arquivo · Melhoria · ✅ Concluído · atende N15 · marco M22

**F220 — Jornal: voltar para hoje.** Serve N15. Com a rolagem infinita do Jornal (a lista rola a página inteira, e o "Arquivo da partida" fica fixo na lateral), quem desceu muito pelas edições antigas só volta a hoje rolando de volta até o topo. O pedido do playtest de 05/11: um botão "Voltar para hoje" que aparece assim que a página desce da primeira edição, e um scroll spy que marca na lateral a edição que está na tela. A decisão em aberto é o desenho: onde o botão fica, o que o destaque do arquivo mostra e como os dois convivem com o carregamento de mais edições ao rolar. É tela nova, então vai ao canvas.

### F233 · arquivado em 2026-11-08

*Kanban:* Constantes de calendário unificadas no core · Manutenção · ✅ Concluído · marco M22

**F233 — Constantes de calendário unificadas no core.** Nasceu `backend/core/periods.py` com `BUSINESS_DAYS_PER_YEAR = 252` (movido de `core/indicators.py`), `CALENDAR_DAYS_PER_YEAR = Decimal("365.25")`, `MONTHS_PER_YEAR = 12` e `DAYS_PER_MONTH`, e a docstring afirma que dia útil é sessão da B3 e dia corrido é dia de calendário. O tesouro, as estatísticas (`risk`, `returns`, `score`), o gerador sintético, o futuro gerado, o orçamento de vida, os efeitos do governo e o crédito importam de lá; os cinco `MONTHS_PER_YEAR` e os dois `DAYS_PER_MONTH` locais saíram, e o literal `12` virou a constante. As janelas de "um ano de pregões" (`achievements/metrics.py`, `newsroom/companies.py` e `newsroom/newsroom.py`) usam `BUSINESS_DAYS_PER_YEAR`. O `synthetic.py` renomeou a régua de dias sem feriado para `WEEKDAYS_PER_YEAR` e a manteve local. `economy/layer.py` ganhou `months_to_days`, que converte meses em dias corridos no mês médio, e `statistics/risk.py` ganhou `VOLATILITY_ANNUALIZER` (√252) em Decimal. Ficaram como estavam as janelas ajustáveis que só coincidem com 252 (`strategy/momentum.py`, `base_strategy.py`) e o `MONTH_DAYS = 30` do crédito, que é outra convenção.

As regras da corrida à meta e de viver de renda, antes escritas duas vezes (no DTO e na requisição da rota), viraram `validate_goal` e `validate_independence` em `core/dto/simulation.py`, no padrão de `validate_government`; a requisição continua validando na entrada (422) e chama as mesmas funções do DTO.

Por fora nada mudou: os números exibidos são os mesmos, `pyright` e `pytest` passam sem nenhum valor esperado alterado.

### F234 · arquivado em 2026-11-08

*Kanban:* Juros compostos num módulo só · Manutenção · ✅ Concluído · marco M22

**F234 — Juros compostos num módulo só.** Nasceu `backend/core/rates.py`, só em Decimal, com `compound(rate, periods)` = (1+r)^n − 1, `period_rate(rate, periods)` = (1+r)^(1/n) − 1 e `compose(*rates)` = ∏(1+r) − 1, com teste próprio. Passam a chamá-las `credit/price.py` (taxa mensal e saldo do ciclo), `fixed_income/accrual.py` (`annual_to_daily_factor` virou `1 + period_rate(...)` e manteve o `lru_cache`; o spread composto virou `compose`), `economy/debt.py`, `government/budget.py` (a dívida e o PIB do mês), `simulation/life_events.py` (juro do cheque especial), `core/indicators.py` (`daily_rate` e `annualize_daily`) e `summaries/summary.py` (o composto dos meses, que tinha o seu `_compound`).

`annualize_growth` mudou de `statistics/returns.py` para `statistics/risk.py`, porque o `returns` já importa do `risk` e o `risk` precisava dela; o `returns` importa de lá e o `score.py` a chama como `risk.annualize_growth`. Com isso `risk.annual_return` e a nota anual do `score.py` deixaram de repetir a conta e o guarda de acumulado ≤ −100%. Os caminhos em float/numpy (`economy/layer.annual_to_daily` e os helpers do `synthetic.py`) ficaram com os helpers próprios; `to_annual` e `to_daily` do `synthetic.py` passaram a públicos e o `future.py` chama `to_annual` em vez de repetir a conta.

Por fora nada mudou: o resultado em Decimal é idêntico e nenhum valor esperado dos testes foi alterado.

### F235 · arquivado em 2026-11-08

*Kanban:* Tipo Percent no indicador do BCB · Manutenção · ✅ Concluído · marco M22

**F235 — Tipo Percent no indicador do BCB.** `Percent = NewType("Percent", Decimal)` e `from_percent(value: Percent) -> Decimal` moram em `core/rates.py`, com a afirmação de que o valor é como o BCB publica (0,0551 = 0,0551%). `index_value_on` devolve `Percent`; `daily_rate` e `annualize_daily` só aceitam `Percent`, e os `/ 100` de `core/indicators.py` e das tabelas de meta, tolerância, dívida bruta e resultado primário viraram `from_percent`. Como `last_known_value` também lê o IBOV, que é nível de índice em pontos, a leitura das taxas ganhou `last_known_rate` (CDI/SELIC/IPCA, devolve `Percent`) e `last_known_value` ficou só para as séries de nível; `accrual.py`, `economy/panel.py` e a checagem de cobertura migraram para `last_known_rate`. Onde a história é lida direto (`economy/panel.py`, `economy/layer.py`, `newsroom/macro.py`) o `Percent(...)` nasce na leitura, e os testes de `economy_layer` e `economy_panel` passam `Percent`. A chamada de prova com um `Decimal` cru em `annualize_daily` falhou no pyright e foi removida.

Por fora nada mudou: os valores são os mesmos; `pyright` e `pytest` passam sem nenhum valor esperado alterado.

### F236 · arquivado em 2026-11-08

*Kanban:* Prévia do impacto de preço fora da rota · Manutenção · ✅ Concluído · marco M22

**F236 — Prévia do impacto de preço fora da rota.** A conta da curva saiu de `routes/simulation.py` e virou `preview_curve(k, decay_days)` em `features/variable_income/price_impact.py`, junto de `impact()` e `decay()`, levando `PREVIEW_VOLUME_SHARE` e o volume médio fixo do exemplo (`PREVIEW_AVERAGE_VOLUME`, 1 milhão). A função devolve o impacto de cada pregão afetado, e a rota só chama `preview_curve` e monta o `PriceImpactPreviewDTO`. Um teste novo confere `preview_curve` contra `impact()` e `decay()`.

Por fora nada mudou: a resposta da rota é a mesma e o `docs/openapi.json` não mudou.

### F237 · arquivado em 2026-11-08

*Kanban:* Componentes do mercado na pasta da renda variável · Manutenção · ✅ Concluído · marco M22

**F237 — Componentes do mercado na pasta da renda variável.** `market-mark.tsx` e `scale-ruler.tsx` saíram de `shared/components/` e foram para `features/variable-income/components/`, a única feature que os usa (`order-book-card.tsx` e `indicator-selector.tsx`). `chart-scale.ts` e `tutorial-topic-ids.ts` ficam em `shared/`, porque também têm consumidores lá.

Por fora nada mudou: só os caminhos de import.

### F238 · arquivado em 2026-11-08

*Kanban:* Features do front sem import atravessado · Manutenção · ✅ Concluído · marco M22

**F238 — Features do front sem import atravessado.** Os padrões de vela passaram a ser compartilhados: `candle-patterns.ts`, `pattern-geometry.ts`, `pattern-view.ts` (com o seu teste) foram para `shared/lib/`, e `pattern-drawing.tsx` com o `pattern-drawing-animated.tsx` que ele carrega foram para `shared/components/candle-patterns/`. A geometria e o desenho animado subiram junto porque o desenho depende deles e nenhum outro código os usa; assim `shared/` não importa de feature. O resto de `candle-patterns/` (cartão, lista, controles) ficou em variable-income.

O minigame de candles desceu para dentro do lobby, o único que o usa: `features/candle-challenge/` virou `features/lobby/candle-challenge/`, com `components/`, `hooks/` e `lib/` preservados. O `lobby-button.tsx` do tutorial desceu para `lobby/components/`.

Dentro de `features/`, a única aresta entre features que sobra é a do tutorial para variable-income, aceita como exceção.

### F239 · arquivado em 2026-11-08

*Kanban:* Formatadores de percentual unificados · Manutenção · ✅ Concluído · marco M22

**F239 — Formatadores de percentual unificados.** `displayPercent` ganhou a opção `{ trim: true }`, que mostra casas só quando há (0,4 → "40%", 0,0025 → "0,25%"). O `chancePercent` do governo saiu e seus 4 usos viraram `displayPercent(x, 2, { trim: true })`; os três `formatPercent(Number(x) * 100, 1)` dos cards do mapa viraram `displayPercent(x, 1)`. O `formatPercent` ficou, porque é o formatador de pontos (52 = "52%"), unidade só do governo, e a docstring dele agora afirma isso.

Uma varredura das formatações à mão trocou mais cinco pontos por `displayPercent`: `percentLabel` (governo), o toast do 2º turno, `percentOf` do tesouro, as três linhas da ilustração de alavancagem do tutorial e `cashShare` do lobby. O texto exibido é o mesmo de antes.

Ficaram de fora, por não terem equivalente exato: `yearShare` (mínimo de 2 e máximo de 3 casas) e os formatadores de valores que já chegam na escala 0–100, ou sem o "%" (`pointsOf`, `signedPointsOf`, `pollPercent`, os de pontos percentuais do mapa).

### F240 · arquivado em 2026-11-08

*Kanban:* Badge de passo como variante do design system · Manutenção · ✅ Concluído · marco M22

**F240 — Badge de passo como variante do design system.** O círculo numerado do `Step` em `pyspy-card.tsx` era um `Badge` reimplementado com classes inline. O `Badge` ganhou `size="step"` (`size-5.5 px-0 font-semibold`) em `badgeVariants.ts`, e o `Step` passou a `<Badge variant="secondary" size="step">`.

O círculo de `measure-steps.tsx` ficou de fora: é outro selo, maior (`size-7`), em tom de informação e com fonte mono, e não o mesmo círculo do py-spy.

### F241 · arquivado em 2026-11-08

*Kanban:* Card de ações de campanha em arquivos por parte · Manutenção · ✅ Concluído · marco M22

**F241 — Card de ações de campanha em arquivos por parte.** `campaign-actions-card.tsx` virou a pasta `campaign-actions-card/`, com `index.tsx` (o card e o subtítulo do dado) e um arquivo por parte: `action-body.tsx`, `tv-reach.tsx`, `action-choice.tsx`, `group-choices.tsx`, `group-poll-cell.tsx`, `summary-body.tsx`, `summary-row.tsx` e `summary-title.ts`, no padrão de `statistics-report/`. Quem importa o card continua com o mesmo caminho.

O rival antes era resolvido duas vezes, no card e no corpo da ação. Agora o `index.tsx` resolve uma vez e passa o `rival` pronto ao `ActionBody`, com o tipo tirado do `CampaignPanel`.

Por fora nada mudou.

### F242 · arquivado em 2026-11-08

*Kanban:* Partida do lobby em arquivos por parte · Manutenção · ✅ Concluído · marco M22

**F242 — Partida do lobby em arquivos por parte.** `lobby-match.tsx` virou a pasta `lobby-match/`, com `index.tsx` (o card, os hooks e as duas folhas de regras) e um arquivo por parte: `summary-rows.tsx` (as linhas do resumo das regras), `newcomers-alert.tsx`, `teams-block.tsx` e `start-actions.tsx` (continuar, iniciar nova e esperar o host). Quem importa o card continua com o mesmo caminho.

`dateField`, `simulationFormSchema` e o tipo `SimulationFormValues` foram para `lobby/lib/simulation-form.ts`, que já era dono de `toFormValues` e `toSettingsBody`; os oito arquivos que importavam o tipo do card agora importam de lá, e a lib deixou de depender de um componente.

As linhas do resumo ficaram como função (`summaryRows`) e não como componente, porque o `index.tsx` também usa os rótulos delas no esqueleto de carregamento.

Por fora nada mudou.

### F243 · arquivado em 2026-11-08

*Kanban:* Folha de regras do lobby em arquivos por parte · Manutenção · ✅ Concluído · marco M22

**F243 — Folha de regras do lobby em arquivos por parte.** `rules-sheet.tsx` virou a pasta `rules-sheet/`, com `index.tsx` (a folha, as abas, o `useWatch` e as escolhas de tipo de partida e de impacto de preço) e um arquivo por seção do formulário: `basics-fields.tsx`, `grouping-fields.tsx`, `game-type-fields.tsx`, `goal-fields.tsx`, `victory-fields.tsx` e `price-impact-fields.tsx`. Cada seção recebe o `form`, o `readOnly` e só os valores observados que usa. Quem importa a folha continua com o mesmo caminho.

O `SaveStatus` ganhou arquivo próprio, com o tipo `RulesSaveStatus` que a folha e o lobby passam a compartilhar, e o `useNow` foi para `shared/hooks`.

Por fora nada mudou.

### F244 · arquivado em 2026-11-08

*Kanban:* Gráfico de ações em arquivos por parte e um hook · Manutenção · ✅ Concluído · marco M22

**F244 — Gráfico de ações em arquivos por parte e um hook.** `stock-chart.tsx` (994 linhas) virou a pasta `stock-chart/`: `index.tsx` com o componente e a composição, `chart-config.ts` (constantes, formatos e tipos), `chart-helpers.ts` (funções puras do dia, do período e dos textos da mira), `pop-row.tsx`, `legend-item.tsx`, `pane-label.tsx` e o hook `useStockChartInstance.ts`, que cria o gráfico, mantém as séries preenchidas e assina a mira. O corpo do efeito de criação e o preenchimento das séries foram movidos sem mudança de lógica; os efeitos mantêm a ordem de antes.

### F245 · arquivado em 2026-11-08

*Kanban:* Limpeza de scripts e docs · Manutenção · ✅ Concluído · marco M22

**F245 — Limpeza de scripts e docs.** Saíram `scripts/plot_beta_distribution.py`, `scripts/tree.py` e `scripts/tree_descriptions.yaml`, junto com a seção "Atualização da Árvore de Estrutura" de `docs/docs/desenvolvimento/estrutura-pastas.md`, que ensinava a rodá-los. Os scripts `profile:line` e `profile:line:view` saíram do `package.json`, e com eles `line-profiler` (`pyproject.toml`, exclude do `.spec`) e `cross-env`; os dois lockfiles foram regenerados e o deptry confirma. O padrão `*.lprof` saiu do script `clean`. Na docs de estrutura de pastas, o exemplo `base-card.tsx`, que não existe, passou a `shared/components/kpi.tsx`. O `matplotlib`, que só o `plot_beta_distribution.py` usava, continua no grupo `dev` do `pyproject.toml`.

### F69 · arquivado em 2026-11-13

*Kanban:* Imprevistos configuráveis e tipos novos · Feature · ✅ Concluído · atende N23 · marco M26

**F69 — Imprevistos configuráveis e tipos novos.** Serve N23. O modo viver de renda (F53) já nasce com os tipos de imprevisto num registro, em que cada tipo é uma entrada com nome, múltiplo da despesa mensal, efeito (sai do caixa ou corta o salário do mês seguinte) e peso no sorteio; adicionar um tipo é acrescentar uma entrada, sem mexer no motor, no log nem nas telas. Esta feature expõe esse registro ao host: no lobby, o host edita o valor de cada tipo (por exemplo, o conserto passa de 1 para 2 despesas mensais), liga e desliga tipos e cria tipos próprios com nome, valor e efeito. O sorteio continua saindo da semente da partida, então todos os jogadores seguem recebendo os mesmos imprevistos nos mesmos dias, e a configuração vale para a partida salva.

### F194 · arquivado em 2026-11-13

*Kanban:* Dólar e ativos internacionais · Feature · ✅ Concluído · atende N34, N11 · decisões D20 · marco M26

**F194 — Dólar e ativos internacionais.** Serve N34 e N11; condicionado por D20. Ideia do playtest de 31/out: a cotação do dólar no jogo, subindo com a desconfiança na moeda e caindo com o juro real alto, e os ativos internacionais andando junto. Antes tudo era em real: não existia a desvalorização da moeda, e investir fora não protegia de nada. Agora ter ativo dolarizado é estratégia de proteção, e o governo irresponsável pesa no câmbio e, pelo câmbio, na inflação.

**Feito.**
1. **O dólar da partida** é a PTAX da história vezes e elevado ao desvio: cada ponto de prêmio de risco acima da história soma 4% ao dólar e cada ponto de juro real acima da história tira 2%, cada causa com teto no expoente. Sem governo, o dólar da partida é a PTAX. Depois do último dado real a PTAX vira série macro e anda pela paridade do poder de compra.
2. **Repasse à inflação:** cada 1% de alta do dólar em 12 meses, contra a da história, soma 0,07 ponto ao IPCA em 12 meses. O prêmio de risco deixou de entrar direto no IPCA e chega a ele só pelo dólar. Para fechar o ciclo prêmio, dólar, inflação e juro com números finitos, a dívida do governo tem teto de 300% do PIB.
3. **Origem do ativo:** Nacional ou Internacional, inferida na importação (moeda USD ou classe BDR é Internacional), com troca manual na Central de dados que a reimportação preserva. O ativo Internacional anda só com o fator do dólar da partida (a razão entre o dólar da partida e a PTAX do dia, para o câmbio não contar duas vezes).
4. **Na tela:** card do dólar e KPI no painel da Economia, com o detalhe de cada ligação; seletor de origem com bandeirinha na Central de dados; filtro e bandeira na listagem de renda variável.

**Fica de fora.** O caixa em dólar com o juro americano é a F260. A calibragem dos pesos usa o CLI da economia (`.claude/trabalho/economia/calibrate10.py`); o teto de 300% do PIB deixa o cenário de gasto desenfreado com o BC cooperando derrubar a bolsa a perto de 5 mil pontos em 2010.

### F226 · arquivado em 2026-11-13

*Kanban:* Mercado reage à surpresa: o Focus da partida · Feature · ✅ Concluído · atende N34, N31, N41 · decisões D20 · marco M26

**F226 — Mercado reage à surpresa: o Focus da partida.** Serve N34, N31 e N41; condicionado por D20. Antes a bolsa reagia ao tamanho do desvio da SELIC no mesmo dia da decisão, anunciada ou não. No mercado real o preço já carrega o esperado, e no dia só mexe a parte que ninguém esperava. Agora a bolsa separa o esperado da surpresa, e a pesquisa Focus do Banco Central entra na base.

**Feito.**
1. **A bolsa reage em duas partes.** O esperado é a regra do Banco Central e se dilui no trimestre; a surpresa é o afastamento que o presidente mostrou na última reunião e entra inteira no dia em que a decisão passa a valer (o dia seguinte à reunião). Os 2,9% por ponto valem para as duas, então um desvio mantido por um ano dá o mesmo efeito acumulado de antes: muda o momento, não o tamanho. O presidente que segue a regra move a bolsa antes da reunião; quem segura a SELIC com a inflação alta surpreende no dia.
2. **O Focus é importado:** a SELIC da próxima reunião, o IPCA dos próximos 12 meses, o PIB do ano e o câmbio do fim do ano, todos pela mediana da pesquisa inteira, a partir da API de expectativas do Banco Central. As quatro aparecem na Central de dados, num grupo próprio, com dica de como ler; não limitam o período da partida nem ganham futuro gerado.
3. **No cartão da SELIC,** o KPI "Mercado espera": a mediana do Focus quando a última pesquisa tem até 30 dias (senão, a SELIC de hoje) mais o que o mercado espera do presidente, com a dica do que é o Focus e de como a surpresa mexe na bolsa.

**Fica de fora.** Só a SELIC esperada entra na conta da bolsa; IPCA, PIB e câmbio do Focus ficam como informação. O comunicado do Copom, que move a expectativa e cobra credibilidade, segue fora.

### F232 · arquivado em 2026-11-13

*Kanban:* Crescimento que sente o rombo do governo · Correção · ✅ Concluído · atende N34 · decisões D20 · marco M26

**F232 — Crescimento que sente o rombo do governo.** Serve N34; condicionado por D20. Na calibragem de 10 anos, o presidente que dá reajuste real de 15% ao ano por 10 anos chega a um primário de −22,7% do PIB e mesmo assim cresce 8% ao ano, o teto do jogo (`MAX_GROWTH` em `backend/features/economy/growth.py`), em 78 de 120 meses, com o desemprego no piso de 4% em 81. O crescimento do jogo já é o real, descontada a inflação, então o número é implausível de fato. O impulso fiscal (`IMPULSE` em `backend/features/economy/links.py`) empurra o PIB a cada piora do primário, e nada do outro lado segura o crescimento. Pior: o presidente que gasta e segura a SELIC baixa gera inflação alta e juro real muito negativo, e o modelo lê o juro real negativo como estímulo, então a inflação alta empurra o PIB para cima.

**Plano.** Duas ligações novas no alvo de crescimento (`GrowthAim`), cada uma sobre "partida menos história" (D20), uma linha própria no detalhe do PIB e uma entrada no `EconomyLink`, com a fonte na docs da economia:
1. **Inflação acima do limiar tira crescimento.** O IPCA de 12 meses acima de 12% ao ano tira crescimento a cada ponto acima do limiar; abaixo dele, nada. Base: Khan e Senhadji (FMI, 2001) acharam que, em países emergentes, a inflação acima de 11 a 12% ao ano passa a reduzir o crescimento, porque a incerteza trava o investimento; Bruno e Easterly (1998) mostram a queda forte do crescimento nas crises acima de 40% ao ano, como a dos anos 1980 no Brasil.
2. **O prêmio de risco encarece o crédito (efeito expulsão).** O prêmio acima da história tira crescimento mesmo com a SELIC baixa, porque o juro longo que as empresas pagam sobe com a desconfiança no governo, e elas investem menos. Foi o caminho do Brasil em 2002 e de 2014 a 2016.

**Sai a faixa do crescimento da partida:** o teto de 8% e o piso de −6% deixam de valer para o desvio (`next_month`), e quem segura o crescimento passa a ser o freio, com cada número explicado por uma ligação. Só sobra um piso de −15% ao ano (`COLLAPSE_GROWTH`), porque abaixo disso o ciclo dívida, prêmio e crescimento deixa de ser finito; para cima não há teto. Calibrado em 1,2 ponto por ponto de IPCA acima de 12% e 0,75 ponto por ponto de prêmio acima da história. A faixa do modelo da história onde a série não cobre (`step_growth`) fica, porque ali nenhuma medida do governo age.

**Calibragem** pelo CLI, com os cinco presidentes do roteiro em `.claude/trabalho/economia/calibrate10.py`, junto com a dos impostos e cortes (F253), que mexe na mesma conta.

**Aceite:** na calibragem de 10 anos, o gastador que nunca para cresce abaixo da história na média dos anos 6 a 10 e entra em recessão quando o prêmio dispara; os presidentes que não geram inflação acima de 12% (historiador, austero, austero com Banco Central autônomo) ficam a menos de 0,5 ponto do crescimento médio que já fecharam; nenhum mês de nenhum presidente passa de 15% ou de −15% ao ano. Quem gasta por 4 anos passa de 12% de IPCA e perde crescimento pelo freio, que é o efeito pedido.

### F250 · arquivado em 2026-11-13

*Kanban:* Correções da 4.1 · Correção · ✅ Concluído · atende N15, N34 · marco M26

**F250 — Correções da 4.1.** Lote do playtest de 08/11. Serve N15 e N34.

1. **Nome do jogador com limite.** O apelido não tem tamanho máximo em lugar nenhum (`backend/routes/auth.py:16`, `frontend/features/auth/pages/login.tsx:17`; a coluna `users.nickname` é `Text`), e um apelido gigante quebrou os diálogos da partida. Entra o limite de 20 caracteres no DTO e no formulário do login. Na mesma varredura, o nome do bot (30 no front e sem limite no backend, `routes/simulation.py:198`), o nome da partida e o do backtest (sem limite nos dois lados) ganham o mesmo limite no DTO e no formulário, e a sigla do partido aceita o mesmo tamanho nos dois lados (o front aceita de 2 a 8 letras e o DTO recusa acima de 5, `core/dto/government.py:44`). Os diálogos que mostram o apelido inteiro cortam com reticências e mostram o nome completo numa dica: `lobby-player-menu.tsx:52`, `expel-dialog.tsx:30`, `danger-zone-card.tsx:60` e `frozen-portfolio-card.tsx:38`. Os apelidos longos das partidas salvas continuam valendo e aparecem cortados; confere-se abrindo uma partida salva com o apelido longo.
2. **"Ver como tabela" do Mapa e tabela da Economia.** No Mapa, o link (`map-view.tsx:80`) rola até a tabela de lugares, e com pouca página para rolar o clique parece não fazer nada: sai o link, e a tabela de lugares fica no fim da página. Na Economia sai a tabela que abre e fecha (`economy-table.tsx`, usada só em `economy.tsx:55`), porque os gráficos já mostram os números.
3. **Card da aprovação sem o mapa.** O mini mapa de `approval-regions.tsx` abre um vão grande no card da aprovação (`approval-card.tsx`). Sai o mapa, e ficam o gráfico e um botão "Ver no mapa", que abre o Mapa na lente de aprovação (`mapLink("approval", "region")` de `lib/map-url.ts`, que o Mapa já lê da URL).
4. **Sai o aviso "Novo: indicadores técnicos".** O aviso (`stock-chart/index.tsx:338`) aparece sempre que nenhum indicador está ligado e não tem botão de dispensar. Ele depende do estado, e não de um "já visto": volta toda vez que o jogador desliga o último indicador, e em toda conta nova. Os indicadores já não são novidade, então o aviso sai, e o botão de indicadores do gráfico continua.
5. **Abertura da campanha na janela central do Jornal.** O resultado de turno e o "vão ao 2º turno" saem na janela central, porque o tipo resultado de eleição tem o nível janela fixo (`features/notifications/registry.py:108`). A manchete da abertura da campanha é do tipo calendário eleitoral, que sai como cartão por padrão (`registry.py:130`, `government/headlines.py:73`). Ela passa a sair na janela central, com o nível fixo como o do resultado de turno, e o diálogo de campanha aberta que pausa a partida continua. A janela do Jornal e o diálogo da pausa aparecem um depois do outro, sem se cobrir.
6. **Triagem: orientar a bancada num governo do computador.** O backend respeita a orientação do líder da bancada num governo do computador (teste em `tests/test_congress.py`). O relato de que a orientação Sim por padrão não podia ser recusada tem três causas de desenho, sem bug de código: o acordo de apoio força Sim e o Não só pega depois de "Orientar Não e romper"; o controle aparece mesmo quando a federação tem outro partido como líder e o clique volta 403; e em velocidade alta o mês passa antes de a medida ser orientada, porque a janela vai até a véspera, o último dia útil do mês.

### F251 · arquivado em 2026-11-13

*Kanban:* Mapa da eleição ao longo do tempo · Melhoria · ✅ Concluído · atende N34 · marco M26

**F251 — Mapa da eleição ao longo do tempo.** Serve N34; retrabalho do mapa por região (F164). O Mapa mostrava só o momento atual; agora uma linha do tempo percorre o ciclo inteiro de cada eleição da partida.

**Entregue:** o seletor escolhe o ano e a régua cobre o ciclo (pesquisas mensais do 1º turno, apuração do 1º turno, pesquisas semanais do 2º turno e apuração do 2º). A lente "Quem lidera" junta a pesquisa e o resultado: ponto de pesquisa mostra quem lidera (listras no empate técnico), ponto de resultado mostra quem venceu. Aprovação, Rejeição e Onde vive cada grupo não têm data e escondem a linha do tempo inteira. A Variação compara com o ponto anterior. Marcos entre as pesquisas (promessa, ações de campanha e aliança) aparecem na régua, no máximo dois por intervalo e o resto em "+N". O card do lugar ganha o gráfico "<Lugar> ao longo da campanha", e clicar num ponto leva a régua até ele. As setas ← e → andam a régua, "Reproduzir" anda um ponto por segundo até o hoje e "Voltar ao hoje" sai do ponto passado. Com cinco eleições ou mais, os anos antigos vão para a grade "Anteriores". Se o histórico falha, só a régua mostra o erro, com "Tentar de novo"; o mapa segue no hoje.

**Aceite:** a rota `/api/government/map/timeline` devolve anos, pontos e marcos; conferido no app de teste com duas eleições passadas, a 1920 e a 1366, e com a rota do histórico falhando.

### F252 · arquivado em 2026-11-13

*Kanban:* Atalhos de valor no Tesouro e varredura de qualidade de vida · Melhoria · ✅ Concluído · atende N15 · marco M26

**F252 — Atalhos de valor no Tesouro e varredura de qualidade de vida.** Atalhos de 25%, 50% e Tudo na compra e na venda do Tesouro (a venda perdeu o seletor e ganhou o campo sempre visível). Varredura: Enter confirma, foco no primeiro campo e motivo do botão desabilitado (dica ao passar o mouse) nas telas de valor e de ação; atalhos de valor no pagamento antecipado do crédito.

### F253 · arquivado em 2026-11-13

*Kanban:* Impostos e cortes que fecham a conta do governo · Melhoria · ✅ Concluído · atende N34, N41 · decisões D20 · marco M26

**F253 — Impostos e cortes que fecham a conta do governo.** Serve N34 e N41; condicionado por D20. No playtest de 08/11, taxar não pagou a dívida e não houve como cortar gasto, e o código confirma as duas coisas.

**Receita hoje:** os impostos do jogo são só os do investimento (IR das vendas comuns, do day trade, da renda fixa e da LCI/LCA, e as regras por setor), modelados em % do PIB. Com a política padrão eles somam 0,69% do PIB (`backend/features/government/budget.py:213`); o resto da receita é um valor fixo que fecha o gasto-base de 19% do PIB (`spending.py:26`). Cada imposto rende `base × (alíquota ÷ referência)^(1 − elasticidade)`. A renda fixa a 50% (a referência é 17,5%) passa de 0,60% para cerca de 1,46% do PIB, e as vendas de ações a 100% (referência de 15%) passam de 0,06% para cerca de 0,19%. Na vida real, o IR sobre aplicações também é uma fatia pequena de uma carga de cerca de 32% do PIB: o grosso vem do imposto de renda de pessoas e empresas, dos impostos sobre consumo e da contribuição à previdência.

**Gasto hoje:** só o auxílio e as obras descem, e só até zero. O gasto-base não se mexe, e o reajuste de servidores e de aposentadorias não aceita valor negativo (`spending.py:43`).

**Plano.**
1. **Quatro impostos novos abrem o valor fixo da receita**, cada um um `MeasureKind` novo com a alíquota de referência que reproduz a história e a mesma fórmula de rendimento dos de hoje. Com as alíquotas de referência, a soma deles é o valor fixo de hoje, então sem governo a conta não muda (D20). Cada um cobra um preço, como parcela do desvio:
   - **Consumo (ICMS/IPI):** arrecada muito e com elasticidade baixa; sobe a inflação na hora e tira aprovação dos grupos de renda baixa (D19).
   - **IR das empresas:** tira lucro e derruba a bolsa, no molde do risco fiscal no Ibovespa.
   - **IR das pessoas:** pesa nos grupos de renda alta e desconta do salário no viver de renda (F257).
   - **Contribuição sobre a folha:** arrecada bem e encarece contratar: sobe o desvio do desemprego.
2. **O gasto-base se abre em folha, previdência e custeio**, nos pesos do orçamento real. O reajuste de servidores e de aposentadorias aceita valor real negativo, o reajuste abaixo da inflação do teto de gastos de 2016, e irrita servidores e aposentados. O corte de custeio é uma medida nova que freia o PIB, no molde das obras com o sinal trocado. A reforma da previdência fica fora.
3. **A isenção move o setor:** enquanto a isenção por setor vale, as ações do setor ganham uma alta como camada sobre o preço histórico, como a redução do IPI dos carros em 2012.
4. **Calibragem** pelo CLI (`.claude/trabalho/economia/calibrate10.py`), junto com a do crescimento que sente o rombo (F232), que mexe na mesma conta: a elasticidade e o efeito de cada imposto e corte na inflação, no PIB, no desemprego e na aprovação.

A aba Contas mostra cada imposto e cada parte do gasto-base como card próprio, com a dica do que ele custa. A docs da economia ganha os impostos e os cortes novos.

**Aceite:** sem governo, receita, gasto e primário saem iguais aos de antes da mudança em toda a calibragem; um presidente que usa as alavancas novas consegue mudar o primário em 3 pontos do PIB dentro de um mandato, e cada alavanca cobra o preço dela (inflação, bolsa, desemprego ou aprovação) no painel da Economia.

### F254 · arquivado em 2026-11-13

*Kanban:* Programas de governo com nome · Feature · ✅ Concluído · atende N34, N31 · decisões D19 · marco M26

**F254 — Programas de governo com nome.** Serve N34 e N31; condicionado por D19. Hoje o auxílio é uma medida de gasto sem nome (`WELFARE_SPENDING`, em passos de 0,5 ponto do PIB até 5%). A ideia do playtest de 08/11: o presidente cria o programa com nome ("Bolsa Família", "Auxílio Brasil"), e o nome aparece no Jornal ("Governo lança o Bolsa Família") e no card de gasto da aba Contas.

**Plano.** O nome é um campo da medida de hoje, sem medida nova:
1. O auxílio (`WELFARE_SPENDING`) e as obras (`PUBLIC_WORKS`) aceitam nome ao propor a medida, com até 30 caracteres no DTO e no formulário, no molde dos outros nomes da partida. O nome sai no Jornal e no card de gasto da aba Contas; sem nome, tudo fica como hoje.
2. **Extinguir custa mais:** levar a verba de um programa com nome a zero soma rejeição no grupo que a medida atende (a memória da D19), além da queda de apoio que o mesmo corte sem nome já dá. Reduzir sem zerar funciona como hoje.
3. **Rebatizar** (o "Auxílio Brasil" no lugar do "Bolsa Família", em 2021) mantém a verba e o apoio do programa e custa uma vez um pouco de aprovação geral, com a manchete no Jornal.
4. O tamanho do custo de extinguir e de rebatizar se calibra jogando, como os outros números da D19.

Plano econômico com nome ("Plano Real") fica fora: não existe medida de plano econômico.

### F256 · arquivado em 2026-11-13

*Kanban:* SELIC abaixo de zero em futuro com deflação · Melhoria · ✅ Concluído · atende N34 · decisões D20 · marco M26

**F256 — SELIC abaixo de zero em futuro com deflação.** Serve N34; condicionado por D20. Hoje o piso da SELIC é 0%, no DTO (`SelicRequest`, `backend/core/dto/government.py:1098`) e na janela de cada reunião (`backend/features/economy/monetary.py:76` e `frontend/features/government/lib/monetary.ts:17`). No histórico do Brasil a inflação é sempre positiva, e com a SELIC a 0% o juro real já fica muito negativo. A SELIC negativa só faz sentido num futuro gerado com deflação (o regime de inflação do gerador vai até −5 pontos), como no Japão e na Europa dos anos 2010.

**Plano.**
1. Com o IPCA de 12 meses negativo, o piso da SELIC desce para −0,5%, o do Banco Central Europeu; com ele de volta acima de zero, a reunião seguinte volta a ter piso 0%. A regra vale no DTO, na janela da reunião e no formulário, e a dica da SELIC explica quando o piso abaixo de zero abre.
2. O caixa do jogador continua rendendo 0%. Com a SELIC negativa, o dinheiro foge da renda fixa pós-fixada para o caixa, que é a lição real do piso perto de zero: os bancos centrais não descem muito porque as pessoas sacam o dinheiro.
3. A renda fixa pós-fixada rende negativo e mostra isso como qualquer perda, e o IR sobre o rendimento negativo é zero; confere-se o cálculo do IR e do extrato com o rendimento abaixo de zero.

**Aceite:** num futuro gerado com deflação, o presidente leva a SELIC a −0,5%, o Tesouro Selic perde valor dia a dia e o caixa não; com o IPCA de volta acima de zero, a reunião seguinte recusa valor abaixo de 0%.

### F257 · arquivado em 2026-11-13

*Kanban:* Viver de renda que sente a economia · Feature · ✅ Concluído · atende N23, N34 · decisões D20 · marco M26

**F257 — Viver de renda que sente a economia.** Serve N23 e N34; condicionado por D20. No modo viver de renda, o salário e a despesa são valores fixos da partida (`backend/core/life_budget.py:39`). Eles só se corrigem pelo IPCA de 12 meses em cada aniversário do começo da partida, e só com a correção pela inflação ligada (`life_budget.py:55`, `core/indicators.py:254`). O IPCA lido é o da camada da economia (`features/economy/layer.py:270`), então o gasto do governo, que sobe a inflação, chega ao salário e à despesa por esse caminho indireto. Nada mais chega. O IR é só sobre o investimento (`simulation.py:1645`), sem tocar no salário. O juro do cheque especial é fixo e não segue a SELIC (`simulation.py:225`). A demissão é sorteada da semente com a mesma chance por pregão, sem ler o desemprego nem o PIB (`features/simulation/life_events.py:76`).

**Plano.** Quatro ligações, cada uma lendo a série da partida, que sem governo é a história:
1. **A demissão segue o desemprego:** a chance por pregão passa a ser a de hoje vezes o desemprego da partida sobre o neutro de 9%. Com 18% de desemprego, demite o dobro; com 4%, menos da metade. O sorteio continua saindo da semente.
2. **Reajuste real pelo PIB:** no aniversário da partida, além da correção pelo IPCA, o salário ganha parte do crescimento real do PIB dos 12 meses quando ele é positivo; na recessão, não há reajuste real.
3. **O cheque especial segue a SELIC:** o juro passa a ser a SELIC mais um spread fixo, escolhido para que, na SELIC média da história, dê o juro fixo de hoje.
4. **O IR das pessoas desconta do salário:** o desvio da alíquota do IR das pessoas (F253) contra a referência desconta do salário. Sem governo, o salário líquido é o de hoje.

O registro do orçamento mostra cada mudança no salário, na despesa e no juro com a origem ("reajuste pelo PIB de 3,1%", "demissão com desemprego de 14%"). A profissão do jogador, que liga o salário a um grupo do eleitorado, é um card próprio que parte deste.

**Aceite:** com a mesma semente, uma partida sem governo e de desemprego alto sorteia mais demissões que uma de desemprego baixo, e o registro do orçamento mostra a origem de toda mudança de salário, despesa e juro.

### F258 · arquivado em 2026-11-13

*Kanban:* Orientação da bancada que se explica · Melhoria · ✅ Concluído · atende N34 · marco M26

**F258 — Orientação da bancada que se explica.** Serve N34. O líder orienta a bancada até o fim do dia da votação, e a casa apura à noite, com a orientação que ele deu até lá. O acordo de apoio mostra o Não pendente, com o aviso do rompimento e o botão de confirmar; fechar sem confirmar mantém o Sim e avisa. Na federação em que outro partido orienta, o controle aparece travado, dizendo quem orienta.

### F259 · arquivado em 2026-11-13

*Kanban:* Preço dos ativos cotados em dólar convertido para real · Correção · ✅ Concluído · atende N11, N34 · marco M26

**F259 — Preço dos ativos cotados em dólar convertido para real.** Serve N11. O importador manda ao Yahoo Finance o ticker como está quando ele não é da B3 (`yfinance_symbol` em `backend/features/import_data/importer_service.py:44`), e o download (`from_yfinance`, linhas 55-85, e `from_yfinance_batch`) guarda o preço sem ler a moeda que o Yahoo devolve. A AAPL a US$ 200 entra como R$ 200, e o mesmo vale para a MSFT e para o BTC-USD; a tela formata tudo em real (`frontend/shared/lib/utils/format.ts:50`). Comprar uma ação americana sai cinco vezes mais barato do que na vida real, e a alta do dólar não mexe nela. Os BDRs (AAPL34) já vêm em reais e não mudam.

**Plano.**
1. A PTAX, a cotação oficial do dólar que o Banco Central publica todo dia (série 1 do SGS), entra como série nova, desde 1994, e aparece na Central de dados.
2. O importador lê a moeda do ativo no Yahoo e guarda numa coluna nova do ativo (migração pelo `pnpm db:revision`). O preço em dólar se converte para real pela PTAX de cada dia na importação e na atualização, e o histórico antes da PTAX fica de fora. Ativo em outra moeda é recusado na importação com o motivo.
3. Os ativos em dólar já importados ganham a moeda e o preço convertido pela atualização de ativos que já existe. As partidas salvas com esses ativos mudam de preço, então o commit leva `!`.
4. A docs da importação passa a dizer que o preço de fora vem convertido pela PTAX do dia.

**Aceite:** a AAPL e o BTC-USD importados mostram, num dia qualquer, o fechamento do Yahoo vezes a PTAX daquele dia, ao centavo; os ativos da B3 saem iguais aos de antes.

### F260 · arquivado em 2026-11-13

*Kanban:* Caixa em dólar com o juro americano · Feature · ✅ Concluído · atende N41, N34 · marco M26

**F260 — Caixa em dólar com o juro americano.** Serve N41 e N34; amplia o dólar e os ativos internacionais ([F194](#f194)). O carry trade é tomar dinheiro onde o juro é baixo e aplicar onde é alto, ganhando a diferença enquanto a moeda não vira contra. Exemplo: com o CDI a 13% e o juro americano a 5%, quem aplica em real ganha 8 pontos ao ano a mais, e uma alta de 10% do dólar come todo esse ganho. Antes o dólar já se movia e os ativos de fora já protegiam, mas não existia um ativo em dólar que só rendesse juro, e a escolha "CDI ou dólar com juro americano" não aparecia. Agora ela aparece, com o dólar que empata a conta à vista.

**Feito.**
1. **O juro americano da partida:** a série Fed Funds (taxa básica dos EUA, em % ao ano, baixada do FRED na Central de dados) entra como série macro com início em jul/1994, o da PTAX. Depois do último dado real ela volta a 3% pela metade do caminho a cada 2 anos.
2. **A conta em dólar (Nomad):** ativo de liquidez diária que rende 100% do juro americano, marcado pelo dólar da partida. A compra paga 1,1% de IOF de câmbio e vira dólares ao dólar do dia; o saldo em dólar cresce com o fator diário do Fed e o valor em reais acompanha o dólar. O resgate leva IR de 15% sobre o ganho em reais, sem IOF, e a cobertura automática do caixa vende a conta como vende o CDB de liquidez diária. A conta não entra no cálculo da melhor taxa de renda fixa do crédito.
3. **Na tela:** dois cards lado a lado no topo da Renda fixa (CDB de liquidez diária e conta em dólar, com o "empata se o dólar subir"), prévia em dólares e IOF na boleta de investir, "sai da conta" e IR de 15% na de resgatar, saldo em dólar nos detalhes e na carteira, e a série do Fed com dica na Central de dados.

**Fica de fora.** Empréstimo em dólar (o carry trade completo), título do Tesouro americano, apuração anual do IR sobre a variação cambial e alíquota de IR do câmbio definida pelo governo.

### F261 · arquivado em 2026-11-13

*Kanban:* Profissão no viver de renda · Feature · ✅ Concluído · atende N23, N34 · decisões D19 · marco M26

**F261 — Profissão no viver de renda.** Serve N23 e N34; parte do viver de renda que sente a economia ([F257](#f257)). Hoje o salário e a despesa são os mesmos para todos os jogadores da partida (`SimulationSettingsDTO`, `backend/core/dto/simulation.py:108`; `_live` em `simulation.py:1340`). A ideia do playtest de 08/11: uma opção do modo, "salário igual para todos" (o de hoje) ou "cada um escolhe a profissão", como uma classe de RPG. Cada profissão pertence a um grupo do eleitorado (D19), então a medida que taxa os mais ricos, reforça o auxílio ou reajusta as aposentadorias chega direto na renda dos jogadores daquele grupo: o jogador que governa mexe na vida dos outros, e o servidor sente na pele o ajuste fiscal que o presidente aprova.

**Equilíbrio sem limitar a renda.** A renda muda de verdade entre as profissões e oscila com a economia; nenhuma é a melhor em tudo. As alavancas candidatas:
- **Com o que a renda oscila:** o CLT pela demissão que segue o desemprego; o servidor pelo reajuste do governo, que congela no ajuste fiscal, mas não é demitido; o aposentado pelo reajuste das aposentadorias, com renda menor e sem demissão; o empresário pelo PIB e pela bolsa, com renda alta nos anos bons e meses sem retirada, ou com aporte, na recessão; quem vive de auxílio pelo auxílio do governo, que é cortado quando a renda passa do limite.
- **Padrão de vida:** a despesa acompanha a profissão, e a meta do modo (o patrimônio que paga a despesa do ano, `goal_on` em `backend/features/statistics/goal.py:13`) passa a ser a de cada jogador. O empresário ganha mais e precisa de mais para viver de renda. Hoje a meta é uma só por partida: mudar isso muda o contrato do `goal_on`.
- **Alvo das medidas:** o IR das pessoas ([F253](#f253)) e as medidas por grupo pesam mais em quem ganha mais.
- **Vantagens próprias:** a estabilidade do servidor, o FGTS e o seguro-desemprego do CLT na demissão, o crédito do empresário.

**Falta:** a lista de profissões e os números de cada uma; se a meta passa a ser de cada jogador ou se o placar compensa a renda de outro jeito; qual profissão os bots escolhem; e como o imprevisto, que é um múltiplo da despesa mensal ([F69](#f69)), se comporta com a despesa de cada jogador: o dia do sorteio segue igual para todos, e o valor sai da despesa de cada um.

**Feito.**

### F262 · arquivado em 2026-11-13

*Kanban:* Pedido de impeachment aberto por jogador · Feature · ✅ Concluído · atende N34 · marco M26

**F262 — Pedido de impeachment aberto por jogador.** Serve N34. O líder de um partido com pelo menos uma cadeira na casa, fora o do partido do presidente, abre o pedido enquanto a aprovação de um presidente jogador está abaixo do piso de 25% e fora da carência dos 12 primeiros meses. Há um pedido aberto por vez e cada partido pede uma vez por mandato. O pedido rejeitado soma 5 pontos de rejeição ao partido de quem pediu, nos grupos de eleitores que ainda aprovam o presidente. O pedido sai em manchete para a sala toda e em aviso ao presidente, com o partido que pediu; a tela do Congresso mostra o botão com o custo explicado antes de confirmar. A bancada na base orienta Não e protege o presidente, sem código novo. Os 5 pontos ficam para a calibragem pelo CLI.

### F263 · arquivado em 2026-11-13

*Kanban:* Bolsa com piso e dividendo que acompanha o preço da partida · Correção · ✅ Concluído · atende N3, N34 · decisões D20 · marco M26

**F263 — Bolsa com piso e dividendo que acompanha o preço da partida.** Serve N3 e N34; condicionado por D20. Na Simulação #3, o nível da bolsa da partida (`level` em `backend/features/economy/layer.py:270`, a exponencial da soma das forças, sem limite para baixo) levou as ações a 1/400 da série guardada: a PETR4 foi de ~R$ 4,40 a R$ 0,01 no fim de 2031 e ficou assim até o fim. O provento continuou igual ao histórico por ação (`broker.py:142` paga `event.value` sem o fator da partida), e o rendimento passou de ~9% para milhares de por cento ao ano. Uma jogadora aplicou R$ 50 mi em PETR4 entre 2033 e 2035 e recebeu R$ 3,69 bi em dividendos. O arredondamento ao centavo (`_scale` em `variable_income/price_impact.py`) piora o quadro: a ação alterna entre R$ 0,00 e R$ 0,01, e a carteira de um bot foi de R$ 30 mil a R$ 0,01 num pregão e voltou a R$ 7,5 mil.

**Plano.**
1. **Provento na escala da partida.** O dividendo e o JCP por ação são multiplicados pelo `stock_factor` do dia do pagamento, o mesmo do preço. O histórico de proventos e o rendimento (`dividends.py`, `trailing_per_share`) leem o valor já escalado.
2. **Piso com amortecimento no nível da bolsa.** Abaixo de um limiar, a queda do nível se comprime em vez de seguir a exponencial. O limiar e o piso são calibrados na calibragem de 10 anos, com o pior governo que ela simula.
3. **Preço que não arredonda a zero.** O OHLC escalado tem piso de R$ 0,01.

**Aceite.** Teste com o fator da bolsa a 1/400: o provento sai a 1/400 do histórico. A calibragem de 10 anos com o pior governo não leva a bolsa abaixo do piso. Nenhum preço de ação sai R$ 0,00.

### F264 · arquivado em 2026-11-13

*Kanban:* Nota de desempenho que não explode com patrimônio quase zero · Correção · ✅ Concluído · atende N9, N3 · decisões D10 · marco M26

**F264 — Nota de desempenho que não explode com patrimônio quase zero.** Serve N9 e N3; condicionado por D10.

**Sintoma.** Na Simulação #3 o bot Vovô Investidor venceu por nota com 9.067.544 pontos tendo perdido 42%; os outros ficaram entre 117 e 367. O patrimônio dele foi de R$ 30 mil a R$ 0,01 num pregão (ação arredondada a R$ 0,00) e voltou a R$ 7,5 mil dias depois.

**Como reproduzir.** Um histórico de pelo menos 63 pregões que rende perto do CDI, com um pregão em que o patrimônio vai de 30.000 a 0,01 e outro em que volta a 7.500, sem aporte entre eles. `player_score` devolve milhões de pontos no eixo de eficiência.

**Causa.** O retorno do dia é o ganho dividido pelo patrimônio da véspera (`_ScoreWalk.add`, `backend/features/statistics/score.py:122-141`). Sobre uma véspera de R$ 0,01, o dia da volta vale dezenas de milhões de por cento. A média de retornos simples não é simétrica: cair 50% e subir 100% deixa o patrimônio igual, mas a média dos dois dias dá +25% por dia. Esse único dia puxa a média do excesso sobre o CDI para cima, o desvio só das quedas quase não se mexe, e o Sortino (retorno acima do CDI dividido pela oscilação para baixo) sai em centenas de milhares; como a reta de pontos não tem teto (`Band.points`, `score.py:40-42`), viram milhões de pontos. O mesmo cálculo existe uma segunda vez em `backend/features/statistics/risk.py` (`annual_volatility` :92, `rolling_volatility` :99, `sharpe_ratio` :160, `sortino_ratio` :172), que alimenta a aba de risco, o ranking e o critério de vitória por Sharpe (`ranking.py:318-319`), e sofre do mesmo dia.

**O que muda.** As métricas que são média ou desvio de retornos diários passam a usar o retorno em escala logarítmica, `ln(1 + retorno)`. Nessa escala cair 50% vale −0,693 e subir 100% vale +0,693: os dois se anulam, e a ida a R$ 0,01 e a volta entram como dois dias enormes de sinais opostos, que contam como oscilação e não como ganho. A nota continua sem teto de pontos (a D10 fica como está): uma carteira só de renda fixa acima do CDI continua podendo tirar nota muito alta em eficiência, por decisão.

1. Em `risk.py`, uma função `log_return(daily)` devolve `ln(max(1 + daily, LOG_FLOOR))`, com `LOG_FLOOR = Decimal("1e-9")`: a perda total do dia entra como −99,9999999%, porque o logaritmo de zero não existe. O piso fica abaixo de qualquer queda com patrimônio positivo (de R$ 30 mil a R$ 0,01 o fator é 3,3e-7); com piso de 0,0001 a ida a R$ 0,01 seria cortada e a volta não a anularia. O CDI do dia ganha a versão logarítmica guardada junto da tabela que `cdi_return` já mantém.
2. Passam para a escala logarítmica: `annual_volatility`, `rolling_volatility`, `sharpe_ratio` e `sortino_ratio` em `risk.py`, e as somas `_sum`, `_squares`, `_excess` e `_downside` de `_ScoreWalk`. O excesso do dia é `log_return(daily) - ln(1 + cdi)`.
3. Ficam como estão, compostos pelo retorno simples: a cota, a queda máxima, o tempo abaixo do pico, os retornos mensais, o retorno anual e os retornos sobre o CDI e o Ibovespa. `daily_returns` continua devolvendo o retorno simples; a conversão acontece dentro das quatro funções.
4. O caminho incremental (`_ScoreWalk`) e o direto (`player_score` sobre `risk.py`) continuam dando a mesma nota: os testes que comparam os dois ficam.
5. `tests/test_statistics_score.py` e `tests/test_statistics_risk.py` ganham o caso do patrimônio quase zero e o caso simétrico (−50% e +100%), e os valores esperados dos casos atuais são recalculados.
6. `docs/docs/como-usar/estatisticas.md` (trechos de volatilidade, Sharpe e Sortino) e as descrições das métricas em `frontend/features/statistics/lib/metrics.ts` passam a dizer que a oscilação é medida numa escala em que queda e alta do mesmo tamanho se anulam, com o exemplo dos 50% e 100%.
7. `Decimal.ln()` roda duas vezes por snapshot. Medir o tempo do histórico da nota numa partida de 10 anos antes e depois; se passar de 10% a mais, calcular com `math.log1p` sobre `float` e converter para `Decimal`.

**Efeito nas partidas salvas.** A nota é recalculada dos snapshots a cada leitura, então toda partida muda um pouco. Estimativa: de 2 a 7 pontos a menos no eixo de eficiência, mais para quem oscila mais (com volatilidade de 20% ao ano o Sharpe cai cerca de 0,1). A conquista dos 250 pontos (`achievements/catalog.py:282-288`) usa a nota nova.

**Aceite:** no histórico do "como reproduzir", Sharpe e Sortino saem negativos, a volatilidade dá 0 ponto e a nota total fica na casa das dezenas (antes, 9 milhões de pontos). Num histórico de dois dias com −50% e +100%, a média dos retornos usada no Sharpe é 0. Um histórico comum, com volatilidade de até 30% ao ano, muda menos de 10 pontos na nota total.

### F265 · arquivado em 2026-11-13

*Kanban:* Acabamentos do mapa, do Tesouro e dos cards da economia · Correção · ✅ Concluído · atende N15, N34 · marco M26

**F265 — Acabamentos do mapa, do Tesouro e dos cards da economia.** Serve N15 e N34. Lote de consertos pequenos que saíram da partida de 10/11.

1. **Mapa que acompanha a eleição.** `useElectionMap.ts` e `useElectionTimeline.ts` não ouvem o socket nem recarregam: só invalidam no resultado da eleição (`government-notifications.tsx:66-69`). Com isso, a pesquisa nova não aparece até a apuração. Passam a invalidar a cada pesquisa publicada. As pesquisas semanais do 2º turno já estão na linha do tempo (`map_timeline.py:163-172`), e a nota de que elas não apareciam entre os turnos provavelmente tem a mesma causa: conferir no app depois do conserto.
2. **Tesouro sem título vencido.** O catálogo só renova no dia 1 do mês (`useTreasuryCatalog.ts:11-14`). O título vencido continua na lista e devolve 409 ao investir (`fixed_broker.py:159-161`). O catálogo passa a ser invalidado no vencimento.
3. **Card do dólar sem vão.** O `dollar-card.tsx` abre um vão na grade da Economia.
4. **Card Dívida ÷ PIB.** O gráfico não ocupa a altura do card e sobra um vão acima dele. O eixo x repete rótulos ("dez/21 dez/21", "fev/22 fev/22"). "Resultado primário 0,0%" aparece ao lado de "Resultado do mês −R$ 61,6 bi": conferir se o 0,0% é arredondamento ou leitura errada.
5. **Diálogo do resultado da eleição.** Os três botões de `round-result-dialog.tsx:159-172` (Ver no mapa, Fechar e o principal) ficam desalinhados, e o conteúdo fica mais curto.
6. **Lentes do mapa alinhadas.** Os rótulos "precisa de 2 pesquisas" e "sem dados por lugar" na mesma linha desalinham os atalhos numerados. O espaçamento fica igual em todas as lentes.
7. **Atalhos de valor que somam.** Na contribuição mensal (`contribution-field.tsx:9`) e na doação (`donate-dialog.tsx:36`), o atalho substitui o valor; na renda fixa (`investment-ticket.tsx:30-34`), ele soma. Os dois passam a somar, como na renda fixa.
8. **Selo do partido no jornal.** A manchete cita a sigla só em texto ("UPR"); passa a mostrar o selo do partido, o mesmo das telas de governo.
9. **Juro americano na prévia do futuro gerado.** O FED_FUNDS é gerado (`synthetic.py:854-870`), mas não está no `FuturePreviewDTO` (`dto/generated_future.py:78-95`), então não aparece na prévia do diálogo de geração.

### F266 · arquivado em 2026-11-13

*Kanban:* Central de dados redesenhada · Melhoria · ✅ Concluído · atende N13, N15 · marco M26

**F266 — Central de dados redesenhada.** Serve N13 e N15. A tabela de séries ficou apertada: nomes cortados ("FOCUS_S…", "GDP_GRO…") e três colunas que só mostram "—". As séries do Focus são importadas e não ganham futuro gerado, por desenho (F226), mas a legenda genérica "repete o último valor" (`how-to-read.tsx:29`) não diz isso.

### F267 · arquivado em 2026-11-13

*Kanban:* Lobby com topo enxuto e profissão na preparação · Melhoria · ✅ Concluído · atende N15, N39 · marco M26

**F267 — Lobby com topo enxuto e profissão na preparação.** Serve N15 e N39. O topo do lobby quebra linha e fica desarmônico: Conquistas, Minha preparação e Como jogar dividem a linha com o título, o link de convite e o Desafio da vela. No card do bot, "Bot", "CLT" e "robô não prepara" se sobrepõem e "Comp…" corta (`lobby-player-list.tsx:173`, `:192-198`). A profissão sai do seletor do card e vira uma aba do diálogo Minha preparação (`preparation-dialog.tsx:73`, que hoje tem as abas partido e estratégias).

### F268 · arquivado em 2026-11-13

*Kanban:* Tela do Mapa repensada · Melhoria · ✅ Concluído · atende N34, N15 · marco M26

**F268 — Tela do Mapa repensada.** Serve N34 e N15. Em "Estados, do maior para o menor", o "Ver mais" abre um card pequeno numa coluna estreita à direita, com rolagem horizontal, e deixa a página vazia à esquerda. Os rótulos das lentes ocupam espaços desiguais.

### F269 · arquivado em 2026-11-13

*Kanban:* Governo e Eleição com as ações do jogador num lugar só · Melhoria · ✅ Concluído · atende N34, N15 · marco M26

**F269 — Governo e Eleição com as ações do jogador num lugar só.** Serve N34 e N15. Governo e Eleição ganharam a aba "Suas ações", a primeira de cada página, com "Para decidir agora" (o que tem prazo), as ações por papel (presidente, líder, filiado, fundador) e o motivo de cada ação apagada escrito à vista. Cada linha abre o diálogo que já existe ou leva à aba onde a ação mora. A faixa "O país" (PIB, crescimento em 12 meses e dívida) fica no cabeçalho das duas páginas, em todas as abas.

### F270 · arquivado em 2026-11-13

*Kanban:* Cards permanentes da Renda fixa integrados à tela · Melhoria · ✅ Concluído · atende N15 · marco M26

**F270 — Cards permanentes da Renda fixa integrados à tela.** Serve N15. Os cards fixos "CDB Nubank Liquidez Diária", em verde, e "Conta em dólar", em azul, destoam da tela: as cores, o layout e a posição não seguem o resto da Renda fixa.

### F271 · arquivado em 2026-11-13

*Kanban:* Paleta de 20 cores para os partidos, sala de 12 jogadores e um seletor de cor único · Melhoria · ✅ Concluído · atende N20 · marco M26 · dependência de F285

**F271 — Paleta de 20 cores para os partidos, sala de 12 jogadores e um seletor de cor único.** Serve N20.

**O que foi feito.** Os partidos têm 20 cores com nome em `PARTY_PALETTE` (`frontend/shared/lib/party-colors.ts`): as 12 dos jogadores, na mesma ordem, mais 8 só de partido: Vermelho `#D92D20`, Laranja `#E8590C`, Caramelo `#A85F00`, Verde `#1A9A44`, Vinho `#800020`, Magenta `#B5179E`, Âmbar `#CC8A00` e Musgo `#517722`. Os jogadores passaram de 10 para 12 cores (`chart-1` a `chart-12`; Rosa e Azul-céu são as novas) e a sala, de 10 para 12 vagas. O teto de bots, o do backtest e a documentação acompanham `PLAYER_COLORS`/`MAX_PLAYERS`; as equipes mantêm o teto próprio de 10. Vermelho e Âmbar ficam só de partido: nos gráficos de carteira o vermelho significa perda e o âmbar, alerta. A paleta de partido tem sempre mais cores que a sala tem vagas, então toda fundadora acha uma cor livre (o teste confere).

**Avaliação com as tintas do Minecraft.** O alvo do card era uma paleta no nível das 16 tintas do Minecraft. Medidas lado a lado (sem branco, cinzas e preto, que o sistema reserva):

- Contraste contra o fundo do app (de 1, cores iguais, a 21, preto no branco; 3 é o mínimo para um elemento gráfico ser visto): 6 das 12 tintas coloridas ficam abaixo de 3 (Amarelo 1,2; Lima 1,8; Rosa 2,0; Azul-claro 2,1; Laranja 2,3; Ciano 2,9). Nas nossas, só 3 ficavam abaixo, por pouco (Lima, Salmão e Lavanda, entre 2,88 e 2,97), e foram escurecidas de forma imperceptível (ΔE de cada uma contra a original abaixo de 2) até passar de 3.
- Distinção entre cores, pelo ΔE (CIEDE2000: mede o quanto duas cores parecem diferentes; abaixo de 2 quase ninguém nota, perto de 10 dá para distinguir lado a lado, acima de 20 são claramente outras cores): o par mais próximo do Minecraft é Azul~Roxo (14,5) e o da nossa paleta de 16 era Laranja~Vermelho (13,0). Empatam.
- O Minecraft é uma paleta feita para tingir blocos, não para marcar partido sobre fundo claro. O que ele tem de bom é a gama (as famílias de cor cobrem o círculo todo) e o reconhecimento; a nossa pega a mesma gama, com a luminosidade corrigida para o fundo.
- Daltonismo (simulação de Machado, 2009, com ΔE sobre as cores simuladas): as duas têm pares críticos. No Minecraft, Azul~Roxo (2,4 na protanopia) e Verde~MNV (1,2 na deuteranopia); na nossa, Caramelo~MNV (0,8 na protanopia), Vermelho~Caramelo (2,8) e Verde-água~sem cor (2,4 na deuteranopia). A escolha das cores foi só pelo contraste e pelo ΔE normal; o modo daltonismo é um card à parte.

**Por que 20.** Com a paleta de 16, cabiam mais 22 cores com ΔE de pelo menos 12 e contraste de pelo menos 3, mas quase todas quase pretas ou neon. Entraram as 4 que ficam vivas e fáceis de nomear: Vinho (ΔE 14,2 para a Marrom), Magenta (14,5 para a Rosa), Âmbar (15,9 para o Caramelo) e Musgo (14,5 para o Verde). Turquesa não entrou: contra a Verde-água fica a ΔE 5 a 7, e o tom que se separa dela cai abaixo de 3 de contraste. Amarelo e contraste não combinam: o amarelo vivo (`#FFD400`) dá 1,25 para 1 contra o fundo e some, e o mais claro que passa de 3 para 1 é uma mostarda (`#B4811A`), que ficou feia ao lado das outras. O Âmbar é o meio-termo escolhido: `#CC8A00` tem 2,55 para 1 contra o fundo mais escuro do app (abaixo do piso de 3, a única exceção), é bem mais amarelo que a mostarda e se separa de todas as outras por ΔE de pelo menos 15,9. Para um amarelo mais vivo ainda, `#E0A100` dá 1,98 para 1: o preço é sumir mais no fundo.

- O teste da paleta (`party-colors.test.ts`) exige as 20 cores com hex único, contraste de 3 para 1 contra cada fundo do app (2,5 para 1 no Âmbar), texto da sigla com 4,5 para 1 (o mínimo para texto) e ΔE de pelo menos 12 entre as 20, incluídas UPR, ACI, MNV e o cinza sem cor, além de a paleta ter mais cores que a sala tem vagas. O cálculo fica em `frontend/shared/lib/color-math.ts`, sem dependência nova.
- `ColorSwatchPicker` (`frontend/shared/components/color-swatch-picker.tsx`) substitui os três seletores antigos: `radiogroup` com setas, Home e End, nome da cor embaixo, cor em uso esmaecida com a sigla de quem usa, 10 colunas para partidos (2 linhas) e 6 para jogadores (2 linhas). Usam o componente o lobby, a entrada na partida, o diálogo de bot, o editor do backtest e a fundação de partido (preparação e partida).
- Bot não funda nem entra em partido: a cor dele é só a de jogador, escolhida no diálogo de bot entre as livres. As cores dos partidos do computador (UPR, ACI, MNV) ficam fixas e fora da paleta de escolha.
- Conferido no navegador: seletor de 20 cores na fundação de partido, 12 cores no lobby e no diálogo de bot (com a cor do host esmaecida e a sigla dele) e sala com 12 vagas. A Eleição, o mapa por estado com contorno do lugar selecionado e o gráfico de intenção de voto foram conferidos com a paleta de 16 cores da primeira versão; as 4 cores acrescentadas depois (Vinho, Magenta, Âmbar e Musgo) passaram nos testes de contraste e ΔE, mas ainda não foram vistas no mapa.

**Aceite:** o teste da paleta passa com 20 cores de partido; fundar partido, lobby, diálogo de bot e editor do backtest usam o mesmo componente de seletor; a paleta dos jogadores tem 12 cores, `chart-1` a `chart-12`, e a sala tem 12 vagas.

### F272 · arquivado em 2026-11-13

*Kanban:* Seletores e combobox novos · Melhoria · ✅ Concluído · atende N15 · marco M26

**F272 — Seletores e combobox novos.** Serve N15. Um componente só (`OptionSelect`, em cima do Combobox do base-ui) no lugar do `select.tsx` e dos quatro combobox de Command: busca a partir de 8 opções, grupo "Indisponíveis" com o motivo escrito, lista que abre embaixo e opções de 48 px. O campo "Ações que ela opera" ganhou a variante com a contagem no botão e as ações marcadas em etiquetas (limite de 30 vindo do backend, "Só as da carteira", "Voltar ao padrão" e "Limpar"), e `/api/simulation/bots/tickers` passou a devolver código e nome da empresa.

### F273 · arquivado em 2026-11-13

*Kanban:* Convites que se escolhem e se acumulam · Melhoria · ✅ Concluído · atende N34, N23 · marco M26

**F273 — Convites que se escolhem e se acumulam.** Serve N34 e N23. Convidar o vice virou ação própria: escolher no seletor não envia nada, o botão Convidar envia e Retirar convite desfaz, na partida e no lobby. Inscrever a chapa e salvar a fundação deixam de convidar. Quem recebe acumula convites de vice e propostas de federação; aceitar um recusa os incompatíveis do mesmo tipo (vice e federação não se cruzam) e avisa quem convidou. O proponente envia uma proposta de federação por vez. O convite recusado aparece na tela da chapa e no card público do partido.

### F274 · arquivado em 2026-11-13

*Kanban:* Presidência e base do governo que valem a pena · Feature · ✅ Concluído · atende N34 · marco M26

**F274 — Presidência e base do governo que valem a pena.** Serve N34. Revisa duas escolhas antigas do arquivo morto (F95, "o ganho de governar chega só pela própria carteira", e F154, "o aliado ganha só o apoio dos grupos dele"). O presidente recebe 3 vezes o salário da partida no lugar da renda da profissão, sem perda por imprevisto, e acumula legado: 5% de um salário por ponto de aprovação acima de 40 a cada mês fechado, pago no fim normal do mandato e perdido no impeachment (`presidency.py`, `GovernmentBook._pay_legacy`). A medida de obras aceita setor e segmento: as ações do alvo sobem 2,5 vezes a fatia do PIB, até 7,5%, em rampa de 6 meses, e apontar para um setor em que o presidente tem ações tira 6 pontos de aprovação vezes a fatia dele, gravada na medida (`sector_boost.py`, `approval.favoritism_factor`). Ao aceitar o acordo, o líder aliado escolhe o setor da emenda: alta de 30 vezes a fatia do PIB por ano, até 6%, que cai quando o acordo acaba ou é rompido; o partido do computador escolhe um setor fixo, mostrado na prévia. Isenção, obra e emendas somam até 20% por setor. A proposta, a negociação e o card da base mostram o apoio mensal do acordo em verba de campanha (R$ 4.096 por mês, `voters.campaign_amount`). As regras estão em `docs/docs/como-usar/governo.md`. Ficam para o playtest: partida com salário zero não paga a presidência, salário alto pode dominar, e o presidente pode empurrar o próprio setor pela emenda de um aliado sem pagar favorecimento. O ministério para o aliado virou card próprio (F284).

### F275 · arquivado em 2026-11-13

*Kanban:* Vitória política separada do capital · Feature · ✅ Concluído · atende N34, N22 · marco M26

**F275 — Vitória política separada do capital.** Serve N34 e N22. A vitória política deixa de somar o patrimônio dos filiados: vence o partido com mais **capital político**, pontos acumulados a cada mês fechado (`backend/features/government/capital.py`, `party_capital`). Só partidos de jogador pontuam: 1 ponto por cadeira na casa em exercício; a aprovação do fechamento (0 a 100) para o partido do presidente (`governed_months` no `GovernmentState`, gravado no `APPROVAL_MEASURED`); `100 × fração cumprida` por promessa no balanço do mandato; e o impeachment tira metade do que a presidência rendeu naquele mandato. Desempate por cadeiras na casa atual. Decisões: medida aprovada não pontua por si (pesa pela aprovação); vence o partido e os filiados dividem a colocação; continua o tipo "Política", sem tipo novo nas regras (a vitória da Expansão Gestoras citada como molde ainda não existe); o ranking de partidos é por capital político em toda partida com a expansão, e a soma de patrimônio saiu de tela, diálogos e textos. O ranking individual segue em patrimônio, informativo. `PoliticalCapitalDTO` (total e as quatro parcelas) substitui `total_networth` no painel e no relatório; a página Eleição mostra total e parcelas, e a tela de resultado ganhou o pódio de partidos. Sem evento novo: partida salva recalcula pelo replay, e uma migration de dados zera o resultado guardado das partidas políticas. Limite conhecido, fora deste card: com o patrimônio fora do placar, gastar tudo em campanha deixa de ter custo na vitória política.

### F276 · arquivado em 2026-11-13

*Kanban:* Governo ruim perde aprovação · Correção · ✅ Concluído · atende N34, N41 · marco M26

**F276 — Governo ruim perde aprovação.** Serve N34 e N41.

**Sintoma.** Na Simulação #3, com SELIC de 30 a 33% (2030–2031), IPCA de 1 a 1,9% ao mês (2028–2032) e a bolsa em −99,8%, o governo de um jogador (posse em janeiro de 2031) passou 2032 inteiro com aprovação entre 26 e 30 e só caiu no 35º dos 48 meses do mandato.

**O que os eventos da partida mostram.** O contador de meses abaixo do piso funcionou. Em 2031 valeu a carência de 12 meses. Em 2032 a aprovação nunca fechou abaixo de 25, então o contador ficou em 0. De maio a outubro de 2033 fechou em 24, 23, 22, 21, 20 e 19: o contador chegou a 6, o pedido de impeachment abriu e foi aprovado por 79 a 22 em 30/11/2033. A aprovação de 21 com contador em 0, de janeiro de 2034, é do governo interino do computador, para quem o piso não conta por desenho (`_close_month`, `backend/features/government/government_book.py:2970-2976`). A satisfação dos investidores em 0,0006 é só o caminho de um terço por mês até um alvo 0.

**Causa.** A aprovação satura. Cada fator do alvo tem um limite de punição em `backend/features/government/approval.py`: a inflação para de pesar 5 pontos percentuais além da meta mais 1,5 (`INFLATION_CAP`; com meta de 3%, inflação de 25% ao ano pune igual a 9,5%), a bolsa para em 3 passos de 10% (`STOCKS_CAP`; −99,8% pune igual a −25%) e o juro real para 6 pontos fora da faixa de 2% a 7% (`REAL_RATE_CAP`). Com tudo no limite, o alvo geral sem medidas fica em 17,6, contra um piso de 25. Uma crise comum dá 24,6 e a catástrofe total dá cerca de 20: sete pontos separam as duas, e uma medida popular soma 6 por unidade de reação.

**Como reproduzir.** `group_target` para os seis grupos com meta 3%, IPCA 22%, SELIC 31%, bolsa −99,8% em 12 meses, desemprego 13% e prêmio de risco de 6 pontos, sem medidas: `overall` dos alvos dá 20,6.

**O que muda.**

1. Punição que segue crescendo. No lado ruim de inflação, juro real e bolsa, o que passa do limite atual continua tirando pontos com metade do peso (constante nova, `EXCESS_WEIGHT = Decimal("0.5")`). A distância usada na conta deixa de ser `min(distância, limite)` e passa a ser `limite + (distância − limite) × 0,5` quando a distância passa do limite. Vale para: inflação acima da meta mais 1,5 (`inflation_factor`), juro real abaixo de 2% e acima de 7% (`real_rate_factor`) e bolsa em queda (`stocks_factor`). O lado bom continua com o teto de hoje (inflação abaixo da meta, bolsa em alta), e desemprego e prêmio de risco ficam como estão. `group_target` continua limitando o alvo de cada grupo a 0–100. Piso (25), carência (12) e meses seguidos (6) não mudam.
2. Dentro dos limites atuais nada muda: governo medíocre e governo bom recebem exatamente os mesmos pontos de antes.
3. Governo do computador continua imune ao piso, e a tela passa a dizer isso. O DTO da aprovação (`GovernmentApproval`, em `backend/core/dto/government.py`) ganha um campo booleano que diz se o piso vale para o governo em curso (falso quando `term.president_id` é nulo). Em `frontend/features/government/components/impeachment-floor.tsx` o contador ("N de 6") dá lugar a "não conta", com o texto "Governo do computador: o piso de impeachment não conta e ele fica até o fim do mandato"; `impeachment-alert.tsx` segue sem aparecer nesse caso. Rodar `pnpm openapi`.
4. `docs/docs/como-usar/governo.md` (trecho do piso e dos fatores) explica a regra da metade do peso com um exemplo (inflação de 12% com meta de 3%: 5 pontos percentuais cheios mais 2,5 pela metade) e o caso do governo do computador.

**Testes.** Em `tests/test_government_rules.py`, a tabela de cenários do aceite e um teste de que cada fator, no valor exato do limite e antes dele, devolve os mesmos pontos de hoje. Em `tests/test_government_book.py`, um governo de jogador sob o cenário de catástrofe abre o pedido de impeachment no 18º fechamento do mandato (12 de carência mais 6), e o governo do computador no mesmo cenário mantém o contador em 0. Em `frontend/features/government/lib`, o rótulo do piso para o governo do computador.

**Aceite:** alvo geral sem medidas, com meta de inflação de 3% (IPCA, SELIC, bolsa em 12 meses, desemprego, prêmio de risco):

- neutro (4,5%, 9%, +5%, 9%, 0): 50,0, igual a hoje;
- medíocre (8%, 13%, −10%, 10%, 1 ponto): 34,6, igual a hoje;
- tudo no limite (9,5%, 22,5%, −25%, 13%, 6 pontos): 17,6, igual a hoje;
- crise (12%, 18%, −30%, 12%, 3 pontos): 20,0 (hoje 24,6);
- crise forte (15%, 22%, −45%, 13%, 4 pontos): 13,1 (hoje 23,4);
- Simulação #3 em 2031–2032 (22%, 31%, −99,8%, 13%, 6 pontos): abaixo de 5 (hoje 20,6).

Com o cenário da Simulação #3 mantido desde a posse, o pedido de impeachment de um governo de jogador abre no 18º mês do mandato (na partida, abriu no 34º).

### F277 · arquivado em 2026-11-13

*Kanban:* Jornal com eventos raros em destaque e manchetes variadas · Melhoria · ✅ Concluído · atende N31 · marco M26

**F277 — Jornal com eventos raros em destaque e manchetes variadas.** Serve N31.

**O que existe.** Na Simulação #3 o jornal teve 6.815 notícias em 14 anos, e duas regras fizeram 88,6% delas: movimento forte de ativo (3.053, cerca de 18 por mês) e máxima de 52 semanas (2.983, cerca de 18 por mês); "GOLD11 renova a máxima de 52 semanas" saiu 195 vezes. As duas moram em `backend/features/newsroom/companies.py`: movimento forte é toda variação acima de 5% no dia (`MOVE_THRESHOLD`), até 3 por pregão, sem intervalo por ativo; a máxima é todo fechamento acima do maior dos últimos 252, até 3 por pregão, então um ativo em tendência de alta vira notícia quase todo dia. No meio disso se perdem os eventos raros: campanha teve 43 notícias (15 ações que viralizaram), vida de partido 11, e programa lançado, rebatizado ou extinto 3. As manchetes do governo (`backend/features/government/headlines.py`, 30 construtores) têm texto fixo; só a redação das empresas sorteia variações com `pick()` (`backend/features/newsroom/text.py:156-161`), semeado por partida, dia e ativo.

**O que muda e por quê.**

1. Três tipos de notícia novos, que abrem a janela central por padrão (nível `WINDOW` sem `fixed`: a manchete grande por 8 segundos, sem pausar a sala), cada um rebaixável nas preferências como os outros:
   - ação de campanha crítica: tudo o que `campaign_action` (`headlines.py:535-581`) publica, que já é só o dado crítico (viraliza ou dá errado) e o ataque;
   - programa com nome: o lançamento, o rebatismo e a extinção de `program_event` (`headlines.py:353-361`), que hoje saem como medida votada;
   - ruptura de partido: `expelled`, `federation_formed`, `federation_left`, `deal_broken` e `deal_left`.
   Promessas e apoio no 2º turno continuam no tipo de campanha; fundação, doação e acordo fechado continuam em vida de partido. Os tipos entram em `NewsType` (`backend/core/enum/__init__.py:1073-1092`), no registro (`backend/features/notifications/registry.py`, na posição de importância deles, com rótulo e descrição; a descrição do tipo de campanha perde o que saiu) e no catálogo do front (`frontend/features/news/lib/catalog.ts`). `news.news_type` é texto, então não há migration; as notícias já gravadas ficam com o tipo antigo. Rodar `pnpm openapi`.
2. Movimento forte relativo ao próprio ativo. Vira notícia a variação do dia que é pelo menos K vezes a oscilação normal daquele ativo, e não mais um percentual fixo. Oscilação normal é a média do tamanho da variação diária (em módulo) dos últimos 126 pregões; com menos de 63 pregões de histórico vale o limite fixo de 5% de hoje. Exemplo: uma ação que costuma mexer 2% por dia só é notícia a partir de 6%; um fundo imobiliário que costuma mexer 0,8% é notícia com 3%. K começa em 3 e há um piso absoluto de 3%, para que um ativo quase parado não vire manchete com 1%. A ordem dentro do pregão passa a ser por quantas vezes a oscilação normal, e ficam os 3 por pregão. O texto da manchete não muda. K é calibrado numa partida de 10 anos até a meta do aceite.
3. Máxima de 52 semanas só no rompimento: vira notícia quando o fechamento supera uma máxima que já tinha pelo menos 63 pregões (3 meses) de idade. A renovação diária de quem está em tendência de alta deixa de sair, e o mesmo ativo aparece no máximo 4 vezes por ano.
4. Três redações para cada manchete do governo. Cada um dos 30 construtores de `headlines.py` passa a ter 3 variações de título (e de linha fina, onde há), escolhidas por `pick()` com a semente da partida, a data e o identificador do fato (medida, partido ou ação), para a sala inteira ver o mesmo texto e a repetição da leitura dar o mesmo resultado. Os construtores passam a receber essa semente de quem os chama em `government_book.py`. As linhas finas de campanha hoje escolhidas por `action_id % len` passam para o mesmo `pick()`. São cerca de 90 títulos, escritos no tom do jornal e com os mesmos dados da manchete atual.
5. `tests/test_newsroom.py` cobre o limite relativo (os dois exemplos acima, o piso de 3% e o histórico curto) e o rompimento da máxima; `tests/test_government_headlines.py` passa a conferir, por construtor, 3 textos distintos entre sementes e o mesmo texto para a mesma semente; os testes do front cobrem os tipos novos no catálogo e na fila da janela (`frontend/features/news/lib`).
6. `docs/docs/como-usar` (página do jornal) descreve os tipos novos e a regra do movimento forte.

**Como medir.** Uma partida de 10 anos rodada pela linha de comando no banco de teste, contando as notícias por tipo e por manchete na tabela `news`, antes e depois.

**Aceite:** na partida de 10 anos, movimento forte fica entre 5 e 8 notícias por mês em média (hoje cerca de 18) e máxima de 52 semanas em até 4 por mês (hoje cerca de 18); os dois tipos somados ficam abaixo de 60% do total (hoje 88,6% de 6.815); nenhum ativo tem mais de 4 manchetes de máxima no mesmo ano; cada construtor de manchete do governo tem 3 redações.

### F278 · arquivado em 2026-11-13

*Kanban:* Imprevistos e eventos de vida mais variados · Feature · ✅ Concluído · atende N23 · marco M26

**F278 — Imprevistos e eventos de vida mais variados.** Serve N23.

**O que o jogador passa a poder fazer.** Viver imprevistos que não são sempre os mesmos três nem sempre ruins: cerca de 20 tipos, um em cada quatro deles bom (dinheiro que entra), com o texto da profissão de cada um e dois eventos próprios da profissão. O anfitrião regula a frequência por família de evento no lobby, em vez de criar tipos.

**O que existe.** Três tipos de fábrica em `DEFAULT_LIFE_EVENTS` (`backend/core/dto/life.py:35-60`): conserto do carro (1 despesa mensal, peso 3), despesa de saúde (2 despesas, peso 2) e demissão (pula o próximo salário, peso 1). Dois efeitos (`LifeEventEffect`: `CASH_OUT` e `SKIP_NEXT_SALARY`). O sorteio é diário, semeado pela semente da partida e pelo dia, e o evento é o mesmo para a sala inteira (`backend/features/simulation/life_events.py:35-61`); a aplicação fica em `simulation.py:1408-1478`. A demissão já tem versão por profissão (demissão, perda do bico, imóvel vago, pelo `income_loss` de `backend/core/professions.py:108-142`) e pula quem não tem. O lobby deixa criar tipos (`frontend/features/lobby/components/life-events-editor.tsx`), que só repetem os dois efeitos; a frequência é uma só para tudo (`unexpected_per_year`: Nenhum 0, Raros 1, Normais 3, Frequentes 6) e o peso de cada tipo não aparece na tela. `validate_life_events` limita a 12 tipos.

**Mecanismo.**

1. Efeito novo `CASH_IN`: credita no caixa o múltiplo da despesa mensal do jogador. O multiplicador de saúde do aposentado continua valendo só para despesa de saúde.
2. Três famílias (enum novo): despesas, renda e emprego, e eventos bons. Cada tipo do catálogo tem família, peso e múltiplo. Catálogo de fábrica, com o múltiplo da despesa mensal entre parênteses (textos e múltiplos podem ser ajustados na implementação, mantendo a contagem e a regra do item 3):
   - despesas: conserto do carro (1), despesa de saúde (2), conserto da casa (1,5), eletrodoméstico queimado (0,75), celular quebrado (0,5), multa de trânsito (0,25), veterinário (0,5), dentista de urgência (0,75), golpe no cartão (1), viagem de emergência (1), rateio extra do condomínio (0,5), ajuda a um parente (1);
   - renda e emprego: demissão (pula o salário) e revés da profissão (1);
   - eventos bons: restituição do imposto de renda (1), bônus do trabalho (1), prêmio de sorteio (0,5), herança pequena (3), venda de um bem usado (0,75), presente de família (0,5) e boa fase da profissão (1).
3. Um em quatro é bom: com as três famílias em Normal, os pesos dos eventos bons somam 25% do peso total, e o valor esperado dos bons fica abaixo do dos ruins, para o imprevisto continuar sendo, na média, um custo que pede reserva de emergência.
4. Profissão em dois níveis, os dois com o mesmo efeito e o mesmo tamanho para todos, para nenhuma profissão sair favorecida:
   - texto por profissão nos eventos genéricos em que faz sentido (o bônus vira PLR para o CLT, gratificação para o servidor, cliente que pagou adiantado para o empresário, 13º adiantado para o aposentado, bico extra para quem recebe auxílio, reajuste do aluguel para quem vive de aluguel);
   - "revés da profissão" e "boa fase da profissão" são dois tipos do catálogo que cada jogador vive na versão da própria profissão (empresário: máquina quebrada e contrato grande; quem vive de aluguel: reforma entre inquilinos e multa de rescisão recebida; e um par para cada uma das outras quatro profissões). É o mesmo padrão que a demissão já usa, e o sorteio continua único para a sala.
   Os textos por profissão moram junto do catálogo, que sai do arquivo de DTO para um módulo próprio em `backend/core/`.
5. Frequência por família no lobby. A frequência geral (`unexpected_per_year`) continua e diz quantos imprevistos por ano saem com tudo em Normal. Cada família ganha Desligado, Raro, Normal ou Frequente, que multiplica a chance dos tipos dela por 0, 0,5, 1 ou 2; dentro da família, cada tipo tem liga e desliga. Deixar despesas em Frequente não tira chance dos eventos bons. A chance por pregão de um tipo é `(por ano ÷ 252) × (peso do tipo ÷ peso total do catálogo ligado em Normal) × multiplicador da família`, e a correção da demissão pelo desemprego continua. As configurações da sala ganham o nível de cada família, com Normal de padrão.
6. Sai a criação de tipos: `life-events-editor.tsx` perde "Adicionar tipo", o nome editável, o campo de valor e o seletor de efeito, e passa a mostrar as três famílias com o controle de frequência e os tipos de cada uma com o interruptor; `lib/simulation-form.ts` perde `newLifeEvent()`. O DTO do tipo continua aceitando os tipos criados em salas e partidas já salvas (família deduzida do efeito), e `validate_life_events` sobe o limite para caber o catálogo. Partida em andamento segue com os tipos com que foi criada.
7. Exibição: o aviso em tempo real (`frontend/shared/notifications/life-notifications.tsx:30-55`) usa aviso de sucesso e valor com sinal de mais para os bons, e o histórico (`backend/features/simulation/life_history.py`, `frontend/features/goal/components/life-history.tsx`) mostra o sinal certo. O nome mostrado é o da profissão do jogador. O contador de imprevistos conta só os que tiram dinheiro ou salário.
8. Mudou DTO: `pnpm openapi`; se as configurações da sala não forem JSON livre, `pnpm db:revision`. `docs/docs/como-usar/lobby.md` (trecho dos imprevistos) descreve as famílias e o catálogo.

**Testes.** `tests/test_life_events.py`: `CASH_IN` credita o valor certo; em 10.000 sorteios semeados com tudo em Normal, os eventos bons ficam entre 22% e 28%; família em Desligado nunca sai e em Frequente sai o dobro; os dois tipos de profissão aplicam o mesmo valor a todos, com o texto de cada profissão. `tests/test_life_history.py` e `test_unexpected_count.py` para o sinal e o contador; `simulation-form.test.ts` e `life-history.test.ts` no front.

**Aceite:** o catálogo de fábrica tem pelo menos 20 tipos; com tudo em Normal, de 22% a 28% dos sorteios são eventos bons (10.000 sorteios); numa sala com as seis profissões, o mesmo sorteio aplica o mesmo valor a todos; o lobby não cria mais tipos e uma sala salva com tipo criado continua abrindo e jogando.

### F280 · arquivado em 2026-11-13

*Kanban:* Corrida eleitoral com bots sempre presentes e campanha que pesa · Melhoria · ✅ Concluído · atende N34, N8 · marco M26

**F280 — Corrida eleitoral com bots sempre presentes e campanha que pesa.**

Disputa sempre com os três partidos do computador, fundo público mensal de R$ 8.000 por concorrente (metade igual, metade por cadeiras), teto de contribuição de R$ 8.000 por filiado, caixa único do partido e sobra virando propaganda com √sobra ÷ 128. Limite conhecido: os finalistas chegam ao 2º turno com o caixa zerado até o playtest decidir.

### F281 · arquivado em 2026-11-13

*Kanban:* Banco Central autônomo que decide em reunião, em passos de 0,25, olhando através do imposto · Correção · ✅ Concluído · atende N34 · decisões D20 · marco M26

**F281 — Banco Central autônomo que decide em reunião, olhando através do imposto.** O Banco Central autônomo decide só nos dias de reunião do Copom (`meeting_days`, hoje em `backend/core/copom.py`, com `SELIC_STEP` e `to_step`): em cada uma leva a regra do dia ao passo de 0,25 ponto, a até 1 ponto da decisão anterior (`autonomous_decision` e `AUTONOMOUS_CAP` em `monetary.py`), e mantém os pontos até a reunião seguinte. A SELIC da partida é a história do dia mais esses pontos segurados (`EconomyLayer.autonomous_points`, `layer.py`); sem efeito do governo nada muda, e entre `first_day` e a primeira reunião o desvio vale 0. A regra olha através do imposto: `reading_points` tira de `inflation_points` o degrau de preço do imposto sobre consumo (`consumption_points`), então um corte do imposto não derruba a SELIC; a regra também alimenta o presidente computador e o esperado do mercado, e a linha do imposto sobre consumo no painel da economia deixa de mostrar efeito na SELIC e na bolsa. No futuro gerado (`synthetic.py`, `_decided_in_meetings`), a SELIC inteira (trecho sorteado mais regime e surto) só muda no pregão seguinte a uma reunião, em múltiplos de 0,25, e o CDI anda colado; o gráfico "Juros e inflação" fica com no máximo 8 marcadores do Copom por ano no futuro. Limite conhecido: no trecho histórico da partida o marcador soma as mudanças reais da história e as reuniões do autônomo, e a SELIC absoluta segue a da história (o múltiplo de 0,25 vale para o desvio do autônomo).

### F282 · arquivado em 2026-11-13

*Kanban:* Texto dos gráficos com no mínimo 12 px · Correção · ✅ Concluído · atende N15 · marco M26

**F282 — Texto dos gráficos com no mínimo 12 px.** Serve N15. O texto de gráfico (eixos, legendas, rótulos e tooltips) usa um token só, de 12 px: `CHART_TICK` e `CHART_FONT_SIZE`, em `shared/lib/chart-text.ts`. O teste de tamanho mínimo passou a pegar também `fontSize` literal abaixo de 12, além das classes `text-[Npx]`.

### F283 · arquivado em 2026-11-13

*Kanban:* Campos de valor com o mesmo controle de R$ e de porcentagem · Melhoria · ✅ Concluído · atende N15 · marco M26

**F283 — Campos de valor com o mesmo controle de R$ e de porcentagem.**
Os campos de valor (comprar e vender Tesouro, amortizar, aplicar e resgatar renda fixa, doação) ganharam o mesmo controle R$ | % antes dos atalhos, com Shift para ver o outro modo, modo lembrado por tipo de campo e atalho em R$ que para no máximo. A contribuição mensal ficou só com a grade de quatro. Conferido no app em todos menos doação e contribuição mensal.

### F44 · arquivado em 2026-11-20

*Kanban:* Expansão Gestoras: fundar a gestora e abrir capital · Feature · ✅ Concluído · atende N23 · marco M18 · dependência de F139, F140, F159

**F44 — Expansão "Gestoras": fundar a gestora e abrir capital.** Serve N23. Inspiração: o Capitalism Lab (oferta pública, emissão de novas ações, recompra, compra de ações dos concorrentes), o OpenTTD e o Software Inc. Lá cada jogador é uma empresa que fabrica ou transporta; aqui tudo é finanças, então a empresa de cada jogador é uma gestora, e o que ela vende é o próprio desempenho. **Como expansão:** ligável por partida numa **aba própria "Expansões"** no lobby, com banner, emblema e "o que muda", como a loja de DLC dos jogos da Paradox; é enfeite visual, o sistema é o mesmo ligado ou não. **A gestora** tem nome e ticker de 4 letras mais 11, como cota de FII na B3 (o servidor recusa letras que já existam entre os ativos importados), e no livro de ofertas redesenhado (F211) cada linha leva a cor e a sigla de quem pôs a ordem, jogador ou bot, para não se confundir com ativo real. O jogador a funda levando **caixa, ações e títulos** da carteira em troca de cotas, e a opera **pelo rótulo do caixa na topbar** ("Caixa · Aurora Gestão ▾"): o rótulo abre a lista das contas, a pessoal e as gestoras que ele gere, e a escolhida vale para todas as telas de mercado, com uma faixa verde-petróleo dizendo qual conta está ativa. O botão "Operando" do desenho de 22/out sai, porque disputava a linha com a corrida e o governo (F179). **É um fundo fechado listado, como um FII:** (1) **oferta pública** quando o gestor quiser — cotas novas ao preço do patrimônio por cota (patrimônio de R$ 100 mil em 1.000 cotas dá R$ 100), e o dinheiro de quem compra entra na gestora: é investir no amigo; (2) **mercado** — depois da oferta, as cotas são negociadas no livro de ofertas que a renda variável já tem, e o preço sai da oferta e da procura, acima do patrimônio por cota (ágio) quando a sala acredita no gestor e abaixo (deságio) quando não; (3) **liquidez** — a liquidez de fundo do livro nasce dos candles de cada ativo, e a cota não tem candle, então um formador de mercado sintético põe ordens de compra e venda em volta do patrimônio por cota, numa faixa de 20% para cima e para baixo recalculada todo dia; dentro da faixa, o preço sai dos jogadores, e o livro tem contraparte até numa sala de 2; (4) **taxas** — a gestora paga aos gestores taxa de administração todo mês sobre o patrimônio e taxa de performance a cada 6 meses sobre o que passar do CDI, com teto na partida de **2% ao ano de administração e 20% de performance**, e cada gestor escolhe até o teto. Uma taxa nova passa a valer no mês seguinte, com aviso no jornal para a sala. A performance respeita a **marca d'água**, o maior patrimônio por cota sobre o qual a taxa já foi cobrada: se a cota cai de R$ 100 para 80 e volta a 100, a recuperação não paga performance. **O lucro fica dentro da gestora** e valoriza a cota. **Por que abrir capital, e quando:** as taxas são sobre o dinheiro dos outros, e com ágio as cotas do próprio gestor valem mais no ranking; o custo é ficar exposto, porque vender mais da metade abre a porta para perder o controle (F103). Abrir cedo, sem histórico, tende a sair com pouca procura; abrir depois de um bom ano tende a sair com ágio. **O gestor e a própria gestora:** o gestor negocia com a gestora pelo livro como qualquer jogador; a linha leva a sigla dele, então a negociação fica à vista, e quem cobra é a sala, vendendo a cota (deságio) ou trocando o gestor (F103). **Quem compra cotas:** pessoas, jogadores e bots, e o Fundo Soberano do governo; nunca gestoras, o que impede a participação cruzada (A com cotas da B, que tem cotas da A). **Os bots** não fundam gestora: compram e vendem cotas pelas estratégias que já têm, com a cota como mais um ativo do livro, e cada bot fica com no máximo 20% das cotas de uma gestora, para não decidir a assembleia; na assembleia (F103) eles se abstêm. **Regras para o cálculo fechar:** No ranking, cada jogador soma a carteira pessoal, as taxas recebidas e as cotas que tem pelo **preço de ranking**: a média dos negócios dos últimos 20 pregões, ponderada pelo volume e limitada a 30% acima ou abaixo do patrimônio por cota; sem negócio no período, vale o patrimônio por cota. Um ágio de até 30% conta, e um negócio forçado a R$ 1.000 numa cota de R$ 100 conta no máximo como R$ 130. A carteira da gestora só conta através das cotas, sem contar o mesmo dinheiro duas vezes. **Estrutura:** a carteira própria da gestora é a F101; a cota é um ativo no livro de ofertas, com o patrimônio por cota publicado a cada dia. **Com a expansão Governo & Política (F95):** quando o gestor vence a eleição, na posse ele deixa de operar a gestora e de receber as taxas, porque a carteira do presidente fica congelada; um co-gestor (F104) assume e, sem co-gestor, a gestora congela até o fim do mandato; as cotas que ele tem continuam dele. A F95 sai antes, então a carteira congelada do presidente já existe quando a gestora for implementada: cabe a esta feature estender o congelamento à gestora. **Nas features seguintes:** emissão de novas cotas e recompra (F102), troca de gestor pela assembleia (F103), co-gestores (F104) e rendimentos mensais (F105).
 **Na preparação do lobby:** a identidade da gestora (nome e ticker) fica salva no perfil, no molde do Meu partido, e entra numa aba própria da preparação (F174); a gestora preparada é fundada no 1º dia, vazia, e o jogador leva para ela o que quiser da carteira.

**Plano.**

1. **Protótipo pelo CLI**, antes de qualquer tela: uma partida com bots e duas gestoras, o formador sintético na faixa de 20% e jogadores simulados comprando e vendendo cotas, para calibrar a faixa e o preço de ranking.
2. **Redesenho no canvas** das telas das Gestoras na largura de referência de 1920, dentro do layout base, na mesma sessão da topbar (F179): página da gestora, fundar, ações do gestor, a troca de conta pelo caixa, a cota vista pelos outros e os estados. Os desenhos de 22/out são de 1440 e anteriores ao layout atual.
3. **Backend:** a gestora como conta sobre a carteira separada (F101), a cota como ativo do livro com o patrimônio por cota publicado a cada dia, o formador sintético, as taxas com marca d'água, o preço de ranking e o teto de 20% por bot.
4. **Frontend:** a aba Expansões, a aba da gestora na preparação, as telas desenhadas e a troca de conta pelo caixa.
5. **Gestora do presidente:** o congelamento da carteira do presidente passa a valer para a gestora dele.

**Aceite:** no protótipo, sem procura a cota negocia perto do patrimônio por cota; com compra contínua, o preço sobe dentro da faixa e aparece ágio; o formador nunca negocia fora da faixa de 20%; um negócio forçado não leva o preço de ranking além de 30% do patrimônio por cota.

### F55 · arquivado em 2026-11-20

*Kanban:* Modo aquisição hostil · Feature · ✅ Concluído · atende N23 · marco M18

**F55 — Modo aquisição hostil.** Todo jogador funda a gestora no 1º dia; no fim da carência o gestor acima do limite entra em oferta automática ao patrimônio líquido e o formador compra a sobra; perder a assembleia da própria gestora elimina o jogador, e a partida acaba quando resta um só ativo.

### F101 · arquivado em 2026-11-20

*Kanban:* Carteira separada do jogador · Feature · ✅ Concluído · atende N23 · decisões D9 · marco M18

**F101 — Carteira separada do jogador.** Serve N23; segue a D9. A base da expansão Gestoras (F44): hoje eventos e snapshots pertencem ao jogador (`user_id`), e a gestora precisa de carteira própria. Entra uma tabela `portfolios`, e eventos e snapshots passam a apontar para a carteira; a carteira pessoal de cada jogador é migrada uma a uma, inclusive nas partidas salvas. Nada muda na tela: cada jogador segue com uma carteira só até a F44 existir. Gatilho: a F44 sair da avaliação.

### F102 · arquivado em 2026-11-20

*Kanban:* Gestoras: emissão de novas cotas e recompra · Feature · ✅ Concluído · atende N23 · marco M18

**F102 — Gestoras: emissão de novas cotas e recompra.** Emissão com preço fixo, preferência de 10 pregões e sobra de 5, recompra pelo livro com queima das cotas e prévias calculadas no backend; página das gestoras na documentação.

### F103 · arquivado em 2026-11-20

*Kanban:* Gestoras: troca de gestor pela assembleia · Feature · ✅ Concluído · atende N23 · marco M18

**F103 — Gestoras: troca de gestor pela assembleia.** Serve N23; amplia a expansão Gestoras (F44). É o custo de abrir capital; a defesa é a recompra (F102) e comprar cotas com as taxas recebidas. O modo aquisição hostil (F55) se apoia nesta regra.

**Regras.**

1. **Convocar:** quem tem pelo menos 10% das cotas convoca a assembleia e já indica o novo gestor: ele mesmo ou um aliado que aceite o convite.
2. **Votação:** dura 5 pregões. Cada cotista vota a favor ou contra, e o voto conta as cotas que ele tem no fim da janela, então comprar cotas durante a votação vira uma corrida entre quem quer trocar e quem defende. O gestor vota com as cotas dele; os bots se abstêm.
3. **Resultado:** vence a maioria das cotas que votaram; empate mantém o gestor.
4. **O gestor afastado** vira cotista comum: mantém as cotas e as taxas já recebidas, perde a operação e as taxas futuras, e só funda outra gestora depois de 6 meses de jogo.
5. **Intervalo:** cada gestora tem no máximo uma assembleia a cada 3 meses, para a convocação não virar assédio permanente.

**Plano.** Backend da assembleia: convocação, votos, apuração no fim do 5º pregão e a troca do gestor, que leva junto o acesso à conta da gestora. Aviso a todos os cotistas e manchete no jornal na convocação e no resultado. A tela de votação entra na sessão de canvas das Gestoras.

**Aceite:** comprar cotas no último pregão da votação muda o resultado; empate mantém o gestor; o afastado não funda gestora antes de 6 meses.

### F104 · arquivado em 2026-11-20

*Kanban:* Gestoras: co-gestores · Feature · ✅ Concluído · atende N23 · marco M18

**F104 — Gestoras: co-gestores.** Serve N23; amplia a expansão Gestoras (F44). A gestora pode ter mais de um gestor: eles operam a mesma carteira pela troca de conta no caixa da topbar e dividem as taxas, como sócios.

**Quem manda:** o gestor principal convida, escolhe a parte das taxas de cada co-gestor (por exemplo, 30% para o co-gestor e 70% para ele) e pode tirá-lo a qualquer momento. O co-gestor aceita o convite e pode sair quando quiser. A parte das taxas não depende das cotas: quem tem cotas ganha pela cota, e o controle continua seguindo as cotas pela assembleia (F103).

**Com Governo & Política:** o co-gestor assume a gestora quando o gestor vira presidente (F95); com mais de um, assume o que tem a maior parte das taxas.

**Plano.** Convite e aceite por aviso; a lista de co-gestores na página da gestora, com a parte de cada um; a divisão no pagamento mensal da administração e no semestral da performance; a saída e a remoção. O acesso à conta da gestora pelo caixa vale para todos os gestores. As telas entram na sessão de canvas das Gestoras.

**Aceite:** a soma das partes dá 100% da taxa; remover um co-gestor tira o acesso no mesmo pregão.

### F105 · arquivado em 2026-11-20

*Kanban:* Gestoras: rendimentos mensais · Feature · ✅ Concluído · atende N23 · marco M18

**F105 — Gestoras: rendimentos mensais.** A gestora distribui parte do lucro realizado do mês (padrão 95%, de 0 a 100%, escolhida pelo gestor); a performance e a marca d'água seguem o retorno total.

### F179 · arquivado em 2026-11-20

*Kanban:* Topbar que cabe com a corrida e o governo · Melhoria · ✅ Concluído · atende N15 · marco M18

**F179 — Topbar que cabe com a corrida e o governo.** Serve N15. O controle de velocidade (`layouts/partial/topbar.tsx`) é largo: depois do selo de pausa vêm a data, o play e os cinco botões de velocidade (1×, 2×, 4×, 10× e 100×). Com a corrida pela meta, o governo, o Como jogar e o caixa na mesma linha, a topbar quebra. Com as Gestoras, governo, gestora e corrida ligados juntos passam a ser o caso comum, então a topbar é resolvida na 4.2, no mesmo desenho das Gestoras (F44). A referência é 1920 de largura, e em 1366 nada pode quebrar; o estado de teste é corrida, governo e gestora ligados, pausa com o motivo mais longo e o 100× destacado.

**Desenho aprovado em 14/nov** (board "Topbar recombinada" e os estados dela, no canvas). O que muda:

- a velocidade vira tracinhos com o número ao lado, um clique por tracinho, e a dica mostra a tecla (1 a 5); Espaço pausa e retoma, sem agir quando o foco está num campo de texto;
- o selo "Pausado" sai: a data ganha o fundo âmbar e o texto "Pausado · data", e o motivo da pausa fica na dica;
- o caixa vira o seletor de conta: "Caixa · Aurora Gestão ▾" abre a lista (carteira pessoal e gestoras), e com a gestora escolhida uma faixa verde-petróleo aparece sob a topbar; o botão "Operando" das Gestoras não existe;
- o selo "Carteira congelada" do presidente sai: o cadeado entra no rótulo do caixa e nas contas do menu, com a dica "Congelada até <data>".

**Meta e governo ficam como no app de hoje.** O board desenha os dois de forma aproximada, e o código segue os componentes reais (`topbar-goal.tsx`, `topbar-government.tsx`), sem mudar o estilo deles. O que o board não mostra e o app tem: a trilha da meta com 240 px de largura (o board usa 150) e um marcador por jogador ou equipe; a linha sob a meta com o reajuste pelo IPCA, o aviso "quase lá" e a "média da sua equipe"; o governo com presidente no cargo (emblema, nome, aprovação com a seta e a dica ao passar o mouse), que o board só desenha como a pílula "Governo do computador até a posse"; e o botão Como jogar.

**Plano.**

1. **Medir antes de mexer:** o bloco da direita com os componentes de hoje (meta com trilha de 240 px, governo com presidente, Como jogar, tempo e caixa) a 1366 e a 1920, com a velocidade em tracinhos e a pausa dobrada na data. Se a meta e o governo reais não couberem a 1366, o ponto de decisão é aberto e vai para o usuário: encolher a trilha (o board usa 150 px) ou compactar o governo, que o card já previa.
2. **Tempo:** os tracinhos no lugar do `ToggleGroup`, a data âmbar no lugar do selo, o motivo da pausa na dica e os atalhos Espaço e 1 a 5.
3. **Caixa:** o rótulo com o seletor de conta, o menu, a faixa verde-petróleo e o cadeado da carteira congelada (fica para quando a gestora existir, na F44; sem ela o rótulo é "Caixa" como hoje).
4. **Estados:** conferir com a receita do canvas (tudo ligado a 1920 e a 1366, pausado, dica do teclado, menu aberto, governando, cheque especial, nome longo, partida clássica sem expansões, carregando).

**Aceite:** a 1366 a topbar com corrida, governo e gestora ligados cabe numa linha, sem quebra; o 100× e a pausa com o motivo mais longo continuam legíveis; Espaço pausa e 1 a 5 trocam a velocidade, e digitar num campo não aciona nada.

### F211 · arquivado em 2026-11-20

*Kanban:* Livro de ofertas e ordens abertas do detalhe do ativo · Melhoria · ✅ Concluído · atende N15 · marco M18

**F211 — Livro de ofertas e ordens abertas do detalhe do ativo.** Serve N15. O livro (`features/variable-income/components/order-book-card.tsx`) simula a profundidade de mercado a partir do candle do dia, e a ordem do jogador se perde no meio dele. O que o código faz hoje:
- **O livro vem do candle do dia corrente**, o pregão que o jogo acabou de avançar (`market_liquidity.py`: compra abaixo do preço típico `(máxima + mínima + fechamento) / 3`, venda acima, com a distribuição de volume do candle). Não é o candle do dia seguinte.
- **A ordem do jogador entra no livro com a data do dia em que foi enviada** (`operation.py:185`) e só executa quando o candle do dia seguinte injeta liquidez do outro lado; ela executa no preço dela (`matching_engine.py:197`).
- **O livro não vem ordenado por preço**: `order_book.py:93-107` devolve o heap na ordem interna e a tela não define ordenação inicial (`order-book-card.tsx:69`), por isso a ordem do jogador aparece no meio.

**Falta** desenhar, numa rodada no canvas em Opus com variantes e estados (como numa feature nova), a tela do livro. O desenho de 03/11 parte de: a ordem aberta do jogador numa faixa no topo com Cancelar à mão; o livro em duas colunas, Compra (maior preço no topo) e Venda (menor preço no topo), com a melhor compra e a melhor venda em destaque, ligadas à boleta; uma barra de quantidade; a coluna Situação sai (repetia "Aberta"); o balão "Tópico" some. O usuário gostou do rumo e pediu o refinamento pelo método completo. A rodada decide também o que o livro diz sobre si mesmo (que é a pressão ao redor do preço do candle de hoje) e se a ordenação por preço passa a vir do backend. Entra na 4.2, antes das Gestoras: a cota da gestora é negociada nesse livro, e cada linha leva a sigla e a cor de quem pôs a ordem (jogador ou bot), então o livro já é desenhado com essas linhas.

### F249 · arquivado em 2026-11-20

*Kanban:* Núcleo do backend sem import de features · Manutenção · ✅ Concluído · marco M18

**F249 — Núcleo do backend sem import de features.** `core/` importava de `features/` em `user_manager`, `room_preparation`, `dependencies` e `tunnel_manager`, o inverso do que a pasta promete.

O túnel foi para `features/tunnel/`, a preparação da sala para `features/government/` e as dependências do FastAPI, que só as rotas usam, para `routes/dependencies/`. A interface `RealtimeBroker` e os eventos de presença do jogador subiram para o core, e o `UserManager` publica pelo `RealtimeBrokerManager`. A resolução e a validação da estratégia dos bots foram para `features/strategy/bots.py`: `add_bot` e `update_bot` recebem o `BotConfig` pronto, que já leva o nome da estratégia.

**Aceite:** nenhum import de `backend.features` em tempo de execução no core; ficam o import só de anotação do `SimulationManager` e os prefixos de logger em `core/logger.py`, que são texto de configuração. `uv run pyright` e `uv run pytest -n 4` limpos.

### F255 · arquivado em 2026-11-20

*Kanban:* Estatais · Feature · ✅ Concluído · atende N34, N41 · decisões D20 · marco M18

**F255 — Estatais.** O presidente funda estatais em três portes (medida votada, paga com dívida, 51% do governo e 49% no formador), comanda o controle de preço em degraus de 5 a 20% com teto de 1,5 ponto de inflação represada que volta ao soltar, escolhe a política de dividendos (Reinvestir, Normal, Espremer) e privatiza por oferta de 5 pregões com reserva e rateio; a importação marca a estatal histórica, e sem ordem a partida segue a história. O Fundo Soberano fica na F292, e a conferência da tela contra o canvas ficou pendente.

### F287 · arquivado em 2026-11-20

*Kanban:* Slots dos jogadores do lobby no desenho anterior · Melhoria · ✅ Concluído · atende N15, N20 · marco M18

**F287 — Slots dos jogadores do lobby no desenho anterior.** Serve N15 e N20. O redesenho do topo do lobby também refez o card de cada jogador (`lobby-player-list.tsx`): o nome ficou sozinho na primeira linha, a profissão e os papéis desceram para uma segunda linha, a presença e o partido preparado viraram uma terceira, e as vagas livres viraram uma faixa só ("N vagas livres · a sala aceita até 12"), com "Adicionar bot" numa faixa à parte. O usuário preferiu o desenho anterior e pediu a volta.

**O que voltou** (o estado do arquivo antes do commit "Redesenhado o topo do lobby e movida a profissão para a Minha preparação"): o nome com os badges ao lado na mesma linha (Host, Novo e profissão); embaixo, a presença do jogador ou a estratégia do bot; o partido preparado à direita do card ("candidato" ou "sem partido"); cada vaga livre como um card próprio, na altura do card de jogador, e "Adicionar bot" ocupando a primeira vaga.

**O que ficou:** o topo do lobby redesenhado e a escolha da profissão dentro da Minha preparação. Na linha do nome volta só o badge de profissão (leitura), sem o seletor.

**Onde o desenho mudou em relação ao anterior:** com 2 colunas de 264 px, o badge de profissão e o "Bot" deixavam o nome do bot cortado (6 de 11 nomes, com a sala cheia). O badge "Bot" saiu, porque o avatar de robô e a estratégia já dizem que é bot, e os cards ficaram em uma coluna só, na largura do card do próprio jogador: nenhum nome corta a 1366 e a 1920. O custo é a altura: o card Jogadores tem cerca de 1013 px em qualquer sala (as 12 posições ficam à vista), contra cerca de 680 px em 2 colunas. O card do bot não mostra mais "robô não prepara" (bot nunca tem partido, o lado direito fica vazio) e a estratégia trunca com a dica do nome inteiro.

**Conferência feita:** sala com 12 jogadores, bots com nomes e estratégias longas e o próprio jogador com partido de candidato, a 1366 e a 1920: nenhum texto sobreposto nem cortado, vaga e card de jogador com 66 px.

### F288 · arquivado em 2026-11-20

*Kanban:* Badge de profissão legível no lobby e na Minha preparação · Melhoria · ✅ Concluído · atende N15, N20 · marco M18

**F288 — Badge de profissão legível no lobby e na Minha preparação.** Serve N15 e N20. Dois problemas vistos no lobby:

- **Contraste.** O `ProfessionBadge` (`frontend/shared/components/profession-badge.tsx`) usa a variante `secondary` do Badge (`bg-muted`, texto `secondary-foreground`, sem borda). Sobre o card do jogador (`bg-card`, e o do próprio jogador em `bg-info-soft`) o fundo do badge quase some e não se vê onde ele começa. Os badges "Bot" e "Novo" do mesmo card usam a mesma variante e sofrem igual.
- **Botão Minha preparação.** O botão do topo (`preparation-button.tsx`) mostra a profissão como texto solto ("CLT" cinza, sem ícone), quando o desenho aprovado no canvas tinha o badge com ícone, e antes do redesenho a profissão aparecia como badge no card do jogador.

**Plano:** a variante do badge de etiqueta ganha contraste no próprio design system (`badgeVariants.ts`): borda `border-input` e fundo que se destaca do card nos dois temas, seja ajustando a `secondary` (se todos os usos dela ganham com isso) ou criando uma variante nova de etiqueta usada pelo badge de profissão, pelo "Bot" e pelo "Novo". Sem `className` por cima da variante. O botão Minha preparação passa a renderizar o `ProfessionBadge` no lugar do texto.

**Aceite:** a borda ou o fundo do badge tem contraste de pelo menos 3:1 contra o fundo do card, no tema claro e no escuro, no card comum e no card do próprio jogador.

### F289 · arquivado em 2026-11-20

*Kanban:* Cards de profissão com vantagens e desvantagens · Melhoria · ✅ Concluído · atende N39, N25 · marco M18

**F289 — Cards de profissão com vantagens e desvantagens.** Serve N39 e N25. A aba Profissão da Minha preparação (`ProfessionCards` em `frontend/shared/components/profession-grid.tsx`) mostra, em cada card, o ícone, o nome, o "N× o salário" e um parágrafo (`feels` em `frontend/shared/lib/professions.ts`) que mistura demissão, reajuste e imposto. O usuário achou denso demais: ninguém lê prosa para escolher. Na escolha, o que importa é o que cada profissão ganha e o que ela perde.

**Proposta:** o parágrafo vira duas partes. **Vantagens** (✓) e **desvantagens** (✗) em lista curta respondem "vale a pena?". **Afetado por** responde "o que eu acompanho durante a partida": as variáveis que movem a renda (da economia ou do governo), como etiquetas curtas, sem dizer se é bom ou ruim. As etiquetas e as frases saem das regras da profissão (`ProfessionRule`: imposto, reajuste, PIB, auxílio, sorteio de demissão), e as listas moram em `PROFESSIONS` no lugar do `feels`, como fonte única do texto.

**Decidido em 13/11:**

- **Renda em R$ e em múltiplo:** cada card mostra o valor do mês com o salário que o host definiu ("R$ 6.000 por mês") e, embaixo, o "1,2× o salário". A nota de rodapé que explicava o "× o salário" sai.
- **Auxílio:** mostra o total, 0,9× (R$ 4.500), com a divisão "0,5× do bico + 0,4× do auxílio" embaixo.
- **Regras da sala:** o card mostra só o que vale na sala. Sem o Governo, saem as etiquetas e as vantagens que dependem dele (aumento dos servidores e dos aposentados, gasto com auxílio, impostos); sem a correção pela inflação, sai o aumento. Card sem nenhuma etiqueta diz "Nada que mude na partida".
- **Dica das etiquetas:** hovercard com o que a variável é e uma tabela curta do efeito em R$ (PIB do empreendedor, desemprego com a frequência do sorteio, imposto, gasto com auxílio, aumento do governo). Sem dica de texto corrido: etiqueta sem tabela fica só com o nome.
- **Locador:** passa a 1,1× o salário, no card próprio dele no roadmap; os cards já o mostram com R$ 5.500.

**Falta:** o usuário escolher no canvas a variante do card (A: três colunas com lista única; B: duas colunas com Ganha e Perde lado a lado; C: tabela comparativa) e revisar as frases de cada profissão.

### F290 · arquivado em 2026-11-20

*Kanban:* Profissões novas · Feature · ✅ Concluído · atende N23, N34 · decisões D19 · marco M18

**F290 — Profissões novas.** Serve N23 e N34; condicionado por D19. As seis profissões de hoje (`backend/core/professions.py`, `frontend/shared/lib/professions.ts`) ligam a renda ao desemprego, ao PIB, ao reajuste do governo e a um dos três impostos. Cada profissão nova aposta numa variável que a partida já simula e que nenhuma das seis usa, para a escolha ser uma leitura da economia, e cada uma tem um preço. Os múltiplos abaixo são o ponto de partida; os números finais saem da calibragem.

- **Exportador:** a renda segue o dólar; ganha quando o real se desvaloriza e perde quando ele se valoriza. Imposto de empresa. Grupo dos empreendedores; o governo chega por câmbio e imposto de empresa.
- **Bancário:** a renda segue a Selic; ganha com juro alto e perde quando o Banco Central corta. Tem sorteio de demissão e imposto de renda. Grupo dos trabalhadores formais; o governo chega pela Selic.
- **Autônomo:** cerca de 1,4× o salário, sem reajuste nem correção pela inflação, então a inflação come a renda ao longo da partida; o sorteio de demissão vira "mês sem cliente", um mês sem renda. Imposto de renda. Grupo dos empreendedores.
- **Corretor:** a renda segue o Ibovespa dos últimos 12 meses. Imposto de renda. Grupo dos investidores.
- **Herdeiro:** sem renda nenhuma; começa com um patrimônio calibrado para empatar com o CLT aplicado no CDI na duração padrão da partida. É trocar a renda pelo capital de partida: ganha de quem investe mal e perde para quem investe bem o salário. Grupo dos investidores; o governo chega pela Selic, que decide quanto o patrimônio rende.
- **Recém-formado:** começa com patrimônio zero e cerca de 0,6× o salário, que sobe até cerca de 1,5× em 10 anos; o risco de demissão é maior no começo. Imposto de renda. Grupo dos trabalhadores formais.

Os bots recebem uma profissão sorteada entre todas, e o host pode fixá-la no slot do bot. Os cards usam o formato Ganha | Perde dos cards de profissão.

**Plano.**

1. **Calibragem pelo CLI:** cada profissão nova contra o CLT em várias bases e sorteios, ajustando os múltiplos e o patrimônio do Herdeiro.
2. **Backend:** os campos novos do `ProfessionRule` (renda que segue dólar, Selic ou bolsa; sem reajuste; patrimônio inicial; a curva de renda do Recém-formado; a demissão como mês sem cliente) e a profissão sorteada dos bots.
3. **Frontend:** os seis cards Ganha | Perde e o seletor de profissão no slot do bot.

**Aceite:** na calibragem, cada profissão nova termina acima do CLT em algum cenário e abaixo em outro; o Herdeiro que deixa tudo no CDI termina perto do CLT que investe o salário no CDI.

### F291 · arquivado em 2026-11-20

*Kanban:* Locador com aluguel de 1,1× o salário · Melhoria · ✅ Concluído · atende N39 · marco M18

**F291 — Locador com aluguel de 1,1× o salário.** Serve N39. Hoje o Locador (`backend/core/professions.py`) rende 1× o salário, paga o imposto de renda das pessoas e corre o sorteio de demissão como vacância, igual ao CLT, mas sem o aumento acima da inflação que o CLT ganha quando o PIB cresce. Ele sai igual ou pior que o CLT em tudo, e com as vantagens e desvantagens escritas no card da profissão isso fica à vista: ninguém escolhe o Locador.

**Decidido em 13/11:** o aluguel passa a 1,1× o salário (R$ 5.500 com salário de R$ 5.000), 10% mais que o CLT, e segue só com a inflação. A escolha vira uma troca: mais renda agora contra o CLT, que cresce. Com PIB de 2% ao ano o CLT ganha 1% ao ano acima da inflação e alcança o Locador em uns 10 anos de partida. Muda o `income_multiple` do Locador no backend e no `frontend/shared/lib/professions.ts`, e os testes de profissão que fixam o 1×.

### F292 · arquivado em 2026-11-20

*Kanban:* Fundo Soberano: o governo compra ações e cotas · Feature · ✅ Concluído · atende N34, N41 · marco M18

**F292 — Fundo Soberano: o governo compra ações e cotas.** Serve N34 e N41. O governo investe em empresas com uma carteira própria. A referência é o Fundo Soberano do Brasil (2008 a 2019): criado com dinheiro do Tesouro, comprou ações da Petrobras e do Banco do Brasil e foi extinto em 2019, com o saldo usado para pagar dívida.

**Regras.**

1. **É um destino do gasto público**, como o auxílio e as obras: o aporte é uma medida que passa pelo Congresso. A medida sempre existe, sem chave nas configurações do governo.
2. **O presidente escolhe as compras**, ativo por ativo, fora da fila do Congresso, porque o dinheiro já foi aprovado. Toda compra e toda venda sai no jornal.
3. **Como compra:** o presidente troca o caixa da topbar para o Fundo Soberano, como faz com uma gestora, e compra na Renda Variável de sempre, com gráfico, livro de ofertas e busca; uma faixa avisa que a ordem é do fundo. A compra passa pelo livro e mexe no preço, como a de qualquer jogador grande.
4. **O que o fundo compra:** ações importadas, inclusive as das estatais, e até 20% das cotas de cada gestora (F44). Comprar a gestora de um aliado, do partido do presidente ou da base, dá manchete de favorecimento e rejeição nos grupos do eleitorado.
5. **Sem impulso no PIB:** comprar ação na bolsa não constrói nada, o dinheiro só troca de mão. Venda e dividendos voltam ao Tesouro e abatem a dívida.
6. **A carteira do fundo** é uma carteira separada (F101). As telas estão desenhadas no canvas, na linha das Estatais (F255), com a compra pelo caixa da topbar.

**Plano.** A medida de aporte entre os gastos públicos; a carteira do governo; as ações de compra e venda do presidente; as manchetes de compra, de venda e de favorecimento; o teto de 20% por gestora; o retorno de venda e dividendos ao Tesouro.

**Riscos.** O presidente pode usar o fundo para inflar a cota de um aliado; o teto de 20%, a manchete e a rejeição são o preço. Comprar antes de uma medida que valoriza o ativo é informação privilegiada, aceita como nas estatais, porque o aporte passa pelo Congresso à vista de todos.

**Aceite:** sem aporte aprovado o fundo não compra nada; vender devolve o dinheiro ao Tesouro e abate a dívida; o fundo nunca passa de 20% das cotas de uma gestora; comprar ação não move o PIB.

### F293 · arquivado em 2026-11-20

*Kanban:* Profissões das expansões: Comissionado e Banqueiro de ofertas · Feature · ✅ Concluído · atende N23, N34 · decisões D19 · marco M18

**F293 — Profissões das expansões.** Serve N23 e N34; condicionado por D19. Duas profissões que só aparecem com a expansão delas ligada, no formato Ganha | Perde dos cards de profissão. Os múltiplos são o ponto de partida; os números finais saem da calibragem.

- **Comissionado**, com Governo & Política: cerca de 1,5× o salário enquanto o partido escolhido na preparação, de um jogador ou do computador, ocupa a presidência ou está na base do governo, e cerca de 0,5× fora dela. A eleição decide a renda. Grupo dos servidores públicos.
- **Banqueiro de ofertas**, com Gestoras: cerca de 0,7× o salário mais 1% de toda oferta pública e emissão de cotas da sala (F102), descontado do valor captado pela gestora, como a comissão dos bancos nas ofertas reais. Ganha quando a sala abre capital. Grupo dos investidores.

**Plano.** A profissão com requisito de expansão, que só aparece com ela ligada; a escolha do partido na aba Profissão da preparação; a renda do Comissionado lida da presidência e da base a cada mês; a comissão do Banqueiro paga a cada oferta e emissão; os dois cards Ganha | Perde.

**Aceite:** com a expansão desligada a profissão não aparece; o Comissionado muda de renda no mês seguinte à troca de governo; uma oferta de R$ 100 mil paga R$ 1 mil ao Banqueiro.

### F294 · arquivado em 2026-11-20

*Kanban:* Adicionar vários bots de uma vez · Melhoria · ✅ Concluído · atende N8 · marco M18

**F294 — Adicionar vários bots de uma vez.** Serve N8. O diálogo de adicionar bot (`frontend/features/lobby/components/lobby-bot-dialog.tsx`) ganhou o campo de quantidade, de 1 até as vagas livres da sala, e, com quantidade maior que 1, o item "Sortear para cada bot" na lista de estratégias. No lote, o nome sai da lista da estratégia e a cor, a profissão e o time são automáticos; cada bot continua editável no slot depois. Com quantidade 1 o diálogo é o de sempre. Os bots entram pela rota `POST /api/simulation/bots/batch`, sob um único lock: se faltar vaga ou algum nome se repetir, nenhum entra. O desenho é registrado no canvas depois de implementado.

### F295 · arquivado em 2026-11-20

*Kanban:* Orçamento, painel econômico e base do governo por tempo real · Manutenção · ✅ Concluído · atende N15 · marco M18

**F295 — Orçamento, painel econômico e base do governo por tempo real.** O orçamento do país (`useBudget`), o painel econômico (`useEconomyPanel`) e a base do governo (`features/government/hooks/queries/useBase.ts`) buscam os dados de novo a cada 10 s por `refetchInterval`. O resto do app atualiza por tempo real: o backend emite um evento pelo websocket quando o dado muda e o hook invalida a query.

**Aceite:** os três hooks sem `refetchInterval`; um evento do backend para cada dado, emitido quando ele muda (no tick ou na ação que o altera), e o hook invalidando a query ao receber. Molde: `useFixedIncomeAssets` com `fixed_assets_update`, e as páginas da gestora com `funds_update`. O painel de desempenho do modo debug segue buscando de tempo em tempo, porque mede o servidor.

### F296 · arquivado em 2026-11-20

*Kanban:* Correções do playtest: gestoras e renda variável · Correção · ✅ Concluído · atende N23 · marco M18

**F296 — Correções do playtest: gestoras e renda variável.**

Os sete itens do playtest saíram: Levar da carteira sem cotas de gestora, botão de oferta pública só antes da oferta, total vendido na oferta encerrada, menu e tela do presidente com Fundo Soberano, selo de estatal na lista, nome Mercado nas duas pontas do livro e filtros da renda variável em duas linhas a 1366 px.

### F297 · arquivado em 2026-11-20

*Kanban:* Correções do playtest: governo e eleição · Correção · ✅ Concluído · atende N34 · marco M18

**F297 — Correções do playtest: governo e eleição.** Serve N34. Lote do playtest de 17/11. (1) Linha do tempo do segundo turno fora de ordem (04 jan, 02 jan, 09 jan, 2º turno) e marcadores de aliança entre os pontos errados: `map_timeline.py:141-226` monta os pontos sem ordenar e o front (`map-timeline.ts:14-34`) dispõe por índice, com o marcador na média dos vizinhos (`map-timeline-ruler.tsx:243-256`); os pontos saem ordenados por data. (2) Convidar vice dentro da partida inscreve a chapa e o convite não chega: `government_book.py:2024-2056` emite VICE_INVITED e deixa o vice pendente, mas a pendência do convidado não aparece; reproduzir no app de teste e corrigir. (3) "Prometido" mostra o valor prometido no hover do selo e no diálogo de mudar (`taxes-card.tsx:196-212`, `spending-card.tsx:151-155`, `measure-action.tsx`): o DTO passa a mandar o valor além do `promised: bool` (`dto/government.py:969, 996`). (4) O selo "Novo" das Estatais é fixo (`government.tsx:93-96`) e sai. (5) Privatizar não chegou ao Congresso: na partida, nenhuma medida de privatização foi registrada; o botão só aparece com `isPresident && company.can_command` (`state-companies-table.tsx:242-247`); reproduzir e corrigir o caminho até a medida. (6) O Fundo Soberano não teve nenhum aporte nem compra na partida (zero fluxos e zero eventos na conta 0); reproduzir o aporte e a compra e corrigir.

### F298 · arquivado em 2026-11-20

*Kanban:* Correções do playtest: lobby, bots e profissões · Correção · ✅ Concluído · atende N39, N8 · marco M18

**F298 — Correções do playtest: lobby, bots e profissões.** Serve N39 e N8. Lote do playtest de 17/11. (1) Adicionar 4 bots dá 422 "O nome do bot precisa ter de 1 a 20 caracteres, sem # nem /": esgotados os 3 nomes da estratégia, `bot-names.ts:12-15` gera "<nome> #N" e `user_manager.py:1211-1221` recusa o "#", derrubando o lote inteiro; o nome numerado passa a usar um formato aceito. (2) O diálogo de bots ganha duas abas, como a preparação: "Em lote" (quantidade e sorteio) e "Individual" (o diálogo de um bot, sem o campo de quantidade). (3) Fim de partida dessincronizado: um jogador viu derrota e o outro vitória até recarregar; o caminho é `simulation_ended` → invalidação das estatísticas → `/match-result`; reproduzir com dois navegadores e garantir que o resultado só aparece com o placar final. (4) Cards de profissão: o Herdeiro mostra o capital inicial (o valor que importa, já que o salário é zero) e um selo de "difícil"; as profissões das expansões levam o selo da expansão (`profession-cards.tsx`). (5) O Comissionado e o Banqueiro de ofertas não deixam selecionar (`profession-tab.tsx:47-56` exige o partido do Comissionado): reproduzir e corrigir. (6) A profissão escolhida não volta ao lobby depois de uma partida: na partida jogada, `simulation_players.profession` ficou nulo para todos, embora `users.settings` guardasse a profissão (`settings.py:103-116`, carga em `user_manager.py:199-206`).

### F299 · arquivado em 2026-11-20

*Kanban:* Cota de gestora negociada na renda variável · Feature · ✅ Concluído · atende N23 · marco M18

**F299 — Cota de gestora negociada na renda variável.** Serve N23. Do playtest de 17/11: quem abria a oferta pública não achava a cota em lugar nenhum, porque a lista da renda variável e o catálogo dos bots excluíam a classe FUND, e sem negócio o preço de ranking descolou do patrimônio por cota (330,20 contra 552,20). Feito: a cota listada (desde a abertura da oferta) entra na lista da renda variável com o selo de gestora; a gestora fechada fica fora. O detalhe do ativo serve a cota com livro, gráfico e análise técnica, mais os cards da gestora (patrimônio por cota, ágio e P/VP com dica, taxas, rendimentos, gestor e link), o card da oferta ou da sobra da emissão em aberto, e na boleta o ágio pago, a posição depois da ordem e o aviso de perder o controle com "Vender só N". O painel de compra e venda saiu da tela da gestora, que agora leva ao detalhe ("Comprar na oferta", "Vender cotas", "Negociar cotas"). Toda compra automática de cota tem teto de P/VP 1,2. Estratégia nova dos bots, "Cotas de gestoras", só nas salas com a expansão: dá à cota o patrimônio por cota mais um prêmio de 2× o desempenho sobre o CDI em 126 pregões (limitado a ±20%) e uma opinião do dia de ±5% por bot; compra abaixo desse valor, vende acima, e na oferta ou na sobra só compra no último pregão, se o preço fixo couber. O backtest lista as estratégias sem gestoras.

### F300 · arquivado em 2026-11-20

*Kanban:* Tela da gestora em abas, como a do governo · Melhoria · ✅ Concluído · atende N23, N15 · marco M18

**F300 — Tela da gestora em abas, como a do governo.** Serve N23 e N15. Do playtest de 17/11. A tela da gestora mistura tudo numa página: a oferta pública encerrada fica sempre à vista, os botões de ação ficam soltos no topo, a tabela de rendimentos cresce sem paginar (`fund-distributions-card.tsx`) e empurra os cards para baixo, o relatório mensal fica escondido num botão da composição (`fund-composition.tsx:42-62`), e a recompra tem dois jeitos no diálogo (`buyback-dialog.tsx:70-101`). **Decidido em 18/11.** **Topo fixo acima das abas, em todas elas:** identidade (marca, nome, ticker, etapa), os quatro números comuns com ⓘ (patrimônio, patrimônio por cota, preço no mercado, ágio) e o aviso da fase; o patrimônio por cota começa em R$ 100, como `FIRST_NAV`. **Primeira aba "Suas ações", no molde da aba de mesmo nome do governo** (`actions-tab.tsx`, `action-row.tsx`, `action-card.tsx`): um cartão por papel (Como gestor, Como cotista), cada ação numa linha com ícone, explicação, o motivo quando está travada e um botão; botão cheio só na ação principal, os outros contornados; o bloco "Decida agora" no topo para o que tem prazo (votação aberta, preferência da emissão, convite de co-gestão). Quem não gere também vê a aba, com as ações de cotista: comprar na emissão com preferência, votar ou convocar a assembleia, negociar a cota na renda variável, responder convite; sem cota, só a oferta aberta e o atalho para negociar. Os componentes de linha e de grupo do governo sobem para `shared/` (dois consumidores). **Gestora fechada:** os passos (levar da carteira, conferir as taxas, abrir a oferta pública) moram em Suas ações, e a Visão geral vira um estado vazio que explica que preço e histórico chegam com a bolsa. **Abas do gestor:** Suas ações, Visão geral, Carteira, Cotas (cotistas, emissões e a oferta encerrada como histórico), Rendimentos (paginada), Assembleia (F313), Relatório e Configurações (taxas, parte do lucro distribuída e o automático da F306). Quem não gere vê Suas ações, Visão geral, Cotas, Rendimentos, Assembleia e Relatório. **Visão geral:** o gráfico do preço contra o patrimônio por cota ganha a terceira linha, o preço de ranking, com a faixa de ±30% e o número com ⓘ. **Rendimentos:** "parte do lucro distribuída" é a fração do lucro realizado do mês que vai aos cotistas (padrão 95%, vale no mês seguinte), e o controle mostra a prévia em reais por cota com o lucro do mês; o dividend yield é consequência, não controle. **Relatório:** aberto a qualquer cotista, com a rosca da alocação da carteira. **Recompra:** um caminho só, explicado no próprio diálogo. **Cor:** todas as abas no verde-água da expansão (o token `fund`: ícone, botão cheio e sublinhado da aba), escolhido no canvas em 18/11. Desenho na rodada de canvas da linha da gestora, com todas as telas da 4.2 juntas.

### F301 · arquivado em 2026-11-20

*Kanban:* Gestor que vira presidente e mais de uma gestora por jogador · Correção · ✅ Concluído · atende N23 · marco M18

**F301 — Gestor que vira presidente e mais de uma gestora por jogador.** Serve N23. Do playtest de 17/11. O gestor de uma gestora fechada virou presidente; na posse, `on_office` (`fund_book.py:1163-1179`) passou a gestão ao co-gestor (outro jogador, que já tinha a própria gestora), embora o gestor tivesse 100% das cotas. Daí: a lista de gestoras diz "gerida por" quem tem fatia mínima ou nenhuma; o co-gestor promovido não alcança a tela de gestão da segunda gestora (o front supõe uma gestora por jogador: `funds.tsx:33-34`, `sidebar.tsx:72-73`); o dono-presidente perde o acesso à própria gestora e vê "Funde a sua gestora". **A posse segue a regra de hoje:** o co-gestor de maior participação assume e, sem co-gestor, a gestora congela com a carteira do presidente ou segue no automático (F306). **No fim do mandato sem reeleição, o ex-presidente retoma a gestão:** a gestora congelada volta para a mão dele, e a que passou a um co-gestor volta a tê-lo como gestor principal; hoje nada desfaz a troca da posse. **Gerir mais de uma gestora é um caso normal do jogo,** porque a aquisição hostil (F305) termina nele. **O menu Gestoras vira a lista da sala (decidido em 18/11):** três blocos, as que você gere, as em que você tem cotas e as outras, cada linha com ticker, gestor, patrimônio e a sua parte, abrindo a gestora; "Funde a sua gestora" vira um botão no topo, só para quem não tem gestora. O seletor de conta lista todas as geridas, e a tela distingue gestor, co-gestor e cotista. **Fundar exige não ter gestora:** quem perdeu a sua (a assembleia trocou o gestor, alguém comprou o controle) funda outra; quem tem uma, inclusive congelada pela presidência, não. O backend recusa em `found_fund` (`simulation.py:1305-1330`), que hoje só tem o redirecionamento do front (`fund-found.tsx:20`). **O Fundo Soberano não é gestora:** ele só reaproveita o seletor do caixa, e o menu lateral e a lista de gestoras nunca o tratam como uma. As cotas de quem não gere chegam pela renda variável (F299). Desenho da lista na rodada de canvas da linha da gestora. O item do menu lateral se chama sempre "Gestoras", porque leva à lista da sala; o rótulo com o nome da gestora do jogador (`labelOf` em `sidebar.tsx`) sai.

### F302 · arquivado em 2026-11-20

*Kanban:* Caixa da gestora sem ficar negativo · Correção · ✅ Concluído · atende N23 · marco M18

**F302 — Caixa da gestora sem ficar negativo.** Serve N23. Do playtest de 17/11. A gestora ficou com caixa negativo em 106 dias, o pior em −239 mil: a taxa de performance de 225,6 mil foi cobrada logo depois de uma distribuição de 1,14 milhão ter esvaziado o caixa. `charge_fund_fee` cobra sem olhar o caixa, e a distribuição não reserva as taxas. **Decidido em 18/11: taxa a pagar.** A parte da taxa que o caixa não cobre vira "taxa a pagar", uma dívida da gestora com o gestor: ela desconta do patrimônio pelo termo de dívida que `nav_per_quota` já tem, e o próximo dinheiro que entra (dividendo, juro, venda de ativo) quita a taxa a pagar antes de qualquer outra coisa. A distribuição paga só o caixa que sobra depois da taxa a pagar. O gestor recebe quando a gestora paga, e os co-gestores pela divisão de hoje (`split_fee`). A Carteira e o Relatório mostram a taxa a pagar em aberto.

### F303 · arquivado em 2026-11-20

*Kanban:* Dinheiro novo na gestora depois da oferta pública · Feature · ✅ Concluído · atende N23 · marco M18

**F303 — Dinheiro novo na gestora depois da oferta pública.** Serve N23. Do playtest de 17/11. Depois da oferta pública não há como pôr dinheiro novo na gestora: o aporte existe só antes da listagem (`contribute`, `fund_book.py:450`), a emissão vai a público, o co-gestor não aporta e o crédito pega sempre a conta pessoal (`routes/credit.py:25-104` usa o ClientID; `credit_book` não conhece gestora). Desde a cota negociada na renda variável, os bots compram a sobra da emissão no último pregão quando o preço fica abaixo do que acham que a cota vale, e a emissão pública deve passar a vender. **Decidido em 18/11.** **Emissão dirigida ao gestor e aos co-gestores:** o gestor emite cotas novas para si ou para um co-gestor, que aceita na pendência; elas são liquidadas no mesmo pregão e pagas pelo caixa pessoal de quem compra. **Preço: o maior entre o patrimônio por cota e o preço de ranking.** Com deságio, a cota sai ao patrimônio por cota e ninguém é diluído; com ágio, sai ao preço de ranking e o ganho fica na gestora (patrimônio por cota de R$ 100 e ranking de R$ 120: sai a R$ 120). No modo aquisição hostil, a emissão respeita o teto do gestor somado aos co-gestores (1 − participação mínima do mercado: com mínimo de 30%, os dois juntos ficam com até 70% das cotas). **Empréstimo em nome da gestora:** o crédito passa a atender a conta ativa, e a gestora toma empréstimo pelas mesmas regras da conta pessoal (`credit/rules.py`): a nota sai da alavancagem, da volatilidade e do histórico de pagamento sobre o patrimônio da gestora, as parcelas saem do caixa dela e a dívida desconta do patrimônio por cota. Só o gestor principal toma, sem assembleia, e a taxa a pagar conta como dívida no limite. Emissão, empréstimo e fusão ficam com o gestor principal; o co-gestor opera a carteira, como hoje. A emissão dirigida a um cotista qualquer fica fora (abriria o aliado que fura o teto da aquisição hostil). Desenho do diálogo da emissão dirigida na rodada de canvas da linha da gestora.

### F304 · arquivado em 2026-11-20

*Kanban:* Co-gestão combinada no lobby · Feature · ✅ Concluído · atende N23 · marco M18

**F304 — Co-gestão combinada no lobby.** Serve N23. Do playtest de 17/11. A co-gestão só se combina dentro da partida (convite com validade de 7 dias). No lobby, o jogador escolhe começar como co-gestor da gestora de outro jogador, no mesmo molde do convite de vice dos partidos: quem funda convida, o convidado aceita na própria preparação e a partida começa com a co-gestão de pé. Respeita o teto de 3 co-gestores. Desenho do convite no lobby na rodada de canvas da linha da gestora. Aceitar a co-gestão no lobby não impede fundar a própria gestora.

### F305 · arquivado em 2026-11-20

*Kanban:* Aquisição hostil como modo de vitória · Melhoria · ✅ Concluído · atende N23 · marco M18

**F305 — Aquisição hostil como modo de vitória.** Serve N23. Do playtest de 17/11. O modo aquisição hostil é um interruptor no card da expansão de gestoras (`funds-card.tsx:152-186`), e isso dá a entender que ele combina com qualquer tipo de partida, quando ele mesmo define como se vence. **Decidido em 18/11.** A aquisição hostil vira um tipo de partida (`GameType`, `game-types.ts`), ao lado de Clássica, Corrida pela meta, Independência financeira e Política, e sai do card da expansão. **Tipo exclusivo de expansão:** a Aquisição hostil (das Gestoras) e a Política (do Governo) aparecem sempre na lista de tipos; com a expansão desligada, o tipo fica desabilitado com o motivo ("ligue a expansão Gestoras"), e para escolher liga-se a expansão; com o tipo escolhido, o interruptor da expansão trava ligado, com o motivo. A Política deixa de sumir sem o Governo. Com o tipo escolhido, a carência e a participação mínima do mercado aparecem embaixo do tipo, como a meta nos tipos de meta. **Vitória: o último de pé,** como o código já conta: quem perde para a assembleia a gestora que fundou é eliminado e vira espectador, e a partida acaba quando sobra um jogador ativo (`simulation.py:2262`). Se a data final chega com mais de um de pé, vence o maior patrimônio do ranking. A dica do lobby diz "sobra um jogador", e não "sobra uma gestora". Quem conquista gestoras passa a gerir várias (F301) e as junta pela fusão (F311). O ícone da Aquisição hostil é o prédio comercial (`Building`), distinto do `Building2` do Locador. Desenho do tipo no lobby na rodada de canvas da linha da gestora.

### F306 · arquivado em 2026-11-20

*Kanban:* Automático só na carteira da gestora · Feature · ✅ Concluído · atende N23, N4 · marco M18

**F306 — Automático só na carteira da gestora.** Serve N23 e N4. Do playtest de 17/11. O automático (a estratégia que opera pelo jogador, `useMyStrategy`) vale só para a conta pessoal e trava as boletas dela. O gestor liga uma estratégia só na carteira da gestora, na aba Configurações da gestora, e segue operando à mão a conta pessoal; o lock das boletas (`useTradeLock.ts`) passa a olhar a conta ativa. **Na presidência:** o gestor que toma posse sem co-gestor deixa a gestora no automático em vez de congelada, e ela segue operando durante o mandato pela estratégia escolhida; no fim do mandato sem reeleição ele retoma o controle e desliga o automático (a regra da posse está na F301). **Lista do automático:** a aba Configurações usa a mesma lista de estratégias da página Estratégias e da aba Estratégias da Minha preparação, com as seções por grupo (Referências e Táticas, com a dica ⓘ), o ícone do grupo em cada linha e a marca da ativa. Hoje as duas telas têm cada uma a sua cópia da lista (`strategy-list.tsx` e `strategies-tab.tsx`), e só os títulos e o ícone moram em `shared`; com a gestora, a lista vira um componente de `shared/components` usado pelas três. **Posse sem estratégia escolhida:** a gestora congela até o presidente ligar uma estratégia ou convidar um co-gestor, e o co-gestor que aceita assume na hora e descongela a carteira. O automático da gestora não compra cotas de outras gestoras.

### F307 · arquivado em 2026-11-20

*Kanban:* Estatais com preço vivo e lucro à vista · Correção · ✅ Concluído · atende N34 · marco M18

**F307 — Estatais com preço vivo e lucro à vista.** Serve N34. Do playtest de 17/11. A estatal fundada ficou em linha reta: o valor justo sorteia um retorno por ano (`fair_value.py`, média abaixo do juro real, desvio de 10%) e o divide em fatores iguais por dia, então dentro do ano é uma reta, e num ano de sorteio negativo é uma reta descendo; sem negócio, o fechamento repete o último preço; o impacto da compra do jogador decai e parece "só cair"; e num mês de lucro negativo não há dividendo. O volume 0 com milhões no livro é a escada do formador de mercado esperando: volume conta só negócio fechado. A política de dividendos do governo já vale (Reinvestir paga 25% do lucro e cresce o porte 1% ao mês; Normal 50%; Espremer 80% e encolhe o porte, `payout.py`, `gdp.py`). **Decidido em 18/11.** **Preço de referência diário em três camadas:** a tendência do ano ligada ao PIB (ano de PIB acima da média dá retorno maior, e o que o presidente faz no PIB mexe na estatal), a sensibilidade à bolsa do dia (0,8 para começar: a bolsa cai 2% e a estatal cai 1,6%) e um ruído próprio que puxa de volta para o valor justo. Sem negócio, o fechamento é essa referência, e a escada do formador se monta em volta dela. A fonte do retorno da bolsa e a calibração se fecham no plano. **Os bots negociam estatais** como qualquer ação ou cota. **Tela da estatal:** gráfico mensal de lucro, dividendo e valor justo, com o que o jogo já guarda (`state_company_months`), sem receita, que o modelo não tem; o mês sem dividendo diz por quê; a fatia do governo aparece na composição. A estatal importada segue o preço e os proventos da história, com o controle de preço e a política do governo como multiplicadores (`book.py:584-594`); as três camadas valem para a fundada. **Onde mora:** no detalhe da ação na renda variável, onde o investidor decide comprar; a linha da estatal na aba Estatais do governo ganha o link "Ver lucro e dividendos", que leva para lá, porque o presidente escolhe a política olhando esses números. A estatal usa as cores da renda variável, com o selo "Estatal" na cor do governo (`--expansion-government`), e não o verde-água da gestora.

### F308 · arquivado em 2026-11-20

*Kanban:* Spike: impacto do jogador no preço, teto do k e oscilação no pregão · Spike · ✅ Concluído · atende N3, N10 · decisões D22 · marco M18

**F308 — Spike: impacto do jogador no preço, teto do k e oscilação no pregão.** Serve N3 e N10; condicionado por D22. Do playtest de 17/11: a partida das estatais rodou com k 3,0, contra 0,05 das outras, houve preço de 1.837 a 237.871 e o gráfico da estatal saltou e voltou ao pausar. Mediu a faixa realista do k sobre 8 séries reais de preço e volume (81 ativo-anos, 21.315 pregões) com o script `measure_k.py` em `.claude/trabalho/impacto-k/`. **Resultado:** a volatilidade diária mediana é de 2,06% (quartis de 1,70% e 2,61%), o que dá k de 0,01 a 0,04, centrado em 0,02; o teste com preço e volume reais ajusta Y em 0,77 (k ≈ 0,016, um teto). O preset Realista (0,02) está no centro da faixa e o Forte (0,05) logo acima. **Feito:** o campo do k segue sem teto e o lobby avisa acima de 0,10 (compra de 4 vezes o volume médio: k 0,10 sobe 20%, k 1 sobe 200%, com a faixa realista no texto). **A causa do gráfico que saltava ao pausar** era a vela de fechamento da cota de gestora e da estatal fundada, que ia crua pelo tempo real enquanto a leitura de detalhes a multiplicava pelo fator das ordens; esses ativos têm o preço formado pelo livro e passaram a ficar fora do fator (`price_impact.py` e o fluxo de ordens do repositório), com testes. **Impacto dentro do pregão como opção da sala:** viável sem tocar no backtest, com um flag da sala separado de `price_impact_enabled`, mas fica de fora por mudar o fator por dia, os caches, a publicação de preço a cada ordem e a liquidez do livro; a D22 registra quando reabrir. **Limitações:** não há dado real de ordens, só preço e volume, e a amostra tem poucos ativos: a faixa vale como ordem de grandeza. O relatório completo está em `.claude/trabalho/impacto-k/resultado.md`.

### F309 · arquivado em 2026-11-20

*Kanban:* Balanceamento das profissões · Melhoria · ✅ Concluído · atende N39 · marco M18

**F309 — Balanceamento das profissões.** Serve N39. Do playtest de 17/11. Na partida de Independência financeira, o bot Herdeiro venceu no primeiro dia: a meta era 1,2 milhão e o capital inicial dele foi de 1,58 milhão, porque a validação comparava a meta com o caixa da sala, e não com o capital do Herdeiro. **Decidido em 18/11: meta acima do capital de todos.** A criação da partida recusa a meta abaixo do maior capital inicial da sala, bots incluídos, e o lobby mostra "Meta mínima de R$ X" com a despesa ou a taxa de saque que destrava. **Decidido em 20/11: ajuste mínimo de números para a 4.2, mecânica própria na 4.3.** A calibração mediu cada profissão contra o CLT em 5, 10 e 26 anos, nas salas com e sem correção pelo IPCA, e só as mais fora da curva mudaram de número: Servidor e Aposentado passam a ganhar 0,95× o salário, o Auxílio sobe para 0,45×, o Empreendedor cai para 1,1× e o Recém-formado começa em 0,85× e chega a 1,3× em 10 anos. O Herdeiro, o Autônomo e o Bancário ficam como estavam: o Autônomo cai com o tempo porque a renda dele não acompanha a inflação, e isso pede mecânica, não número. As ações próprias de cada profissão ligadas à macroeconomia seguem em F315.

### F310 · arquivado em 2026-11-20

*Kanban:* Página Ofertas públicas · Feature · ✅ Concluído · atende N23 · marco M18

**F310 — Página Ofertas públicas.** Serve N23. Da rodada de canvas da tela da gestora em abas, em 17/11. A compra na oferta pública e na sobra da emissão já sai pelo livro do detalhe da cota na renda variável, que mostra a venda em aberto (preço fixo, quanto sobra e até quando); a tela da gestora leva até lá. Falta quem não tem gestora achar as ofertas da sala: como no app das corretoras, uma página própria no menu lateral, "Ofertas públicas", com as ofertas e emissões abertas da sala, cada uma com o preço fixo, os pregões que faltam e a preferência do cotista na emissão (o gestor a tem só como cotista, na proporção das cotas, sem vantagem de gestor), o atalho para o detalhe da cota e o histórico das encerradas. A emissão segue no card da gestora. A abertura da oferta pública passa a chegar em janela (o nível WINDOW do jornal, no centro da tela, sem pausar), com o botão que leva à compra; a emissão segue no cartão do canto. Desenho na rodada de canvas da linha da gestora.

### F311 · arquivado em 2026-11-20

*Kanban:* Fusão de gestoras · Feature · ✅ Concluído · atende N23 · marco M18

**F311 — Fusão de gestoras.** Serve N23. Da conversa sobre posse de gestoras, em 18/11. No modo aquisição hostil (F305) o jogador acaba gerindo várias gestoras (F301), e controlar dez ao mesmo tempo é inviável. A fusão junta duas: a gestora mãe incorpora a filha, o ticker que fica é o da mãe, e tudo o que a filha tem (caixa, ações, títulos e cotas de outros ativos) passa para a mãe; a filha deixa de existir e sai da renda variável. **Decidido em 18/11: as assembleias das duas aprovam.** Quem gere as duas propõe a fusão, e ela vira pauta na assembleia de cada uma, com 5 pregões de votação; sai se a maioria de quem votou aprovar nas duas. Cada cotista da filha recebe cotas da mãe pela relação entre os patrimônios por cota do dia da aprovação (filha a R$ 50 e mãe a R$ 100: duas cotas da filha viram uma da mãe), e quem votou contra pode sair recebendo o patrimônio por cota, pago pela filha antes da incorporação. O que o caixa da filha não cobre, a mãe paga com o próprio caixa logo depois da incorporação: pagar pelo patrimônio por cota não tira nada de quem fica. Se nem o caixa somado das duas cobre, a fusão trava e o placar mostra quanto falta. Só os cotistas da filha podem sair; os da mãe não, porque ela continua existindo. Depende da assembleia com aba própria (F313). Desenho na rodada de canvas da linha da gestora.

### F312 · arquivado em 2026-11-20

*Kanban:* Cor da expansão na conta que opera · Melhoria · ✅ Concluído · atende N15, N23 · marco M18

**F312 — Cor da expansão na conta que opera.** Serve N15 e N23. Do comentário no canvas da tela da gestora, em 18/11. Os desenhos perderam a cor da expansão, e no app nada lembra o jogador de que a ordem sai pela gestora. Quando a conta ativa no topo é uma gestora, a boleta e o botão de comprar e vender ficam na cor da expansão Gestoras (a variante `fund` do botão já existe); com a conta do Fundo Soberano, na cor da expansão do governo. **A boleta inteira muda de cor**, escolhida no canvas em 18/11: borda, cabeçalho "Operando pela <gestora>" e o botão "Comprar pela gestora"; a faixa do alto e o seletor de conta ficam como estão.

### F313 · arquivado em 2026-11-20

*Kanban:* Assembleia de cotistas com aba própria e aumento de taxa · Feature · ✅ Concluído · atende N23 · marco M18

**F313 — Assembleia de cotistas com aba própria e aumento de taxa.** Serve N23. Do comentário no canvas da tela da gestora, em 18/11. A assembleia de cotistas existe em toda partida com Gestoras (`fund_assembly.py`): quem tem 10% das cotas convoca, a votação dura 5 pregões, vence a maioria de quem votou (bots e formador de mercado não votam) e a única pauta é trocar o gestor. Ela mora num bloco da página da gestora (`fund-assembly.tsx`) e não chega às pendências, que só levam o convite de candidato (`FUND_ASSEMBLY_INVITE`). **Decidido em 18/11.** **Aba Assembleia na tela da gestora, no nível da aba Congresso do governo:** a votação aberta com placar, pauta, prazo e o voto; a convocação; o histórico das encerradas. **Pautas:** trocar o gestor (a de hoje), a fusão de gestoras (F311) e o aumento de taxa: subir a taxa de administração ou a de performance passa a depender de aprovação e vale no mês seguinte ao resultado; baixar continua livre. Cada pauta tem a própria votação; o intervalo de 3 meses entre convocações segue valendo para a troca de gestor. **Pendência:** a votação aberta vira pendência para quem tem cota e ainda não votou, com o prazo, e entra no "Decida agora" da aba Suas ações. Desenho na rodada de canvas da linha da gestora. **Conflito de interesse:** gestor e co-gestores não votam no aumento de taxa, porque ganham com ele, e votam nas outras pautas (a Ana, com 54,8% das cotas, fica fora e a Bia e o Caio decidem). Sem nenhum voto a pauta não passa: na sala em que as outras cotas são só de bots, a taxa só desce.

### F314 · arquivado em 2026-11-20

*Kanban:* Aquisição hostil no modo Equipes · Feature · ✅ Concluído · atende N23 · marco M18

**F314 — A equipe é a gestora.** Na Aquisição hostil com Equipes ligado, a equipe nasce da gestora: o fundador e os co-gestores aceitos no lobby (até 3, equipes de até 4 pessoas). O lobby não mostra o seletor de equipe; a equipe leva o nome da gestora. Decidido em 20/11.

**Formação no lobby:** todo humano funda uma gestora ou aceita ser co-gestor de uma, e de uma só (ser de duas é estar em dois times). Quem está numa equipe não funda nem aceita outro convite; a partida só começa com cada humano em exatamente uma equipe e pelo menos 2 gestoras, e o conflito aparece no aviso do lobby como os da aquisição hostil. No 1º dia o caixa de cada membro, co-gestor incluído, entra na gestora da equipe e vira cotas dele.

**Times fixos até o fim:** na partida não há convite de co-gestor, saída nem remoção; os co-gestores defendem a gestora junto com o líder, como os filiados de um partido. A assembleia de troca de gestor serve só para tomar a gestora de outra equipe: quem é da equipe não convoca na própria gestora nem é candidato nela.

**Eliminação e vitória:** gestora tomada pela assembleia elimina a equipe inteira, e os co-gestores perdem o posto; quem toma passa a gerir as duas. Vence a última equipe de pé; na data final, a de maior patrimônio médio dos membros (média, não soma: a equipe A com R$ 30 mil e R$ 10 mil tem R$ 20 mil e perde para a B, de um jogador com R$ 25 mil). Equipe eliminada fica abaixo das que estão de pé.

**Bots:** ficam sem equipe e fora do placar das equipes, e seguem no mercado; não bloqueiam o início por falta de equipe.

**Política fica de fora:** a vitória dela já é do partido (o de mais capital político vence e os membros dele vencem juntos). O modo Equipes segue desligado nela, com o texto "Na Política a equipe é o partido: quem está no partido vencedor vence junto".

### F111 · arquivado em 2026-12-01

*Kanban:* Crédito para estratégias e bots · Feature · ✅ Concluído · atende N4, N33 · decisões D8 · marco M29

**F111 — Crédito para estratégias e bots.** Serve N4 e N33; segue a D8. O contexto da estratégia ganha a dívida, a nota de risco, a oferta do dia e os empréstimos abertos, e as ações ganham pegar empréstimo, amortizar, quitar e pagar atraso, que chamam o mesmo serviço da tela de Crédito em nome do jogador (a recusa da tela vira linha "Recusada"). O caixa que a estratégia enxerga desconta as parcelas dos próximos 30 dias e o dinheiro separado para quitar. Toda estratégia que compra ativo de risco ganha o switch **Alavancar** e a **dívida-alvo** (padrão 20% do patrimônio líquido), nos parâmetros do modo automático, do bot e do backtest; o 100% CDI fica sem, porque o juro do empréstimo é sempre maior que a renda fixa. No diálogo de bots, o lote ganha "Alavancar os bots que suportam", que liga em todo bot gerado cuja estratégia suporta, inclusive no sorteio; a partida não tem switch próprio. Uma política comum decide pela estratégia: toma só com o Ibovespa acima da média de 200 pregões, até a dívida-alvo e dentro do teto da nota, com faixa de tolerância para não tomar e devolver na mesma semana; na virada para baixa vende ações na proporção da carteira e quita; caixa parado além da reserva amortiza o empréstimo de taxa mais alta. Nas estratégias mistas a dívida vai inteira para a parte de risco, e a renda fixa continua a da meta. O log registra cada contratação, amortização, quitação e pagamento de atraso com o motivo; as parcelas automáticas ficam no histórico do Crédito. Gatilho: F8 e F94 concluídas.

### F286 · arquivado em 2026-12-01

*Kanban:* Console de trapaça no modo debug · Feature · ✅ Concluído · atende N42 · marco M29

**F286 — Console de trapaça no modo debug.** Com o modo debug ligado, o host ganha um console de comandos, como os dos jogos de estratégia, que leva a partida a um estado sem jogar até ele. Serve para conferir telas, montar o antes de um redesenho no canvas, reproduzir um bug e testar regras no app de teste. O catálogo de comandos mora no backend: cada comando tem nome, argumentos com tipo, ajuda e a ação, e o backend entrega a lista com as escolhas de cada argumento (apelidos, tickers, títulos em oferta, eventos, siglas de partido). O front é um console genérico aberto pela tecla ´ ou ~, com autocompletar de comando e de argumento, `help`, `help <comando>` e histórico na seta para cima; a mesma linha de texto vai a uma rota só, que também se chama pelo terminal. Com o modo debug desligado, o console não existe no front e a rota não responde.

Comandos: `add_cash` e `set_cash` (o caixa nunca fica negativo; a diferença entra no extrato como depósito ou saque); `give_stock` (ação ou cota de fundo de graça, com o custo no preço do dia); `give_title` (título de renda fixa em oferta, de graça); `give_event` (um imprevisto ou evento de vida do catálogo, com o valor calculado como no sorteio e o FGTS na demissão); `give_presidency` (o jogador assume hoje pelo partido dele e governa até a próxima posse, com os efeitos de uma troca de mandato; fora de partido, recusa); `start_impeachment` (abre o pedido como no 6º mês abaixo do piso); `set_selic` (uma decisão do Copom valendo até a próxima reunião, só com o governo no controle da SELIC); `join_party` (filia com a filiação valendo para a próxima eleição); `pass_exam` (a inscrição atual do Administrador no concurso sai aprovada); `unban_fund` (zera a quarentena de fundar fundo depois de uma destituição). Pular para uma data ficou de fora: rodar os dias é o que a velocidade já faz, e o teleporte cria um estado que o jogo nunca produz.

**Aceite:** com o modo debug desligado a rota responde 404 e o console não aparece; para quem não é host, 403; cada comando grava o efeito pelo caminho do jogo (linha no extrato, evento do governo) e recusa com o motivo nos limites acima; a posse e a SELIC sobrevivem ao replay do governo; o console autocompleta e guarda o histórico; `docs/docs/desenvolvimento/setup.md` lista os comandos e o uso pelo terminal.

### F315 · arquivado em 2026-12-01

*Kanban:* Base das mecânicas de profissão: estado por jogador, política razoável e troca no meio da partida · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F315 — Base das mecânicas de profissão.** Serve N39; segue a D23. A fundação onde cada profissão pendura a mecânica dela, só no motor: a página Profissão e os blocos das mecânicas moram no card "Página Profissão e os blocos das mecânicas", desenhados antes no canvas.
- **Estado da mecânica por jogador** em `backend/features/profession/`: tabela com o estado tipado de cada profissão (migração própria), rota de leitura e uma rota de ação por mecânica; o `LifeBudget` lê o estado ao calcular a renda; cada uso vira evento no histórico de vida.
- **Política razoável**: uma função pura por mecânica que, dado o estado, o dia e a macro, devolve a ação de um jogador razoável. O motor a chama todo mês para os bots (junto do pagamento em `_live`, em `simulation.py`), pelo mesmo serviço da rota de ação, e o `calibrate.py` importa a mesma função.
- **Troca de profissão no meio da partida**: a troca que hoje só vale no lobby ganha uma via interna, chamada pelas mecânicas (curso técnico do Auxílio, Administrador), que registra a data no histórico e mantém o capital inicial do jogador; o histórico de vida lê a profissão por período.
- **Calibração** (`calibrate.py`, fora do git): o poupador da sala como régua e a coluna "sem a mecânica".

**Aceite:** a troca no meio da partida tem teste; o estado volta ao carregar a partida; a política roda só para os bots, na virada do mês; `pnpm run check` verde.

### F316 · arquivado em 2026-12-01

*Kanban:* Correções do playtest: gestoras e cotas · Correção · ✅ Concluído · atende N23, N15 · marco M29

**F316 — Correções do playtest: gestoras e cotas.** Do playtest de 20/11 (partida de aquisição hostil). Sete consertos nas telas e regras da gestora:

- **Comprar com preferência para o gestor:** o atalho de Suas ações leva à aba Cotas, mas o formulário de compra da emissão aparece só para quem não é o gestor (`viewer = fund.my_role !== "manager"` em `quotas-tab.tsx`, condição em `fund-issuance-card.tsx`). O backend aceita a compra do gestor; o formulário passa a aparecer para todo cotista com direito, gestor incluído.
- **Meses do Relatório:** com muitos meses, o seletor de mês (ToggleGroup em `report-tab.tsx`) passa da largura da tela. Segue o molde do mapa das eleições (`map-timeline-years.tsx`): os meses mais recentes à vista e um botão "Anteriores · N" que abre a grade com todos. Com dois consumidores, o seletor sobe para `shared/components`.
- **Emissão que não capta:** o cartão da emissão explica quem compra e quando: cotistas na fase de preferência (10 pregões); na sobra (5 pregões), qualquer um, e os bots só no último pregão, se o preço da emissão couber no valor que dão à cota (patrimônio por cota mais um prêmio de até ±20% pelo desempenho acima do CDI). Encerrada sem venda, o cartão diz por quê.
- **Gestora paga com a liquidez diária:** parcela, taxa a pagar e as outras saídas da gestora resgatam primeiro a renda fixa de liquidez diária dela, como a conta pessoal já faz (`cover_before_debit` em `simulation_engine.py`, que hoje pula a gestora).
- **Rendimentos na renda variável:** o cartão de rendimentos da cota no detalhe da renda variável (`fund-distributions-card.tsx`) lista todos os meses. Ganha a paginação da aba Rendimentos da gestora (`HistoryCard` em `income-tab.tsx`), que sobe para `shared` com os dois consumidores.
- **Comprar a própria cota na emissão:** teste que reproduz o gestor comprando na preferência e na sobra pública e confere que a participação dele depois fica acima da que teria sem comprar. O cartão mostra quantas cotas mantêm a participação de hoje.
- **Gestora comprando cota de outra gestora:** o backend recusa ("A gestora não compra cota de gestora.", em `create_order`), mas a boleta não diz nada antes. Com uma gestora ativa no topo, a boleta de uma cota fica desabilitada com o motivo.

### F317 · arquivado em 2026-12-01

*Kanban:* Correções do playtest: lobby, aporte no Fundo Soberano, dicas ⓘ e fim da aquisição hostil · Correção · ✅ Concluído · atende N23, N34, N15 · marco M29

**F317 — Correções do playtest: lobby, aporte no Fundo Soberano, dicas ⓘ e fim da aquisição hostil.** Do playtest de 20/11 (partida de aquisição hostil). Sete consertos fora das telas da gestora:

- **Tipo de partida sem trava de expansão no lobby:** o tipo Aquisição hostil deixa de travar a expansão Gestoras, e o tipo Político deixa de travar a expansão Governo, pela mesma regra. Sai o selo "expansão ligada e travada" e a nota `ExpansionLockNote`. Desligar a expansão com o tipo que depende dela escolhido volta o tipo para o clássico. Com a expansão desligada, o cartão do tipo fica só com a cara de desabilitado, mais escuro, sem o selo "Ligue a expansão" (`game-type-fields.tsx`, `funds-card.tsx`, `expansion-fields.tsx`).
- **Fundar gestora mais enxuto na preparação:** comparada a criar partido, a aba tem blocos que não pedem decisão. Sai "Como a sala vai ver" (repete o nome três vezes); a linha do tempo "Como ela nasce" vira uma frase curta sob a identidade. Ficam Identidade, Co-gestores, Taxas e Nesta sala (`fund-found-tab.tsx`).
- **Aporte no Fundo Soberano recusado:** o aporte de 100 bi volta "O campo value é inválido.". O `value` de `ProposeMeasureRequest` (`core/dto/government.py`) tem `max_digits=14, decimal_places=4`, então não passa de R$ 9.999.999.999,9999, e os quatro atalhos do diálogo (10, 25, 50 e 100 bi) passam desse teto. O campo passa a aceitar o maior valor que uma medida pode ter (conferir obras e estatal fundada), e o erro `decimal_max_digits` ganha frase própria em `validation_messages.py`. Sem aporte o caixa do Fundo é zero, e por isso ele não comprava nada: confirmar na salva que, com o aporte aprovado, a compra pela conta do Fundo sai. A boleta na conta do Fundo mostra o caixa e, sem caixa, o caminho do aporte.
- **Dicas ⓘ que não abrem:** as dicas de "Faixa de hoje", "Preço de ranking" e de outras telas não abrem. O app não monta `TooltipProvider` desde a troca do Radix pelo Base UI (`App.tsx`), e o `InfoHint` só abre por hover. Toda ⓘ abre no hover e no clique, conferido no navegador. Dentro de boleta travada (`inert`), a dica continua acessível.
- **Estatísticas da aquisição hostil:** o layout das estatísticas do fim de partida em aquisição hostil quebra. Sem print: reproduzir na salva da partida e consertar o que passar da borda ou desalinhar.
- **Vencedor da aquisição hostil:** o título diz "Thales venceu: restou uma gestora", enquanto o pódio e o "Você venceu." põem em 1º quem tem mais patrimônio, eliminado ou não (`match-hero.tsx` usa `survivor_nickname`; o pódio usa a `position` de `ranking.py`, que ignora eliminação). Na aquisição hostil, quem restou fica em 1º e os eliminados vêm depois, de quem caiu por último para quem caiu primeiro; título, pódio e "Você venceu." usam a mesma ordem.

### F318 · arquivado em 2026-12-01

*Kanban:* Bots cotistas e o Mercado votam o aumento de taxa pelo desempenho · Feature · ✅ Concluído · atende N23 · marco M29

**F318 — Bots cotistas e o Mercado votam o aumento de taxa pelo desempenho.** Do playtest de 20/11. Hoje as cotas do gestor e dos co-gestores não votam o aumento de taxa, e bots e o formador de mercado também não. Com os outros cotistas todos bots, ninguém vota, e empate ou zero votos mantém a taxa: o gestor nunca sobe a taxa, mesmo com 90% das cotas. Decidido: o bot cotista vota, com o peso das cotas dele, a favor quando a gestora bateu o CDI nos últimos 6 meses (126 pregões, a janela de desempenho de `performance.py`, rendimentos incluídos, a mesma que dá o prêmio que o bot paga pela cota) e contra quando não bateu. O Mercado (formador de mercado), que junta cotas comprando de quem vende, vota com a mesma regra, para a taxa nunca travar com as cotas paradas nele. A aba Assembleia mostra no placar "Bots cotistas" e "Mercado" separados, e a regra numa dica.

### F319 · arquivado em 2026-12-01

*Kanban:* Página Estratégias segue a conta ativa · Melhoria · ✅ Concluído · atende N4, N23 · marco M29

**F319 — Página Estratégias segue a conta ativa.** Do playtest de 20/11. O automático da gestora mora na aba Configurações e não tem o que a página Estratégias tem: gráfico de sinais, prévia antes de salvar, confirmação ao desligar ou trocar, registro completo, painel de resultado e parâmetros salvos no perfil. A página Estratégias opera só a conta pessoal (`useMyStrategy` busca `/api/strategies/me`) e não diz isso, e quem gere a gestora acha que ela mexe no automático da gestora. Decidido: a página Estratégias opera a conta escolhida no topo, como a boleta, e diz no cabeçalho qual conta é; a aba Configurações da gestora fica com um resumo do automático e o link para a página. O aviso de boleta travada (`trade-lock-notice.tsx`) desliga o automático de qualquer conta, não só da pessoal.

### F320 · arquivado em 2026-12-01

*Kanban:* Ações do jogador respondem com o jogo andando · Correção · ✅ Concluído · atende N40 · marco M29

**F320 — Ações do jogador respondem com o jogo andando.** Do playtest de 20/11: com o jogo andando, a boleta e os diálogos (os do presidente, por exemplo) ficam com o botão desabilitado por vários dias de jogo, como se a ação não tivesse ido, e o Máx da boleta dá "caixa não cobre". Na medição pela CLI (salva 10 do banco de teste, 100x, 396 ordens), criar a ordem levou 2 ms na metade dos casos: quem prende o botão é a tela. `useSubmitOrder` devolve no `onSettled` a promessa do `revalidateOrder`, e o TanStack Query mantém a ação pendente até as 8 leituras que ela afeta voltarem, cada uma esperando o dia em andamento (0,5 s típico, 1 s em 95% dos casos). Passos: (1) reproduzir no app de teste a 100x com o modo debug, pela aba Network do DevTools, a boleta (compra a mercado, limitada com Máx, cancelamento) e os diálogos do presidente, e anotar em cada um se o pedido fica pendente no servidor ou volta e a tela não destrava; (2) o botão libera quando o servidor confirma, e as releituras seguem em segundo plano, com o estado novo chegando pelo aviso de dia do websocket, em toda ação que hoje espera releitura; (3) o Máx da ordem limitada vai ao servidor como intenção (todo o caixa, tudo o que tenho), e o servidor calcula a quantidade no preço do dia, como a compra a mercado por valor já faz; (4) conferir se a fila de threads do FastAPI (40 por padrão, e 301 das 303 rotas são síncronas) enche de pedidos parados na trava da partida e segura até rota que não precisa dela. Se encher, a saída se decide com o usuário. O dia lento é a F338.

### F321 · arquivado em 2026-12-01

*Kanban:* Séries do preço de imóvel, do IGP-M e da TR · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F321 — Séries do preço de imóvel, do IGP-M e da TR.** Serve N39; segue a D23. Três séries novas em `IndicatorSeries`, do cliente do Banco Central que o jogo já usa (`bcb_sgs.py`, entradas em `INDICATOR_SOURCES` de `indicators.py`): o IVG-R (índice de valores de garantia dos imóveis residenciais financiados, mensal desde março de 2001), o IGP-M (o índice que reajusta os contratos de aluguel) e a TR (a Taxa Referencial, que rende o FGTS); os códigos SGS se conferem na importação. O futuro se gera em `synthetic.py`/`future.py` como nas outras séries mensais. O IVG-R não ganha preenchimento antes de março de 2001: o Locador, que passa a usá-lo, fica só nas salas que começam a partir dessa data. As três entram na Central como séries da economia, com uma linha dizendo o que medem. Testes do importador com resposta gravada.

### F322 · arquivado em 2026-12-01

*Kanban:* FGTS e hora extra do CLT · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F322 — FGTS e hora extra do CLT.** Serve N39; segue a D23. **FGTS** (passivo, só do CLT): todo mês 8% do salário bruto entram numa conta travada do jogador, sem sair do salário, rendendo 3% ao ano mais a TR; na demissão sorteada o saldo e a multa de 40% sobre ele caem no caixa e a conta recomeça. O saldo conta no patrimônio e aparece na carteira; o bloco do CLT na página Profissão vem no card da página. É o que separa o CLT do Autônomo na demissão. **Hora extra** (ativa): o jogador liga ou desliga por uma rota de ação, e o botão mora no bloco do CLT da página Profissão; ligada, a renda sobe 25% (no salário bruto, e portanto na base do FGTS) e o imprevisto de saúde custa o dobro, pelo mesmo multiplicador da saúde do Aposentado; a oferta de hora extra segue o PIB de 12 meses: só existe com ele a partir de zero, e desliga sozinha na recessão. Campos novos na `ProfessionRule`, aplicados pelo `LifeBudget`; só no modo profissões. Política razoável: liga a hora extra com o PIB acima do neutro e reserva que cubra um imprevisto.

### F323 · arquivado em 2026-12-01

*Kanban:* Consignado do Servidor · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F323 — Consignado do Servidor.** Serve N39; segue a D23. Um produto Consignado só para o Servidor: juro de SELIC + 2% ao ano (abaixo da nota AAA), prazo até 60 meses e parcela descontada do salário antes de entrar no caixa, sem atraso possível. O limite é a margem consignável (soma das parcelas até 35% do salário líquido), independente da nota e do patrimônio: dá crédito no começo da partida, quando o patrimônio é pequeno. Reaproveita `credit_book.py` e a tabela Price de `loan.py`, com a regra nova em `rules.py`; o consignado conta como dívida na nota de risco. Aqui entram o motor e as rotas; o cartão na tela Crédito, com o selo da profissão, e o bloco da página Profissão vêm no card da página. Política razoável: toma metade da margem pelo motor quando o Ibovespa está 20% abaixo do topo de 12 meses; o dinheiro cai no caixa e a estratégia do bot o investe; quando o índice recupera, quita, vendendo o que faltar.

### F324 · arquivado em 2026-12-01

*Kanban:* CDB da casa do Bancário · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F324 — CDB da casa do Bancário.** Serve N39; segue a D23. Todo primeiro dia do mês o banco oferece ao Bancário um CDB prefixado de 1, 2 ou 3 anos, com taxa igual à do prefixado do Tesouro do jogo no mesmo prazo mais 1 ponto e teto de aplicação de 1 salário por mês, sem resgate antes do vencimento. Como o salário dele cai quando a SELIC cai, travar com juro alto protege a renda. Aparece na Renda fixa com o selo "da sua profissão" (variante nova do `Badge`, que nasce aqui); o bloco da página Profissão vem no card da página. Reaproveita o `fixed_broker` e o CDB prefixado que já existe, com a oferta criada por jogador em vez da fábrica de ofertas raras. Política razoável: aplica o teto quando a SELIC está acima da média de 24 meses.

### F325 · arquivado em 2026-12-01

*Kanban:* Trava de câmbio e mix de exportação do Exportador · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F325 — Trava de câmbio e mix de exportação do Exportador.** Serve N39; segue a D23. **Trava:** na página Profissão o Exportador contrata um câmbio futuro para até 100% da receita de 6 ou 12 meses, ao dólar do dia corrigido pela diferença de juros (dólar x (1 + CDI) / (1 + Fed Funds) no prazo, com as séries que já existem); enquanto vale, a parte travada da renda usa o dólar travado no lugar do fator do dólar. Uma trava por vez. **Mix:** escolhe a fração exportada (0 a 100%, mudança no máximo uma vez por trimestre); a parte exportada segue o dólar e a vendida no Brasil segue o PIB, pelas curvas que já existem em `DRIVER_CURVES`, somadas pelo peso. Política razoável: trava 50% por 12 meses com o dólar acima da média de 12 meses; mix 50/50, puxado para o lado cujo indicador está acima do neutro.

### F326 · arquivado em 2026-12-01

*Kanban:* Tabela de preços do Autônomo · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F326 — Tabela de preços do Autônomo.** Serve N39; segue a D23. O Autônomo define o preço em reais, uma vez por mês, contra uma referência de mercado que sobe com o IPCA. A renda é preço x clientes: cobrar acima da referência rende mais por cliente e perde clientes, e a perda cresce com o desemprego acima do neutro; a chance do mês sem clientes também sobe com o preço. Sem reajuste, o preço fica para trás da referência e a inflação corrói a renda, como hoje: a identidade dele fica, e quem reajusta bem resolve o tombo das partidas longas. O mecanismo substitui o `inflation_indexed=False` da regra. Política razoável: repassa o IPCA de 12 meses uma vez por ano, mais 5% com o desemprego abaixo do neutro e nada acima.

### F327 · arquivado em 2026-12-01

*Kanban:* Reinvestimento do Empreendedor · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F327 — Reinvestimento do Empreendedor.** Serve N39; segue a D23. Todo mês o Empreendedor escolhe a fração do lucro (a renda do mês) que volta para a empresa. O capital da empresa rende uma renda extra ligada ao PIB de 12 meses (alta no crescimento, negativa na recessão), conta no patrimônio como uma linha da carteira e só vira caixa vendendo uma parte da empresa com desconto de 20%. Estado na tabela da base; controles no bloco da página Profissão. Política razoável: reinveste 30% com o PIB acima do neutro e nada abaixo, e vende 25% quando o PIB fica negativo por dois trimestres.

### F328 · arquivado em 2026-12-01

*Kanban:* Previdência do Aposentado · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F328 — Previdência do Aposentado.** Serve N39; segue a D23. O Aposentado entra com um saldo de previdência privada além do capital da sala, travado e rendendo o CDI menos 1% ao ano de taxa. Na página Profissão ele pode converter parte ou todo o saldo em renda vitalícia, com a renda do mês calculada pelo juro real do dia (SELIC menos o IPCA esperado pelo Focus) e fixada daí em diante (corrigida pelo IPCA na sala com correção): converter com juro alto dá renda maior para sempre. Ou pode resgatar pagando IR regressivo pelo tempo do saldo no plano (35% até 2 anos, caindo 5 pontos a cada 2 anos, até 10% depois de 10). O saldo conta no patrimônio; o convertido vira renda. A saúde em dobro continua. Política razoável: converte metade quando o juro real passa de 6% ao ano e resgata o resto depois de 10 anos.

### F329 · arquivado em 2026-12-01

*Kanban:* Pé-de-Meia, tarifa social e curso técnico do Auxílio · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F329 — Pé-de-Meia, tarifa social e curso técnico do Auxílio.** Serve N39; segue a D23. **Tarifa social** (passivo): a despesa do Auxílio é 15% menor, por um campo novo na `ProfessionRule`. **Pé-de-Meia:** todo mês em que o caixa termina maior do que começou, o governo deposita 20% dessa sobra (teto de 10% do salário) numa conta travada, liberada a cada 2 anos se o caixa não ficou negativo no período; o bônus escala com o gasto com auxílio das alavancas do governo. **Curso técnico:** o jogador se matricula (12 meses com a renda do bico pela metade) e, ao concluir, vira CLT pela troca de profissão da base, perdendo o benefício e mantendo o saldo do Pé-de-Meia. Política razoável: poupa todo mês e faz o curso no começo quando a partida tem 10 anos ou mais.

### F330 · arquivado em 2026-12-01

*Kanban:* Relatório da casa do Corretor · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F330 — Relatório da casa do Corretor.** Serve N39; segue a D23. Todo mês o Corretor recebe, no bloco da página Profissão, o relatório da corretora: de 3 a 5 ações com recomendação de compra ou venda e preço-alvo, calculados pelos fundamentos, pelo noticiário agendado e pela macro que o jogo já tem, dias antes de as notícias saírem, com acerto acima do acaso mas não garantido (ruído calibrado). A vantagem é informação: bem jogado é saber quando seguir e quando ignorar. Passivo: a renda troca o vínculo com o Ibovespa por salário fixo mais comissão sobre o volume negociado na sala no mês, paga pela casa e dividida entre os Corretores, como a comissão do Banqueiro de ofertas (`simulation_engine.py`). Política razoável: compra as recomendações de compra com 20% do patrimônio e vende no prazo do preço-alvo.

### F331 · arquivado em 2026-12-01

*Kanban:* Escada acadêmica do Recém-formado · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F331 — Escada acadêmica do Recém-formado.** Serve N39; segue a D23. A classe de maior escala da partida, fraca no começo e com o maior salário numa partida longa. Degraus em ordem: especialização (1 ano, mensalidade, trabalha junto), mestrado (2 anos, renda da bolsa no lugar do salário) e doutorado (4 anos, bolsa). Cada degrau concluído sobe o múltiplo final da carreira (ex.: 1,3x, depois 1,6x, 2,2x e 3,0x) e estica a curva (`CareerCurve` por degrau). Matricular com o desemprego acima do neutro dá desconto na mensalidade e bolsa maior. **Mora com os pais:** despesa 40% menor nos 3 primeiros anos, ou até sair de casa por um botão na página. Sem teto de calibração: os alarmes só conferem que ele não é o primeiro em todos os horizontes. Política razoável: sobe um degrau só quando os anos que faltam pagam o degrau (valor presente simples) e sai de casa no prazo.

### F332 · arquivado em 2026-12-01

*Kanban:* Imóveis do Locador · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F332 — Imóveis do Locador.** Serve N39; segue a D23. A renda do Locador passa a ser o aluguel dos imóveis dele: começa com imóveis cujo aluguel soma o múltiplo de hoje, no lugar do 1,1x do salário. Cada imóvel tem preço pelo IVG-R e aluguel de 0,5% do preço ao mês na assinatura, reajustado pelo IGP-M a cada 12 meses do contrato. A vacância é sorteada por imóvel todo mês, com chance que sobe com o desemprego e a queda do PIB, e substitui a vacância de hoje; vago, o imóvel volta ao mercado com aluguel pelo preço do dia. Compra e venda no bloco Imóveis da página Profissão, com custo de transação de cerca de 5% (ITBI e corretagem) e venda concluída em até 1 mês. O valor dos imóveis conta no patrimônio e aparece na carteira. Tabela nova de imóveis por jogador, com migração. Como o IVG-R começa em março de 2001, o Locador só existe nas salas que começam a partir dessa data: a regra ganha a data mínima e `available_professions` filtra pelo início da sala. Política razoável: compra quando o aluguel do dia rende mais que o CDI menos 2 pontos e vende quando rende menos que o CDI menos 5.

### F333 · arquivado em 2026-12-01

*Kanban:* Administrador, a profissão que troca de setor · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F333 — Administrador, a profissão que troca de setor.** Serve N39; segue a D23. Profissão nova (enum, regra, card e textos em `professions.ts`, elegível para bots). Setores: CLT, Empreendedor, Exportador, Bancário, Autônomo e Corretor; ele leva só a renda do setor (múltiplo, indicador e demissão), não a mecânica. **Experiência por setor:** entra júnior (0,85x a renda do setor) e chega a sênior (1,0x) em 12 meses no setor; sair não apaga a experiência, e voltar retoma o nível. Trocar toda hora o deixa júnior em tudo; trocar de vez em quando o deixa sênior nos setores onde mais ficou. A troca leva 1 mês, com a renda do mês pela metade, pela troca de profissão da base. **Servidor por concurso:** edital aberto algumas vezes por ano (mais com o gasto do governo alto), inscrição com meses de estudo e renda menor, e chance de aprovação; aprovado, vira Servidor com estabilidade e a perde se sair. A página Profissão mostra a experiência em cada setor e a renda que cada um daria hoje. Política razoável: troca para o setor de maior renda esperada quando a diferença passa de 20% e o setor atual já está sênior.

### F334 · arquivado em 2026-12-01

*Kanban:* Calibração das profissões pelo poupador da sala · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F334 — Calibração das profissões pelo poupador da sala.** Serve N39; segue a D23. O `scripts/calibrate_professions.py` (`pnpm calibrate:professions`) roda a simulação básica de orçamento das 15 profissões, com as políticas razoáveis dos bots, nas salas com e sem correção pelo IPCA, em 5, 10, 20 e 26 anos, contra o poupador da sala, e grava texto, JSON e um HTML local com as curvas. São cinco alarmes: mecânica que não vale a pena (mediana com a mecânica menor ou igual à sem), profissão primeira em todos os horizontes, última em todos, abaixo do piso de 0,8 do poupador e acima do teto de 3 vezes o poupador em algum horizonte. O Comissionado entra em todos pela média das duas fases (começa no governo e começa fora). Os cards de `professions.ts` e a docs descrevem a mecânica de cada profissão, com uma dica ⓘ por número citado; o formato da curva fica só aqui e na saída do calibrador. A recusa do banco ao consignado do bot (falta de margem) deixou de escapar do pregão.

Números ajustados: Corretor e Banqueiro de ofertas com fixo de 0,7× para 1,05×; Comissionado fora do governo de 0,5× para 0,6×; Servidor com 1% de reajuste real ao ano de base (a alavanca do governo soma por cima) e consignado do bot só a partir de 30% de queda do Ibovespa (era 20%); Herdeiro com taxa real da herança de 5% para 4,8%; Empreendedor com `RATE_DOWN_REFERENCE` de 0,014 para 0,012; Exportador-bot pendendo o mix para 85/15 quando só o dólar sobe (era 70/30); Locador com 20% da renda em aluguel dos 3 imóveis iniciais e 80% em salário corrigido pelo IPCA (antes a renda inteira vinha dos imóveis, que valiam cerca de R$ 1,76 milhão com salário de R$ 8.000; agora cerca de R$ 352 mil). Recém-formado sem mudança.

Alarme aceito: teto do Locador na sala sem correção aos 5 anos (3,11 vezes o poupador), por decisão do usuário.

Tabela final, mediana com a mecânica contra o poupador (5 / 10 / 20 / 26 anos) e o formato pela sala com IPCA:

| Profissão | Com IPCA | Sem correção | Formato |
|---|---|---|---|
| CLT | 1,56 / 1,47 / 1,46 / 1,47 | 1,58 / 1,53 / 1,57 / 1,57 | constante |
| Servidor | 0,88 / 0,86 / 0,82 / 0,81 | 0,90 / 0,90 / 0,90 / 0,88 | constante |
| Empreendedor | 1,33 / 1,16 / 1,12 / 1,10 | 1,39 / 1,31 / 1,59 / 1,59 | começo forte |
| Aposentado | 1,48 / 1,21 / 0,99 / 0,91 | 1,60 / 1,41 / 1,40 / 1,39 | começo forte |
| Auxílio | 1,23 / 1,40 / 1,40 / 1,41 | 1,31 / 1,39 / 1,46 / 1,42 | fim de jogo |
| Locador | 2,67 / 1,74 / 1,23 / — | 3,11 / 2,30 / 2,10 / — | começo forte |
| Exportador | 1,28 / 1,20 / 1,02 / 0,99 | 1,35 / 1,39 / 1,35 / 1,41 | começo forte |
| Bancário | 1,06 / 0,98 / 1,07 / 1,10 | 1,12 / 1,14 / 1,60 / 1,72 | constante |
| Autônomo | 2,00 / 1,84 / 1,03 / 1,09 | — | começo forte |
| Corretor | 1,07 / 0,99 / 0,85 / 0,81 | 1,14 / 1,14 / 1,14 / 1,14 | começo forte |
| Herdeiro | 0,95 / 0,82 / 1,15 / 1,22 | 0,91 / 0,93 / 1,59 / 1,89 | fim de jogo |
| Recém-formado | 1,24 / 1,48 / 2,24 / 2,66 | 1,24 / 1,46 / 1,91 / 1,90 | fim de jogo |
| Administrador | 1,37 / 1,47 / 1,37 / 1,35 | 0,90 / 1,24 / 1,38 / 1,44 | constante |
| Comissionado (média) | 1,06 / 0,98 / 0,84 / 0,80 | 1,12 / 1,13 / 1,13 / 1,13 | começo forte |
| Banqueiro de ofertas | 1,08 / 0,99 / 0,85 / 0,81 | 1,16 / 1,16 / 1,16 / 1,15 | começo forte |

O n de cenários cai com o horizonte (26 anos tem 1 a 8), então a coluna de 26 anos é frágil.

### F337 · arquivado em 2026-12-01

*Kanban:* Mercado e bots cotistas compram a emissão pelo desempenho e pelo ágio · Feature · ✅ Concluído · atende N23 · marco M29

**F337 — Mercado e bots cotistas compram a emissão pelo desempenho e pelo ágio.** Do playtest de 20/11. A sobra de uma emissão de cotas só tem dois compradores além dos jogadores: os bots da estratégia "Cotas de gestoras" (Cotista, Caçador de Ágio, Dona Cota), que compram só no último pregão da sobra e só se o preço couber no valor que dão à cota (patrimônio por cota mais um prêmio de até ±20% pelo desempenho acima do CDI, em `fund_quotas.py`); e mais ninguém, porque o Mercado (formador de mercado) nunca compra do emissor (`bid_ceiling` em `maker.py`). Numa sala com um bot cotista ou nenhum, a emissão não capta, o que não vendeu não nasce (`_close_issuance` em `fund_book.py`) e a cota fica sem liquidez. O ágio, que o jogador espera que ajude a captar, não entra em conta nenhuma.

Decidido:

- **Mercado compra a sobra:** no último pregão da sobra, depois dos jogadores e dos bots, o Mercado mede a atratividade da cota como o maior entre o prêmio do desempenho (o mesmo dos bots, sem a opinião do dia) e o ágio do livro (P/VP menos 1, com o P/VP sendo o preço da cota dividido pelo patrimônio por cota). Leva da sobra a fração atratividade ÷ 20%, até a sobra inteira, e revende essas cotas na escada dele. Atratividade zero ou negativa, não compra. Exemplos: gestora 3 pontos acima do CDI dá prêmio de 6% e o Mercado leva 30% da sobra; cota a P/VP 1,12 dá 12% e ele leva 60%. Só o ágio não basta porque a escada do Mercado se centra no patrimônio por cota, e numa sala com poucos compradores o P/VP fica perto de 1: o Mercado nunca compraria justo onde falta comprador. Só o desempenho ignora a demanda que o livro mostra.
- **Bots cotistas pesam o ágio na emissão:** na oferta e na sobra, o bot compara o preço com o maior entre o valor que dá à cota e o preço do livro, sem passar do teto de 1,2 vez o patrimônio por cota. Cota a P/VP 1,15 faz a emissão a R$ 100 sair 13% abaixo do que o livro paga (R$ 115), e o bot compra mesmo com a gestora um pouco abaixo do CDI. A descrição da estratégia diz isso.
- **Estimativa de captação:** o diálogo de anunciar e o cartão da emissão mostram uma faixa de quanto o mercado deve levar (a opinião diária dos bots varia ±5%), somando os bots da sala, pelo valor e pelo caixa de cada um, e o Mercado, pela fração acima. Quando a faixa é zero, o cartão diz o que falta: "a gestora rende 2 pontos abaixo do CDI e a cota não tem ágio". Diz também em que pregão bots e Mercado decidem.
- **% e quantidade nos formulários de cota:** anunciar emissão, comprar na preferência ou na sobra e emitir para si ou para um co-gestor ganham os atalhos de percentual e o campo de quantidade inteira da boleta de ações, sobre o teto de cada um (o teto da emissão, o direito de preferência, o caixa).

**Aceite:** testes da compra do Mercado (fração pela atratividade, zero sem atratividade, depois de jogadores e bots) e do bot cotista com ágio; a estimativa bate com a compra numa emissão de teste sem opinião do dia; `pnpm run check` verde.

### F338 · arquivado em 2026-12-01

*Kanban:* Dia da partida mais rápido com gestoras e bots · Performance · ✅ Concluído · atende N40 · marco M29

**F338 — Dia da partida mais rápido com gestoras e bots.** Do playtest de 20/11 e da medição pela CLI. Na partida com gestoras e bots (salva 10 do banco de teste, 200 dias a 100x), um dia leva 0,34 s na metade dos casos, 0,95 s em 95% deles (as viradas de mês) e chega a 1,5 s. A 100x o jogo entrega cerca de 1 dia por segundo, e toda leitura e ação do jogador espera o dia em andamento, porque o loop segura a trava da partida o dia inteiro. Ceder a vez entre um dia e outro foi medido e descartado: só baixa os picos. Medir com o modo debug (`backend/core/metrics.py`, `GET /api/debug/metrics`) onde o dia gasta o tempo, por etapa (gestoras, bots, estratégias, idas ao banco), comparar com uma partida sem gestoras e otimizar o que pesa mais. O alvo sai da medição; a régua é a 100x passar de 1 dia por segundo nessa partida. O script da medição de espera e de duração do dia está em `.claude/trabalho/medicao-dia/`.

Primeira leitura, pelos perfis do motor de 28/11 (`profiles/motor-20261128-010608-2455.prof`, 133 dias, e `motor-20261128-023332-4921.prof`, 57 dias com a página da gestora aberta), em ordem de peso:

1. **Séries da partida refeitas até o fim dos dados.** `EconomyLayer.adjust` (`backend/features/economy/layer.py:391`) leva 28 s dos 63,6 s do primeiro perfil (44%). Cada `refresh_from` (reunião do Copom, fechamento mensal das ligações em `linked_economy.py:209`, medida do governo em `government_book.py:1417` e `:3985`) descarta o cache, e a leitura seguinte recalcula todo dia de `history.dates` desde o primeiro efeito, inclusive os anos que a partida ainda não alcançou: 48 refeituras em 133 dias, cerca de 4.600 dias cada. Quem dispara são `StateCompanyMarket.deviation` e `Newsroom._market` lendo o IBOV, cujo `level` passa por `stocks_parts`/`quarter_mean`. Caminho: calcular só até o dia corrente (ou sob demanda, dia a dia), para que o custo de um refresh acompanhe os dias desde a mudança. Antes, conferir quem lê a série além de hoje.
2. **Página da gestora recarrega todos os negócios da cota.** Com a página aberta, `FundsFeed.flush` → `FundDetailsBuilder.build` (`backend/features/funds/fund_details.py:138`) custa 0,63 s por publicação, e 24 s dos 62 s do segundo perfil (39%). `quota_trades` (`backend/core/repository/fund.py:752`) traz as compras e vendas da cota de todas as carteiras, cerca de 9 mil linhas por chamada, para o builder ficar só com as do gestor (`fund_details.py:205`). E o builder roda uma vez por assinante. Caminho: filtrar pela carteira do gestor na consulta e montar a parte comum uma vez por publicação.
3. **Idas ao banco.** psycopg e SQLAlchemy somam cerca de 17 s no primeiro perfil, com cerca de 145 consultas por dia. Vale contar por etapa depois de 1 e 2.
4. **Carteira do jogador dentro da trava.** `Simulation.get_portfolio` leva 37 ms por chamada (266 chamadas, 9,8 s). Não é o dia, mas segura a trava que o dia espera.

Os perfis gravam a espera entre os dias (70 s de `lock.acquire` no segundo); a soma acima já a desconta.

### F339 · arquivado em 2026-12-01

*Kanban:* Partida com gestora incorporada volta a carregar · Correção · ✅ Concluído · marco M29

**F339 — Partida com gestora incorporada volta a carregar.** Achado na cópia das salvas do usuário: a partida de id 14 quebra no primeiro dia depois de recarregada, com `KeyError: 'BBMM11'` em `income_tax.category` (`assess`, chamado por `SimulationEngine._assess`). A gestora Banco Master (fundo 6, cota BBMM11) foi incorporada numa fusão em 14/12/2028 (`merged_into_fund_id` 5, 0 cotas). Ao carregar, a cota incorporada fica fora de `engine.stocks`, mas as compras e vendas dela continuam nos eventos de renda variável dos portfólios, e o IR monta `asset_classes` só a partir de `engine.stocks`. A cota incorporada segue conhecida pela classe dela (`stock.asset_class` = FUND) em todo lugar que lê o histórico: IR, extrato, carteira e relatórios. Achar onde o carregamento a deixa de fora e conferir os outros leitores do histórico. Teste: fundir duas gestoras, salvar, recarregar e rodar um dia com o IR apurado.

### F340 · arquivado em 2026-12-01

*Kanban:* Página Profissão e os blocos das mecânicas · Feature · ✅ Concluído · atende N39 · decisões D23 · marco M29

**F340 — Página Profissão e os blocos das mecânicas.** Serve N39; segue a D23. Implementada a partir dos boards do canvas, desenhados numa sessão de criação antes do card. A página Profissão fica no grupo Você, ao lado de Meta, só no modo profissões (`frontend/features/profession/pages/profession.tsx`, item em `App.tsx`): o card da profissão (o `ProfessionBadge` e as `ProfessionTags` que hoje moram no card de vida da Meta), as séries que movem a renda (gráfico curto do indicador da profissão), o histórico de uso e o molde do bloco da mecânica. Entram os blocos das mecânicas que já têm motor: o do CLT (saldo do FGTS e o botão da hora extra), o do Servidor (consignado) e o do Bancário (CDB da casa), mais o cartão do Consignado com o selo "da sua profissão" na tela Crédito. As mecânicas seguintes chegam com o board pronto e fazem o motor e o bloco no próprio card.

**Aceite:** a página mostra o card e as séries para toda profissão; os três blocos e o cartão do Consignado seguem os boards; `pnpm run check` verde.

### F341 · arquivado em 2026-12-01

*Kanban:* Correções do playtest: lobby, carteira, cotas, console e perfil do motor · Correção · ✅ Concluído · atende N15 · marco M29

**F341 — Correções do playtest: lobby, carteira, cotas, console e perfil do motor.** Do playtest de 28/11. Onze consertos:

- **Tipo de partida com a expansão desligada:** com Gestoras ou Governo desligado, os cartões da Aquisição hostil e da Política têm a mesma cara dos outros e o clique não faz nada. O `disabled` (`game-type-fields.tsx:82`) só apaga a bolinha do radio (`radio-group.tsx`), e o cartão não muda. O cartão inteiro passa a ter cara de desabilitado (mais escuro, sem hover, cursor de bloqueio), como a correção do lobby da 4.3 já pedia, e a dica diz qual expansão ligar.
- **Resumo sticky com o jornal em faixa:** o resumo de Fundar gestora usa `xl:top-4` (`fund-found-form.tsx:197`) e o painel da renda variável usa `lg:top-[89px]` (`variable-income-details.tsx:171`). Nenhum dos dois conta a faixa do jornal, que tem 40 px dentro da topbar, e o resumo some por baixo dela. Os dois passam a usar `--topbar-height`, que a topbar publica já com a faixa, como `journal-archive.tsx` faz.
- **Vazio no card Sua preferência:** em Ofertas públicas sobra um vão embaixo da linha da emissão (`fund-offers.tsx:58-71`, `preference-offer-row.tsx`).
- **Indicadores hoje na Carteira:** o bloco é um quadro cinza (`bg-subtle`) com borda à esquerda e margem (`portfolio-summary.tsx:145`), entre Alocação e Proventos, que são colunas soltas, e parece recortado. Vira uma coluna igual às vizinhas, com o mesmo separador e sem o quadro.
- **Máx da emissão dirigida:** o Máx usa só o teto de cotas emitíveis (`preview.room`, `directed-issuance-dialog.tsx:130-135`) e cai em "O seu caixa pessoal não cobre". Para o gestor, o Máx passa a ser o menor entre o teto e o que o caixa paga; para o co-gestor, continua o teto. A dica embaixo do campo dá os dois limites ("o teto é 1.200 cotas; o seu caixa paga 274").
- **"Preço" no gráfico da cota:** o tooltip diz só "Preço" (`fund-price-chart.tsx:92-98`), ao lado de outros dois preços. Ganha o nome de `MARKET_PRICE` em `fund-metrics.ts` (o preço do último negócio no livro).
- **Aviso da carteira de gestora:** na coluna estreita da boleta, `personal-account-notice.tsx` quebra título e texto em onze linhas. Vira uma frase ("Cota de gestora se compra na sua carteira pessoal") com o botão embaixo, na largura toda.
- **Preset do lobby entre partidas:** o preset aplicado vive só em memória (`settings_manager.py:36`), e a configuração da sala persiste (`LastSimulationSettings`, `models.py:200-210`). Na partida seguinte, a configuração é a do preset, mas nenhum preset aparece escolhido, e mexer nela parece editar o preset. O id do preset aplicado passa a ser salvo junto da configuração e volta com ela, e a marca de alterado que já existe (`applied.changed`, `preset-bar.tsx`) segue valendo.
- **Tecla do console com o foco no campo:** a tecla dispara dois handlers. O do campo fecha o console (`debug-console.tsx:93-96`), o da janela inverte de volta (`:53-67`), e o console continua aberto. A tecla passa a ter um handler só.
- **Perfil do motor:** a gravação etiqueta a thread do motor inteira (`mark_engine_thread` em `simulation_loop.py:121`), com relógio de parede (`profiling.py`). Entra a espera entre um dia e outro, que vira a maior caixa no snakeviz. As funções que já estavam na pilha quando a gravação começou (o laço do motor) ficam de fora, e os filhos delas aparecem como raízes soltas. A etiqueta passa a valer só dentro do dia, do começo ao fim do pregão. O arquivo continua cobrindo a gravação inteira, com todos os dias que ela pegou somados sob o dia como raiz, e só a espera entre um e outro sai.
- **Alavancar no lote de bots:** "Alavancar os bots que suportam" (`bot-dialog.tsx:455-470`) aparece no Em lote com qualquer estratégia e repete o "Alavancar" dos parâmetros dela. Passa a aparecer só com "Sortear para cada bot".

### F342 · arquivado em 2026-12-01

*Kanban:* Compra da preferência num diálogo de Ofertas públicas e card da emissão enxuto · Melhoria · ✅ Concluído · atende N15 · marco M29

**F342 — Compra da preferência num diálogo de Ofertas públicas, e o card da emissão enxuto.** Do playtest de 28/11. Hoje a compra da preferência fica no card "Emissão de cotas em andamento" da aba Cotas da gestora (`fund-issuance-card.tsx`), junto com o bloco "Quem compra e quando", que descreve a regra dos bots e do Mercado. O "Comprar até N cotas" de Ofertas públicas (`preference-offer-row.tsx:55-64`) e o atalho de Suas ações levam para lá. A queixa: o card é poluído e mostra regra de motor na tela. Decidido em 28/11: a preferência se compra num diálogo próprio, fora do livro, como pela corretora na B3, e não pela boleta.

(1) **Diálogo de compra da preferência**, aberto pelo botão da linha em Ofertas públicas, pelo atalho de Suas ações e pelo card da gestora. Traz quantas cotas (atalhos 25%, 50% e Máx; o Máx é o menor entre o direito e o que o caixa paga), o preço fixo, o total, quantas cotas mantêm a participação de hoje e o prazo. A sobra continua no livro, pela boleta da cota ("Comprar na oferta" em `open-offer-card.tsx`).
(2) **Card da emissão na gestora vira resumo:** vendidas de total, prazos da preferência e da sobra, captação estimada e, quando a estimativa é zero, o motivo numa frase. O formulário e o bloco "Quem compra e quando" saem. A regra de quem compra fica na dica ⓘ da captação estimada.

### F343 · arquivado em 2026-12-01

*Kanban:* Linha de classificação do ativo reorganizada · Melhoria · ✅ Concluído · atende N15 · marco M29

**F343 — Linha de classificação do ativo reorganizada.** Do playtest de 28/11. Na importação de ativos, a linha aberta (`classify-row.tsx`, `state-owned-popover.tsx`) traz a sugestão do yFinance num quadro no topo e, embaixo, Setor e Segmento. No rodapé ficam "Tirar classificação", um link vermelho ao lado do botão "Estatal", e o Cancelar e o Salvar à direita. O link parece texto e não botão, o Estatal parece fazer parte de tirar a classificação, e a linha aberta só fecha pelo Cancelar. Muda: (1) clicar no ativo de novo fecha a linha sem salvar (`onClassify` em `assets-table.tsx`); (2) Estatal sai do rodapé e vira o campo "Controle" no grid, ao lado de Segmento, com o mesmo popover da participação; (3) "Tirar classificação" vira botão do DS, com variante destrutiva discreta (adicionada ao `Button` se faltar), sozinho à esquerda do rodapé; Cancelar e Salvar ficam à direita; (4) a sugestão do yFinance vira uma linha compacta acima dos campos, com "Usar sugestão" e "Atualizar perfil". Sem canvas: confere no próximo playtest.

### F344 · arquivado em 2026-12-01

*Kanban:* Console do modo debug com autocompletar de terminal · Melhoria · ✅ Concluído · marco M29

**F344 — Console do modo debug com autocompletar de terminal.** Do playtest de 28/11. Hoje as sugestões são uma fileira de chips embaixo do log (`debug-console.tsx:138-149`, até 12), que tira espaço do log (`ScrollArea h-56`). A tela do modo debug não diz que o console existe. Referências: o console da Valve abre uma lista embaixo do campo com o que começa pelo digitado; o do Minecraft mostra a lista acima do campo e a assinatura do comando em cinza, com o argumento da vez destacado; o zsh-autosuggestions completa em cinza dentro do campo, e a seta para a direita aceita; o PowerShell (PSReadLine) faz a previsão em cinza e lista as opções do argumento. Plano: (1) os chips saem; (2) texto fantasma: a primeira sugestão completa em cinza o que está sendo digitado, e Tab ou seta para a direita aceita; (3) uma lista flutuante acima do campo, só enquanto houver o que sugerir, com até 8 linhas: nome, assinatura em cinza e ajuda curta; as setas escolhem, Tab aceita, o primeiro Esc fecha a lista e o segundo fecha o console; (4) a assinatura do comando atual fica em cinza, com o argumento da vez destacado; (5) o log ocupa a altura toda do console menos o campo, e a lista flutua por cima dele; (6) a tela do modo debug ganha a linha "Console de comandos: tecla ' (à esquerda do 1), só para o host".

### F34 · arquivado em 2026-12-09

*Kanban:* Gráfico de ações em tela cheia, com ferramentas de trader · Feature · ✅ Concluído · atende N19 · marco M24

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

### F167 · arquivado em 2026-12-09

*Kanban:* Notícias do ativo como marcadores no gráfico de preço · Feature · ✅ Concluído · marco M24

**F167 — Notícias do ativo como marcadores no gráfico de preço.** Serve N31. As manchetes do noticiário (F92) sobre a própria empresa aparecem também na tela do ativo, como marcadores no gráfico de preço, com a manchete ao passar o mouse; as do setor e da economia ficam só no Jornal. O marcador entra pelo mesmo caminho das anotações de vela (`chart-annotations.ts` e o `ChartOverlay` do `lightweight-charts`), então o formato e o agrupamento de várias notícias no mesmo pregão se decidem no código, no molde dos marcadores de padrão de vela; a tela vai ao canvas depois de pronta, para registro.

**Decidido na implementação:**

- **Quais manchetes:** as que citam o ticker. As da economia não citam nenhum, e não existe manchete só de setor.
- **Onde e quando:** um selo na base do gráfico, no esquema dos selos de provento e desdobramento: sempre visível, no modo linha e no modo vela, com ou sem as dicas do gráfico, e com o item "Notícia" na legenda. Um selo por pregão, com o número de manchetes quando há mais de uma; no pregão que também tem provento ou desdobramento, o selo da notícia fica acima.
- **Preferências:** seguem as do Jornal. O tipo de manchete desligado não aparece, e o tipo "só carteira" aparece só para quem tem o ativo.
- **Ao passar o mouse:** com o cursor num pregão com notícia, uma caixa junto ao selo mostra as manchetes do dia (até 3, e "mais N").
- **Cor:** verde quando a manchete é de alta, vermelha quando é de queda, neutra sem variação.
- **Dado:** uma rota com as manchetes do ativo na partida, e a manchete nova chega pelo aviso que o Jornal já recebe.

### F197 · arquivado em 2026-12-09

*Kanban:* Rebalanceamento por meta com vários ativos · Melhoria · ✅ Concluído · atende N4 · marco M24

**F197 — Rebalanceamento por meta com vários ativos.** Serve N4. Hoje o `TargetRebalance` (`backend/features/strategy/rebalance.py:55`) divide só entre um ativo de ações (BOVA11 por padrão) e a renda fixa de liquidez diária: a meta em ações vai de 10% a 90% (padrão 60%), e o desvio máximo, de 1 a 20 pontos (padrão 5). O playtest de 31/out pediu configurar a meta de cada classe.

**O que muda:** os parâmetros viram uma lista de alvos, cada um com um ticker e a sua meta; a renda fixa de liquidez diária fica com o resto até 100%. Quem quer uma classe inteira (FII, por exemplo) escolhe um FII ou um ETF dela. Ações fora da lista ficam fora da conta: as metas valem sobre a soma dos alvos e da renda fixa. O limite é o do rebalanceamento por meta do Finance Manager, com dois números para a carteira toda: o **desvio máximo de um item** (padrão 5 pontos) e o **desbalanceamento máximo** (padrão 8 pontos), que junta os desvios de todos os itens num número só, a raiz da soma dos quadrados: desvios de +4, +3 e −5 pontos dão √(16+9+25) ≈ 7,1 pontos. Se um dos dois estoura, a carteira inteira volta à meta, vendendo o que passou antes de comprar o que ficou abaixo; dentro dos limites, só o caixa parado se move, primeiro para quem está mais abaixo da meta. Com alavancagem, a dívida financia os alvos de ações na proporção das metas. O formulário da estratégia mostra a lista com o total e o que sobra para a renda fixa, e recusa a lista que passa de 100%; o painel da estratégia mostra o desvio de cada item e o desbalanceamento com o limite. O padrão continua 60% em BOVA11 e 40% em renda fixa com 5 pontos por item; com dois itens o desbalanceamento é 1,41 vez o desvio, e o limite de 8 deixa o do item agir primeiro, então partidas salvas e backtests antigos dão o mesmo resultado; um teste compara os dois. Os parâmetros gravados (perfil, histórico da estratégia, bots e backtests) passam para a lista por uma migração.

### F221 · arquivado em 2026-12-09

*Kanban:* Lista de ações que aguenta muitas ações · Performance · ✅ Concluído · atende N40 · marco M24

**F221 — Lista de ações que aguenta muitas ações.** Serve N40. A tela de ações (`variable-income.tsx`) busca todas as cotações de uma vez (`useVariableIncomeStocks`), filtra e ordena no navegador e desenha um mini gráfico por linha. A cada pregão chega um `stocks_update` com todas as ações, e a tabela inteira renderiza de novo. Com poucas ações não pesa; com muitas (uma base importada grande) o navegador trava. O playtest de 05/11 sugeriu paginar com carregamento por rolagem (como no Jornal) e só atualizar o que está na tela. O primeiro passo é medir: o custo do render por pregão com 100, 1.000 e 5.000 ações, para escolher entre paginar a busca, virtualizar as linhas (só as visíveis existem no DOM) ou assinar a atualização só das linhas visíveis. O filtro e a ordenação hoje são do navegador; paginar do lado do servidor leva os dois junto.

### F335 · arquivado em 2026-12-09

*Kanban:* Venda a descoberto e compra com margem · Feature · ✅ Concluído · atende N43 · marco M24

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

### F336 · arquivado em 2026-12-09

*Kanban:* Ordem stop e validade na boleta · Feature · ✅ Concluído · atende N43 · marco M24

**F336 — Ordem stop e validade na boleta.** Serve N43. A boleta ganha um "Avançado" recolhido, fechado por padrão, com o stop (vira ordem a mercado ou limitada quando o preço cruza o gatilho: o stop loss limita a perda, o stop gain realiza o lucro) e a validade (vale hoje ou até cancelar; o padrão é até cancelar, como a limitada de hoje). `OrderType` ganha o stop e o stop limitado, o `order_book` dispara o gatilho a cada pregão e a lista de ordens pendentes mostra o gatilho. O stop bloqueia o dinheiro (na compra) ou as ações (na venda) ao ser enviado, como a limitada, e o bloqueio dura até executar ou ser cancelado: assim o stop sempre consegue executar quando o preço bate no gatilho. A boleta padrão continua com a ordem a mercado e a limitada. Fica fora a OCO e as outras ordens de nicho.

### F345 · arquivado em 2026-12-09

*Kanban:* Dívida do frontend: tipos da API, boleta dividida e arquivos no lugar · Manutenção · ✅ Concluído · atende N15 · marco M24

**F345 — Dívida do frontend: tipos da API, boleta dividida e arquivos no lugar.** Serve N15 pela base que sustenta a interface; vem da varredura de dívida técnica do frontend. Entra antes da venda a descoberto e da ordem stop, que acrescentam valores justamente às uniões e à boleta que este card arruma. Por dentro muda: (1) **tipos da API**: `"buy" | "sell"` e `"market" | "limit"` escritos à mão em `order-ticket.tsx`, `order-ticket-account.ts`, `fund-quota-block.tsx`, `fund-quota-order.ts` e `tutorial/topics/buy-stock.tsx` passam a vir de `OrderAction` e `OrderType` exportados em `types/api.ts`; `PromiseDraft` (`government/lib/promises.ts`) vira o `PromiseRequest`; o argumento inline de `useJoinMatch` vira o `JoinMatchRequest`; `ProgressEvent` (`shared/lib/backtest-progress.ts`), `BrazilRegionCode` (`brazil-geometry.ts`) e o retorno `"FOUND" | "NONE"` de `fund-preparation.ts` puxam o schema ou o enum que repetem; o `BacktestFormValues` de `backtest/lib/form.ts` passa a ser inferido do zod do mesmo arquivo; (2) **boleta**: `order-ticket.tsx` (558 linhas, 198 caminhos, 9 `useState`) se divide em um hook com o estado e a conta do tamanho da ordem (texto de quantidade, valor e limite, `orderSizeOf`, o preenchimento vindo do livro), com teste, e em componentes para o resumo e a estimativa de imposto; o componente que sobra só monta; (3) **dependências**: `shadcn` vai para `devDependencies` e o `pnpm install` acerta o `@hookform/resolvers` instalado (7.0.0) com o que o `package.json` pede (^7.0.6); (4) **utilitárias**: o `capitalize` copiado em 5 arquivos vira um só em `shared/lib`, e `map-trend.ts` e `map-fills.ts` formatam percentual e "p.p." pelo `displayPercent` e pelo `displayPercentagePoints`; (5) **o que tem um consumidor desce**: `useGovernment`, `useBudget` e `party-mark-pair` vão para `government`; `useSubmitOrder` e `fund-distributions-card` para `variable-income`; `useRedeemFixedIncome` para `fixed-income`; `useBacktestResult` e `useStatisticsNextUpdate` para `statistics`; `useNow` e `useAsyncLock` para `lobby`; `strategy-data-block` para `strategies`; `toFormData` para `import-assets`; `useActivePage` para `layouts`. A pasta `player-line-chart/` fica com o card dos gráficos padronizados, que a reorganiza; (6) **import cruzado**: o `usePending`, usado também por `funds/components/fund-room-list.tsx`, sobe para `shared/hooks/queries/`. O tutorial segue importando os componentes da renda variável: ele é composição, como `layouts/` e `App.tsx`. Por fora nada muda: mesmas telas, mesmos textos, mesma boleta. Confere-se pelo `pnpm run check` (o `tsc` acusa união divergente e import quebrado, o `knip` acusa arquivo órfão), pelo teste novo do hook da boleta e por uma compra e uma venda a mercado e limitada no app de teste, inclusive pelo livro de ofertas e no tutorial "comprar ação". Gatilho: antes da venda a descoberto e da ordem stop.

**Aceite:** `order-ticket.tsx` com nota do FTA abaixo de 60 (hoje 88), e nenhuma união `"buy" | "sell"` ou `"market" | "limit"` fora de `types/`.

### F346 · arquivado em 2026-12-09

*Kanban:* Dívida do backend: erros visíveis, dinheiro num lugar só e features sem ciclo · Manutenção · ✅ Concluído · atende N3 · marco M24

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

### F348 · arquivado em 2026-12-09

*Kanban:* Extrato de caixa · Feature · ✅ Concluído · atende N3, N43 · marco M24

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

### F349 · arquivado em 2026-12-09

*Kanban:* Fundo Soberano não acha empresa elegível · Correção · ✅ Concluído · atende N34 · marco M24

**F349 — Fundo Soberano não acha empresa elegível.** Do playtest de 04/12. Na boleta do Fundo Soberano, toda empresa mostra "Sem o número de ações em circulação, o fundo não compra esta empresa", e a fatia "Sem o número de papéis em circulação não há fatia para medir" (`sovereign-stake.tsx:28-53`). O número sai só de `issued_of()` (`government_book.py:351-358`), que lê o `ticker_profile.shares_outstanding`. Esse perfil só é gravado pelo yFinance quando a linha de classificação da importação busca o perfil (`importer_service.py:294-353`); ativo que nunca teve o perfil buscado, ou que o yFinance não devolve, fica sem número. A estatal fundada na partida também fica sem: o número existe em `state_companies.shares` (`state_companies/book.py:207-219`), mas `issued_of` não lê essa tabela, nem o "Ações da empresa" da marcação de estatal (`state_owned_stocks.shares`).

Junto: a nota "Sai no Diário do Pregão de amanhã: Fundo Soberano compra R$ …" (`order-ticket-reading.ts:190-197`) aparece mesmo com a recusa na tela, e mostrou R$ 999.999.999.999,48. Com a recusa, a nota some.

**Decidido em 06/12/2026:** o número sai das duas fontes.

- `issued_of` lê, nesta ordem: a estatal fundada na partida (`state_companies.shares`), a marcação de estatal (`state_owned_stocks.shares`) e o perfil do yFinance (`ticker_profile.shares_outstanding`).
- A importação busca o perfil do yFinance de todo ativo que está sem o número, e não só na linha de classificação. Ativo que o yFinance não devolve continua recusado com a frase de hoje.
- A nota do Diário do Pregão some quando a boleta mostra a recusa, e o valor absurdo (R$ 999.999.999.999,48) se investiga junto: ele não aparece com a boleta válida.
- Testes: estatal fundada e marcada são elegíveis sem perfil; ativo sem nenhuma fonte é recusado; a nota não aparece com a recusa.

### F350 · arquivado em 2026-12-09

*Kanban:* Boleta: largura e a seção Avançado revistas · Melhoria · ✅ Concluído · atende N43 · marco M24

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

### F351 · arquivado em 2026-12-09

*Kanban:* Correções do playtest: gráfico, toasts, importação, calendário e console · Correção · ✅ Concluído · atende N15 · marco M24

**F351 — Correções do playtest: gráfico, toasts, importação, calendário e console.** Do playtest de 04/12 e 05/12. Seis consertos:

- **Cabeçalho do gráfico de preço quebrando linha:** no card Histórico de Preços, a legenda dos selos (Provento, Desdobramento ou grupamento, Notícia), "Ir pro dia de hoje" e "Tela cheia" ficam num grupo à direita da linha do período e do tipo (`stock-chart/index.tsx:408-440`). Na largura do detalhe do ativo o grupo inteiro cai para uma segunda linha e o cabeçalho fica torto. A legenda dos selos sai dessa linha e vai para perto do que ela explica (a base do gráfico ou a linha de legenda do preço), e o período, o tipo e os dois botões cabem numa linha só.
- **Código HTTP nos toasts:** todo erro da API mostra embaixo da mensagem a linha "Erro 409 · conflito" (`ApiError.statusLine`, `toast-api-error.ts:6`), que não diz nada ao jogador. O toast fica só com a mensagem. A linha técnica continua onde ajuda a diagnosticar: a tela de erro (`error-state.tsx`) e o cadastro (`login.tsx`).
- **Segmento na classificação do ativo:** o campo Segmento é um `Input` com `datalist` nativo (`classify-row.tsx:111-116`), que abre a lista do navegador, com outra cara, ao lado do Setor feito com `OptionSelect`. Passa a usar o mesmo `OptionSelect`, com busca e "Criar o segmento …", e continua opcional.
- **Seletor de mês e ano do calendário:** no calendário (`ui/calendar.tsx:40-51`, usado na data da primeira eleição do lobby), o mês e o ano são um `select` nativo invisível sobre o rótulo, e escolher pede segurar o clique; soltar não seleciona. O mês e o ano passam a abrir uma lista do design system com um clique.
- **Placeholder do console:** o campo vazio mostra "help" (`debug-console.tsx:210`), que parece a sugestão que o Tab aceita, e o Tab não faz nada até digitar. O placeholder passa a dizer o que fazer sem parecer sugestão, como "Digite um comando".
- **Argumento do give_event:** a chave do imprevisto vem de `debug_life_events()` (`debug_console/service.py:48-52`). Na partida sem imprevistos a lista é vazia, e o console mostra o comando sem nenhuma sugestão para o último argumento. Comando cujo argumento de escolha não tem opção na partida some da lista.

### F352 · arquivado em 2026-12-09

*Kanban:* Tela de resultado esperando a lista de partidas · Performance · ✅ Concluído · atende N40 · marco M24

**F352 — Tela de resultado esperando a lista de partidas.** Do playtest de 04/12: a tela de resultado demorou a abrir, com o log "GET /api/simulation/list levou 30391 ms". A tela de resultado (`match-result.tsx:36-63`) mostra o esqueleto até a lista de partidas chegar, só para saber se é backtest e para o topo. A lista (`list_simulations`, `routes/simulation.py:544`, e `describe` em `saved_simulation.py:103-126`) faz umas 8 consultas por partida salva, sem limite, e recalcula o relatório inteiro (`build_overview_report`, com todos os snapshots) de toda partida sem resultado guardado. A partida ativa nunca guarda o resultado (`saved_simulation.py:98`), e no `end_match` a que acabou de terminar ainda é a ativa (`simulation_loop.py:191-196`): o relatório dela é refeito a cada chamada, e chamadas simultâneas refazem em paralelo. Primeiro passo: medir a rota com muitas partidas salvas e logo depois do fim da partida, separando o recálculo do resto.

### F353 · arquivado em 2026-12-09

*Kanban:* Tela cheia do gráfico redesenhada · Melhoria · ✅ Concluído · atende N19 · marco M24

**F353 — Tela cheia do gráfico redesenhada no canvas.** Do playtest de 05/12: a tela cheia funciona, mas a cara ficou ruim. A F34 previa uma sessão de canvas se o resultado ficasse ruim. Pontos vistos no print: a barra de cima espalha período, tipo, Log, comparação, a legenda dos selos e "Ir pro dia de hoje" numa linha só, com a legenda do candle (abertura, máxima…) solta embaixo; a barra de ferramentas de desenho é só de ícones; a boleta compacta usa "Tudo" e o seletor Quantidade/Valor, enquanto a boleta da tela do ativo usa "Máx".

**Decidido em 06/12/2026:** no mockup local em HTML, a barra de cima em duas faixas, as ferramentas de desenho numa coluna com nome que recolhe, e o "Máx" nas duas boletas.

- **Cabeçalho:** o ativo com o nome, a cotação e a variação do dia. Ao lado, a legenda da vela sob o cursor: o dia, a abertura, a máxima, a mínima, o fechamento com a variação e o volume. O rótulo fica em cinza, o valor na cor do texto e só a variação leva verde ou vermelho. O X no canto do cabeçalho fecha a tela inteira.
- **Faixa de controles:** à esquerda o período, Linha/Velas, o Log e a comparação; à direita os Padrões de vela, os Indicadores e "Ir pro dia de hoje".
- **Sobre o gráfico:** as séries (o preço e as médias) e o aviso dos padrões viram chips no canto de cima ("20 padrões de vela no período · Ver em velas"). A faixa azul dos padrões sai.
- **Legenda dos selos:** provento, desdobramento ou grupamento e notícia, numa linha fina embaixo do gráfico.
- **Ferramentas:** coluna à esquerda com ícone, nome e tecla, em dois grupos: Desenhar (tendência, horizontal, canal, retângulo, Fibonacci, texto) e Medir (régua). Depois vêm o ímã nas velas e, no pé, "Apagar todos". Um botão recolhe a coluna para só os ícones, com o nome e a tecla na dica; a tela abre com a coluna aberta.
- **Boleta:** a mesma boleta compacta de hoje. O atalho do total passa a ser "Máx" em toda ordem, inclusive na compra a mercado, nas duas boletas: a compacta e a da tela do ativo.
- **Tela de 1366×768:** tudo cabe sem passar da borda, e o gráfico fica com ~810×570 px com a coluna aberta.

### F354 · arquivado em 2026-12-09

*Kanban:* Emprestar minhas ações: lugar e efeito do controle · Melhoria · ✅ Concluído · atende N43 · marco M24

**F354 — Emprestar minhas ações: lugar e efeito do controle.** Do playtest de 05/12. O "Emprestar minhas ações" é um interruptor colado em cima da tabela de Renda variável da Carteira, e parece empresta tudo sem dizer o que acontece. Hoje o efeito é só ganho: a taxa de 1% ao ano entra a cada pregão, as ações continuam suas, podem ser vendidas na hora e o dividendo chega como sempre. Sem custo nenhum, ligar é sempre a escolha certa, e o controle vira um botão que todo mundo liga uma vez. Na vida real (o aluguel da B3) o doador recebe o provento por reembolso, mas para vender o papel emprestado pede a devolução, que leva uns dias.

**Decidido em 06/12/2026:** a contrapartida é a devolução, como na B3.

- **Por posição:** o interruptor sai de cima da tabela. Cada posição da Carteira ganha o controle "Emprestar", com a frase do efeito: "Rende 1% ao ano a cada pregão e os proventos chegam como sempre. Para vender, você pede a devolução, e as ações voltam no pregão seguinte."
- **Devolução leva um pregão:** a ação emprestada não entra no Máx da venda, não arma stop e não vende na hora. "Pedir devolução" na posição devolve as ações no pregão seguinte; enquanto isso a linha mostra "volta amanhã". A venda que passa das ações livres diz o motivo na boleta ("N ações estão emprestadas; peça a devolução").
- **Emprestar só as livres:** ação reservada por ordem aberta e ação comprada com margem não entram no empréstimo.
- Partida salva com o interruptor antigo ligado abre com as posições emprestadas.
- Testes: vender ação emprestada é recusado; pedir a devolução libera no pregão seguinte; a taxa para de entrar no dia da devolução.

### F355 · arquivado em 2026-12-09

*Kanban:* Rebalanceamento por meta aplica o caixa aos pedaços · Correção · ✅ Concluído · atende N4 · marco M24

**F355 — Rebalanceamento por meta aplica o caixa aos pedaços.** Do playtest de 05/12. Dentro dos limites, o rebalanceamento manda o caixa parado para o item mais abaixo da meta toda vez que sobra caixa: o histórico da estratégia fica com dezenas de linhas de R$ 7 a R$ 90 ("O caixa parado foi para o item abaixo da meta: aplicou R$ 19,52 em CDB…") e compras de 1 cota. O Finance Manager não faz assim: o aporte é dividido de uma vez entre todos os itens, o mais perto possível da meta (`distribute` em `backend/domain/rebalance.py`), e o caixa parado vira um aviso de saúde dos dados, não uma ordem por dia.

**Decidido em 06/12/2026:** o caixa parado se aplica por limiar, como o aviso de caixa parado do Finance Manager.

- A estratégia de rebalanceamento ganha o campo "Aplicar o caixa quando passar de R$ X", na tela da estratégia. Estratégia salva antes abre com um padrão.
- Quando o caixa parado é **maior ou igual** ao limiar, ele é aplicado de uma vez, dividido entre todos os itens o mais perto possível da meta, pelo `distribute` que já existe em `backend/features/strategy/allocation.py`. Item cuja parte não compra 1 cota fica no caixa para a próxima vez.
- Abaixo do limiar o caixa fica parado e não gera linha no histórico. Cada aplicação vira uma linha só, com o total e a divisão.
- Testes: abaixo do limiar nada acontece; no limiar exato aplica; a divisão bate com o `distribute`; o histórico ganha uma linha por aplicação.

### F356 · arquivado em 2026-12-09

*Kanban:* Primeira eleição acompanha a janela da partida · Correção · ✅ Concluído · atende N34 · marco M24

**F356 — Primeira eleição acompanha a janela da partida.** Do playtest de 05/12. A data da primeira eleição é uma data fixa no lobby (`first_election`, `simulation-form.ts:299,355`). Mudar a janela da partida deixa a data fora dela, e a partida dá erro em vez de ajustar.

**Decidido em 06/12/2026:** a data vai à próxima eleição real.

- No lobby, ao mudar o início ou o fim da partida, se a primeira eleição cai fora da janela, ela vai para o primeiro domingo de outubro do primeiro ano eleitoral de verdade (2002, 2006, 2010…) depois do início e dentro da partida, com um aviso embaixo do campo ("A eleição foi para 06/10/2002, a primeira dentro da partida"). Data que continua dentro não muda. A partida com governo tem 5 anos ou mais, então sempre há um ano eleitoral dentro.
- O que a partida e o preset guardam não muda; o backend continua validando. Preset carregado com a data fora da janela passa pelo mesmo ajuste.
- Testes: a conta da próxima eleição real (início antes e depois de outubro do ano eleitoral); a data dentro da janela fica.

### F357 · arquivado em 2026-12-09

*Kanban:* Central de dados atualizada para todos os jogadores · Correção · ✅ Concluído · atende N23 · marco M24

**F357 — Central de dados atualizada para todos os jogadores.** Do playtest de 05/12. Os dois jogadores veem "24 desatualizadas" na Central de dados; o host atualiza, e o outro continua vendo 24 até o cache do navegador dele vencer. A atualização é HTTP e só o navegador de quem clicou relê. Pela regra do frontend, um aviso raro do websocket pede a releitura: ao terminar a atualização, o servidor avisa a sala e cada navegador relê a Central de dados. A varredura procura as outras ações do host com o mesmo defeito (o que um jogador muda por HTTP e outro vê com a tela aberta) e cada uma ganha o seu aviso.

### F362 · arquivado em 2026-12-09

*Kanban:* Correções das promessas de campanha · Correção · ✅ Concluído · atende N34 · marco M24

**F362 — Correções das promessas de campanha: recuo de setor e prévia da rejeição.** Achados na auditoria do governo. Dois consertos:

- **Manter a promessa de setor cobra recuo:** salvar a lista de promessas sem mexer numa promessa de setor (isenção de um setor ou segmento) conta como voltar atrás. `_dropped` (`promises.py:227-240`) devolve o pedaço abandonado sempre que a promessa é de setor, mesmo quando a lista nova traz a mesma promessa. Reproduzido: `backs_down(p, p)` dá verdadeiro, e `retreat(p, p)` cobra 4,40 de rejeição dos investidores, 5,96 dos empresários e 0,76 dos trabalhadores formais. O efeito aparece na lista do que recuou (`government_book.py:3178-3180`) e na rejeição gravada em `_apply_promises_set` (`state.py:1825`). O conserto: `new is None` continua devolvendo a promessa inteira, e a promessa de setor que segue na lista (a chave é a medida, o setor e o segmento) devolve nulo. Teste: manter a mesma promessa de setor não muda a rejeição.
- **Prévia da promessa com a rejeição errada:** a prévia (`promise_panel.py:142` e `:155`) desconta o rendimento pela rejeição própria do partido (`party.rejection[group]`), e o motor desconta pela rejeição sentida (`party.felt_rejection(group)`, `state.py:191-206`: a própria mais metade da de cada parceiro de federação). Exemplo: com 10 de rejeição própria e 40 no parceiro, o eleitor sente 30, e a prévia mostra 1,8 ponto de apoio quando o voto recebe 1,4. Fora de federação os dois números batem. O conserto: a prévia lê `felt_rejection`. A prévia da campanha (`campaign_panel`) continua com a rejeição própria, porque a ação de campanha muda a rejeição do próprio partido. Teste: partido federado com parceiro rejeitado, a prévia bate com o que o motor soma.

### F363 · arquivado em 2026-12-09

*Kanban:* Estatal não fundada tentada de novo depois de recarregar · Correção · ✅ Concluído · atende N34 · marco M24

**F363 — Estatal que não foi fundada volta a ser fundada depois de recarregar a partida.** Achado na auditoria do governo. Quando a fundação aprovada não acha ticker livre, `_found_state_company` (`government_book.py:4606-4627`) grava só uma manchete "não fundada" e um aviso no log, e guarda o número da medida em `_failed_foundings` (`government_book.py:254`), um conjunto que vive na memória. A cada pregão, `_put_state_measures_in_force` (`government_book.py:4539-4560`) pula a medida que está nesse conjunto. Depois de recarregar a partida o conjunto volta vazio, e no primeiro pregão a medida é tentada de novo: ou a manchete "não fundada" sai outra vez, ou, se o ticker ficou livre nesse meio tempo, a empresa nasce em silêncio com a data da vigência antiga.

Como reproduzir: aprovar a fundação de uma estatal com o ticker de uma empresa que já existe, deixar a vigência passar, salvar e recarregar a partida; a manchete se repete no primeiro pregão.

**Como fazer:** a falha vira um evento do governo (a fundação que não aconteceu, com a medida e o dia), e o replay do estado guarda as medidas que falharam. `_put_state_measures_in_force` lê do estado, e o `_failed_foundings` sai do livro. Teste: a fundação que falhou não é tentada de novo depois de remontar o estado pelos eventos.

### F364 · arquivado em 2026-12-09

*Kanban:* Aporte do Fundo Soberano consultado no banco a cada pregão · Performance · ✅ Concluído · atende N34, N40 · marco M24

**F364 — Aporte do Fundo Soberano consultado no banco a cada pregão.** Achado na auditoria do governo. A cada pregão, `_put_state_measures_in_force` passa por todas as medidas e chama `_contribute_to_fund` (`government_book.py:4574-4589`) para cada aporte aprovado com vigência já passada. Cada chamada vira `SovereignFundBook.record` (`sovereign_fund/book.py:51-68`), que manda um `INSERT ... ON CONFLICT DO NOTHING` ao banco (`repository/sovereign_fund.py:79-84`). O banco descarta a repetição, e o resultado está certo, mas a partida com aportes aprovados paga um `INSERT` por aporte em todo pregão até o fim, e o número de aportes só cresce.

**Medida de hoje:** numa partida com N aportes aprovados em vigor, cada pregão faz N `INSERT` no fundo, todos descartados. Como medir: contar as chamadas de `add_flow` por pregão no `profile:match` de uma partida com aportes aprovados.

**Como fazer:** o livro do fundo já guarda os movimentos em memória (`self._flows`). Antes de ir ao banco, `record` confere se já existe movimento com aquele `measure_id` e, se existir, devolve falso. A restrição única do banco continua como garantia.

**Aceite:** um aporte aprovado faz um `INSERT` no dia em que entra em vigor e nenhum nos pregões seguintes; o caixa do fundo e o do governo ficam iguais aos de antes.

### F366 · arquivado em 2026-12-09

*Kanban:* Correções do playtest: retrospectivas, link do extrato e notícias no gráfico · Correção · ✅ Concluído · atende N15 · marco M24

**F366 — Correções do playtest de 06/12: retrospectivas, link do extrato e notícias no gráfico.** Três consertos pequenos:

- **Retrospectivas não chegam:** a aba Retrospectivas da Estatística diz "Nada por aqui ainda" numa partida com anos jogados. Na virada do ano, `SummaryDelivery.on_year_turn` (`backend/features/summaries/service.py:34-35`) busca os snapshots com `user.id`, mas `history_between` (`backend/core/repository/summaries.py:61-80`) filtra por `portfolio_id` desde a separação da carteira em tabela própria. O histórico vem vazio, `year_review` devolve `None` e nada é gravado nem avisado. O `portfolio_id` certo já é calculado duas linhas abaixo; a consulta passa a usá-lo. O `tests/test_summaries.py` (`test_only_the_year_turn_delivers_the_review`) passa porque o id do jogador e o da carteira coincidem no teste: o teste passa a montar ids diferentes.
- **"Ver extrato" escondido:** o link mora no bloco de dívida da Carteira (`portfolio-summary.tsx:107`, `{indebted && <DebtBreakdown/>}`) e só aparece com empréstimo em aberto. O card do extrato pedia o link perto do caixa, para todo jogador.
- **Notícia no gráfico segue o Jornal:** o gráfico de preço aplica as preferências do Jornal aos selos "N" (`visibleNews` em `variable-income/lib/chart-news.ts:8`, chamado em `stock-chart/index.tsx:210-216`): tipo desligado some e "só carteira" só aparece para quem tem o ativo. As preferências do Jornal governam a manchete que aparece na faixa; o gráfico mostra toda notícia do ativo, tenha ou não a ação.

### F367 · arquivado em 2026-12-09

*Kanban:* Venda a descoberto e margem: recompra, encerrar e chamada à vista · Melhoria · ✅ Concluído · atende N43 · marco M24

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

### F368 · arquivado em 2026-12-09

*Kanban:* Carteira: tabela de Renda variável com o Emprestar · Melhoria · ✅ Concluído · atende N43 · marco M24

**F368 — Carteira: tabela de Renda variável com o Emprestar.** Do playtest de 06/12. O empréstimo por posição ficou melhor de usar, mas a tabela piorou: o controle "Emprestar" com ⓘ entra embaixo do nome da empresa, a linha engorda e a tabela ganha rolagem horizontal (no print, com uma posição só, as colunas Qtd., Preço médio, Preço atual, Valor, % do investido, DY 12m, YoC e Resultado não cabem). A tela foi desenhada no experimento dos quatro métodos (canvas, mockup local, a skill frontend-design e a skill impeccable), junto com a tela cheia do gráfico.

**Decidido em 07/12/2026:** no desenho da skill impeccable (`.claude/trabalho/experimento/impeccable/carteira/index.html?v=1&foto=1`, variante "O empréstimo ganha coluna"; notas em `entrega.md` na mesma pasta), o empréstimo vira uma coluna sempre visível e a tabela cabe sem rolar:

- Coluna **Empréstimo** com a chave e o efeito em reais ao lado ("rende R$ 11,37/mês"). Desligar uma posição emprestada pede a devolução, e a linha mostra "Volta amanhã · pode vender em 19 mar". O clique na chave não abre a tela da ação.
- Quando não dá para emprestar, a célula diz a causa: "Sem ações livres · 120 na ordem de venda", "Não se empresta · comprada com margem / venda a descoberto".
- As colunas viram pares: preço atual com o médio embaixo, valor com o % do investido embaixo; DY 12m e YoC entram juntos numa coluna **Proventos** em âmbar; Resultado vem logo depois do valor. São 6 colunas de número no lugar de 8, todas as linhas da mesma altura.
- A tabela usa a densidade compacta (12 px de lado na célula, 10 px abaixo de 1400 de largura). Em 1366 sobram só 7 px; a implementação confere essa folga.
- A ordenação usa o valor de cima de cada par. O rendimento do mês é valor × taxa ÷ 12, entregue pelo servidor junto com a posição.

### F369 · arquivado em 2026-12-09

*Kanban:* Tela cheia do gráfico: segunda rodada · Melhoria · ✅ Concluído · atende N19 · marco M24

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

### F370 · arquivado em 2026-12-09

*Kanban:* Correções da conferência: extrato, dica da boleta, posição vendida e profissões · Correção · ✅ Concluído · atende N43, N15 · marco M24

**F370 — Correções da conferência de 07/12: extrato, dica da boleta, posição vendida e textos das profissões.** Achados da conferência da partida "Simulação #25" depois da venda a descoberto com recompra e encerramento. Decidido em 07/12/2026:

- **Saldo do extrato segue as linhas:** a linha mensal do aluguel, do juro da margem e do resgate automático do aluguel aparece no último lançamento do mês, mas o saldo de cada linha é o caixa real daquele ponto (`_ledger`, `backend/core/repository/statement.py:87-106`, soma acumulada sobre o livro diário). Uma linha do meio do mês mostra o saldo já sem o aluguel dos dias anteriores, sem linha que explique: em 04/06/2030 a "Renda fixa liberada da garantia" termina em R$ 4.922,76 depois de um "Aporte" que terminava em R$ 5.000,00, um degrau de R$ 77,24 (um dia de aluguel). O saldo passa a ser a soma das linhas como aparecem: cada saldo é o anterior mais o valor da linha, a linha mensal entra na posição dela, e no fim de cada mês e na linha do topo ele bate com o caixa real. Com filtro ligado, o saldo continua sendo calculado sobre todas as linhas agrupadas, antes do filtro.
- **Datas repetidas no extrato:** `groupByDay` (`frontend/features/statement/lib/statement-days.ts:7-15`) agrupa só linhas consecutivas da mesma data, e `statement-table.tsx:111-112` usa a data como chave; a mesma data vira duas faixas e o React avisa de chave duplicada (ex.: 2030-11-22). Uma data é uma faixa só.
- **Dica da quantidade de outra ordem:** ao alternar Comprar e Vender no VALE3 sem posição, a dica mostra por um instante "Você tem 179. Acima disso, vende a descoberto." (179 é o "O caixa paga até" da compra), e na stop com margem aparece "A margem paga até 0." durante "Conferindo a ordem…". `readOrderTicket` (`order-ticket-reading.ts:102`, `:157-186`) lê `preview.max_quantity` e `preview.held` sem checar se a prévia é da ordem na tela; só a alavancagem usa `requestMatches` (`order-ticket-state.ts:171-186`). Dica e erro da quantidade saem só da prévia que confere com a ordem; enquanto ela não chega, o campo fica sem dica.
- **Venda de quem já está vendido:** na aba Vender da PETR4 vendida (−11.837) a boleta diz "Você não tem PETR4: vender abre uma venda a descoberto", a frase de quem não tem a ação (`free` e `max_quantity` são 0 para a vendida). A dica passa a dizer "Você está vendido em 11.837 PETR4: vender aumenta a venda a descoberto." seguida de até quanto a garantia de hoje sustenta.
- **FGTS na troca de profissão:** a regra de saída (`LockedAssetKind.FGTS` em `backend/core/locked_assets.py:42-45`), mostrada na ⓘ da linha travada, diz "Sai só na demissão sem justa causa, com a multa de 40%"; na troca de profissão o saldo cai inteiro, sem multa, como diz o Como jogar (`docs/docs/como-usar/lobby.md:251`). O texto passa a dizer as duas saídas.
- **Histórico do Locador:** o histórico da página Profissão não registra imóvel vago nem aluguel reajustado (`life_history.py:128-150` só escreve reajuste de salário e de despesa, e o de salário é pulado para o Locador). Entram "Imóvel X ficou vago", "Imóvel X voltou a alugar por R$ Y" e "Aluguel do imóvel X reajustado para R$ Y: IGP-M de Z%", no molde do reajuste de salário.
- **Juro real do Aposentado é o de Fisher:** a renda vitalícia usa (1 + SELIC) ÷ (1 + IPCA esperado) − 1 (`backend/core/pension.py:70-72`), e a dica da tela já explica assim (`profession-metrics.ts:307`). O código fica; o Como jogar (`lobby.md:258`, "a SELIC acima do IPCA esperado") passa a dar a conta com um exemplo: SELIC de 13,76% e IPCA de 5,2% dão 8,1% ao ano.

**Testes:** saldo de cada linha igual ao anterior mais o valor, com um mês de aluguel entre lançamentos comuns, e a linha do topo igual ao caixa; `groupByDay` com a mesma data fora de ordem; a dica não sai de uma prévia de outra ordem; a dica da venda com posição vendida; o histórico do Locador com vago, volta e reajuste.

### F371 · arquivado em 2026-12-09

*Kanban:* Recompra e compra com margem que não usam o dinheiro da garantia · Correção · ✅ Concluído · atende N43 · marco M24

**F371 — Recompra e compra com margem que não usam o dinheiro da garantia.** Achado na implementação da recompra a mercado, em 07/12/2026, e ampliado na conferência da 4.4, em 08/12/2026. A ordem limitada (e a stop) de compra sem margem reserva o preço reservado × a quantidade só do caixa (`reserve_limit_order`, `backend/features/variable_income/broker.py:416-418`): com o caixa zerado e a garantia sobrando, a recompra da venda a descoberto é recusada por falta de caixa. A compra a mercado já soma ao caixa o que a recompra solta da garantia, em dinheiro e em renda fixa (`market_buy_limit`, `broker.py:611`, com `cover_release`).

A compra **com margem** de quem está vendido tem o mesmo buraco. Vendido em 200 ações com o caixa zerado, o Máx da boleta com margem dá 0 em vez de 200: `_buying_power` (`broker.py:607-609`) não soma o `cover_release`, e o `size_max_order` (`simulation_engine.py:739-743`) e a prévia (`simulation_engine.py:839-848`) leem esse número. E a compra com margem de 201 a 300 ações, que recompra as 200 e abre 100 novas, falha em `_require_blockable` (`backend/features/variable_income/leverage.py:482`) depois de já ter aplicado a recompra e debitado o caixa: a ordem sai pela metade.

- A ordem de compra que cobre uma posição vendida passa na checagem com o caixa mais o que a recompra da quantidade dela solta da garantia, como a compra a mercado — com ou sem margem.
- O teto da boleta da ordem limitada, da stop e da compra com margem conta a mesma soma: hoje o Máx usa só o caixa (`simulation_engine.py:749-762`), a prévia só soma a garantia quando não há preço limite (`simulation_engine.py:872-879`) e o poder de compra da margem ignora a garantia solta.
- A compra com margem que recompra e abre posição nova confere tudo antes de aplicar a primeira parte: ou executa inteira, ou é recusada sem mexer em nada.
- A recompra limitada ou stop tira do caixa, ao entrar no livro, só o que a garantia não paga; a garantia continua presa à venda até a execução. Uma segunda recompra pendente da mesma venda conta só a garantia da parte que a primeira ainda não cobre.
- Se a venda acaba antes (recompra a mercado, encerrar, chamada à vista), a recompra pendente que contava com a garantia é cancelada, devolve o que reservou e o jogador é avisado; a que reservou o preço inteiro do caixa continua no livro.
- A compra limitada ou stop com margem de quem está vendido continua recusada: com margem e vendido, só a compra a mercado recompra e abre a posição nova de uma vez.

**Testes:** com o caixa zerado e a garantia em dinheiro e em renda fixa, a recompra limitada de metade e a de tudo são aceitas e executam; o Máx da compra com margem de quem está vendido em 200 é pelo menos 200; a compra com margem que passa do que a garantia cobre é recusada sem mudar a posição nem o caixa; a compra limitada de outro ativo continua olhando só o caixa.

### F372 · arquivado em 2026-12-09

*Kanban:* Correções da segunda conferência: reserva pendente e gestora · Correção · ✅ Concluído · atende N43, N4, N23, N33 · marco M24

**F372 — Correções da segunda conferência: reserva pendente e gestora.** Achados na conferência da 4.4, em 08/12/2026. Três consertos pequenos, cada um com o sintoma, como reproduzir, a causa e o conserto decidido.

- **Reserva da venda limitada pendente some ao sair e entrar.** Com uma venda limitada pendente da BBAS3, a quantidade reservada aparece na posição; o jogador sai e entra de novo, e a reserva volta zerada: as ações ficam livres para uma segunda venda (ou para o Emprestar) que, somada à pendente, passa do que ele tem. Reproduz: comprar BBAS3, lançar uma venda limitada acima do preço, sair e entrar com o mesmo jogador e ler a posição. Causa: sair da conta chama `clear_user_cache` (`backend/features/simulation/simulation.py:5693`), e a posição é remontada por `replay_positions` (`backend/features/variable_income/broker.py:64-99`), que refaz as operações executadas mas não a reserva que `reserve_limit_order` (`broker.py:401-438`) fez para as ordens pendentes. Conserto: ao remontar a posição, refazer a reserva das ações de cada venda limitada ou stop pendente do jogador, pela quantidade que falta executar. A reserva da compra já volta sozinha, porque é um lançamento de caixa gravado.
- **Estratégia da gestora sempre em "Prévia · ainda não salva".** Com os parâmetros já salvos, a página Estratégias operando a gestora continua oferecendo "Descartar" e "Salvar parâmetros". Reproduz: salvar a estratégia da gestora com o ativo ITUB4 e ler de volta: `GET /api/strategies?fund=true` lista só o parâmetro `asset`, mas o `PUT` gravou `{"asset": "ITUB4", "leverage": false, "target_debt": 20}`. Causa: `with_defaults` (`backend/features/strategy/catalog.py:78-99`) preenche também os parâmetros de alavancagem que `base_strategy.py:131-135` acrescenta, e o catálogo da gestora os tira (`catalog.py:66-70`); o front compara os dois (`sameValues`, `frontend/shared/lib/strategy-params.ts:137-147`, chamado em `frontend/features/strategies/components/strategy-detail.tsx:72-75`) e acha duas chaves a mais. Conserto: o servidor grava na estratégia da gestora só os parâmetros do catálogo dela.
- **Consignado na conta da gestora cai em "a simulação não respondeu".** Operando a gestora, Crédito → Novo empréstimo → "Consignado da sua profissão" mostra "Não deu para calcular a parcela", e "Calcular de novo" repete o erro. Reproduz: `GET /api/credit/payroll/quote` com o `X-Account` da gestora responde 409 "O consignado é da conta pessoal, não da gestora." (`_payroll_salary`, `simulation.py:2881`). Causa: a aba aparece em qualquer conta, e a tela trata todo erro da cotação como falha de conexão. Conserto: na conta da gestora fica só o empréstimo comum, e a recusa da cotação mostra a mensagem do servidor.

**Testes:** venda e compra limitadas pendentes, limpar o cache do jogador e remontar: a reserva continua igual e a segunda venda acima do livre é recusada; salvar a estratégia da gestora e ler de volta dá exatamente os parâmetros do catálogo dela, e a da conta pessoal mantém a alavancagem; e, na conta da gestora, Novo empréstimo mostra só o comum, e uma recusa 409 da cotação mostra o texto do servidor.

### F373 · arquivado em 2026-12-09

*Kanban:* Extrato repete ou some linha quando um pregão passa entre as páginas · Correção · ✅ Concluído · atende N3 · marco M24

**F373 — Extrato repete ou some linha quando um pregão passa entre as páginas.** Achado na conferência da 4.4, em 08/12/2026. Com a partida rodando, o jogador rola o extrato: quando entra um lançamento novo entre o carregamento de uma página e o da seguinte, a primeira linha da página nova repete a última da anterior (e a mesma data aparece repartida em dois blocos); se um lançamento sai do topo, uma linha some.

**Como reproduzir:** ler a primeira página do extrato, registrar um lançamento novo para o jogador e ler a segunda página com o mesmo tamanho: a linha que fechava a primeira página volta no começo da segunda.

**Causa:** a paginação é por deslocamento (`offset`): a consulta pula as N primeiras linhas da ordem do momento (`backend/core/repository/statement.py:243-248`, rota em `backend/routes/statement.py:60-67`), e o front pede a página seguinte pelo número dela (`pageParam` em `frontend/features/statement/hooks/queries/useStatement.ts:29-33`). Lançamento novo empurra tudo uma posição para baixo.

**Conserto decidido (corte no servidor):** a primeira página devolve o id do último lançamento gravado (`as_of_id`); as páginas seguintes pedem "até este id", e a consulta ignora o que entrou depois. Os lançamentos novos continuam anunciados pela barra "N lançamentos novos · Atualizar", e o Atualizar recomeça a lista com um corte novo.

**Testes:** primeira página, um lançamento novo e a segunda página: nenhuma linha repetida nem faltando, e a soma das duas páginas é a lista inteira de antes do lançamento novo.

### F374 · arquivado em 2026-12-09

*Kanban:* Correções do playtest: tela cheia, switch, ofertas, faixa do jornal, preço da cota e ⓘ · Correção · ✅ Concluído · atende N15, N19, N3 · marco M24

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

### F375 · arquivado em 2026-12-09

*Kanban:* Proventos e taxas da gestora sobre todas as cotas · Correção · ✅ Concluído · atende N41, N23 · marco M24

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

### F376 · arquivado em 2026-12-09

*Kanban:* Barra de filtros da lista de ações que não quebra linha · Melhoria · ✅ Concluído · atende N15 · marco M24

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

### F28 · arquivado em 2026-12-19

*Kanban:* Muitos futuros (Monte Carlo) · Feature · ✅ Concluído · atende N10 · decisões D7 · marco M25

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

### F93 · arquivado em 2026-12-19

*Kanban:* Rumores antecipados · Feature · ✅ Concluído · atende N31 · decisões D18 · marco M25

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

### F202 · arquivado em 2026-12-19

*Kanban:* Backtest que corre mais rápido que a partida comum · Performance · ✅ Concluído · atende N10 · decisões D8 · marco M25 · dependência de F347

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

### F279 · arquivado em 2026-12-19

*Kanban:* Estratégias automáticas novas e revisão das atuais · Feature · ✅ Concluído · atende N4, N8 · marco M25 · dependência de F396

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

### F358 · arquivado em 2026-12-19

*Kanban:* Varredura dos recálculos caros que podem virar cópia derivada · Spike · ✅ Concluído · atende N40 · decisões D24 · marco M25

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

### F359 · arquivado em 2026-12-19

*Kanban:* Fim da retrocompatibilidade na 5.0 · Manutenção · ✅ Concluído · decisões D25 · marco M25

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

### F360 · arquivado em 2026-12-19

*Kanban:* Banco redesenhado para a 5.0, sem migration da 4.4 · Manutenção · ✅ Concluído · atende N40, N10 · decisões D24, D25, D18 · marco M25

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

### F361 · arquivado em 2026-12-19

*Kanban:* Classificação da partida gravada a cada pregão · Performance · ✅ Concluído · atende N40 · decisões D24 · marco M25

**F361 — Classificação da partida gravada a cada pregão.** Serve N40; segue a D24. A lista de partidas salvas e a rota de uma partida descobrem o líder e a colocação de cada jogador montando o relatório Geral inteiro (`build_overview_report`, com todos os snapshots de todos os jogadores) só para tirar dele o ranking. A partida terminada grava esse resultado no fim. A ativa, rodando ou pausada, refaz a conta a cada chamada: ~6 s de servidor ocupado disputando com o motor. A tela de Estatísticas aberta no meio da partida pede a lista inteira em segundo plano só para saber se a partida é em equipes e se terminou (`statistics-report/shared.tsx` e `overview-tab.tsx`).

A classificação de um dia só precisa do último valor de cada jogador. Pela D24 ela vira cópia derivada: uma linha por partida com o líder, a colocação de cada jogador e o resultado da meta e do último de pé, gravada no mesmo flush dos snapshots e reconstruível a partir deles. A lista e a rota leem a linha, e o cálculo pelo relatório vira o reconstrutor da linha que falta. O resultado guardado por ponto de retomada se funde nela. As Estatísticas passam a pedir só a rota de uma partida.

**Como medir:** a lista com 40 partidas salvas e uma ativa pausada, e a rota de uma partida ativa, antes e depois; o dia do motor pelo `profile:match`, para a gravação da linha não pesar no pregão.

**Aceite:** a rota de uma partida e a lista com a partida ativa respondem em menos de 50 ms no servidor; a classificação lida bate com a reconstruída até o mesmo dia; o dia do motor não fica mais lento além do ruído.

### F365 · arquivado em 2026-12-19

*Kanban:* Enxugar o código do governo · Manutenção · ✅ Concluído · atende N34 · marco M25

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

### F377 · arquivado em 2026-12-19

*Kanban:* Correções do playtest de 11/12: diálogo do acordo da base, boleta e cor do Fundo Soberano · Correção · ✅ Concluído · atende N34, N15 · marco M25

**F377 — Correções do playtest de 11/12: diálogo do acordo da base, boleta e cor do Fundo Soberano.** Achados na partida de 11/12/2026, com a expansão Governo & Política ligada e o jogador operando pela conta do Fundo Soberano. Decidido em 11/12/2026:

- **Prazo do acordo invade a coluna ao lado:** no diálogo "O governo X propõe que o PL entre na base" (`frontend/features/government/components/deal-proposal-dialog.tsx:59-83`), os três números ficam em três colunas, e o Prazo tem como valor o texto "até o fim do mandato". O valor do `Kpi` é `font-mono whitespace-nowrap` (`frontend/shared/components/kpi.tsx:21`), então o texto não quebra e passa por cima do "21 → 38" da Base do governo. O Prazo mostra a data do fim do mandato (`term_end` do painel do governo, que o diálogo já carrega com `useGovernment`, no formato mês/ano de `displayMonthSlashYear`), e a nota embaixo diz "fim do mandato, a partir da sua resposta". Os três valores usam o `size="sm"` do `Kpi` no lugar do `text-lg` posto por fora, num `<span>` dentro do valor.
- **Fundo Soberano não compra cota de gestora:** o backend aceita ação e cota de gestora (`_ensure_sovereign_order`, `backend/features/simulation/simulation.py:1646-1648`), e o governo.md, o cartão do fundo e o aviso de troca de conta dizem que ele compra as duas. A boleta bloqueia a cota para qualquer conta que não seja a pessoal: `quotaOnFundAccount = quotaFund !== undefined && fund !== null` (`frontend/features/variable-income/components/order-ticket.tsx:92`), e o Fundo Soberano é uma conta com `fund_id` 0, não nula. O `canSubmit` (`frontend/features/variable-income/lib/order-ticket-reading.ts:150`) fica falso e a boleta mostra "Cota de gestora se compra na sua carteira pessoal." O bloqueio vale só para a carteira de gestora; com o Fundo Soberano ativo a cota se compra e se vende como uma ação, com o teto de 20%.
- **Máx do Fundo Soberano dá erro ao comprar:** o Máx calcula a quantidade só pelo caixa (`size_max_order`, `backend/features/simulation/simulation_engine.py:805-850`, e `max_quantity` da prévia, `simulation_engine.py:952-954`), e o teto de 20% das ações emitidas é conferido depois, no envio (`simulation.py:1654-1661`, com `fund_rules.room`, `backend/features/sovereign_fund/rules.py:27-29`). Com R$ 500 mi de caixa, ação a R$ 10 e 1 mi de ações emitidas, o Máx pede 50 mi e o teto aceita 200 mil, e a ordem volta com "O fundo não passa de 20% do que existe". Com o Fundo Soberano ativo, o Máx e o `max_quantity` da prévia são o menor entre o que o caixa paga e o que cabe no teto (o `room`, que já desconta a posição e as ordens de compra abertas), e a dica do Máx diz qual dos dois limitou.
- **IR estimado na venda do Fundo Soberano:** a prévia da venda mostra "IR estimado nessa venda" (`frontend/features/variable-income/components/order-tax-estimate.tsx`, a partir de `tax` calculado em `simulation_engine.py:1053-1056`), mas o fundo nunca paga esse IR: o DARF mensal (`_collect_income_tax`, `simulation.py:5925-5941`) só passa pelos participantes com apelido, humanos e bots, e a venda e o provento do fundo voltam brutos ao Tesouro (`backend/features/government/government_book.py:431-451`). O fundo é do governo, que é quem receberia o imposto, então ele é isento: a prévia da venda com o Fundo Soberano ativo vem com `tax` nulo e sem a régua da isenção, e a boleta não mostra o bloco do IR.
- **Fundo Soberano com a cor da gestora:** no menu "Operar com" o selo "FS" do Fundo Soberano é verde, a cor da expansão Gestoras, e não a da expansão Governo. O `FundMark` (`frontend/shared/components/fund-mark.tsx`) usa a cor de gestora quando `palette` fica de fora, e três lugares que mostram a conta ativa não passam a paleta: o menu (`frontend/layouts/partial/account-menu.tsx:46`, onde o item escolhido também usa a variante `fund`, com `bg-fund-soft`), o aviso de origem das boletas (`frontend/shared/components/account-origin-notice.tsx:13-14`, com `bg-fund-soft` no fundo) e o cabeçalho do Automático (`frontend/features/strategies/components/account-header.tsx:9`). A cor sai de `accountTone` (`frontend/shared/lib/active-account.ts:59-64`) nos três: o selo leva `palette="government"` e o fundo claro vira `bg-expansion-government-soft`; o `DropdownMenuItem` ganha a variante `government` no componente do design system, ao lado da `fund`.

**Testes:** com o Fundo Soberano ativo, a boleta de uma cota de gestora deixa enviar a compra e a ordem passa no backend; o Máx do fundo numa ação com teto menor que o caixa devolve a quantidade do teto e a compra é aceita; a prévia de venda do fundo vem sem IR; o diálogo do acordo mostra a data do fim do mandato no Prazo.

### F378 · arquivado em 2026-12-19

*Kanban:* Nome e ticker sorteados ao fundar uma estatal · Melhoria · ✅ Concluído · atende N34, N15 · marco M25

**F378 — Nome e ticker sorteados ao fundar uma estatal.** Pedido no playtest de 11/12/2026: o diálogo "Fundar uma estatal" (`frontend/features/government/components/state-companies/found-state-company-dialog.tsx:80-83`) abre com nome e ticker vazios, e o presidente digita os dois a cada fundação. Os bots já ganham nome sorteado de uma lista da estratégia (`bot_names`, entregue pelo catálogo em `backend/features/strategy/catalog.py:58` e sorteado por `drawBotName`, `frontend/shared/lib/bot-names.ts`).

Decidido em 11/12/2026:

- **A lista mora com a alavanca:** cada alavanca (Combustíveis, Energia, Banco) tem uma lista de pares nome e ticker fictícios, no tom de estatal brasileira ("Combustíveis do Brasil" · CBRS3, "Centrais Elétricas do Norte" · ELNO3, "Banco Federal de Fomento" · BFFO3), com uns dez pares por alavanca. O backend entrega no `StateLeverRuleDTO` das regras do painel (`backend/core/dto/state_company.py:181-189`) só os pares ainda livres na partida: o nome e o ticker que nenhuma estatal e nenhum ativo da partida usam.
- **O diálogo abre preenchido:** nome e ticker vêm sorteados da alavanca escolhida. Ao trocar a alavanca, um nome que ainda é o sorteado é trocado por um da nova alavanca; um nome digitado fica. Ao lado do nome, um botão de dado sorteia outro par. Os campos continuam editáveis, com a mesma validação de hoje.
- **Lista esgotada:** sem par livre na alavanca, os campos abrem vazios, como hoje.

**Testes:** o sorteio só devolve par livre na partida; trocar a alavanca troca o nome sorteado e mantém o digitado; o dado troca o par.

### F379 · arquivado em 2026-12-19

*Kanban:* Ordem OCO: saída programada com alvo e proteção · Feature · ✅ Concluído · atende N43 · marco M25 · dependência de F380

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

### F381 · arquivado em 2026-12-19

*Kanban:* Projeção do orçamento do governo sem refazer as estatais desde a fundação · Performance · ✅ Concluído · atende N40 · marco M25

**F381 — Projeção do orçamento do governo sem refazer as estatais desde a fundação.** Serve N40. `StateCompanyBook.fair_value_after` (`backend/features/state_companies/book.py`) anda mês a mês desde a fundação da estatal a cada chamada, e a projeção do orçamento (`BudgetCourse.project`, em `backend/features/government/budget.py`) a chama por mês projetado e por estatal: ~300 mil `add_months` numa prévia. Passam por ela a prévia de medida, o orçamento, a prévia e a proposta de acordo, a SELIC, o aporte do Fundo Soberano e a fundação de estatal; no motor, a abertura e o fechamento do pregão das estatais (6% do pregão).

**Medido em 11/12** (partida do playtest em 2032, perfil das rotas ligado, que infla os tempos em ~2,2 vezes): de 1 a 5 s por chamada, todas sob o lock da partida. A janela de nova medida (`new-measure-dialog.tsx`) pede uma prévia por tecla, sem esperar o jogador parar de digitar: 25 prévias seguidas formaram uma fila de 38 s que travou o pregão e todas as telas, com a partida pausada.

**Plano:** (1) o caminho do valor justo de cada estatal guardado por mês fechado, já que o mês fechado depende só dos campos fixos da empresa, do PIB e do histórico de ordens das estatais, gravado na virada do mês; cada chamada estende o caminho guardado em vez de refazê-lo, e o caminho de uma estatal é refeito quando o histórico de ordens dela muda. (2) A prévia de medida espera ~300 ms sem digitação antes de pedir ao servidor. (3) A mesma memória em `_policy_price_factor`, que anda desde a primeira ordem da estatal importada.

**Como medir:** prévia de medida, orçamento e prévia de acordo na partida do playtest, servidor sem o perfil das rotas, 5 rodadas cada; o pregão pelo `profile:match`. Para conferir que nada mudou: orçamento projetado e valor justo de cada estatal iguais antes e depois.

**Aceite:** cada uma dessas rotas responde em menos de 100 ms no servidor; digitar um valor na medida dispara uma prévia só; orçamento e preço das estatais iguais centavo por centavo.

### F382 · arquivado em 2026-12-19

*Kanban:* Fator de impacto guardado por dia na janela de preços das estratégias · Performance · ✅ Concluído · atende N40, N10 · marco M25

**F382 — Fator de impacto guardado por dia na janela de preços das estratégias.** Serve N40 e N10. `PriceHistory.window` (`backend/features/strategy/price_history.py`) passa a janela inteira para `PriceImpact.factors_on`, que recalcula `_market` (o impacto do book, o fator da economia e o efeito setorial do governo, `sector_boost_on`) para cada dia da janela, a cada chamada, sem guardar nada.

**Medido em 11/12** (perfil do motor, 43 pregões, 12 jogadores e 11 bots): 1.773 janelas fizeram 301 mil cálculos de `_market`, 19% do pregão. O fator de um dia passado só depende de fluxos anteriores a ele (`_factor_on` corta com `bisect_left`), e o fim de um acordo não muda o histórico de preços.

**Plano:** (1) primeiro, o `profile:match` passa a conferir que o resultado não mudou, e as otimizações seguintes do motor usam a mesma conferência: `--seed` fixa a semente do rascunho, e ao fim ele imprime o patrimônio de cada participante e uma impressão digital (hash) das ordens de cada pregão. Assim, o código antigo e o novo rodam lado a lado com a mesma semente e comparam a saída. (2) O fator guardado por (ação, dia) na `PriceImpact`, preenchido uma vez; o dia corrente segue calculado a cada pregão. Antes, confirmar por teste que nenhum evento (acordo, medida, estatal fundada) reescreve o fator de um dia passado. O backtest roda o mesmo motor e ganha o mesmo.

**Como medir:** `profile:match --days 1000 --seed` fixa, 3 rodadas sem o perfil para o tempo e uma com `--profile` para a proporção, no código antigo e no novo; o backtest de 10 anos com 5 bots e semente fixa.

**Aceite:** `_market` roda no máximo uma vez por ação e dia; a etapa "Bots e estratégias" cai pelo menos 30% no `profile:match`; com a mesma semente, o patrimônio de cada participante e a impressão digital das ordens saem iguais aos do código antigo, no `profile:match` e no backtest.

### F383 · arquivado em 2026-12-19

*Kanban:* Imposto da carteira sem reler o histórico inteiro a cada pregão · Performance · ✅ Concluído · atende N40 · decisões D24 · marco M25

**F383 — Imposto da carteira sem reler o histórico inteiro a cada pregão.** Serve N40; segue a D24. `SimulationEngine.get_portfolio` roda `assess_income_tax`, que lê todos os eventos de patrimônio do jogador desde o começo da partida (`PortfolioRepository.get_equity_events`, sem limite de data) e refaz o day trade e o prejuízo a compensar mês a mês. O pregão publica a carteira de cada jogador com a tela aberta e o painel do governo monta a do presidente, então a conta cresce com a duração da partida.

**Medido em 11/12** (perfil do motor, 43 pregões): 86 carteiras custaram 16% do pregão.

**Plano:** pela D24, o resultado de cada mês fechado (prejuízo a compensar, day trade apurado, imposto devido) vira cópia derivada guardada no motor, refeita dos eventos na retomada, como já são as posições; a avaliação lê só os eventos do mês corrente. A prévia de venda usa o mesmo caminho.

**Como medir:** `profile:match` de 200 pregões no começo e no fim de uma partida de 5 anos, para ver que o custo não cresce; o imposto de todos os meses da partida de teste comparado antes e depois.

**Aceite:** imposto devido e prejuízo acumulado iguais aos de hoje em todos os meses; o tempo da carteira no pregão não cresce com os meses da partida.

### F384 · arquivado em 2026-12-19

*Kanban:* Participantes da partida guardados no motor · Performance · ✅ Concluído · atende N40 · marco M25

**F384 — Participantes da partida guardados no motor.** Serve N40. `PlayerRepository.participants` consulta o banco a cada chamada; `Simulation._client_of_player` a chama para achar um id, e `FundBook.audience_of` a chama uma vez por operador de gestora a cada aviso. `_participants` só usa a lista guardada dentro da rodada de publicação.

**Medido em 11/12** (perfil do motor, 43 pregões): 705 consultas, 5% do pregão.

**Plano:** a lista mora no `Simulation`, refeita nos pontos que mudam participante (entrada, saída, remoção e troca de apelido); `_client_of_player` vira consulta a um dicionário.

**Como medir:** consultas por pregão no modo debug e `profile:match` de 200 pregões, antes e depois.

**Aceite:** nenhuma consulta de participantes num pregão sem entrada ou saída de jogador; os avisos chegam aos mesmos destinatários (testes do websocket).

### F385 · arquivado em 2026-12-19

*Kanban:* Indicadores das estratégias atualizados um dia por vez · Performance · ✅ Concluído · atende N40, N10 · marco M25

**F385 — Indicadores das estratégias atualizados um dia por vez.** Serve N40 e N10. As estratégias de médias móveis, IFR e rompimento por volume montam séries do pandas com a janela inteira a cada pregão (`_crossings` em `moving_average.py` e `rsi.py`, `rsi` em `technical_analysis/indicators.py`).

**Medido:** ~13% do pregão da partida em 11/12 (perfil do motor, 11 bots) e 37% do dia do backtest em 09/12 (~93 séries por pregão).

**Plano:** estado por (bot, ativo) atualizado com o candle do dia: soma deslizante para as médias e as médias de Wilder para o IFR; a série inteira só na primeira chamada e na retomada. O risco é o arredondamento: uma diferença na casa decimal pode inverter um cruzamento, então a conta incremental reproduz a ordem das operações da série do pandas.

**Como medir:** o backtest de 10 anos com 5 bots e semente fixa, 3 rodadas, com as ordens de cada pregão comparadas; `profile:match` de 200 pregões.

**Aceite:** as mesmas ordens em todos os pregões e o mesmo patrimônio final de cada bot, centavo por centavo; a etapa "Bots e estratégias" do backtest cai pela metade.

### F387 · arquivado em 2026-12-19

*Kanban:* Extrato que abre rápido em carteira grande · Performance · ✅ Concluído · atende N40 · marco M25

**F387 — Extrato que abre rápido em carteira grande.** Serve N40. A página do extrato calcula o saldo de cada linha juntando as linhas agrupadas com o extrato inteiro pela chave do grupo (`_rows` em `backend/core/repository/statement.py`). O Postgres estima 46 linhas de cada lado e escolhe o laço aninhado, que compara cada linha com todas as outras: o custo cresce com o quadrado do número de lançamentos. O total do rodapé paga o mesmo join, sem precisar do saldo.

**Medido em 13/12** no banco de teste, tempo de execução no Postgres (EXPLAIN ANALYZE), na maior carteira (15.896 lançamentos): a primeira página leva 15 s, com 252 milhões de comparações descartadas, e o total mais 14 s. Com o filtro "entradas", a página leva 9,5 s. As duas leituras do extrato que o join junta custam de 20 a 40 ms cada.

**A reescrita:** o total conta as linhas sem o saldo; sem filtro, o saldo sai na mesma passada das linhas, como soma corrida; com filtro, a página corta as 50 linhas antes de juntar o saldo do extrato inteiro. Testada à mão, a saída bateu linha a linha com a de hoje (primeira página, página 10, filtro "entradas" e total), com 56 ms a página sem filtro, 115 ms com filtro e 24 ms o total.

**Aceite:** na maior carteira do banco de teste, a página de 50 linhas mais o total abaixo de 500 ms no Postgres, sem filtro, com o filtro "entradas" e na página 10, com as linhas iguais às da consulta de hoje.

### F388 · arquivado em 2026-12-19

*Kanban:* Rodada de muitos futuros mais rápida, na tela e no script · Performance · ✅ Concluído · atende N10 · decisões D7, D8 · marco M25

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

### F389 · arquivado em 2026-12-19

*Kanban:* Taxa longa do Tesouro ancorada num juro real de longo prazo · Melhoria · ✅ Concluído · atende N12 · marco M25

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

### F390 · arquivado em 2026-12-19

*Kanban:* Futuro da rodada lido da memória e os gargalos que sobraram · Performance · ✅ Concluído · atende N10 · decisões D7, D8 · marco M25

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

### F391 · arquivado em 2026-12-19

*Kanban:* Futuro gerado com metade da vantagem de cada ativo sobre os pares · Melhoria · ✅ Concluído · atende N4, N8 · decisões D26 · marco M25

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

### F392 · arquivado em 2026-12-19

*Kanban:* Importar várias ações de uma vez pela Central de dados · Melhoria · ✅ Concluído · atende N8 · marco M25

**F392 — Importar várias ações de uma vez pela Central de dados.** Serve N8. Hoje o campo do ticker importa uma ação por vez, e cada uma é uma chamada ao yfinance. Importar 30 ações para dar variedade aos futuros pede 30 idas.

**Plano.**
- O campo do ticker (`add-asset-panel.tsx`) aceita vários tickers separados por vírgula. Com mais de um, a importação vai pela rota de lote (`/api/import-assets/yfinance/batch`), que já baixa tudo numa chamada só ao yfinance (`update_from_yfinance_batch`).
- A rota de lote passa a devolver o resultado de cada ticker em vez de 204: importado (com a cobertura), não encontrado ou falhou (com o motivo), e a sugestão de setor e segmento de cada um importado.
- A tela mostra a lista do resultado: os importados ganham a linha de classificar (`classify-row.tsx`) com a sugestão já preenchida; os não encontrados aparecem com o ticker, para corrigir e tentar de novo.
- O aviso de mudança da base sai uma vez, no fim do lote.
- `pnpm openapi` depois da rota.

**Aceite:** importar "BBDC4, WEGE3, XXXX9" traz as duas primeiras com setor sugerido e diz que a XXXX9 não foi encontrada, numa chamada só ao yfinance.

### F393 · arquivado em 2026-12-19

*Kanban:* Ordem OCO para recomprar a venda a descoberto · Feature · ✅ Concluído · atende N43 · marco M25

**F393 — Ordem OCO na recompra da venda a descoberto.** A boleta oferece "Alvo e proteção" também para quem está vendido a descoberto, com os lados invertidos: o alvo recompra mais barato, se o preço cair até ele, e a proteção recompra a mercado, se o preço subir até ela. O backend já aceita o par na recompra; falta a tela: a opção no tipo da ordem com a quantidade vendida, a escada com o alvo embaixo e a proteção em cima, os desfechos sobre o preço da venda e a entrada do par em "Suas ordens".

**Decidido em 15/12/2026.** A proteção fica do lado de cá do preço de chamada: no vendido, abaixo da chamada; na compra com margem, acima dela. Do outro lado, o encerramento forçado chega antes e a proteção nunca dispara, então o campo acusa o erro e o servidor recusa o par. Depois de abrir uma venda a descoberto, a boleta mostra "Vendeu N … a R$ …" com o botão "Programar saída", que abre a recompra já em Alvo e proteção com a quantidade vendida que ainda não tem recompra aberta.

### F394 · arquivado em 2026-12-19

*Kanban:* Linhas das ordens pendentes no gráfico do ativo · Feature · ✅ Concluído · atende N43 · marco M25

**F394 — Ordens pendentes desenhadas no gráfico.** O gráfico do ativo desenha o preço de cada ordem pendente do jogador como uma linha tracejada com rótulo: a limitada, o disparo do stop e as duas pernas da OCO (alvo e proteção). A linha some quando a ordem executa ou é cancelada.

**Decidido em 15/12/2026.** Junto das ordens, uma linha neutra do preço médio da posição, quando há posição, e a do preço de chamada da operação alavancada (venda a descoberto ou compra com margem), o preço em que a posição é encerrada à força. As linhas são só de leitura: cancelar e mudar continuam em "Suas ordens".

**Desenho decidido em 15/12/2026**, pela impeccable (variante "Faixas e resultado"; HTML local em `.claude/trabalho/desenho-linhas-grafico/index.html`, modo foto `index.html?v=2&foto=1&estado=comprado`, com os estados `vendido`, `margem`, `varias`, `fora` e `oculto`; notas em `entrega.md` na mesma pasta):

- Uma camada nova "Ordens e posição" entra na fileira de "Padrões de vela" e "Indicadores", com o mesmo gatilho de camada (ícone, nome, contagem de linhas e seta). O popover tem o interruptor "Mostrar no gráfico", a lista das linhas (cor, nome, preço e distância em % do preço de hoje) e o rodapé dizendo que cancelar e mudar ficam em "Suas ordens".
- Cada linha tem a etiqueta do preço no eixo, na cor dela: alvo em verde tracejado, proteção em vermelho tracejado, limitada e stop avulsos em cinza tracejado, preço médio em cinza contínuo e chamada de margem em âmbar pontilhado.
- À esquerda, cada linha ganha uma etiqueta com o nome, o que a ordem faz e o resultado em R$ se ela executar ("Alvo · vende 300 · +R$ 345,00", "Proteção · recompra 200 · −R$ 120,00"); o preço médio mostra a quantidade e a chamada diz "encerra a posição à força". Etiquetas que se sobrepõem empilham, com um conector até a linha delas.
- Com posição e OCO, uma faixa verde clara vai do preço médio ao alvo e uma vermelha clara do preço médio à proteção. Além da chamada de margem, a área fica hachurada em âmbar.
- A escala cobre o preço e as linhas até 15% do preço de hoje. Uma linha mais distante fica presa na borda de cima ou de baixo, com ▲/▼, o preço e a distância em %, sem esticar a escala.

### F398 · arquivado em 2026-12-19

*Kanban:* Chamada de margem zera a operação inteira · Correção · ✅ Concluído · marco M25

**F398 — Chamada de margem zera a operação inteira.** Achado no playtest de 18/12/2026, na venda a descoberto e na compra com margem: a chamada estava em R$ 220, o preço bateu nela, a posição não zerou, a chamada pulou para R$ 720 e o gatilho voltou a disparar a cada pregão, com o caixa ficando cada vez mais negativo. A causa é a regra atual, não um erro de conta: na abertura do dia seguinte à chamada, `_enforce_margin_calls` (`backend/features/simulation/simulation.py:6009-6038`) chama `LeverageDesk.restore` (`backend/features/variable_income/leverage.py:746-771`), que primeiro trava o caixa livre e a renda fixa de liquidez diária como garantia (na venda a descoberto, garantia maior empurra a chamada para cima, `_call_price`, `leverage.py:297-307`) e depois corta só a quantidade que devolve a parte do jogador a 50%. Com o preço seguindo contra, a chamada dispara de novo. Decidido em 18/12/2026:

- A chamada fecha a operação alavancada inteira. Na abertura do pregão seguinte ao aviso, se a parte do jogador continua abaixo de 30%, `broker.force_close` recebe a quantidade toda (`abs(position.size)`), no preço do dia, e nada do caixa livre nem da renda fixa livre é travado. O `restore` some do motor com o `OPENING_SHARE` usado só por ele; o aviso do dia da chamada continua (`deadline` e a linha da chamada no gráfico), e até a abertura o jogador pode reduzir ou fechar por conta própria.
- O `restore` do `PositionLeverageDTO` e o texto que pede "recompor até 50%" saem do cartão da posição (`frontend/features/variable-income/components/position-card.tsx:159-169`) e do aviso (`frontend/shared/lib/margin-call-toast.ts:17-36`); o aviso do dia diz que a operação fecha inteira na abertura se o preço não voltar, e o do fechamento diz quanto a operação rendeu ou perdeu.
- Vale para humanos e bots, e o Como jogar da alavancagem passa a descrever a regra nova.

**Testes:** venda a descoberto que bate na chamada fecha inteira na abertura seguinte, sem travar o caixa livre; idem para a compra com margem; operação que volta acima de 30% antes da abertura não fecha; depois do fechamento não sobra estado alavancado nem chamada nova.

### F399 · arquivado em 2026-12-19

*Kanban:* Correções do playtest de 18/12: telas dos futuros, lote de bots, sala e Central de dados · Correção · ✅ Concluído · marco M25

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

### F400 · arquivado em 2026-12-19

*Kanban:* Cinco níveis de dificuldade para os presets dos bots · Melhoria · ✅ Concluído · marco M25

**F400 — Cinco níveis de dificuldade para os presets dos bots.** Pedido no playtest de 18/12/2026: graduar melhor a dificuldade, com níveis acima do Difícil. Hoje são três (`StrategyPresetLevel`, `backend/core/enum/__init__.py:942-947`), com cortes pela razão contra o 100% CDI em `backend/features/strategy/presets.py:40-41` e `:69-76` (Fácil abaixo de nota 10, Médio até 15, Difícil de 15 para cima), e a nota mais alta medida é 18. Decidido em 18/12/2026:

- Cinco níveis: Fácil (nota abaixo de 10), Médio (10 a 13), Difícil (13 a 16), Muito difícil (16 a 20) e Lendário (20 para cima). O Lendário fica vazio até existir preset que chegue lá; no sorteio pelo nível ele aparece desabilitado, com a dica de que nenhum preset chega a nota 20 ainda.
- O enum, os cortes, os rótulos (`frontend/shared/lib/strategy-presets.ts:5-12`) e as cores do selo (`frontend/shared/components/preset-level-badge.tsx:5`) ganham os dois níveis novos: verde, amarelo, vermelho, vermelho escuro e quase preto, com os tokens no design system.
- O Como jogar dos bots lista os cinco níveis com as notas.

**Testes:** o nível de cada preset sai dos cortes novos, inclusive nas bordas 13, 16 e 20; o sorteio pelo nível Lendário não sorteia nada.

### F401 · arquivado em 2026-12-19

*Kanban:* Escolha de nível e nota dos bots redesenhada · Melhoria · ✅ Concluído · marco M25

**F401 — Escolha de nível e nota dos bots redesenhada.** Pedido no playtest de 18/12/2026, com três queixas: o preset de cada bot se escolhe num combobox (`frontend/shared/components/preset-picker.tsx:19-47`), e o jogador esperava um seletor por nível, como o do lote; o sorteio "Pela nota" são dois campos de número (`frontend/shared/components/preset-draw-field.tsx:59-80`), sem escala nem os cortes de nível; e a sala não mostra o nível dos bots (`frontend/features/lobby/components/lobby-player-list.tsx:126-170`), que não guardam o preset (`RoomBotDTO`, `backend/core/dto/bot.py:5-12`; o preset se reconhece pelos parâmetros, `matchingPreset`, `frontend/shared/lib/strategy-presets.ts:22-33`).

Decidido em 18/12/2026, a partir do desenho da impeccable (crítica da tela de hoje e duas variantes num HTML local). Entra a variante dos segmentos, com a sala da outra variante:

- **Diálogo do bot:** a Configuração sobe para logo depois da prévia, e a prévia ganha o selo do nível. A escolha vira o mesmo controle segmentado do lote, ocupando a largura toda, com um segmento por nível (ponto na cor do nível e quantas configurações a estratégia tem nele); nível sem nenhuma fica desligado. Abaixo, um cartão de rádio por configuração do nível escolhido, com o nome, "Nota 17,6" e "entre 14,5 e 20,1". Bot com parâmetros mexidos fica sem segmento marcado e mostra "Personalizado".
- **Sorteio pela nota:** faixa de 0 a 25 com o fundo nas cores dos cinco níveis, claras fora do intervalo e fortes dentro; um contorno escuro de 2 px marca o intervalo no lugar da barra azul, com alças brancas nas pontas, e arrastar o meio leva o intervalo inteiro. Em cima da faixa, uma bolinha por configuração mostra onde elas ficam (colorida dentro do intervalo); embaixo, os cortes 0, 10, 13, 16, 20 e 25 com os nomes dos níveis, e os números digitáveis. Sem nenhuma configuração no intervalo, a mensagem diz a mais alta ("Nenhuma configuração tem nota entre 20,0 e 25,0. A mais alta é Comprar e segurar · Melhor por setor, com 18,0.") e o botão fica desligado.
- **"Pelo nível | Pela nota"** ocupa a largura toda.
- **Sala:** cada bot mostra "Estratégia · Configuração", e o selo do nível fica numa coluna à direita, alinhado entre os bots, para o nome longo não cortar o selo. Bot personalizado diz "· Personalizado" e não tem selo. O cabeçalho do card fica como hoje, sem resumo por nível.
- **Nota com uma casa decimal** em todo lugar que mostra a nota de configuração.
- **Design system:** o `ToggleGroupItem` do segmentado ganha `leading` (o ponto de cor) e `count`; nasce o `PresetOption` (cartão de rádio com a nota à direita); o `RangeSlider` ganha `variant="outline"` e o fundo por segmentos (`segments`).

**Testes:** o segmento sem configuração fica desligado; a sala mostra o selo do preset reconhecido e "Personalizado" sem selo; a faixa vazia desliga o botão e cita a configuração mais alta.

### F402 · arquivado em 2026-12-19

*Kanban:* Resultado parcial enquanto a rodada de futuros roda · Melhoria · ✅ Concluído · marco M25

**F402 — Resultado parcial enquanto a rodada de futuros roda.** Pedido no playtest de 18/12/2026: durante a rodada só aparece a barra de progresso, e o backtest comum já mostra o resultado enquanto corre. Hoje o serviço recebe o resultado de cada futuro pronto (`finished`, `backend/features/backtest/monte_carlo_service.py:41-44`) e avisa só o progresso (`monte_carlo_progress`, lido por `frontend/features/backtest/hooks/queries/useMonteCarloStatus.ts:16-21`); o consolidado sai no fim, por `consolidate` (`backend/features/backtest/monte_carlo.py:472`). Plano:

- A cada futuro pronto, o serviço refaz o consolidado com os futuros prontos (o mesmo `consolidate`, sobre a lista parcial) e o aviso do progresso o carrega; o front aplica no cache com `setQueryData`, no molde do websocket do projeto. Com muitos futuros prontos de uma vez, o aviso sai no máximo a cada segundo.
- A tela da rodada (`frontend/features/backtest/pages/futures-running.tsx`) mostra a tabela do consolidado (`RunTable`) embaixo da barra, com o título "Parcial: 12 de 100 futuros" e a nota de que os números mudam até o fim. O aviso "O consolidado só aparece com todos os futuros prontos" sai.
- Com menos de 3 futuros prontos a tabela espera, porque pior, do meio e melhor futuro ainda não existem.

**Testes:** o consolidado parcial com 5 de 10 futuros é igual ao `consolidate` desses 5; o aviso do progresso leva o parcial.

### F403 · arquivado em 2026-12-19

*Kanban:* Rodar de novo uma rodada de futuros e cancelar sem perder a configuração · Melhoria · ✅ Concluído · marco M25

**F403 — Rodar de novo uma rodada de futuros e cancelar sem perder a configuração.** Pedido no playtest de 18/12/2026: cancelar a rodada volta ao formulário vazio, e rodar a mesma configuração mudando um parâmetro exige montar tudo de novo. Hoje o formulário nasce do backtest mais recente (`frontend/features/backtest/lib/form.ts:60-100`, com o `setup` de `useBacktestSetup`), a configuração da rodada vive só em memória no `_Round` (`backend/features/backtest/monte_carlo_service.py:31-38`) e o cancelar navega para o formulário recriado (`frontend/features/backtest/pages/futures-running.tsx:22-31`). O cartão da rodada salva tem "Ver o consolidado", que abre a tabela no próprio cartão, e "Abrir", que leva a `/backtest/futures/:id` (`frontend/features/backtest/pages/futures-run.tsx`) com a mesma tabela (`frontend/features/backtest/components/run-card.tsx:37-50`). Decidido em 18/12/2026:

- O cartão da rodada salva fica com "Ver o consolidado", "Rodar de novo com esta configuração" e "Apagar". A página `/backtest/futures/:id`, a rota e o "Abrir" saem.
- "Rodar de novo" abre o formulário de futuros preenchido com a configuração guardada da rodada: estratégias e parâmetros, anos, quantos futuros, quais futuros, saldo, aporte e impacto de preço. O formulário recebe os valores já resolvidos do pai, como o `?from=` do backtest por período (`frontend/features/backtest/pages/backtest-new.tsx:28`).
- Cancelar volta ao formulário preenchido com a configuração da rodada cancelada: o servidor guarda a configuração da última rodada iniciada na sala, salva ou cancelada, e o formulário de futuros abre com ela.

**Testes:** a rodada salva devolve a configuração completa; depois de cancelar, o formulário de futuros recebe a configuração da rodada cancelada.

### F404 · arquivado em 2026-12-19

*Kanban:* Quantos processos a rodada de futuros usa, com a estimativa de memória · Melhoria · ✅ Concluído · marco M25

**F404 — Quantos processos a rodada de futuros usa, com a estimativa de memória.** Pedido no playtest de 18/12/2026: a rodada usa no máximo 6 processos em qualquer computador. Hoje `round_processes` (`backend/features/backtest/monte_carlo.py:248-251`) usa o menor entre 6 (`MAX_ROUND_PROCESSES`, `:75`), os núcleos menos 2 (`SPARE_CORES`, `:76`) e o número de futuros; cada processo joga um futuro inteiro, com todas as estratégias, e pega o próximo ao terminar (`_run_in_processes`, `:311-352`). O comentário de `:72-74` diz que, de 6 em diante, banco e memória limitam mais que os núcleos. Plano:

- Medir a memória de um processo de rodada (pico do RSS, o quanto de RAM o processo ocupa) jogando um futuro, variando anos e número de estratégias, e o tempo da rodada com 4, 6, 8, 12 e 16 processos na máquina de desenvolvimento, para conferir se o teto de 6 ainda vale. A medição vira uma fórmula simples de memória por processo (base mais uma parte por estratégia e por ano) gravada como constantes.
- O cartão "Futuros e dinheiro" ganha o campo "Processos em paralelo": "Automático" (a regra de hoje, como padrão) ou um número de 1 até os núcleos da máquina. Ao lado, a estimativa "~2,4 GB de memória com 6 processos" e a memória total do computador; acima de 80% da memória, o campo avisa que o computador pode travar.
- A dica ⓘ explica que cada processo joga um futuro por vez, que mais processos terminam antes até o limite do banco e dos núcleos, e que a memória sobe com cada processo.

**Aceite:** a estimativa fica a menos de 25% do pico medido em rodadas de 5 e 20 anos com 1 e 6 estratégias.

### F405 · arquivado em 2026-12-19

*Kanban:* Itens da Vida real recolhidos nas regras da partida · Melhoria · ✅ Concluído · marco M25

**F405 — Itens da Vida real recolhidos nas regras da partida.** Pedido no playtest de 18/12/2026: as regras da partida ficam compridas, porque cada família da Vida real (Despesas com 12 itens, Renda e emprego com 2, Eventos bons com 7) mostra a frequência e, embaixo, a lista inteira de itens com o "Sortear" e o "× despesa" (`frontend/features/lobby/components/life-events-editor.tsx:50-129`). No uso comum, só a frequência (Desligado, Raro, Normal, Frequente) importa. Plano: cada família mostra a frequência e um "Ajustar cada item (12)" recolhido; aberto, a lista é a de hoje. A família com item mudado do padrão abre já expandida e o resumo diz quantos itens mudaram ("3 itens ajustados").

**Testes:** a família com item fora do padrão abre expandida.

### F406 · arquivado em 2026-12-19

*Kanban:* Busca na aba Ativos e códigos do lote em pílulas · Melhoria · ✅ Concluído · marco M25

**F406 — Busca na aba Ativos e códigos do lote em pílulas.** Pedido no playtest de 18/12/2026, em duas partes. A aba Ativos da Central de dados é uma tabela plana, só com o filtro "Todas / Precisam de atenção" (`frontend/features/import-assets/components/assets-table.tsx:87-95`), e a ação recém-importada some no meio da lista. E no campo de importar várias ações (`frontend/features/import-assets/components/add-asset-panel.tsx:167-180`) a sugestão de nome só aparece para o primeiro código: ela se desliga quando o texto tem vírgula (`:176`) e usa o texto inteiro (`frontend/features/import-assets/components/ticker-combobox.tsx:23`). Plano:

- Um campo "Buscar por código ou nome" na barra da tabela, à esquerda do filtro, que filtra por código, nome e setor enquanto se digita, junto com o filtro de atenção; o contador do filtro mostra o resultado da busca.
- No campo do lote, cada código fechado com vírgula ou Enter vira uma pílula com o nome da empresa e um × para tirar; o código que a busca de tickers não reconhece fica com a pílula de aviso. A sugestão vale para o código que está sendo digitado. As pílulas usam o `Badge` do design system.

**Testes:** a busca filtra por código e por nome; o campo do lote separa as pílulas e sugere para o último código.

### F407 · arquivado em 2026-12-19

*Kanban:* Alvo e proteção em porcentagem sobre o preço médio · Melhoria · ✅ Concluído · marco M25

**F407 — Alvo e proteção em porcentagem sobre o preço médio.** Pedido no playtest de 18/12/2026: o alvo e a proteção da saída programada se digitam em reais (`frontend/features/variable-income/components/order-exit-fields.tsx:11-51`), e num ativo como o Bitcoin isso é digitar "205.000" e calcular de cabeça o preço que dá 2%. A distância "+x,x% de hoje" (`frontend/features/variable-income/lib/order-exit.ts:69-72`) é só leitura. Decidido em 18/12/2026:

- Cada campo ganha o seletor R$ | % dentro dele, à direita. Em %, o alvo é "+2%" e a proteção "−2%" sobre o preço médio da posição; embaixo aparece o preço em reais ("+2% = R$ 102,00") e o resultado bruto da saída ("lucro de R$ 40,00 sobre o custo, antes de corretagem e IR"). A troca de modo converte o valor já digitado.
- A dica ⓘ diz que +2% é 2% de lucro sobre o que se pagou e que a proteção vira ordem a mercado ao ser tocada, então o preço pode sair pior se o ativo abrir abaixo dela.
- O que vai ao servidor continua sendo o preço em reais; o modo é só da boleta, lembrado por jogador no navegador.

**Testes:** a conversão de % para preço e de volta, nos dois lados (venda e recompra da venda a descoberto).

### F408 · arquivado em 2026-12-19

*Kanban:* Comprar ou vender a descoberto já com alvo e proteção · Feature · ✅ Concluído · marco M25

**F408 — Comprar ou vender a descoberto já com alvo e proteção.** Pedido no playtest de 18/12/2026: programar a saída exige ter a posição antes, porque o "Alvo e proteção" só aparece com ações livres ou venda a descoberto sem recompra (`ocoAvailable`, `frontend/features/variable-income/components/order-ticket.tsx:147-148`), e o backend exige a posição (`ensure_exit_position`, `backend/features/variable_income/broker.py:460-486`). Logo depois da compra a boleta oferece "programar a saída" (`order-ticket.tsx:379-395`), mas é um segundo passo. Decidido em 18/12/2026:

- A boleta de compra (e a de venda a descoberto) ganha "Com alvo e proteção", com os mesmos campos da saída programada, em R$ ou % sobre o preço da compra.
- A ordem de entrada leva a saída junto: quando executa, o par OCO nasce com a quantidade executada e os preços em reais, pelo mesmo caminho de `create_exit_pair` (`backend/features/simulation/simulation.py:1003-1010`). Execução parcial arma o par com o que executou e o aumenta a cada parte; entrada cancelada ou vencida não arma nada. Em %, a base é o preço médio da execução.
- "Suas ordens" mostra a entrada com a saída anexada, e cancelar a entrada cancela a saída que ainda não nasceu.
- Bots não usam a saída junto.

**Testes:** compra com saída anexada que executa arma o par com a quantidade executada; execução parcial arma e aumenta o par; entrada cancelada não arma nada; a mesma regra na venda a descoberto.

### F409 · arquivado em 2026-12-19

*Kanban:* Alíquotas e valores com limite nas medidas do governo por slider · Melhoria · ✅ Concluído · marco M25

**F409 — Alíquotas e valores com limite nas medidas do governo por slider.** Pedido no playtest de 18/12/2026: no diálogo de nova medida, a "Nova alíquota (%)" é um campo de número livre (`frontend/features/government/components/new-measure-dialog.tsx:268-287`) e o limite só aparece como erro do servidor (piso e teto em `backend/features/government/government_book.py:3577-3584`, tetos em `TAX_LIMITS`, `backend/features/government/promises.py:41-47`). O mesmo vale para "Quanto (pontos)" do IR de setor (0,1 a 20, `:322-332`). O editor de promessas já usa o `Slider` do design system com piso e teto (`frontend/features/government/components/promise-editor.tsx:190-198`). Plano: os dois campos viram `Slider` com o piso e o teto de cada tipo, vindos do servidor no mesmo dado que o editor de promessas usa, com o valor atual marcado e o número escolhido ao lado; o teto de cada imposto aparece no fim da barra.

Decidido em 19/12/2026: o "Novo limite por mês" da isenção de IR em ações continua campo de dinheiro, com o valor de hoje ao lado, porque o limite não tem teto.

**Testes:** o slider de cada imposto vai do piso ao teto do servidor.

### F123 · arquivado em 2026-12-23

*Kanban:* Redesenhar o aviso de conquista desbloqueada · Melhoria · ✅ Concluído · atende N22, N15 · marco M28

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

### F131 · arquivado em 2026-12-23

*Kanban:* Catálogo de padrões de vela · Feature · ✅ Concluído · atende N19 · marco M28

**F131 — Catálogo de padrões de vela.** Serve N19. Um tópico do "Como jogar" (F126) que lista todos os padrões que as dicas de análise técnica (F96) reconhecem, cada um com o ícone e o nome que aparecem no gráfico (o martelo com o símbolo dele, por exemplo). Navegar pelo catálogo mostra um padrão por vez, com a animação das velas se formando no molde dos roteiros do tutorial, o que o padrão costuma sugerir e o lembrete de que padrão não é garantia. Em aberto: se o catálogo é um tópico do tutorial ou uma tela própria, e se o card do padrão no gráfico ganha um "ver no catálogo". Gatilho: com as dicas de análise técnica e a janela "Como jogar" prontas.

### F133 · arquivado em 2026-12-23

*Kanban:* Tópicos de conceitos do Como jogar · Feature · ✅ Concluído · atende N25 · decisões D21, D27 · marco M28

**F133 — Tópicos de conceitos do Como jogar.** Serve N25; condicionado por D21 e D27. Completa o grupo de conceitos da janela (F126), ao lado de "Alavancagem", com médias móveis, nota de risco, correlação e corte de perdas forçado, e é o molde da ilustração de conceito que os cards de tópicos por área (F411 a F416) repetem. Cada tópico é uma ilustração numérica com um exemplo concreto: números pequenos que mostram a ideia, texto curto e o aviso "Bom e ruim" com o que é valor bom e ruim. O corte de perdas forçado usa o caso de 100 ações a R$ 40 com R$ 2.000 emprestados, em que a chamada vem a R$ 28,57. Entra no registro `features/tutorial/lib/topics.ts`, com a cena em `features/tutorial/topics/`. A dica de cada um desses conceitos encolhe para ~30 palavras e ganha o `topic`, e o clique no ⓘ abre o tópico (D27). **Antes do código:** o desenho da ilustração pela impeccable, com "Alavancagem" (`features/tutorial/topics/leverage.tsx`) como a tela de hoje e duas variantes; a escolhida vale para todos os tópicos de conceito. **Decidido em 19/12/2026:** o tópico de conceito toca no mesmo reprodutor das telas (passos ao lado, relógio, pausa), com peças desenhadas (pilhas, barras, linhas) no lugar da tela real. Um molde só, e o movimento varia com o conceito: onde a ideia é mudança no tempo ou causa e efeito (juros compostos, diversificação, liquidez, médias móveis, corte de perdas, inflação) a cena anima; onde é ler um número, os passos acendem as partes de uma figura parada. No exemplo dos juros compostos, a pilha de R$ 10 mil cresce ano a ano e a camada dos juros sobre juros aparece separada até R$ 25.937, contra R$ 20 mil dos juros simples. A rodada da impeccable desenha as duas formas: uma cena animada e uma parada. **Decidido em 20/12/2026:** no desenho da skill impeccable (`.claude/trabalho/desenho-conceito/index.html`, variante 1 "Gráfico do exemplo", modo foto `index.html?v=1&foto=1&estado=compostos&passo=4` e `estado=risco&passo=4`, fotos em `capturas/shot/`). O palco do reprodutor mostra uma figura com eixo e escala. Nos juros compostos, uma coluna por ano, de 0 a 10, numa escala fixa de 0 a R$ 30 mil, empilhada em três partes: os R$ 10.000 do começo, os juros sobre os R$ 10.000 e os juros sobre juros, com a linha tracejada dos juros simples por cima. Acima do gráfico, o "Ano N" e o valor de cada jeito, e no último passo uma chave marca "R$ 5.937 sobre juros" na última coluna. Na nota de risco, uma barra por parte (alavancagem até 40, volatilidade até 30, pagamentos em dia até 30) com o que se fez em azul e o que se perdeu hachurado ("−10"), depois a barra da soma na escala de 0 a 100 sobre as faixas de D a AAA, com o marcador no 78 e a faixa A acesa, e o veredito com a nota, o juro e quanto se pode dever. Cada passo acende a sua parte da figura e esmaece as outras; clicar num passo leva a cena até ele, o fim mostra "Rever", passar o mouse no palco pausa, e com animações reduzidas a cena abre parada no fim. O conceito só se assiste: o exemplo é fixo. Carregando é um skeleton no formato da figura; erro é o aviso "A animação não carregou" com "Tentar de novo" sobre o quadro final esmaecido. O "Bom e ruim" sai da dica cinza para o callout embaixo dos passos. Os tópicos de conceito ficam em grupos na lista lateral (Fundamentos, Crédito). Variantes do design system: `Figure.Columns`, `Figure.ScoreBar` e o `CreditGradeMark` no tamanho md; o tópico de conceito ganha passos, marcos de tempo e duração, e a cena é função do tempo do reprodutor.

### F139 · arquivado em 2026-12-23

*Kanban:* Demonstração regravada com o jogo de hoje · Docs · ✅ Concluído · atende N25 · marco M28

**F139 — Demonstração regravada com o jogo de hoje.** Serve N25; retrabalho da F47 e da F48. A última publicação do branch `demo` é de 2026-10-21, e de lá para cá entraram dezenas de features que a demonstração não mostra: modo automático com estratégias e bots na sala, backtest, crédito, governo e eleição, cripto, indicadores técnicos e dicas de análise técnica, presets e linha do tempo do período no lobby, compra a mercado por valor na boleta, a janela "Como jogar". Plano: (1) **Inventário:** cruzar o `git log` de `frontend/src` desde a última publicação com as cenas de `scripts/demo/script.py` (lobby, ações, renda fixa, tempo, estatísticas, fechamento) e as screenshots de `docs/static/demo/screens/`, listando cena por cena o que mudou na tela e o que não tem imagem. (2) **Cenas que mudaram:** o lobby passa pelo preset e pela linha do tempo; a cena de ações usa a compra por valor e mostra o gráfico com um indicador ligado. (3) **Cenas novas:** uma do modo automático (escolher a estratégia e ver o bot negociar) e screenshots de crédito, governo, análise técnica, backtest e "Como jogar"; o banco-base da demo ganha o que essas telas precisarem (um ativo cripto, os indicadores do governo). (4) **Página das imagens:** cada screenshot nova ganha o nome que a página dos docs vai usar, e a lista de screenshots esperadas fica no próprio roteiro, para a reorganização da docs (F140) pedir imagem acrescentando uma linha. (5) `pnpm demo` e `pnpm demo publish`. Gatilho: agora; destrava o README (F141). **Decidido em 22/12/2026:** (a) **imagens:** todas as que o jogo alcança sozinho, cerca de 34 das 36 pedidas pela documentação; ficam fora a fusão de gestoras em assembleia e o backtest consolidado. (b) **GIFs:** os 6 de hoje regravados, com o mesmo nome, e 3 cenas novas (automático com Momentum, governo e backtest). (c) O README é vitrine: mostra só as 4 ou 5 cenas mais fortes, escolhidas depois da gravação, com texto curto e links para a documentação.

### F140 · arquivado em 2026-12-23

*Kanban:* Docs reorganizada por tipo de leitor · Docs · ✅ Concluído · atende N25 · decisões D21 · marco M28

**F140 — Docs reorganizada por tipo de leitor.** Serve N25; retrabalho da F48. As páginas cresceram junto com as features e misturam três leituras: o passo a passo de quem joga, a referência campo a campo e a explicação de como o simulador calcula (o lobby tem 3 mil palavras e uma seção "Como funciona internamente"; estatísticas e futuro gerado carregam a metodologia inteira no meio do guia). "Novidades" mora dentro de "Como Usar", o "Desenvolvimento" põe o setup lado a lado com notas internas (async × sync, investigação de lentidão, cotações em lote, ordenação de tabelas), e há features sem página para quem joga (modo automático e backtest só aparecem em `desenvolvimento/estrategias.md`; a janela "Como jogar" não aparece em lugar nenhum); a intro e o README ainda dizem "Estratégias automáticas: em breve". Guia de escrita: o Diátaxis (https://diataxis.fr), que separa tutorial (aprender fazendo), guia prático (resolver uma tarefa), referência (consultar) e explicação (entender o porquê). Plano: (1) **Auditoria** página por página contra o app de hoje: o que está desatualizado, o que falta e de qual dos quatro tipos é cada seção, numa tabela entregue ao usuário com a barra lateral proposta antes de mover arquivo. (2) **Barra lateral nova:** "Primeiros passos" (instalação e uma primeira partida curta, apoiada no tour), "Como usar" com uma página curta por tela dizendo o que dá para fazer nela, "Referência" (os campos do lobby, as regras de imposto, os tipos de ordem) e "Como funciona" (a nota da partida, o futuro gerado, o governo, a correlação), para onde a metodologia sai do meio dos guias. "Novidades" vai para a barra superior, ao lado da API. (3) **Desenvolvimento:** o caminho de quem contribui (setup, estrutura de pastas, convenções, contribuindo, versionamento) separado das notas internas, num subgrupo próprio. (4) **Páginas novas:** modo automático e bots na sala, backtest, e a menção à janela "Como jogar" na primeira partida. (5) **Tom:** caixa-alta, negrito em sequência, avisos em excesso e seções "Próximos passos" saem; cada página abre dizendo para que serve a tela, e toda métrica ganha a definição curta e um exemplo numérico. (6) Os links do README, do app (link de ajuda da sala) e entre páginas são conferidos depois de mover, com o build do Docusaurus, que já falha em link quebrado entre páginas (`onBrokenLinks`); os links de fora (README e app) são conferidos à mão. As imagens que faltarem entram no roteiro da demonstração (F139). Gatilho: agora; a auditoria do passo 1 não depende da regravação.

### F141 · arquivado em 2026-12-23

*Kanban:* README com as features de hoje · Docs · ✅ Concluído · atende N25 · marco M28

**F141 — README com as features de hoje.** Serve N25; retrabalho da F48. O README lista o que o jogo fazia em 2026-10-21 e termina em "Estratégias automáticas: em breve", que já existe. Plano: (1) "O que ele faz" ganha modo automático com estratégias e bots, crédito, governo e eleição, cripto e análise técnica, cada um com uma frase e a imagem da demonstração regravada (F139); as seções com GIF ficam nas quatro ou cinco mais fortes, e o resto vai para "E também", que deixa de ter item "em breve". (2) O parágrafo de abertura e os tipos de partida conferidos contra o lobby de hoje (presets, período). (3) Os links para os docs apontam para as páginas da reorganização (F140) quando ela tiver mudado os caminhos. (4) A intro dos docs repete a mesma lista, e as duas mudam juntas. Gatilho: F139 publicada.

### F158 · arquivado em 2026-12-23

*Kanban:* Animações do Como jogar revistas · Melhoria · ✅ Concluído · atende N25 · marco M28

**F158 — Animações do Como jogar revistas.** Serve N25; retrabalho da F126. No playtest, o tutorial pareceu estranho: o estilo lembrava o do Create, e o número do passo num círculo ao lado do alvo poluía a cena. **Decidido em 19/12/2026:** no desenho da skill impeccable (`.claude/trabalho/desenho-como-jogar/index.html`, variante 2 "A peça do passo", fotos em `index.html?v=2&foto=1&estado=<compra|livro|carregando|erro>`). A crítica do palco atual deu 25 de 36 nas heurísticas, com quatro achados graves: a escala encolhe a tela e o texto chega a 8,4 px; o anel do passo 3 fica na quantidade, e não no total e no caixa de que o passo fala; o botão que fecha a compra aparece cortado; e o passo aparece em três lugares (número na cena, lista e barra do player). O palco passa a ser assim:
- **Só a peça do passo, em tamanho real:** uma peça por passo (no "Comprar uma ação", a lista de ações, a boleta e a carteira; no "Ordem a mercado e limitada", a boleta e o livro de ofertas), centrada no palco quando cabe e, quando não cabe, subida até o alvo ficar a um terço da altura, com um esmaecido na borda de baixo. Sem escala para baixo: o texto da cena tem o tamanho do app. Um caminho no topo do palco diz onde a peça mora ("Renda variável › PETR4 › Livro de ofertas").
- **Holofote no alvo:** anel de 2 px na cor primária e um véu claro (cerca de 40% de opacidade) sobre o resto da peça. O número do passo sai da cena.
- **A lista de passos vira o player:** pausa e tempo ("0:05 / 0:13") no cabeçalho da lista, e o passo ativo destacado com uma barra de progresso dentro dele. A barra escura do player sai. O clique numa etapa continua saltando para o trecho dela.
- **Comportamento:** a animação para no fim e mostra "Rever", em vez de recomeçar; passar o mouse ou focar o palco pausa; com movimento reduzido, o tópico abre já no resultado; o passo 3 destaca o total e o caixa, e o caixa conta de R$ 100.000,00 até R$ 96.188,00.
- **Estados:** carregando é um esqueleto no formato da peça; no erro, a peça aparece parada e esmaecida, com o aviso "A animação não carregou" e o botão "Tentar de novo", e a lista de passos continua legível. Um alvo que falta não derruba a cena: a peça aparece sem o holofote.
- **Em 1366:** nada passa da borda; o resumo da boleta (preço, total, caixa) fica abaixo da dobra do palco e entra no passo 3 pela subida até o alvo.

**Plano:** em `features/tutorial/`, o `TutorialStage` (`stage/tutorial-stage.tsx`) ganha `fit="piece"`, que posiciona a peça em vez de escalar a tela; o `stage-kit.tsx` ganha `Highlight variant="spotlight"` e perde o uso do `StepMarker` na cena; `topic-illustration.tsx` passa a altura do palco à coluna e entrega o player à lista (`StepList` com pausa, tempo e progresso), e o `player-bar.tsx` sai. `topics/buy-stock.tsx` e `topics/order-types.tsx` passam a montar só a peça, com o alvo do passo 3 no total e no caixa. Testes: os `beats` em ordem e dentro da `duration`, o fim sem laço, a pausa no passe do mouse e a cena sem alvo renderizando sem holofote.

### F159 · arquivado em 2026-12-23

*Kanban:* Rodada de novas conquistas e revisão das existentes · Feature · ✅ Concluído · atende N22 · decisões D1 · marco M28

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

### F193 · arquivado em 2026-12-23

*Kanban:* Indicadores técnicos e padrões de vela explicados no Como jogar · Feature · ✅ Concluído · atende N25, N19 · decisões D21, D27 · marco M28

**F193 — Indicadores técnicos e padrões de vela explicados no Como jogar.** Serve N25 e N19. Hoje cada indicador técnico diz Compra, Venda ou Neutro, com um "i" de texto curto que não ensina a ler, e o "i" dos padrões de vela nem abre. A ideia do playtest de 31/out: um tópico por indicador no Como jogar, em fases: o que é e como se calcula; por que ele aponta compra ou venda; um caso em que acerta; as ressalvas, quando ele engana. O "i" do indicador abre o tópico na aba dele. O mesmo molde serve aos padrões de vela, junto do catálogo (F131). As ordens a mercado e limitada ganham conceito e passo a passo próprios (F426), e as médias móveis se dividem em o que é e como ler (F427).

### F225 · arquivado em 2026-12-23

*Kanban:* Conceitos de economia real na docs e nomeados na tela · Docs · ✅ Concluído · atende N41, N25 · decisões D21, D27, D29 · marco M28

**F225 — Conceitos de economia real na docs e nomeados na tela.** Serve N41 e N25; condicionado por D21, D27 e D29. **Para quem:** quem joga e quer entender por que a economia da partida reagiu como reagiu, e quem lê a docs sem jogar. **O que cobre:** uma página por conceito na categoria de explicação que a reorganização da docs cria: juro real e juro real neutro, curva IS, lei de Okun, curva de Phillips, princípio de Taylor e a reação do Banco Central, defasagem da política monetária, meta de inflação e tolerância, credibilidade e expectativas, prêmio de risco, dinâmica da dívida (r − g) e espiral da dívida, primário que estabiliza a dívida e dominância fiscal. Cada página diz o que o conceito mede, um exemplo numérico, o que é valor bom e ruim, a fonte (relatório do Banco Central, artigo ou livro-texto) e como o jogo o implementa, com a fórmula e os coeficientes: é o lugar único dos números do modelo (D21), e a seção de economia interligada de `docs/docs/como-usar/governo.md` passa a apontar para as páginas. Cada página fecha com o que o jogo simplifica em relação à economia real, e uma página própria reúne as simplificações do modelo inteiro: as defasagens comprimidas, os coeficientes fixos em todas as épocas, o Banco Central que reage só à inflação (e não ao hiato do PIB) e o câmbio representado pelo prêmio de risco enquanto o dólar não entra na partida. O conteúdo parte dos conceitos e das explicações do [EconomicStatistics](https://github.com/LiloMarino/EconomicStatistics) (`frontend/shared/concepts/concepts.tsx` e `frontend/features/explainers/`), adaptado ao que o jogo faz, e as fórmulas entram com KaTeX no Docusaurus (`remark-math` e `rehype-katex`). **Na tela:** onde um texto do jogo cita um conceito ("segue o princípio de Taylor"), o nome dele vem com o sublinhado pontilhado do app e o cursor de interrogação, o mesmo `HoverCardTrigger term` de `frontend/shared/components/ui/hover-card.tsx` que o nome do padrão de candle usa no desafio. Passar o mouse ou focar abre um cartão no molde de `pattern-hint.tsx`, com três blocos. Primeiro, o nome e uma frase do que o conceito é, sem fórmula. Depois, "Na partida agora": o conceito aplicado ao estado da partida, como "IPCA 6,2% contra meta de 3,0%: o Copom tende a subir a SELIC na próxima reunião". Por fim, o "Saiba mais" para a página da docs. Os dois primeiros funcionam sem rede, e só o link depende dela. **Mecanismo:** um componente `ConceptTerm` em `frontend/shared/components/` e um catálogo dos conceitos em `frontend/shared/lib/` (chave, nome, frase e caminho da página da docs). Cada tela que cita o conceito passa o trecho da partida que o cartão lê, já resolvido pela tela, e o "Na partida agora" é montado a partir desse trecho. No mesmo bloco de texto, só a primeira menção ao conceito leva o sublinhado. Um teste confere que o caminho de cada conceito do catálogo existe em `docs/docs/`. Os pontos de partida são o painel da Economia (cada parcela leva o nome do conceito), a decisão do Copom, o prêmio de risco do Tesouro e o card da dívida. **Onde mora:** `docs/docs/`, na categoria de explicação. **Com os tópicos de conceito:** o cartão do termo leva ao tópico do Como jogar quando o conceito tiver um (D27), e os tópicos do governo e da economia (F415) apontam o "Saiba mais" para as páginas daqui. **Fonte e data-base:** cada página fecha com a seção "Referências", com a fonte e o dia em que o texto foi conferido (D29). As páginas de explicação que já existem e imitam uma regra real sem citá-la ganham a mesma seção neste card: `gestoras.md`, `renda-fixa-e-tesouro.md`, `profissoes.md` e `preco-e-ofertas.md`, em `docs/docs/como-funciona/`, e o FGC em `docs/docs/como-usar/renda-fixa.md`. **Gatilho:** depois da reorganização da docs.

### F227 · arquivado em 2026-12-23

*Kanban:* Intensidade do efeito do governo · Feature · ✅ Concluído · atende N41, N34 · decisões D20 · marco M28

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

### F410 · arquivado em 2026-12-23

*Kanban:* ⓘ em dois gestos: o mouse mostra a dica, o clique abre o Como jogar · Melhoria · ✅ Concluído · atende N25 · decisões D27, D21 · marco M28

**F410 — ⓘ em dois gestos: o mouse mostra a dica, o clique abre o Como jogar.** Serve N25; condicionado por D27 e D21. **Hoje:** o ⓘ (`shared/components/info-hint.tsx`) abre a dica ao passar o mouse, e o clique só a mantém aberta (`keepOpenOnTriggerPress`). O `MetricHint` (`shared/components/metric-hint.tsx`) mostra o "Saiba mais no Como jogar" dentro da dica quando o `MetricInfo` tem `topic`, e o `InfoHint` avulso não tem como apontar para um tópico. Das ~265 dicas do jogo, só Alavancagem aponta. **O que muda:** o `InfoHint` ganha a prop `topic?: TopicId`, e o `MetricHint` repassa o `metric.topic`. Com `topic`, o clique no ⓘ (e o Enter com o foco nele) chama `useTutorial().open(topic, rótulo)` e abre a janela direto no tópico, e a dica, que continua no mouse, termina com uma linha curta dizendo que o clique abre o tópico, no lugar do botão "Saiba mais" de hoje. O popover deixa de ser interativo, porque o link sai de dentro dele. Sem `topic`, o ⓘ fica como está. O ícone com tópico ganha um sinal visual de que leva a algum lugar (cursor de link e uma variante do ícone no componente, sem `className` avulso), para o jogador distinguir os dois. **Por quê:** a D27 põe a dica curta no mouse e o tópico no clique; abrir o Como jogar pausa a partida solo (`hooks/useTutorialPause.ts`), então só o clique, que é intenção, pode abri-lo. **Módulos:** `info-hint.tsx`, `metric-hint.tsx`, `learn-more-link.tsx` (sai ou vira a linha da dica) e o teste do componente (clique com `topic` abre o tópico, clique sem `topic` mantém a dica). Alavancagem é o primeiro caso e serve de conferência. **Gatilho:** antes dos cards de tópicos de conceito por área, que usam o `topic` em todas as dicas.

### F411 · arquivado em 2026-12-23

*Kanban:* Tópicos de conceito da boleta e da renda variável · Feature · ✅ Concluído · atende N25, N19 · decisões D27, D21 · marco M28

**F411 — Tópicos de conceito da boleta e da renda variável.** Serve N25 e N19; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** clicar no ⓘ de qualquer conceito da boleta e da tela da ação e aprender com um exemplo, em vez de ler o textão da dica. Os textões de hoje estão aqui: "De onde vêm essas ofertas" (~130 palavras), alvo e proteção (~70), saída em par (~60), alvo e proteção em % (~50) e o risco da venda a descoberto (~40). **Conceitos:** livro de ofertas e preço típico; diferença entre compra e venda (spread); preço estimado e impacto da ordem no preço; ordem com gatilho e stop limitada; alvo e proteção em par (OCO), em reais e em % sobre o preço médio; escada de preços; preço médio e preço médio de venda; o Máx da quantidade; corretagem, IR estimado e isenção; proventos recebidos, DY 12m e YoC; renda fixa de liquidez diária presa como garantia; o Diário do Pregão; os níveis de Fibonacci do desenho. Ficam fora: os indicadores técnicos e os padrões de vela (F193 e F131), o preço limite (F426), a compra com margem e a venda a descoberto (F430), Alavancagem (já existe), médias móveis, correlação e corte de perdas forçado (F133), a cota de gestora (card da carteira) e as estatais e o Focus (card do governo). **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

### F412 · arquivado em 2026-12-23

*Kanban:* Tópicos de conceito das estatísticas e do backtest · Feature · ✅ Concluído · atende N25 · decisões D27, D21 · marco M28

**F412 — Tópicos de conceito das estatísticas e do backtest.** Serve N25; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** entender cada número do relatório da partida e do resultado do backtest pelo exemplo, clicando no ⓘ. Os textões de hoje estão aqui: "De onde veio o retorno" (~147 palavras), Sortino (~89), nota ao longo da partida (~89), nota (~86), retorno sobre o aportado (~83), volatilidade (~75), pior, meio e melhor futuro (~75), retorno acumulado (~64), custo de impacto (~62) e IR pago (~55). **Conceitos:** retorno anual e retorno acumulado; comparação com o CDI e meses acima do CDI; queda máxima, distância do pico e maior tempo abaixo do pico; volatilidade (desvio-padrão, anual e em janela); índice de Sharpe; índice de Sortino; pior mês e amostra; número efetivo de setores e lucro por setor; giro e custo de impacto; IR pago (DARF, day trade, FII); a nota, os quatro eixos e a nota ao longo da partida; retorno sobre o aportado (no ranking e no backtest); de onde veio o retorno; no backtest, "ganhou do CDI" em N futuros, a razão mediana, o pior, o meio e o melhor futuro e a margem de ± pontos; o gráfico do patrimônio da carteira. Os dois "Retorno sobre o aportado" com definições diferentes (`features/statistics/lib/metrics.ts`) viram um tópico só, com o caso do ranking e o do backtest. **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

### F413 · arquivado em 2026-12-23

*Kanban:* Tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos · Feature · ✅ Concluído · atende N25 · decisões D27, D21 · marco M28

**F413 — Tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos.** Serve N25; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** aprender pelo exemplo o que decide numa oferta de crédito, num título e numa gestora, clicando no ⓘ. Os textões de hoje estão aqui: captação estimada (~130 palavras), custo da dívida (~82), cheque especial (~71) e marcação do Tesouro (~70); e há campos sem explicação nenhuma (prazo e juro no prazo todo do empréstimo, o rendimento e a performance da gestora, os campos do resgate, a liquidez diária). **Conceitos:** no crédito, o spread sobre a SELIC, a parcela pela Tabela Price, prazo, juro no prazo todo e limite, margem consignável e juro travado, multa e mora, pagar antes (o juro que não correu), as faixas da nota e como subir, custo da dívida e cheque especial; no Tesouro, marcação a mercado, Selic, Prefixado e IPCA+, cobertura, termômetro de risco e prêmio de risco; na renda fixa, liquidez diária, valor bruto e líquido, IR que cai com o tempo, IOF dos 30 primeiros dias e conta em dólar (o ponto em que empata e o IR de 15%); nos fundos, ágio e P/VP, captação, preço de ranking, controle de 50%, taxa de administração, taxa de performance e marca d'água, emissão, oferta pública e sobra, caixa da gestora e relação de troca na fusão; na meta, a previsão pelo ritmo. Ficam fora: a nota de risco (F133) e Alavancagem (já existe). **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

### F415 · arquivado em 2026-12-23

*Kanban:* Tópicos de conceito do governo, da eleição e da economia · Feature · ✅ Concluído · atende N25, N41 · decisões D27, D21 · marco M28

**F415 — Tópicos de conceito do governo, da eleição e da economia.** Serve N25 e N41; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** aprender a jogar o governo e a eleição pelo exemplo, clicando no ⓘ, em vez de ler as dicas mais longas do jogo: de 135 dicas nessas telas, 131 passam de 50 palavras, e a maior (o Focus na decisão do Copom) tem 174. **Conceitos:** na SELIC, a decisão do Copom, o Focus e a surpresa, o juro real, o teto por reunião e a credibilidade; na conta do governo, receita, resultado primário, juros da dívida, dívida sobre o PIB, primário que estabiliza a dívida e as causas da dívida; nos impostos, a alíquota, os quatro impostos e o ajuste ao primário; no gasto, o custo e o efeito na inflação; a fila das medidas, a inflação esperada e como uma medida vira regra; no Congresso, base do governo, bancada e orientação do líder, desobediência, emendas, verba equivalente, alta do setor e favorecimento; na eleição, barreira de 5%, como os votos viram cadeiras, intenção e votos válidos, segundo turno, indecisos, margem e empate técnico, apoio, rejeição e afinidade, chapa, federação, promessas (o que rendem e o custo de quebrar), capital político, legado e impeachment; na economia, as ligações do painel (curva de Phillips, risco fiscal, hiato do PIB, juro real e o hiato dele, impulso fiscal, freio da inflação, efeito expulsão, os impostos e as estatais), o IPCA, o dólar e a ligação dele com a bolsa; nas estatais, fatia do governo, dividendos ao Tesouro, valor justo, controle de preço, política de dividendos, fundar e abrir o capital, privatizar com ágio, Fundo Soberano e teto da fatia; o Focus da importação de ativos (SELIC, IPCA, PIB e dólar esperados). **Com a F225:** o tópico é o exemplo jogável, e a página da docs da F225 é o modelo com a fórmula; quando ela existir, o "Saiba mais" do tópico aponta para ela, e o cartão do termo da F225 aponta para o tópico quando houver um. **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

### F416 · arquivado em 2026-12-23

*Kanban:* Tópicos de conceito da profissão · Feature · ✅ Concluído · atende N25 · decisões D27, D21 · marco M28

**F416 — Tópicos de conceito da profissão.** Serve N25; condicionado por D27 e D21. **O que o jogador passa a poder fazer:** entender a ação própria da profissão dele pelo exemplo, clicando no ⓘ. As dicas da profissão vão de 44 a 148 palavras (as do auxílio passam de 140), e o CDI, o Fed Funds e o regime CLT aparecem nas telas sem explicação. **Conceitos:** renda da profissão, ganho real, chance de demissão e custo de saúde; na CLT, o regime, o FGTS, a TR, a hora extra e o PIB de 12 meses; no servidor, o consignado e o juro travado; no bancário, o Tesouro prefixado e o placar da casa; na corretora, a comissão, o preço-alvo e o múltiplo; no empresário, o capital da empresa, a renda do capital, a parte reinvestida e a venda; no administrador, a experiência no setor; no autônomo, o preço do serviço e a referência do mercado; no exportador, o dólar travado, a mistura de exportação, o Fed Funds e o CDI da conta; no aposentado, o saldo da previdência, a renda convertida, o IR do resgate e o reajuste; no dono de imóveis, o rendimento do aluguel, a vacância e os índices de reajuste; no recém-formado, o múltiplo de fim de carreira, morar com os pais e o curso técnico; no auxílio, a poupança e o depósito do auxílio e a tarifa social. Os conceitos de crédito que a profissão usa (margem consignável) apontam para o tópico do card da carteira. **Mecanismo (igual nos cards de área):** cada conceito vira um tópico no molde da ilustração de conceito (F133): exemplo numérico, texto curto e o aviso "Bom e ruim", com a cena em `features/tutorial/topics/`, a entrada no registro `features/tutorial/lib/topics.ts` (num grupo próprio da área, no `groups`) e o ID em `shared/lib/tutorial-topic-ids.ts`. A dica do conceito encolhe para ~30 palavras (o que o número é e como lê-lo) e ganha o `topic`, e o resto do texto de hoje migra para o tópico (D27). Onde o conceito aparece sem dica nenhuma, a dica nasce. O tópico termina no "Saiba mais" para a página da docs da tela (D21) até a reorganização da docs criar a página do conceito. **Antes do código:** a lista abaixo, tirada da varredura das dicas de 19/12, passa pelo usuário (o que vira tópico, o que fica só na dica curta, o que se junta num tópico só), e os textos dos tópicos são aprovados em lote. Um teste confere que todo `topic` citado por dica existe no registro. **Gatilho:** depois do ⓘ em dois gestos e do molde da F133.

### F417 · arquivado em 2026-12-23

*Kanban:* Versão da docs por versão do jogo · Docs · ✅ Concluído · atende N25 · decisões D21 · marco M28

**F417 — Versão da docs por versão do jogo.** Serve N25; condicionado por D21. **Para quem:** quem lê a docs, dentro e fora do jogo, e precisa saber se ela descreve a versão que tem instalada. **Hoje:** a docs é uma só (`docs/`, sem `versions.json`) e muda junto com a `dev`, então quem joga a 5.1 lê o que ainda vai sair, e quando a docs fica para trás do jogo nada avisa. **O que cobre:** (1) **Versões do Docusaurus:** a cada versão menor do jogo (5.1, 5.2; os patches não geram versão), `docusaurus docs:version X.Y` congela a docs em `versioned_docs/version-X.Y/`. A última congelada é a padrão (`lastVersion`), a pasta `docs/docs/` passa a ser a "Próxima", com a faixa nativa de versão não lançada, e as versões antigas ganham a faixa nativa de versão antiga com o link para a atual. A barra superior ganha o seletor de versão (`docsVersionDropdown`). (2) **Docs atrás do jogo:** o `docusaurus.config.ts` lê a versão do jogo (`pyproject.toml`) e a última versão da docs (`versions.json`) no build. Se o jogo estiver numa versão menor mais nova, todas as páginas mostram a barra de aviso (`announcementBar`) "O jogo está na 5.2; esta documentação cobre até a 5.1. O que mudou está nas Novidades". A docs só é congelada quando a versão dela estiver escrita, e o aviso é o que diz a verdade enquanto isso. (3) **O link do jogo:** um helper só em `frontend/shared/lib/` monta o link da docs com a versão do executável (`/X.Y/caminho`) e cai na última versão quando a do jogo ainda não tem docs. Os três links que hoje têm o endereço escrito à mão (`lobby-header.tsx`, `future-readings.ts` e `pyspy-card.tsx`) e o "Saiba mais" dos tópicos passam por ele. (4) **Release:** o `scripts/release.py` avisa, sem bloquear, quando a versão menor que sai não tem docs congelada, e a página de versionamento (`docs/docs/desenvolvimento/versionamento.md`) ganha o passo. O build confere os links entre versões (`onBrokenLinks`). **Onde mora:** `docs/` e o helper do front. **Gatilho:** depois da reorganização da docs (F140), para a primeira versão congelada já nascer na estrutura nova.

### F419 · arquivado em 2026-12-23

*Kanban:* Tópico "Aplicar em renda fixa" do Como jogar · Feature · ✅ Concluído · atende N25 · decisões D21, D28 · marco M28

**F419 — Tópico "Aplicar em renda fixa" do Como jogar.** Serve N25; condicionado por D21. Um tópico de passo a passo na tela de renda fixa: escolher a oferta pela taxa e pelo prazo, aplicar um valor, ver o rendimento correr e resgatar, com o IR e o IOF aparecendo no resgate. Animado como "Comprar uma ação", no visual que a revisão das animações (F158) definir: componentes reais do app no palco, com dados de exemplo, e cursor e destaque que medem o DOM. Entra no registro `features/tutorial/lib/topics.ts`, com a cena em `features/tutorial/topics/` e o ID em `shared/lib/tutorial-topic-ids.ts`; o dado novo do palco vai em `stage/stage-data.ts`, a rota falsa em `stage/stage-fetch.ts`, e o `screens` liga o aviso à tela. **Antes do código:** o roteiro em texto (os passos, a duração, o que o cursor toca e os dados de exemplo), aprovado junto com os outros tópicos de como se joga numa parada só. **Gatilho:** depois da revisão das animações.

### F421 · arquivado em 2026-12-23

*Kanban:* Tópico "Pegar crédito" do Como jogar · Feature · ✅ Concluído · atende N25 · decisões D21, D28 · marco M28

**F421 — Tópico "Pegar crédito" do Como jogar.** Serve N25; condicionado por D21. Um tópico de passo a passo na tela de crédito: comparar as ofertas, escolher o valor e o prazo, revisar a parcela e o juro total e confirmar. Acompanhar as parcelas ao longo dos meses fica para o cenário do empréstimo na partida guiada. Animado como "Comprar uma ação", no visual que a revisão das animações (F158) definir: componentes reais do app no palco, com dados de exemplo, e cursor e destaque que medem o DOM. Entra no registro `features/tutorial/lib/topics.ts`, com a cena em `features/tutorial/topics/` e o ID em `shared/lib/tutorial-topic-ids.ts`; o dado novo do palco vai em `stage/stage-data.ts`, a rota falsa em `stage/stage-fetch.ts`, e o `screens` liga o aviso à tela. **Antes do código:** o roteiro em texto (os passos, a duração, o que o cursor toca e os dados de exemplo), aprovado junto com os outros tópicos de como se joga numa parada só. **Gatilho:** depois da revisão das animações.

### F422 · arquivado em 2026-12-23

*Kanban:* Partida guiada: tutoriais jogáveis com roteiro gravado · Feature · ✅ Concluído · atende N25 · decisões D21, D27, D28 · marco M28

**F422 — Partida guiada para aprender um fluxo jogando.** Serve N25; condicionado por D21, D27 e D28. A animação do Como jogar mostra um gesto numa tela. O fluxo que passa por várias telas e precisa de meses de partida se aprende fazendo: o presidente propondo, votando e acompanhando uma medida; a primeira partida, do lobby à primeira estatística; um empréstimo pagando as parcelas. A partida guiada é um tutorial jogável, de um jogador, que começa no ponto que o fluxo pede e conta uma história com objetivos. Referência: os tutoriais do Factorio, uma lista de cenários com objetivos num mapa limitado.

**O primeiro tutorial é a primeira partida:** do lobby à primeira estatística, passando por onde se compra e se vende, a boleta, as opções de investir e o tempo correndo até ver se bateu o CDI. Nas partidas com quem nunca jogou, as pessoas não achavam onde comprar e vender nem a boleta, e não sabiam quais opções tinham para investir. Este primeiro ensina só o básico de comprar; as expansões pedem tutoriais próprios depois dele, como o do presidente, o da gestora e o de quem deixa o dinheiro parado e perde para o CDI.

**Decidido em 19/12/2026:** os objetivos ficam numa lista num canto, com um destaque onde fazer. As camadas dividem o ensino: a dica lê o número, a animação mostra o gesto de uma tela, a partida guiada ensina o fluxo com tempo e várias telas, e a docs explica o modelo. O tutorial também serve à conferência dos fluxos difíceis de alcançar no banco de teste, como propor uma medida, que exige ganhar a eleição.

**Decidido em 20/12/2026 (regras):** o tutorial é **cravado e igual para todos, e o motor não roda**: é como assistir a um vídeo interagindo. **Entrada:** uma aba "Tutoriais" no lobby lista os tutoriais jogáveis, no molde da lista de partidas salvas (título, o que ensina, duração e ✓ de concluído); a primeira partida é o primeiro item, e o Como jogar ganha um item que abre essa lista. Qualquer jogador da sala abre e joga o seu, sozinho, no próprio navegador, sem hospedar e sem tocar na partida da sala. **Roteiro gravado:** a gravação sai uma vez de uma partida real com dados fixos (janeiro de 2019, R$ 10.000 em caixa, sem salário), com as ações do roteiro feitas, e guarda, quadro a quadro, as respostas das rotas e os avisos do websocket que as telas do tutorial leem; um script de gravação refaz os quadros. No tutorial, o `apiFetch` (`shared/lib/api/apiFetch.ts`) e o `SocketClient` (`shared/lib/realtime/SocketClient.ts`) respondem com o quadro atual em vez do servidor: as telas, os hooks e o cache são os de sempre e não sabem que é tutorial, e os quadros têm os tipos gerados da API, então o `tsc` acusa o roteiro defasado. **Ordem do roteiro:** um objetivo por vez, na ordem da história: comprar 10 PETR4, aplicar parte do caixa em renda fixa, avançar o tempo até virar o mês e abrir as estatísticas para ver se a carteira rendeu mais que o CDI. O play avança os pregões gravados, e o tutorial pausa sozinho quando um objetivo fica pronto ou quando o roteiro aponta algo. **Fora do roteiro trava com o motivo:** o menu mostra só as telas do tutorial, e as outras aparecem com cadeado e "fora deste tutorial"; a boleta aceita só a ordem do roteiro, e confirmar outra quantidade responde "este tutorial pede 10 PETR4". **Extensível:** o roteiro mora em dados, um arquivo por tutorial, com os quadros gravados, os objetivos, as falas e os destaques de cada passo ("olhe aqui: este é o seu preço médio"); um tutorial novo é um arquivo novo, sem código de tela. Com o último objetivo, o painel traz o resultado contra o CDI e "Encerrar", que volta ao lobby. O tutorial não destrava conquistas e avisa isso. Os tópicos "Avançar o tempo" e "Ler as estatísticas" viram objetivos deste tutorial e saem do Como jogar; "Entrar na sala", "Aplicar em renda fixa" e "Pegar crédito" seguem como animações. O presidente, a gestora e o empréstimo pagando as parcelas viram tutoriais em cards próprios.

**Decidido em 20/12/2026 (desenho):** desenho pela impeccable em `.claude/trabalho/desenho-guiada/index.html` (fora do git), variante 1 (`?v=1&foto=1&estado=<estado>`), sem rodada nova para a lista e para o véu, que seguem os moldes. No tutorial, os objetivos ficam numa coluna fixa de 340 px à direita da tela, aberta desde o começo e recolhível, sem cobrir nada; a aba do Como jogar vira um link no rodapé dela. O painel "Primeira partida" mostra o progresso em quatro marcas ("1 de 4"), e cada objetivo tem título, dica e "Mostrar onde", que acende o caminho a pedido: primeiro o item do menu e, ao chegar na tela, o botão. Ao cumprir um objetivo, o tutorial pausa (a topbar diz "Pausado · objetivo cumprido"), o objetivo ganha ✓ e um cartão verde no topo do painel diz o que aconteceu e o que observar ("Comprou 10 PETR4 por R$ 236,40. O preço muda a cada pregão: aperte o play para ver para onde ele vai"); o jogador segue pelo play, e o cartão vira uma linha curta sob o objetivo. "Avançar até virar o mês" mostra quantos pregões faltam. O rodapé do painel avisa "Partida guiada: não destrava conquistas", e Conquistas na barra lateral aparece "Desligadas". **Destaque:** um componente só no design system, o `Highlight` do palco do Como jogar (`features/tutorial/stage/stage-kit.tsx`) promovido a ele, com o parâmetro do véu: sem véu, é o contorno que pulsa três vezes e para, com o balão da próxima ação e "Ocultar" (o "Mostrar onde"); com véu, escurece o resto da tela em volta do componente apontado pelo roteiro e some no OK do balão ou no clique no destacado. O palco do Como jogar passa a importá-lo de lá. Nasce também o `GuidePanel` (painel do roteiro). Em 1366 a tela de dentro fica com ~794 px, e a tabela da Renda variável compacta durante o tutorial.

**Decidido em 20/12/2026 (lacunas):** **Renda fixa:** o objetivo é aplicar R$ 5.000 num CDB fixo do roteiro; outro título ou outro valor responde "este tutorial pede R$ 5.000 neste CDB". **Boleta:** o motivo aparece já na prévia: com quantidade diferente de 10, a prévia mostra "este tutorial pede 10 PETR4" e o Confirmar fica travado. **Partida da sala começando durante o tutorial:** o tutorial fecha na hora e o jogador vai para a partida, perdendo o progresso. **Item do Como jogar com a partida rodando:** a lista de tutoriais abre só no lobby; durante a partida o item mostra "disponível no lobby" e não abre.

### F423 · arquivado em 2026-12-23

*Kanban:* Tópicos de conceito dos fundamentos de investir · Feature · ✅ Concluído · atende N25 · decisões D27, D28 · marco M28

**F423 — Tópicos de conceito dos fundamentos de investir.** Serve N25; condicionado por D27 e D28. **O que o jogador passa a poder fazer:** entender o que vale para todas as telas antes de escolher onde pôr o dinheiro. Os cards por área ensinam o número de cada tela; estes conceitos atravessam as telas e não têm dono em nenhuma delas. **Conceitos:** as opções de investir do jogo e o que cada uma oferece (ações, renda fixa, Tesouro, fundos, e o crédito como dinheiro emprestado); juros compostos (R$ 10 mil a 10% ao ano viram R$ 25.937 em 10 anos, não R$ 20 mil); risco e retorno (quem promete mais pode cair mais); diversificação; inflação e retorno real (render 5% com inflação de 6% é perder poder de compra); o CDI como régua da nota e do ranking (estar ganhando é render acima do CDI); liquidez e prazo. **Mecanismo:** um tópico por conceito no molde da ilustração de conceito, com o exemplo numérico, o texto curto e o "Bom e ruim"; entram num grupo próprio no topo da lista da janela, como trilha de quem começa. As dicas das telas que citam esses conceitos (o CDI do relatório, a rentabilidade da renda fixa) apontam para o tópico, e a primeira partida guiada abre esses tópicos nos passos em que eles aparecem.

### F424 · arquivado em 2026-12-23

*Kanban:* Cursor reto e digitação no passo certo nos passo a passo do Como jogar · Correção · ✅ Concluído · atende N25 · marco M28

**F424 — Cursor reto e a digitação no passo certo do "Comprar uma ação".** Serve N25. **Hoje:** o cursor dos tópicos de passo a passo ziguezagueia. Ele anda em reta de 0,7 s (`features/tutorial/stage/stage-kit.tsx`), mas o `useTargetRect` mede o alvo antes de a peça terminar de deslizar (a peça leva 0,7 s, a medida sai aos 450 ms) e mede de novo até quatro vezes; cada medida nova começa outra reta até um ponto um pouco diferente. Em "Comprar uma ação" o clique no campo de quantidade e a digitação caem em passos diferentes, e o "100" só aparece no passo 3. **O que muda:** o cursor mede o alvo uma vez, com a peça parada (a posição final do layout), e faz um movimento por passo, reto e preciso. "Comprar uma ação" passa a ter: passo 2, clicar no campo e digitar a quantidade; passo 3, o cursor vai até o resumo da boleta e destaca o preço e o total; passo 4, confirmar e destacar a posição na carteira. O tópico é o passo a passo da compra a mercado, e a ordem limitada ganha o passo a passo dela no card do livro de ofertas. **Aceite:** em todos os passos dos tópicos de passo a passo, o cursor vai em reta, sem trocar de direção no meio do movimento. **Módulos:** `stage/stage-kit.tsx` (Cursor, `useTargetRect`), `topics/buy-stock.tsx` e a entrada `buy-stock` em `lib/topics.ts` (passos e beats).

### F425 · arquivado em 2026-12-23

*Kanban:* Lista do Como jogar em trilhas · Melhoria · ✅ Concluído · atende N25 · decisões D28 · marco M28

**F425 — Lista do Como jogar em trilhas.** Serve N25; condicionado por D28. **Hoje:** a barra lateral da janela (`features/tutorial/components/topic-list.tsx`) tem dois níveis, área e tópico, e os tópicos de uma área aparecem sem a ordem de quem aprende. Com os cards de conceito por área, a Renda variável passa de dez tópicos. **O que muda:** três níveis, e o do meio é só um rótulo: a área abre e fecha; dentro dela, a trilha é um título pequeno, sem clique, na ordem de pré-requisito; sob ela, os tópicos na ordem de leitura. Exemplo da Renda variável: "Comprar e vender" (Comprar uma ação, Ordem a mercado e limitada, Comprar com ordem limitada), "Operar alavancado" (Alavancagem, Compra com margem, Venda a descoberto, Corte de perdas forçado) e "Ler o gráfico" (O que é uma média móvel, Como ler as médias móveis). Área com poucos tópicos fica sem rótulo de trilha. Um quarto nível fica de fora: na barra de ~280 px o recuo come o título e o jogador passa a abrir pastas para achar um tópico. **Mecanismo:** o `groups` de `lib/topics.ts` ganha as trilhas de cada área, em ordem, e cada tópico ganha o campo `track`, tipado pelas trilhas da área dele; a lista agrupa por área e trilha. Um teste confere que todo tópico aponta para uma trilha da própria área. **Módulos:** `lib/topics.ts`, `components/topic-list.tsx` e o teste do registro.

### F426 · arquivado em 2026-12-23

*Kanban:* Ordem a mercado e limitada como conceito, e o passo a passo da limitada · Feature · ✅ Concluído · atende N25, N19 · decisões D27, D28 · marco M28

**F426 — Ordem a mercado e limitada como conceito, e o passo a passo da ordem limitada.** Serve N25 e N19; condicionado por D27 e D28. **Hoje:** "Ordem a mercado e limitada" (`features/tutorial/topics/order-types.tsx`) mostra as duas ordens na boleta. A diferença entre elas é a regra de casamento no livro de ofertas, que a boleta não mostra, e na parte da limitada o cursor para sobre "A mercado" em vez de clicar em "Limitada". **O que muda:** dois tópicos na trilha "Comprar e vender", depois de "Comprar uma ação", que é o passo a passo da compra a mercado. (1) **Ordem a mercado e limitada**, conceito com figura própria no molde da correlação (`features/tutorial/figure/`): o livro de ofertas com as vendas em cima e as compras embaixo; a ordem a mercado come a melhor oferta na hora e, se a quantidade passa dela, a seguinte, mais cara; a limitada entra na fila no preço dela e espera, e quando o preço desce até ela, executa. O "Bom e ruim" sai do textão e vira cena: a mercado executa na hora, mas pode pagar mais; a limitada garante o preço, mas pode não executar. (2) **Comprar com ordem limitada**, passo a passo na boleta real: a boleta começa em Comprar e A mercado; o cursor clica em "Limitada" e a boleta muda na hora; digita o preço; confirma; a ordem aparece pendente e executa quando o preço chega. O conceito "preço limite" sai da lista do card da boleta e da renda variável, e o livro de ofertas da figura é o mesmo exemplo que aquele card usa em "De onde vêm essas ofertas". **Módulos:** `topics/order-types.tsx` vira a figura, um tópico novo para o passo a passo, as entradas em `lib/topics.ts` e o ID novo em `shared/lib/tutorial-topic-ids.ts`. Usa o cursor reto do card dos passo a passo.

### F427 · arquivado em 2026-12-23

*Kanban:* Médias móveis em dois tópicos: o que é e como ler · Melhoria · ✅ Concluído · atende N25, N19 · decisões D27, D28 · marco M28

**F427 — Médias móveis em dois tópicos: o que é e como ler.** Serve N25 e N19; condicionado por D27 e D28. **Hoje:** "Médias móveis" junta a definição (passos 1 a 3) e a leitura (passo 4), e o uso fica num "Bom e ruim" de texto longo. **O que muda:** dois tópicos na trilha "Ler o gráfico". (1) **O que é uma média móvel**: os passos 1 a 3 de hoje, com a mesma figura. (2) **Como ler as médias móveis**, uma cena por caso, cada uma com a sua parte da figura acesa: a curta cruza a longa para cima, o que costuma ser lido como sinal de alta; cruza para baixo, sinal de baixa; e a ressalva, num mercado andando de lado, em que as linhas se cruzam várias vezes e cada sinal falha. A cena diz também que o sinal vem atrasado (no exemplo de hoje, veio no dia 11, com o preço já 24% acima). O texto fala em "costuma ser lido como" e não em "indica", porque a evidência de que o cruzamento dá lucro é fraca e mista. O "Bom e ruim" em textão sai: as cenas o mostram. **Módulos:** `topics/moving-averages.tsx` dividido em duas cenas, as entradas em `lib/topics.ts`, o ID novo em `shared/lib/tutorial-topic-ids.ts`; o ⓘ das médias no gráfico aponta para "O que é", e o "Como ler" fica ligado ao fim dele.

### F428 · arquivado em 2026-12-23

*Kanban:* Chamada de margem vende ao preço da abertura · Correção · ✅ Concluído · atende N33, N43 · marco M28

**F428 — Chamada de margem vende ao preço da abertura.** Serve N33 e N43. **Hoje:** a operação com a parte do jogador abaixo de 30% no fechamento recebe a chamada e tem até a abertura seguinte; na abertura, `_enforce_margin_calls` (`backend/features/simulation/simulation.py`) roda antes de `update_market_data` e fecha a operação inteira ao preço do fechamento que disparou a chamada (`call.price`). Com isso, a queda na abertura não pesa: no exemplo do Como jogar, a chamada a R$ 28 vende a R$ 28 e sobram R$ 800 dos R$ 2.000, quando o tópico diz R$ 27 e R$ 700. E como a checagem da abertura reusa o mesmo fechamento, a abertura acima do gatilho não cancela a chamada. **O que muda:** como numa corretora, a venda forçada sai no preço do momento. Na abertura, depois de o candle do dia entrar e antes de o livro executar qualquer ordem, a parte do jogador é medida de novo com o preço de abertura: se continua abaixo de 30%, a operação fecha inteira a esse preço; se a ação abriu de volta acima do gatilho, ou se o jogador reduziu a posição, não há venda. O aviso de corte (`MarginCutLineDTO`) traz o preço e o resultado da abertura. Desdobramentos e proventos do dia continuam entrando antes, e a medida já vê a unidade nova. **Testes:** abertura abaixo do fechamento vende mais barato e o prejuízo cresce; abertura acima do gatilho não vende; venda a descoberto com abertura acima vende mais caro; caixa negativo depois do corte continua gerando a pendência de saldo negativo. **Módulos:** `simulation.py` (`_enforce_margin_calls` e a ordem dentro do pregão), `features/variable_income/leverage.py` (o status ao preço dado) e os testes da chamada de margem.

### F429 · arquivado em 2026-12-23

*Kanban:* Nota de risco conta a margem e a venda a descoberto como dívida · Melhoria · ✅ Concluído · atende N33 · marco M28

**F429 — Nota de risco conta a margem e a venda a descoberto como dívida.** Serve N33. **Hoje:** a parte de alavancagem da nota (40 dos 100 pontos, `backend/features/credit/rating.py`) é dívida ÷ patrimônio, e a dívida é só a do crédito bancário (`credit_book.debt`, somado em `simulation_engine.py`). Quem tem R$ 10.000 e compra R$ 30.000 com R$ 20.000 de margem fica com alavancagem 0 e os 40 pontos inteiros; a margem só pesa de forma indireta, quando o prejuízo encolhe o patrimônio. **O que muda:** a dívida da nota passa a somar o crédito bancário, o empréstimo da compra com margem e o valor de mercado das ações vendidas a descoberto (a obrigação de recomprá-las). O patrimônio continua o líquido de hoje, que já desconta o empréstimo e põe a posição vendida como negativa. No exemplo, a alavancagem vai de 0 para 2 (R$ 20.000 ÷ R$ 10.000) e a parte de alavancagem cai de 40 para 0 pontos. A regra vale para todo cliente com nota, jogador ou bot. Na partida em curso, a nota muda no próximo fechamento de mês. A dica da alavancagem na tela do crédito passa a dizer o que entra na conta. **Testes:** compra com margem e venda a descoberto sobem a alavancagem; só crédito dá o mesmo número de hoje; patrimônio zero ou negativo continua sem pontuar. **Módulos:** `rating.py`, `simulation_engine.py` (a dívida que vai para a nota), `credit_book.py` (o retrato mensal) e o texto da métrica no front.

### F430 · arquivado em 2026-12-23

*Kanban:* Trilha "Operar alavancado" do Como jogar · Feature · ✅ Concluído · atende N25, N33 · decisões D27, D28 · marco M28

**F430 — Trilha "Operar alavancado" do Como jogar.** Serve N25 e N33; condicionado por D27 e D28. **Hoje:** o corte de perdas forçado só existe na compra com margem e na venda a descoberto, e o Como jogar não ensina nenhuma das duas; a figura do corte não mostra onde fica o gatilho nem a venda terminando em prejuízo, e a Alavancagem fala só do empréstimo. **O que muda:** a trilha "Operar alavancado", na Renda variável, com quatro tópicos em ordem. (1) **Alavancagem**, ampliada para as três formas de operar com mais do que se tem: o empréstimo, a compra com margem e a venda a descoberto, e a nota de risco contando as três. (2) **Compra com margem**, passo a passo na boleta real: escolher a margem, a boleta mostra o valor emprestado e o juro, confirmar, e o gráfico da ação mostra a linha da chamada com a área hachurada embaixo, a faixa de preço em que a posição é encerrada à força. (3) **Venda a descoberto**, passo a passo: vender sem ter a ação, a boleta mostra a garantia presa, o aluguel e os proventos que o vendido paga, e o gráfico mostra a hachura acima da linha da chamada. (4) **Corte de perdas forçado**: a figura ganha a linha do gatilho com a área hachurada, o fechamento entrando nela e a venda na abertura terminando em prejuízo (a R$ 27, dos R$ 2.000 sobram R$ 700). Os conceitos "compra com margem e o juro dela" e "venda a descoberto, o aluguel e os proventos" saem do card da boleta e da renda variável e viram estes passo a passo. **Módulos:** `topics/` (Alavancagem, dois passo a passo novos, o corte), as entradas em `lib/topics.ts`, os IDs em `shared/lib/tutorial-topic-ids.ts`; o passo a passo reusa a hachura de `features/variable-income/lib/order-lines-primitive.ts` no gráfico do palco. Depende da venda na abertura e da nota contando a margem, porque os textos as descrevem.

### F431 · arquivado em 2026-12-23

*Kanban:* Correções do playtest de 21/12: sorteio pela nota, formulário do gasto, juros compostos e cenas do Como jogar · Correção · ✅ Concluído · atende N25, N15, N34 · marco M28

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

### F432 · arquivado em 2026-12-23

*Kanban:* Varredura das animações do Como jogar · Spike · ✅ Concluído · atende N25 · marco M28

**F432 — Varredura das animações do Como jogar.** Pedido no playtest de 21/12/2026: boa parte dos 88 tópicos foi feita sem a impeccable e ficou abstrata, mostrando só números e cartões, o que quase não ensina. A Lilo apontou os que viu (os cards de refazer de cada trilha) e pediu uma passada geral nos outros. **Como:** Haikus assistem cada tópico no navegador (app de teste, foto por passo) e leem a cena, e classificam cada um: figura própria que mostra o mecanismo (bom), abstrato ou parecido com os outros (números e cartões, sem a causa), quebrado, ou em dúvida. O caso em dúvida vai a um Opus, e se a dúvida continuar, à Lilo. **Referência do que é bom:** "Nota de risco" e "Correlação" (figura dedicada ao conceito; se a varredura acusar essas duas, é falso positivo) e o desenho aprovado dos juros compostos. **Entrega:** uma tabela por trilha (tópico · o que a cena mostra · veredito · o que falta ensinar), e só o que a Lilo escolher pelo nome entra num card de refazer. Os tópicos já listados nos cards de refazer ficam de fora.

### F433 · arquivado em 2026-12-23

*Kanban:* Skill de animação para o Como jogar: pesquisa e teste com e sem · Spike · ✅ Concluído · atende N25 · marco M28

**F433 — Skill de animação para o Como jogar: pesquisa e teste com e sem.** Pedido no playtest de 21/12/2026: as animações de conceito feitas sem a impeccable ficaram abstratas (números e cartões na tela), e a pergunta é se existe uma skill ou plugin de animação que melhore o resultado, como a impeccable melhorou o desenho de tela no experimento de 07/12 (`.claude/trabalho/experimento/gabarito.md`). **Passos:** (1) Pesquisa geral, sem citar Instagram: skills e plugins do Claude Code para animação e ilustração didática na web (SVG, Motion, Remotion, Lottie e o que mais aparecer), feita por Haikus em buscas separadas. (2) Só depois, a pesquisa das animações do Instagram "feitas com Claude": o que estão usando. (3) Uma ferramenta só entra no teste se as duas pesquisas, feitas sem saber uma da outra, chegarem nela. (4) Teste cego no molde do experimento de 07/12: o mesmo tópico (um dos que a Lilo apontou como ruins, por exemplo "Prêmio de risco do Tesouro") desenhado pela impeccable sozinha e pela impeccable com a skill nova, duas variantes cada, fotos e vídeo rotulados só por letra, com o custo de cada rodada medido. (5) O resultado decide se as rodadas de refazer as animações usam a skill. **Liberdade da cena:** a cena não precisa ser só gráfico animado; pode ter objetos, ícones, calendário, outros tipos de gráfico, desde que deixe o conceito mais didático.

### F434 · arquivado em 2026-12-23

*Kanban:* "Bom e ruim" com o bom separado do ruim · Melhoria · ✅ Concluído · atende N25, N15 · marco M28

**F434 — "Bom e ruim" com o bom separado do ruim.** Pedido no playtest de 21/12/2026: o aviso "Bom e ruim" dos tópicos de conceito é um bloco azul com "Bom: … Ruim: …" num parágrafo só (`frontend/features/tutorial/components/topic-view.tsx:44-58`, campo `callout: string` em `frontend/features/tutorial/lib/topics.ts:59-60`), e os dois lados se confundem. A ideia dela: o bom em verde e o ruim em vermelho, ou em seções. **Antes do código:** o desenho pela impeccable, com o "Juros compostos" de hoje e duas variantes. O `callout` vira dois campos (`good` e `bad`) nos 79 tópicos de conceito que têm o aviso; os três sem ele (ordem a mercado e limitada, médias móveis, como ler as médias móveis) continuam sem. Decidido em 21/12/2026: 76 avisos seguem "Bom: … Ruim: …" e se dividem por script; os três em prosa corrida (Onde pôr o dinheiro, Alavancagem e Nota de risco) são reescritos em bom e ruim, e a Lilo confere os textos antes do commit.

### F435 · arquivado em 2026-12-23

*Kanban:* Animações dos Fundamentos refeitas pela impeccable · Melhoria · ✅ Concluído · atende N25 · marco M28

**F435 — Animações dos Fundamentos refeitas pela impeccable.** Pedido no playtest de 21/12/2026: os tópicos de "Antes de investir" feitos sem a impeccable ficaram abstratos e destoam dos bons. **Tópicos:** "Onde pôr o dinheiro"; "Risco e retorno" (ocupa espaço e ilustra pouco); "Diversificação"; "Inflação e retorno real" (talvez esteja bom: rever se dá para melhorar); "Liquidez e prazo"; "A previsão da meta". **Como (igual nos três cards de refazer):** a impeccable desenha cada tópico na sessão principal, com a cena de hoje ao lado e duas variantes, e com a skill de animação se o teste dela der vantagem. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não só os números e cartões (o exemplo da Lilo é o prêmio de risco do Tesouro, que só faz sentido com a dívida subindo e descendo ao lado). A cena pode ter objetos, ícones, calendário e outros gráficos além da animação. O roteiro dos passos fica onde está bom e muda onde a cena nova pedir. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos. Tópicos que a varredura achar e a Lilo escolher entram no card da trilha deles.

### F436 · arquivado em 2026-12-23

*Kanban:* Animações da Renda variável refeitas pela impeccable · Melhoria · ✅ Concluído · atende N25, N19 · marco M28

**F436 — Animações da Renda variável refeitas pela impeccable.** Pedido no playtest de 21/12/2026: os tópicos de conceito da renda variável feitos sem a impeccable ficaram abstratos ou quebrados. **Tópicos:** "Preço médio" (o roteiro está bom; melhorar a ilustração e o exemplo); "Ordem com gatilho (stop)"; "Alvo e proteção"; "Corte de perdas forçado" (a linha de corte aparece desde o começo, e a cena mostra o lucro ou o prejuízo da posição); "Como ler um padrão de vela" (completamente quebrado); "Proventos, DY e YoC" (por exemplo, um calendário com os meses passando e os proventos caindo); e "Níveis de Fibonacci", conferido depois que o conserto do gráfico de linhas fizer a cena aparecer. **Junto, achado na varredura:** no "Resumo técnico", o passo 3 põe os rótulos "dia 50" e "R$ 38,50" um em cima do outro no gráfico. "Comprar com margem" e "Vender a descoberto" só voltam aqui se, depois do conserto, ainda estiverem ruins. **Como (igual nos três cards de refazer):** a impeccable desenha cada tópico na sessão principal, com a cena de hoje ao lado e duas variantes, e com a skill de animação se o teste dela der vantagem. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não só os números e cartões (o exemplo da Lilo é o prêmio de risco do Tesouro, que só faz sentido com a dívida subindo e descendo ao lado). A cena pode ter objetos, ícones, calendário e outros gráficos além da animação. O roteiro dos passos fica onde está bom e muda onde a cena nova pedir. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos. Tópicos que a varredura achar e a Lilo escolher entram no card da trilha deles.

### F437 · arquivado em 2026-12-23

*Kanban:* Animações da Renda fixa e do Tesouro refeitas pela impeccable · Melhoria · ✅ Concluído · atende N25 · marco M28

**F437 — Animações da Renda fixa e do Tesouro refeitas pela impeccable.** Pedido no playtest de 21/12/2026. **Tópicos:** "Aplicar em renda fixa" (entre o passo 2 e o 3 o tempo passa, mas a cena salta direto do depósito para o resgate e parece que o dinheiro entra e sai na hora: falta mostrar o tempo correndo e o dinheiro rendendo); "Marcação a mercado"; "Conta em dólar" e "Selic, Prefixado e IPCA+" (achados na varredura: a cena é uma pilha de cartões que acende um por passo, sem desenhar o dólar contra o CDI nem a régua que compara os três títulos); "Prêmio de risco do Tesouro" (abstrato demais: o jogador não vê que o prêmio vem da dívida, e a cena precisa da dívida subindo e descendo ligada ao prêmio). **Como (igual nos três cards de refazer):** a impeccable desenha cada tópico na sessão principal, com a cena de hoje ao lado e duas variantes, e com a skill de animação se o teste dela der vantagem. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não só os números e cartões (o exemplo da Lilo é o prêmio de risco do Tesouro, que só faz sentido com a dívida subindo e descendo ao lado). A cena pode ter objetos, ícones, calendário e outros gráficos além da animação. O roteiro dos passos fica onde está bom e muda onde a cena nova pedir. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos. Tópicos que a varredura achar e a Lilo escolher entram no card da trilha deles. **Decidido em 21/12/2026, no teste da skill de animação:** o "Prêmio de risco do Tesouro" parte do desenho do termômetro da dívida (a dívida de 0 a 120% do PIB ao lado dos três títulos novos, com a barra base e o prêmio por cima), e a cobertura automática sai do tópico. O passo 3 diz que quem compra ganha a taxa maior e que, se a dívida cai, o prêmio cai junto; o passo 4 mostra o governo pagando mais juros em cada título novo e perdendo aprovação, mais entre investidores e aposentados. O aviso fica: bom, aproveitar um prêmio alto sabendo que ele vem do risco do país; ruim, como presidente, deixar a dívida passar de 50% do PIB faz cada título novo sair mais caro para o governo e derruba a aprovação. A "Marcação a mercado" passa a contar que a perda se realiza na venda, seja o jogador vendendo, seja a cobertura vendendo para pagar uma despesa, e que quem compra com a taxa alta leva vantagem. **Método dos tópicos refeitos (aqui e nas outras duas trilhas):** em cada tópico, uma variante sai da impeccable sozinha e a outra da impeccable com o Motion, embaralhadas e às cegas; depois de 3 ou 4 tópicos, o placar decide o método dos restantes.

### F438 · arquivado em 2026-12-23

*Kanban:* Alíquota própria do setor, de 0% ao teto, numa régua só · Feature · ✅ Concluído · atende N34, N15 · marco M28

**F438 — Alíquota própria do setor, de 0% ao teto, numa régua só.** Pedido no playtest de 21/12/2026. No diálogo de nova medida de imposto do setor, o seletor "Taxar a mais | Isentar" e a barra "Quanto (pontos)" (`frontend/features/government/components/new-measure-dialog.tsx:332-370`) complicam o que no imposto geral é uma régua só. **Decidido em 21/12/2026:** o seletor sai e fica uma régua em %, igual à da alíquota geral: vai de 0% (Isento) até a alíquota geral mais 20 pontos, nasce na alíquota de hoje do setor com a marca "Hoje X%", e a descrição embaixo acompanha a posição. Abaixo da geral, a régua dá um benefício fiscal: o setor paga menos que a média (com a geral em 15%, um setor em 10%). Hoje o motor só aceita isentar (0%) ou somar de 0,1 a 20 pontos à geral (`backend/features/government/government_book.py:3564-3571`), porque a expansão de governo nasceu com esses dois exemplos de medida. **O motor guarda a distância da geral:** a régua mostra a alíquota em %, e a medida grava quantos pontos o setor fica acima ou abaixo da geral (de −geral a +20; 0% continua a isenção). Com a geral em 15%, "Energia 10%" grava −5 pontos; se a geral for a 20%, a energia vai a 15%, e o day trade do setor anda os mesmos pontos (20% − 5 = 15%), como os pontos de hoje (`backend/features/variable_income/income_tax.py:219-230`, `:329-342`). Os saves da 5.0 abrem sem conversão. Se a geral cair abaixo da distância, a alíquota do setor para em 0%. Voltar à geral também é uma escolha da régua. **Efeitos do benefício parcial, pela fração do desconto:** a parte do imposto que o setor deixou de pagar (desconto ÷ geral) pesa no preço e nos eleitores. Com a geral em 15%, um setor a 7,5% tem metade do desconto: as ações sobem 5% em 6 meses, em vez dos 10% da isenção (`backend/features/government/sector_boost.py:20,46-48`), e os eleitores reagem a meio passo da isenção (`backend/features/government/voters.py:535-563`). A isenção total e o acima da geral ficam como hoje: a isenção vale 1 passo e +10% no preço, e cada 5 pontos acima vale 1 passo ao contrário, sem mexer no preço. **Promessa:** a de setor continua só isentar, cumprida com a régua em 0% (`backend/features/government/promises.py:88-90`, `frontend/features/government/components/promise-editor.tsx`). **Também muda:** a tabela "Medidas por setor" (`frontend/features/government/components/taxes-card.tsx:130-164`) e o orçamento (`backend/features/government/budget.py:137-154`) mostram a alíquota do setor; o guia do governo (`docs/docs/como-usar/governo.md:196-201`) passa a descrever a régua. **Testes:** pytest do pedido (0%, abaixo da geral, igual à geral, no teto, acima do teto recusado), do IR com setor abaixo da geral no comum e no day trade, do impulso e dos eleitores pela fração do desconto, e do save com as medidas de hoje; vitest da régua.

### F439 · arquivado em 2026-12-23

*Kanban:* Animações de Fundos e gestoras refeitas pela impeccable · Melhoria · ✅ Concluído · atende N25 · marco M28

**F439 — Animações de Fundos e gestoras refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. **Tópico de teste:** "Taxas da gestora e marca d'água" (a taxa de performance só incide sobre o que passa do pico anterior, e hoje isso é só número). **Os outros:** "Ágio, P/VP e preço de ranking" (a diferença entre o valor da cota e o preço nunca é desenhada); "Rendimento da gestora"; "Emissão de cotas"; "Controle e fusão". **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

### F440 · arquivado em 2026-12-23

*Kanban:* Animações da Análise refeitas pela impeccable · Melhoria · ✅ Concluído · atende N25 · marco M28

**F440 — Animações da Análise refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. Aqui a cena só acende cartões com os números do texto, sem figura do que eles explicam. **Tópico de teste:** "Giro e custo de impacto" (nenhuma figura mostra a compra que empurra o preço). **Os outros:** "Retorno sobre o aportado" (falta o aporte contra o ganho); "Ler o backtest". **Junto, fora da rodada de teste:** no "Retorno anual e acumulado", o passo 2 diz que o patrimônio "passa de R$ 13.000"; o texto passa a dizer o valor que a barra mostra, R$ 13.200. **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

### F441 · arquivado em 2026-12-23

*Kanban:* Animações do Crédito refeitas pela impeccable · Melhoria · ✅ Concluído · atende N25 · marco M28

**F441 — Animações do Crédito refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. **Tópico de teste:** "Atraso e cheque especial" (o juro que se acumula com o tempo não aparece). **Os outros:** "Consignado"; "Juro do empréstimo e Tabela Price" (o gráfico das parcelas fica vazio nos passos 1 e 2, que falam do juro, e só aparece no 3). **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

### F442 · arquivado em 2026-12-23

*Kanban:* Animações de Governo e economia refeitas pela impeccable · Melhoria · ✅ Concluído · atende N25 · marco M28

**F442 — Animações de Governo e economia refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. Vale para os 14 tópicos da trilha. **Tópico de teste:** "As ligações da economia" (quatro efeitos em cadeia, Phillips, hiato, impulso fiscal e efeito expulsão, que hoje são quatro cartões soltos). **Os outros:** A SELIC e o Copom; Juro real e inflação; O dólar e a bolsa; A conta do governo; Impostos, gastos e a fila das medidas; A base do governo; Emendas e favorecimento; Como os votos viram cadeiras; Pesquisas: intenção, válidos e margem; Apoio, rejeição e afinidade; Promessas, capital político e legado; Estatais; Fundar, vender e o Fundo Soberano. Em alguns deles o cartão aceso não é o que o texto do passo cita; a cena nova acerta a ordem. **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

### F443 · arquivado em 2026-12-23

*Kanban:* Animações de Sua profissão refeitas pela impeccable · Melhoria · ✅ Concluído · atende N25 · marco M28

**F443 — Animações de Sua profissão refeitas pela impeccable.** Achado na varredura das animações do Como jogar, em 22/12/2026: a cena de todos estes tópicos é uma pilha de cartões de texto que acende um por passo, com a metade de cima do palco vazia, e a Lilo julgou que isso quase não ensina. Vale para os 13 tópicos da trilha. **Tópico de teste:** "O Bancário e o Tesouro prefixado" (junta a profissão a um título, e a ligação entre os dois só existe no texto). **Os outros:** A renda da profissão; Demissão e imprevisto de saúde; Experiência no setor; O regime CLT; A sala do Corretor; O capital da empresa; O preço do Autônomo; O dólar travado do Exportador; O aluguel do Locador; O primeiro emprego; O Auxílio e o Pé-de-Meia; A previdência do Aposentado. **Como:** primeiro uma rodada de teste só com o tópico de teste: a impeccable desenha a cena com a de hoje ao lado, pelo método que o placar dos cards de refazer já decidiu, e a Lilo julga se ficou bem mais fácil de entender. Se ficou, os outros tópicos da trilha seguem do mesmo jeito; se não, o card fecha só com o tópico de teste. A cena ensina o mecanismo: mostra a causa ligada ao efeito, e não uma pilha de cartões que acende um por passo. Referência do que é bom: "Nota de risco", "Correlação" e o desenho aprovado dos juros compostos.

### F444 · arquivado em 2026-12-23

*Kanban:* Visual da docs com a identidade do jogo · Docs · ✅ Concluído · atende N25 · decisões D21 · marco M28

**F444 — Visual da docs com a identidade do jogo.** Serve N25; condicionado por D21. **Para quem:** quem lê a docs, dentro e fora do jogo: o jogador leigo, quem avalia o projeto e, na API, quem escreve um bot. **Hoje:** a docs é o tema padrão do Docusaurus (`docs/src/css/custom.css` é o do template, só com o azul trocado) e não usa nada do `DESIGN.md` do jogo. Medido na crítica: sem busca; linhas de 93 a 119 caracteres em 1920; rodapé de 270 px, que no fim da página empurra a barra lateral para cima; na API, rótulos e tags em inglês, 27 categorias soltas (a "Operations" junta 22 rotas de três telas), exemplo que abre em C# e aponta para um servidor sem endereço, e os campos `type` e `action` da ordem sem os valores aceitos. **Decidido em 22/12/2026**, a partir de um desenho iterado com a impeccable: (1) **Moldura:** topo com Documentação, API, Novidades, busca, GitHub e tema; menu da esquerda azul-marinho, igual à barra lateral do jogo, nos dois modos de cor; rodapé de uma linha; IBM Plex Sans, com a Mono só em código; os tokens do `DESIGN.md` no `custom.css`. (2) **Introdução:** a frase principal, um parágrafo e os botões de baixar e de primeiros passos ao lado de uma captura grande do jogo; abaixo, três colunas (Quero jogar, Quero entender, Quero programar), cada página com uma linha que a explica; depois, "Como usar, por assunto" e "Tipos de partida" lado a lado. (3) **Guia:** cerca de 70 caracteres por linha, o recorte da tela logo abaixo do título da seção, índice à direita. (4) **Busca local** no topo, com Ctrl+K, índice gerado no build e nenhum serviço externo, cobrindo os guias. (5) **API no Scalar**, em português e no tema da docs, no lugar do docusaurus-openapi-docs: lê o `openapi.json`, mostra sempre a versão em desenvolvimento e fica fora das versões congeladas da docs; curl primeiro; o botão de testar fica escondido, porque o site publicado não alcança o servidor de quem lê. Os endereços antigos de `/api/...` redirecionam para a página nova. (6) **OpenAPI 100% gerada do código**, sem descrição, exemplo ou página de entrada escritos à mão: um enum de tags em português em que cada tag declara o seu bloco (Sessão, Mercado e ordens, Carteira, Governo, Gestoras, Sistema), usado pelos routers e de onde o app gera o `x-tagGroups`; "Operations" se divide em Renda variável, Renda fixa e Tesouro; o endereço do servidor local entra no app; `type` e `action` passam a usar os enums que já existem. Mudou o OpenAPI, `pnpm openapi`. **Depois:** imagens novas dos guias vêm da demonstração regravada (F139). Gatilho: depois da reorganização da docs.

### F56 · arquivado em 2026-12-25

*Kanban:* Novidades no app · Feature · ✅ Concluído · atende N14 · marco M30

**F56 — Novidades no app.** Serve N14. Como as notas de patch de um jogo: o `CHANGELOG.md` da F51 vai junto no executável, o backend o serve com a versão, e o lobby mostra as novidades da versão atual.

**Decidido em 25/12/2026** (desenho com 2 variantes, escolhida a faixa de aviso):

- Na primeira abertura depois de atualizar, uma faixa sob o convite diz "O que há de novo na X" com o começo do resumo, "Ver novidades" e fechar. Ela some quando a pessoa abre ou fecha, e o navegador guarda a última versão vista.
- O histórico fica num cartão "Novidades" em Fora da partida, com o número da versão.
- A janela é uma leitura de cima para baixo: o resumo da versão em lista, uma frase por item; o aviso sobre as partidas salvas, em verde quando continuam valendo e em amarelo quando a versão quebra algo; as listas de Novidades, Correções, Desempenho e Quebras fechadas, com a contagem; e, embaixo, as versões anteriores para abrir.

### F445 · arquivado em 2026-12-25

*Kanban:* Gestora que compra com margem e vende a descoberto · Feature · ✅ Concluído · atende N43, N33 · decisões D29 · marco M30

**F445 — Gestora que compra com margem e vende a descoberto.** Serve N43 e N33; condicionado por D29. Depende do dinheiro dos investidores com limite (F447), porque alavancar sobre um caixa que cresce sem limite só amplia o ciclo das emissões. Pedido do uso: operando a gestora, fez falta apostar na queda e comprar com dinheiro da corretora. Hoje as duas operações são só da conta pessoal, e na boleta da gestora o campo some sem explicação; a gestora só se endivida pelo empréstimo comum, em nome dela.

**O que já existe.** O livro das operações alavancadas (`LeverageDesk`, `backend/features/variable_income/leverage.py`) é por conta, e o patrimônio da gestora já soma posição vendida, garantia e empréstimo da margem (`_equity_term`, `simulation_engine.py`): a cota refletiria a operação sem conta nova.

**O que muda.**
- **Tipo da gestora:** escolhido na fundação, ele limita quanto do patrimônio pode ficar preso em garantia: conservadora até 20%, ações até 40% e multimercado até 70%. A operação abre com 50% de garantia, então 70% sustentam uma posição de até 1,4 vez o patrimônio. Trocar o tipo depois passa pela assembleia.
- **Dinheiro próprio em jogo:** para alavancar, o gestor e os co-gestores precisam ter juntos **10% das cotas**, em qualquer tipo, porque a taxa de performance premia a alta e a perda é dividida com os cotistas. Cada emissão dilui o fundador, então crescer e alavancar pede comprar cotas junto. Abaixo dos 10%, a operação aberta continua e nenhuma nova abre.
- **Quem opera:** o gestor principal e o co-gestor.
- **Recusas:** `_ensure_can_leverage` (`simulation.py`) deixa passar a gestora dentro do limite, e a boleta (`canLeverage`, `order-ticket.tsx`) mostra o campo e o quanto do limite está em uso.
- **Custo, chamada de margem e corte:** o custo diário e a chamada percorrem `_participants()`, que tem só pessoas e bots. Sem incluir as gestoras, a operação delas não pagaria aluguel nem juro e nunca seria cortada. É a parte obrigatória do card.
- **Quem recebe o aviso:** a chamada de margem da gestora vai para quem a administra.
- **Documentação:** as páginas de estratégias, da carteira e do catálogo de estratégias dizem que a gestora não alavanca. A página da gestora ganha os limites com a fonte e a data-base: o art. 73 do [Anexo Normativo I da Resolução CVM 175](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/100/resol175consolid_Anexo01.pdf), que limita a garantia do fundo a 20%, 40% ou 70% do patrimônio conforme o tipo.

- **Alvo e proteção na ordem de entrada** entram junto: `_ensure_can_attach_exit` (`simulation.py`) passa a aceitar a conta da gestora.
- **O que o cotista vê** antes de comprar a cota: o tipo, o limite e quanto dele está em uso.
- **As gestoras de uma partida salva** ficam conservadoras.

**Quebra da gestora.** Uma alta forte contra a venda a descoberto pode custar mais do que a gestora tem, e hoje o jogo não tem fechamento de gestora. Com o patrimônio em zero ou menos depois do corte forçado:
- as ordens são canceladas, as posições encerradas, e a cota sai do mercado a zero;
- o cotista perde o que pôs e nada além, como no fundo de responsabilidade limitada, e a perda entra na apuração de IR dele como uma venda a zero;
- a corretora absorve o que a gestora ainda devia (empréstimo, margem e taxa a pagar);
- o jornal noticia, e a página da gestora fica só para consulta, como a da incorporada.

**Fora do card:** o Fundo Soberano, que é dinheiro público, e a estratégia automática da gestora.

**Aceite:** a operação da gestora paga aluguel e juro, recebe a chamada e é cortada como a pessoal; a que passa do limite do tipo ou tem menos de 10% com quem administra é recusada com o motivo; uma alta que zera o patrimônio fecha a gestora sem deixar dívida para cotista nem gestor.

### F446 · arquivado em 2026-12-25

*Kanban:* Cota de gestora que oscila todo dia · Melhoria · ✅ Concluído · atende N23 · marco M30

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

### F447 · arquivado em 2026-12-25

*Kanban:* Dinheiro dos investidores com limite na emissão de cotas · Melhoria · ✅ Concluído · atende N23 · marco M30 · dependência de F453

**F447 — Dinheiro dos investidores com limite na emissão de cotas.** Serve N23. Depende da cota que oscila todo dia (F446), porque a média dos fechamentos só dilui uma compra manipulada quando o preço volta à referência. Do playtest de 23/12: dá para ganhar a partida em poucos anos repetindo a emissão de cotas.

**Como o ciclo funciona.** Quem administra funda a gestora, aplica em renda fixa, compra as cotas que sobraram para criar ágio, emite de novo e repete. Cada regra funciona como foi escrita; juntas, elas criam dinheiro:
- O formador compra a sobra da emissão com caixa sintético, sem limite (`_maker_buys_leftover` em `backend/features/funds/fund_book.py`, `subscribe_maker` em `backend/core/maker_account.py`).
- O quanto ele compra vem do maior entre o desempenho e o ágio (`maker_attractiveness`), e o ágio vem do último negócio, de qualquer tamanho e idade.
- Cada emissão pode dobrar as cotas (`ISSUANCE_LIMIT`), sem intervalo entre elas, e as taxas incidem sobre todas as cotas.

**Medido em duas partidas:** uma gestora foi de R$ 40 mil a R$ 1,7 bilhão em seis anos, com 20 emissões, R$ 1,485 bilhão vindo do formador e 99,9% das cotas nas mãos dele. Na outra, cerca de R$ 22 mil em cotas compradas pelo fundador seguraram um ágio de 19,5% por quatro meses, e a emissão seguinte vendeu R$ 999 mil ao formador.

**Decidido.**
- **Um bolso finito, comum a todas as gestoras.** É o dinheiro dos investidores de fora da sala, e ele paga o dinheiro novo que entra numa gestora: a sobra da emissão e a parte do formador na oferta de abertura (`_open_offer`), porque sem ela fundar gestoras em série repetiria o ciclo. Bolso vazio é emissão que não vende. O modelo é o [Realistic Money Supply](https://www.capitalismlab.com/banking-dlc/realistic-money-supply/) do Capitalism Lab.
- **O tamanho acompanha o que a sala aportou:** R$ 2 para cada R$ 1 de caixa inicial e de aporte mensal, de pessoas e bots. Quatro jogadores com R$ 10 mil e R$ 500 por mês dão R$ 80 mil no começo e cerca de R$ 320 mil em 5 anos. Contar só o caixa inicial deixaria o bolso parado enquanto a sala cresce. O aportado é a mesma conta do "Retorno sobre o aportado".
- **Cresce com o PIB nominal:** a cada mês, o que já entrou no bolso cresce 1/12 da soma do PIB em 4 trimestres com o IPCA em 12 meses, entre 0% e 15% ao ano. Com PIB de 2% e IPCA de 5%, são 7% ao ano. O máximo impede uma disparada da economia de encher o bolso.
- **O livro diário fica fora do bolso.** O formador continua comprando e vendendo cota no livro como hoje, sem limite, para nenhum cotista ficar preso. A venda dele no livro também não devolve dinheiro ao bolso: se devolvesse, comprar e vender em círculo o encheria de graça. O que volta ao bolso é o rendimento que as gestoras pagam ao formador.
- **Duas emissões que fecham no mesmo dia** dividem o bolso na proporção do que cada uma venderia sem o limite.
- **Aparece na tela:** quanto há no bolso e quanto está livre, antes de emitir.
- **Regra do lobby, ligada por padrão.** Desligada, o formador compra sem limite, como hoje. A partida salva antes da regra continua com ela desligada: as regras moram num JSON, e o campo ausente assume o padrão do DTO, então a migration grava "desligada" nas partidas que já existem.
- **O ágio que conta na emissão é a média simples dos fechamentos dos últimos 20 pregões**, com o bolso ligado ou desligado: um dia manipulado pesa 1/20. A média ponderada por quantidade (`ranking_price`) não serve aqui, porque numa cota quase sem negócio a compra do fundador é a janela inteira.

**O que isso revê:** o ágio da emissão pelo fechamento anterior ao anúncio e a compra da sobra sem limite, escolhidos quando a emissão ganhou compradores automáticos.

**A medir na implementação.** O 2 é ponto de partida, e o risco é travar a gestora honesta: a medição compara 2 e 3 e fica com o menor que passa no aceite. A venda aos poucos no livro continua sem limite; a medição diz quanto dinheiro o fundador tira por ali.

**Aceite:** a receita repetida na partida de teste, com o antes e o depois de duas medidas: a parte do patrimônio da gestora que veio do formador e o que o fundador recebeu em taxas. Uma gestora que só investe bem, sem o ciclo, ainda vende as primeiras emissões.

### F448 · arquivado em 2026-12-25

*Kanban:* Taxa e distribuição que pesam na escolha do cotista · Melhoria · ✅ Concluído · atende N23 · marco M30

**F448 — Taxa e distribuição que pesam na escolha do cotista.** Serve N23. Depende do dinheiro dos investidores com limite (F447): com dinheiro infinito, ninguém precisa escolher entre duas gestoras. Do playtest de 23/12: cobrar menos ou distribuir mais não dá vantagem nenhuma sobre a gestora concorrente.

**Hoje.** Quem compra cota sozinho (o formador na sobra da emissão e os bots da estratégia "Cotas de gestoras", `backend/features/strategy/fund_quotas.py`) olha só o desempenho contra o CDI e o ágio. A taxa entra de lado, porque reduz o rendimento: 1 ponto a mais por ano tira cerca de meio ponto na janela de 126 pregões. A distribuição é neutra, porque o desempenho soma o que foi distribuído.

**A ideia: dois públicos, cada um com a sua parte do dinheiro dos investidores.**
- **Renda:** prefere a gestora que distribui bem e com regularidade, como quem compra fundo imobiliário.
- **Crescimento:** prefere taxa baixa e lucro reinvestido, como quem compra um ETF.

Duas gestoras passam a conviver ganhando públicos diferentes, e a taxa e a distribuição viram escolha de estratégia. A tela da gestora diz qual público ela atrai e o que a afasta do outro.

**Decidido.**
- **O desempenho abre a porta.** Gestora que perde do CDI na janela de 126 pregões não recebe nada, por mais barata que seja e mesmo com ágio. A que ganha tem a atratividade de hoje (`maker_attractiveness`) multiplicada por um fator de 0,5 a 1,5, um por público:
  - **Crescimento:** 1,5 menos a média de três frações: a taxa de administração sobre o teto da sala, a de performance sobre o teto e a parte do lucro distribuída. Tudo em zero dá 1,5; tudo no máximo dá 0,5.
  - **Renda:** 0,5 mais o rendimento dos últimos 12 meses dividido pelo CDI do período, até o máximo de 1,5, vezes a fração dos meses que pagaram. Um mês de venda grande não passa por distribuição regular. Com menos de 12 meses, valem os que existem, a partir do 3º; antes disso o fator é 1.
- **Quanto cada público compra:** a parte dele no dinheiro × a sobra × a atratividade já multiplicada, sobre o prêmio máximo de 20%. Os dois satisfeitos compram a sobra inteira.
- **A divisão entre os públicos muda com a SELIC,** em linha reta: 65% de renda com a SELIC a 2% ou menos, 35% a 14% ou mais. Com juro baixo, quem vivia da renda fixa procura cota que distribui; foi o que aconteceu com os fundos imobiliários quando a SELIC caiu a 2%. A página da docs traz a fonte e a data-base.
- **Os bots da estratégia "Cotas de gestoras"** ganham o parâmetro "Público": Dona Cota segue a renda, Cotista segue o crescimento, e Caçador de Ágio continua olhando só desempenho e ágio, que é também o padrão de quem já usa a estratégia.
- **Distribuição sustentável já está garantida:** o rendimento sai só do lucro realizado do mês (`settle_month`, `backend/features/funds/distribution.py`), então a gestora não consegue distribuir o próprio caixa.

**Na tela da gestora:** qual público ela atrai mais, a frase do que afasta o outro ("a taxa de 2% ao ano, no teto da sala, afasta quem busca crescimento") e a divisão de hoje entre os dois. As fórmulas ficam na docs.

**Aceite:** na partida de teste, duas gestoras com o mesmo desempenho e taxas diferentes captam valores claramente diferentes do público de crescimento, e o mesmo vale para a distribuição no público de renda.

### F449 · arquivado em 2026-12-25

*Kanban:* Bots compram cota de gestora pelas regras de escolha de ações · Melhoria · ✅ Concluído · atende N8, N23 · marco M30

**F449 — Bots compram cota de gestora pelas regras de escolha de ações.** Serve N8 e N23. Depende da cota que oscila todo dia (F446): com o preço parado, a cota ganharia sempre a regra da menor oscilação. Do playtest de 23/12: uma gestora que paga bons dividendos deveria atrair quem segue a regra do maior dividendo.

**Hoje.** As regras que escolhem ativos sozinhas (maior dividendo, maior alta, menor oscilação, mais negociadas e uma por setor) olham só ações: `_measure`, em `backend/features/strategy/asset_ranking.py`, pula o que não é `AssetClass.STOCK`. A cota é `AssetClass.FUND`, então só os bots da estratégia "Cotas de gestoras" a compram. A estatal fundada na partida já entra, porque nasce como ação.

**O que muda.**
- As regras passam a medir também a cota listada, e a distribuição da gestora conta como provento no `trailing_per_share` (`backend/features/variable_income/dividends.py`), que hoje não a enxerga.
- A estratégia automática de uma gestora continua sem comprar cota de outra gestora.

**Decidido.**
- **Opção na regra, já ligada:** "incluir cotas de gestoras", para bots e jogadores. Sem a expansão das gestoras, a opção não aparece.
- **Liquidez mínima:** a cota entra na lista depois de 60 pregões negociada e só se a posição que a regra quer comprar couber em 5 pregões do volume médio dela. O corte vale para a cota; a escolha entre ações não muda.
- **Dividendo:** contam os rendimentos dos últimos 12 meses, e a cota com menos de 12 meses fica fora só da regra do maior dividendo. Distribuição inflada pelo próprio caixa não existe no jogo: o rendimento sai do lucro realizado do mês (`settle_month`). O que resta é o ano com uma venda grande, igual ao dividendo extraordinário de uma ação.
- **O backtest,** que roda sem gestoras, dá o mesmo resultado de hoje.

**Aceite:** numa partida de teste, a gestora que paga mais do que as ações da lista é comprada por um bot da regra do maior dividendo, e a que quase não negocia não é; a opção desligada e o backtest dão a mesma lista de hoje.

### F450 · arquivado em 2026-12-25

*Kanban:* Tesouro Selic na renda fixa automática e no rebalanceamento · Melhoria · ✅ Concluído · atende N4 · marco M30

**F450 — Tesouro Selic na renda fixa automática e no rebalanceamento.** Serve N4. Do playtest de 23/12: não dá para mandar a estratégia aplicar todo o caixa no Tesouro Selic. O título já existe no jogo (`backend/features/fixed_income/treasury.py`, três anos, SELIC + 0,10 ponto), e nenhuma regra justifica a ausência dele.

**Mecanismo.**
- **Renda fixa automática** (`backend/features/strategy/fixed_income.py`): a opção `selic` entra em `INDEXERS`, ligada a `RateIndexType.SELIC`, e nas opções do parâmetro "Indexador", com a frase e a dica no molde das outras. O texto do parâmetro e a descrição da estratégia passam a citar a SELIC.
- **Liquidez diária:** o Tesouro não marca `daily_liquidity`, então `selic` entra em `NO_DAILY_LIQUIDITY` e o `validate` recusa a combinação, como já faz com o IPCA+ e o prefixado.
- **Rebalanceamento por meta** (`backend/features/strategy/rebalance.py`): `TargetKind` ganha `TREASURY_SELIC`, que entra em `_TREASURY_INDEX`, em `_KIND_OPTIONS` e em `KIND_NAMES` (`base_strategy.py`).
- **Taxa comparada:** conferir que `_net_rate` e `_rate_text` leem o título pós-fixado na SELIC, com um ramo próprio para o texto "SELIC + 0,10%".
- O formulário do front monta as opções a partir do que o backend manda; `pnpm openapi` regenera os tipos.
- **Documentação:** o catálogo de estratégias cita a opção nova.

**Aceite:** um teste em que a estratégia, com o indexador na SELIC, aplica o caixa de cada pregão no Tesouro Selic, e outro em que o rebalanceamento mantém o alvo dele.

### F451 · arquivado em 2026-12-25

*Kanban:* Resultado da eleição e jornal sem disputar a tela · Melhoria · ✅ Concluído · atende N15, N31 · marco M30

**F451 — Resultado da eleição e jornal sem disputar a tela.** Serve N15 e N31. Do playtest de 23/12/2026: o diálogo do resultado é pequeno e centralizado, e o jornal da eleição sai por baixo dele, então ninguém lê.

**Hoje.** No mesmo instante aparecem três avisos da mesma notícia: o toast (`government-notifications.tsx`), a janela "Edição extra" do jornal (`frontend/features/news/components/news-window.tsx`, que some em 8 segundos) e o diálogo com a partida pausada (`round-result-dialog.tsx`). No 1º turno, o diálogo tem cerca de 1.400 px de conteúdo para 575 px visíveis em 1366×768. O impeachment tem o mesmo conflito, com o `ImpeachmentDialog`, que ainda some quando a página recarrega.

**Decidido em 24/12/2026: o resultado é a edição extra.** Escolhida entre duas variantes desenhadas com a impeccable (a outra mostrava o resultado e abria o jornal ao fechar). É uma peça só para notícia grande com a partida pausada, em três estados: 1º turno, 2º turno e impeachment aprovado.

- **Forma:** diálogo de 1.040 px em papel de jornal, com o cabeçalho "Diário do Pregão", o selo "Edição extra" e a data; abaixo, a manchete do dia e uma frase de apoio. O 1º turno diz se já elegeu ou quem vai ao 2º e quando; o 2º, quem venceu e por quanto.
- **Coluna da esquerda, votos válidos no país:** uma linha por partido, com candidato, selo "2º turno" ou "Eleito", barra e percentual, e uma marca contínua em "50% dos votos válidos elege". No 2º turno entram também a fatia do eleitorado todo e as doações entre os turnos. Uma frase conta como foi o partido do jogador: percentual, votos, se ficou fora do 2º turno, melhor e pior estado.
- **Coluna da direita, quem venceu em cada estado:** o mapa, a contagem de estados e "Vence quem tem mais votos no país, e não em mais estados."
- **Faixa de baixo:** à esquerda, a agenda. Até o 2º turno: a data, o apoio (com "Escolher" para quem pode, e quais eliminados ainda podem declarar) e o prazo da doação. Com vencedor: a posse, o vice e as promessas. À direita, o Congresso eleito resumido, com o plenário, as cadeiras e a mudança de cada partido e quem ficou abaixo de 5%; "Votos e cadeiras" abre a tabela completa.
- **Impeachment na mesma peça:** como a casa votou, com a marca dos votos que derrubam; a causa; o plenário; e quem governa agora: o vice, o partido do computador com mais cadeiras ou o governo neutro. Quem deixa ou assume o governo lê o texto na segunda pessoa. Abre pela pausa da partida, como os turnos, e sobrevive ao recarregar. Pedido e rejeição de impeachment e a abertura da campanha ficam como estão.
- **Rodapé:** "Continuar a partida" fecha e volta a correr na última velocidade; "Fechar" só fecha, e a partida segue pausada. Numa sala, o play de um jogador não fecha o diálogo dos outros: cada um fecha o seu, e uma linha avisa que a partida voltou a correr.
- **Sem repetição:** o toast do turno sai, e nenhuma janela do jornal abre por cima do diálogo. As outras manchetes do dia vão para o cartão do canto, e a do resultado fica no histórico do jornal.
- **Detalhes:** o foco começa no diálogo, então Enter não aciona nada; carregando, o mapa é uma silhueta; se o mapa falhar, o placar continua e há "Tentar de novo". Em 1366×768 nada rola com até sete partidos.

**No design system** nascem o tamanho largo e a aparência de papel do `DialogContent`, como variantes do componente.

**No servidor,** o painel do governo passa a dizer, no último impeachment, qual partido assume sem vice e quando acaba o mandato, e a frase de apoio do 1º turno sem vencedor passa a trazer a data do 2º.

### F452 · arquivado em 2026-12-25

*Kanban:* Expansão Vida e profissão, em qualquer tipo de partida · Feature · ✅ Concluído · atende N23, N41 · decisões D23 · marco M30

**F452 — Expansão Vida e profissão, em qualquer tipo de partida.** Serve N23 e N41; condicionado por D23. Do playtest de 23/12: jogar com profissão exige a meta de viver de renda, e a meta acaba a partida cedo demais.

**Hoje.** A profissão só existe no tipo "Viver de renda" (`uses_professions`, `backend/core/dto/simulation.py`), e o orçamento de vida só é montado nele (`LifeBudget`, em `backend/core/life_budget.py`, criado em `backend/features/simulation/simulation.py`). As outras partidas têm um aporte mensal fixo.

**Decidido.**
- **Tudo da vida mora na expansão:** salário, despesas, imprevistos, profissões e a vitória "Viver de renda", que passa a exigi-la, como a vitória política exige Governo & Política.
- **Liga em qualquer tipo de partida**, inclusive sem meta. Ligada, o salário menos a despesa toma o lugar do aporte mensal; desligada, fica o aporte fixo.
- **Mesmo salário para todos** continua como opção, dentro da expansão.
- **Valores padrão iguais aos do "Viver de renda":** salário de R$ 8.000 e despesa de R$ 5.000 em todo tipo de partida.
- **Quem fica sem dinheiro continua jogando**, como hoje: o jogo vende a renda fixa para pagar a conta, e o que falta vira saldo negativo no cheque especial. Vale igual nas partidas sem meta; ninguém é eliminado.
- **O salário conta no patrimônio.** O critério Patrimônio, a corrida à meta, a vitória política e a aquisição hostil usam o patrimônio inteiro, e a equipe vale a média dos membros, como hoje. A profissão é uma classe já calibrada, e quem quer igualdade usa "mesmo salário para todos". A nota, o retorno e o Sharpe já descontam o salário e a despesa.
- **A meta da corrida fica acima do capital de quem começa mais rico** (o Herdeiro), a mesma regra que já vale para o "Viver de renda".
- **13º salário:** quem o recebe na vida real (CLT, Servidor e Aposentado, e as profissões que seguem a regra do CLT) ganha um salário a mais em dezembro, proporcional aos meses do ano na profissão, num lançamento próprio do extrato. São 8,3% a mais por ano, e por isso ele entra junto com a medição do equilíbrio entre as profissões (D23).
- **A vida financeira** (o mês a mês, a reserva de emergência e o histórico) aparece em toda partida com a expansão: na Meta do "Viver de renda" e numa página própria nas demais.

**Onde mexe.** A regra nova é uma chave do JSON das regras; as partidas, os presets e as últimas regras "Viver de renda" já gravados são convertidos para a expansão ligada. Validação no molde de `validate_government`; `Expansion` (`backend/core/professions.py`); `EXPANSION_NAMES` (`backend/features/strategy/registry.py`); `frontend/shared/lib/expansions.ts`; o cartão das regras no lobby; e a barra lateral. O orçamento de vida deixa de pressupor uma meta, e as cerca de 40 leituras de `uses_professions` passam a olhar a expansão.

### F456 · arquivado em 2026-12-25

*Kanban:* Opções e futuros · Feature · ✅ Concluído · atende N43, N41 · marco M30

**F456 — Opções e futuros.** Serve N43 e N41. Ideia do playtest de 23/12: os dois instrumentos que faltam para operar como numa corretora completa.

**A ideia.**
- **Opção:** paga-se um valor pequeno pelo direito de comprar (call) ou vender (put) uma ação a um preço combinado até uma data. Serve de seguro: com a ação a R$ 100, uma put de R$ 95 que custa R$ 2 limita a perda a R$ 7 por ação, por mais que ela caia.
- **Futuro:** um contrato que trava hoje o preço de uma data adiante, com o ganho ou a perda acertado todo dia na conta. Serve para se proteger da bolsa ou do dólar, ou para apostar com pouco dinheiro.

O alvo e proteção, a margem e a venda a descoberto continuam no jogo base.

**Formato.** Uma chave nas regras da sala, ao lado da margem e da venda a descoberto, desligada por padrão. Operam os jogadores e as gestoras do tipo Multimercado. Bots e estratégias automáticas ficam fora.

**Opções.**
- **Quais ações:** toda ação e ETF com 63 pregões (3 meses) de preço. Cota de gestora, FII, BDR e cripto ficam fora.
- **Séries:** vencimento na terceira sexta-feira do mês, nos 3 meses à frente, com 5 preços: o de hoje, ±5% e ±10%. São 15 calls e 15 puts por ação, calculadas quando alguém abre a tela; a série que tem posição aberta continua negociável até vencer.
- **Preço:** Black-Scholes, com a oscilação da ação nos últimos 63 pregões e o CDI do dia. O outro lado é sempre o formador de mercado, com a diferença dele entre compra e venda. Só ordem a mercado.
- **Vencimento:** automático, em dinheiro. A call de R$ 40 com a ação a R$ 45 paga R$ 5 por ação; sem ganho, a opção vence valendo zero. O aviso mostra a conta. A opção só se exerce no vencimento, e antes dele se vende ao formador.
- **Venda coberta:** a call vendida por quem tem as ações, que ficam presas até ela fechar.
- **Venda descoberta:** prende em dinheiro o preço da opção mais 20% do valor da ação. Com a ação a R$ 40 e a opção a R$ 1,78, são R$ 9,78 por ação, ou R$ 978 em 100. A garantia é refeita todo pregão, e quando falta dinheiro o jogo fecha a posição, no prazo da chamada de margem.
- **Provento, desdobramento e grupamento:** ajustam o preço combinado e a quantidade, como na B3, para que o evento não dê ganho nem perda a ninguém.

**Futuros.** Os minicontratos da B3: o da bolsa vale R$ 0,20 por ponto do Ibovespa, e o do dólar, US$ 10 mil. O preço é o do dia corrigido pelos juros até o vencimento, a garantia é de 15% do valor do contrato, e o ganho ou a perda do dia entra e sai do caixa todo pregão. Sem dinheiro para o acerto, o jogo fecha a posição.

**Gestora Multimercado.** A garantia e o que ela pagou por opções compradas contam no limite de 70% do patrimônio preso em operações, com as outras travas da alavancagem (os gestores com 10% das cotas, sem fusão em votação). As posições entram no patrimônio por cota, na carteira que o cotista vê e na liquidação da quebra. A gestora que deixa de ser Multimercado mantém o que está aberto e não abre mais nada.

**Imposto.** 15% sobre o ganho, 20% no day trade, sem a isenção mensal de R$ 20 mil das ações. O prejuízo compensa com o de ações, e vice-versa.

**Telas (decidido em 25/12/2026).**
- **Opções:** uma aba na página da ação, que começa pelo objetivo do jogador: proteger as ações, ganhar com a alta, ganhar com a queda ou receber agora. Depois vêm a data e o preço combinado, com um gráfico do resultado no vencimento. A boleta mostra o custo, a perda máxima, o preço em que empata e a chance. A venda descoberta pede confirmação.
- **Futuros:** uma página no menu Mercado, com os quatro contratos em lista, a boleta ao lado e o acerto de cada dia em gráfico.
- **Carteira:** uma aba com as posições abertas e as encerradas, com a conta de cada vencimento.
- As telas só aparecem com a regra ligada na sala.

**Ensino.** O tutorial do Como jogar é a F482. Aqui entram as telas, as dicas e a docs.

### F457 · arquivado em 2026-12-25

*Kanban:* Correções da 5.1.0 · Correção · ✅ Concluído · marco M30

**F457 — Correções da 5.1.0.** O lote de consertos da versão: dois defeitos vistos numa partida com a expansão Governo e os achados do playtest de 23/12/2026.

**Governo e Economia**

1. **Próxima reunião do Copom no passado.** Sintoma: com a Selic nas mãos do governo e presidente do computador, o cartão "Selic no Copom" mostra "Próxima reunião 14 fev · Hoje" em 01/07/2013. Causa: até o primeiro presidente de jogador tomar posse, `selic_by_government()` é falso e nenhuma reunião acontece, então `next_selic_meeting` devolve a primeira do mandato, já passada. Conserto: em `selic-card.tsx`, o indicador "Próxima reunião" aparece só com `by_government`; o texto do cartão já diz que quem decide até lá é o Banco Central.
2. **Parcelas do IPCA que não somam o total.** Sintoma: em "De onde vem o IPCA" as parcelas somam 6,31% e o total mostra 6,19%. Causa, pela leitura do código: `IpcaBreakdown` (`effects-card.tsx`) soma ao IPCA da história os pontos em vigor hoje, e o IPCA da partida é o acumulado de 12 meses, em que cada mês leva só a sua fração dos pontos que havia nele. Decidido em 23/12/2026: separar as duas leituras. As parcelas seguem sendo a pressão de hoje, iguais às da tabela acima; a tela mostra o IPCA atual e, à parte, quanto ele seria com essa pressão valendo o ano inteiro, com título e legenda dizendo isso.
3. **Dois ⓘ no "Placar previsto"** do cartão Medidas a caminho. Causa: o `MetricLabel` já desenha um, e `queue-card.tsx` acrescenta outro ao lado. Fica um só, com os dois textos juntos.
4. **Pontilhado e ⓘ explicando a mesma coisa.** Nas telas Economia, Tesouro e Governo, termos como "juro real" têm o sublinhado pontilhado (com o cartão que traz "Na partida agora", "Como jogar" e "Saiba mais") e, ao lado, um ⓘ com quase o mesmo texto. Regra: o termo que tem `ConceptTerm` perde o ⓘ, e o que só o ⓘ dizia (o exemplo de como ler) passa para o cartão, em `concepts.ts`. O ⓘ continua onde não há conceito. Conferir `economy-chart.tsx`, `risk-thermometer.tsx`, `debt-card.tsx`, `dollar-card.tsx`, `growth-card.tsx`, `unemployment-card.tsx` e `effects-card.tsx`.

**Lobby**

5. **Iniciar travado sem dizer por quê.** Sintoma: em equipes com Aquisição hostil, o botão fica apagado e nada explica. Causa: `canStart` (`lobby-match/index.tsx`) junta sete condições, e três não têm aviso: gestoras preparadas em conflito com a expansão Governo desligada (o `RoomPreparationSummary` só aparece com ela ligada), backtest rodando e formulário inválido. Qual delas travou o caso visto não foi provado. Conserto: uma função devolve a lista de motivos, o botão trava quando a lista tem algo, e os motivos aparecem escritos embaixo dele. Condição nova sem motivo deixa de ser possível. Vale também para "Continuar" uma partida salva. Texto na tela, e não só dica no mouse: botão desligado não recebe foco, e quem está travado precisa ver sem procurar.
6. **"Não há preço real: a partida repete o último valor" com futuro gerado.** Causa: `checkCoverage` (`features/lobby/lib/coverage.ts`) compara só o `real_end` com a data final e ignora o `generated_end`, que já vem no mesmo DTO. Conserto: avisar só quando nem o dado real nem o gerado chegam à data final, e citar a data em que o último deles acaba. A mesma afirmação está em `docs/docs/referencia/regras-da-partida.md` e `docs/docs/como-usar/central-de-dados.md`.
7. **Tipo de jogo das expansões fora do padrão.** Política e Aquisição hostil mostram avisos diferentes no mesmo lugar ("Quem vence já está definido" e "Como se vence"): os dois passam a usar o mesmo aviso, com o mesmo título, "Como se vence", e a cor e o ícone da expansão (`rules-sheet/index.tsx`, `goal-fields.tsx`, `takeover-fields.tsx`). A bolinha marcada é verde só na Aquisição hostil: `RadioGroupItem` ganha a variante `government`, na cor da expansão. A frase "Em equipes o time já está definido…" sai, porque repete o selo "Só em Todos contra todos" do próprio cartão (`game-type-fields.tsx`).
8. **Ordem dos cartões do lobby** (`offline-tools.tsx`), do que mais se usa para começar ao que é manutenção: Simulações salvas, Tutoriais, Testar estratégias, Comparar simulações, Correlação entre ativos, Central de dados.

**Conquistas, boleta e ajuda**

9. **"No lobby" numa conquista de partida** (visto em "Bola de neve"). Causa: a tela lê "sem nome de partida" como "no lobby", mas a conquista antiga cuja partida foi excluída antes da 5.1 também ficou sem nome, porque a migração não tinha de onde tirá-lo. Conserto: o backend diz se a conquista é do desafio da vela. Ela mostra "no desafio da vela", e as outras sem nome, "partida excluída".
10. **Recusas da boleta que começam em minúscula e mostram o nome do campo** ("limit_price é obrigatório para ordem limitada"), em `backend/routes/operation.py`: viram frases com maiúscula e o nome que a tela usa ("Informe o preço limite").
11. **"Saiba mais" de "Onde pôr o dinheiro" dá 404.** O tópico aponta para `intro`, e a introdução da docs mora na raiz. Conserto no `topics.ts`, com um teste que confere cada endereço de docs dos tópicos e dos conceitos contra as páginas que existem, lendo o `slug`.
12. **"Comprar com margem": no primeiro passo o cursor clica no canto da boleta.** Causa: o tutorial procura a chave pelo id (`margin-buy-script.ts`), e o `Switch` do Base UI põe o id num checkbox invisível, fixo no canto (0, 0), e não na chave que se vê. Conserto: em `stage/targets.ts`, a busca por id que cai num campo escondido de chave ou de caixa de seleção devolve o controle visível dele. Conferir pela tela, porque o teste do roteiro só confere que o alvo existe.

**Aceite:** a data da próxima reunião nunca é anterior à data do jogo; todo total apresentado como soma das parcelas é igual à soma delas; não existe estado do lobby com o Iniciar travado e nenhum motivo na tela; com futuro gerado até a data final, o aviso de cobertura não aparece; o teste dos endereços da docs passa.

### F458 · arquivado em 2026-12-25

*Kanban:* Cenas dos Fundamentos mais claras · Melhoria · ✅ Concluído · atende N25 · decisões D17, D28 · marco M30

**F458 — Cenas dos Fundamentos mais claras.** Serve N25; condicionado por D17 e D28. Do playtest de 23/12/2026, com os tópicos vistos um a um. O texto dos tópicos está bom; o que falha é a cena.

**Custo:** os itens 1 a 4 são ajuste de cena pronta e vão para o Sonnet. O item 5 muda a cena inteira, e o 6 muda metade dela: também começam no Sonnet, com o roteiro abaixo, e sobem para o Opus só se a primeira versão não ensinar.

1. **Risco e retorno** (`topics/risk-return.tsx`): em "Quanto cada um rendeu no ano", as barras do A aparecem sem número e as do B depois, e parecem um gráfico só. A e B passam a crescer juntos, ano a ano, lado a lado, cada um com a sua cor da primeira cena e o rendimento escrito em cima da barra.
2. **Previsão da meta** (`topics/goal-forecast.tsx`): os 12 aportes de R$ 10.000 são blocos soltos na diagonal e parecem um quadriculado. Viram colunas que crescem do chão, cada mês com o que já havia embaixo e o aporte novo em cima. A explicação não muda.
3. **Link entre tópicos.** "O tópico Correlação mostra quais andam juntas" cita um tópico do próprio Como jogar sem levar até ele. O texto de passo e o do "Bom e ruim" (`step-list.tsx`, `topic-verdict.tsx`) aceitam a marca de um tópico pelo id, desenhada com o sublinhado pontilhado que a tela já usa em conceito, e o clique abre o tópico. O id é tipado, então link quebrado não compila.
4. **Inflação, rótulos:** "Seu saldo" vira "Investido a 5% ao ano", e sai "eixo a partir de R$ 9.800".
5. **Inflação e poder de compra** (novo nome de "Inflação e retorno real", `topics/real-return.tsx`). A cena fica mais longa e responde o que acontece com R$ 10.000 em três lugares: parado, a 5% e a 8% ao ano, com inflação de 6%. O prazo passa de 1 para 10 anos: em um ano a diferença é de poucos quadradinhos (94, 99 e 102 de 100) e quase não se vê; em dez, a mesma compra de 100 vira 56 com o dinheiro parado, 91 a 5% e 121 a 8%. Conclusão: parado perde muito, abaixo da inflação perde devagar, e só acima dela se compra mais. "Retorno real" continua no texto, como o nome dessa conta.
6. **Liquidez e prazo** (`topics/liquidity.tsx`). O 4º passo, do cheque especial, não se entende. Novo roteiro:
   - os dois CDBs andam lado a lado, e o de 2 anos rende mais, com a diferença em reais;
   - o caixa aparece desde o começo, em R$ 0, com a frase "Todo o dinheiro está aplicado";
   - chega a conta de R$ 3.000. Primeiro só o de liquidez diária: ele resgata e paga;
   - depois só o de 2 anos: o resgate está trancado, o caixa vai a −R$ 3.000 e entra o cheque especial;
   - resultado: o juro da dívida ao lado do que o prazo rendeu a mais, e a dívida come o ganho.
   
   O empréstimo entra como uma barra no resultado, e não como uma segunda história: contar as duas dobraria a cena para chegar à mesma lição. Os números saem de `concept-examples.ts`, com as taxas do jogo, e o texto diz por quanto tempo a dívida dura.

   **Decidido em 24/12/2026:** o empréstimo curto custa menos que o ganho do prazo (R$ 124 em 6 meses, contra R$ 351 de ganho e R$ 487 de cheque especial em 2 meses). Por isso ele aparece como terceira barra, e a conclusão muda: "O cheque especial come todo o ganho do prazo. Se a conta apertar, um empréstimo curto sai mais barato".

**Aceite:** cada número da cena e do texto vem de `concept-examples.ts` e está coberto pelo teste; nenhum passo depende de um valor que a cena não mostra.

### F459 · arquivado em 2026-12-25

*Kanban:* Tutoriais de ordens num grupo só, com stop, alvo e proteção · Melhoria · ✅ Concluído · atende N25, N43 · decisões D17, D27, D28 · marco M30

**F459 — Tutoriais de ordens num grupo só, com stop, alvo e proteção.** Serve N25 e N43; condicionado por D17, D27 e D28. Do playtest de 23/12/2026.

**O grupo.** "Comprar e vender" e "Sair da operação" viram um grupo só, **Operações**, porque mercado, limitada, stop e alvo são a mesma família. Ordem de leitura:
1. Ordem a mercado e limitada (a diferença)
2. Comprar a mercado (novo nome de "Comprar uma ação", que já mostra a ordem a mercado)
3. Comprar com ordem limitada
4. Preço médio
5. IR na venda
6. Stop loss (hoje "Ordem com gatilho")
7. Stop a mercado ou limitada (novo)
8. Alvo e proteção

Preço médio e IR vêm antes do stop porque o alvo e a proteção em % são contados sobre o preço médio, e o ganho do alvo paga IR. "Operar alavancado" segue como o grupo seguinte.

**1. "Ordem a mercado e limitada" refeita** (`topics/order-types.tsx`). A cena de hoje não mostra por que a compra levou 200 ações da oferta seguinte, e os cartões de baixo passam batidos: o foco apaga o resto e segura o olho nas barras. Tudo passa a acontecer em cima do livro, com as falas curtas que surgem na cena (o `Figure.Reveal enter="pop"` do "Risco e retorno"), sem cartões embaixo. Roteiro:
- **A mercado:** pedido de 400. "200 a R$ 12,35: acabou esta oferta." "Faltam 200: vem da próxima, a R$ 12,37." O preço médio, R$ 12,36, se forma na frente do jogador.
- **Limitada a R$ 12,30:** entra na fila das compras. Quem oferece mais que R$ 12,30 é atendido antes; no mesmo preço, quem chegou antes.
- **Pode nunca executar:** os pregões passam, os preços mudam, entram compras melhores na frente e a ordem continua esperando.
- **Quando executa:** as compras da frente são atendidas, a do jogador vira a melhor, chega uma venda que aceita R$ 12,30 e a ordem executa a R$ 12,30.
- **Conclusão, com as duas lado a lado:** a mercado executa na hora, mas pode pagar mais; a limitada garante o preço, mas pode nunca executar.

**2. "De onde vêm as ofertas" deixa de ser um tópico** (decidido em 24/12/2026, com a cena montada das duas formas). A abertura coube num passo só: o livro, a diferença de R$ 0,02 entre a melhor venda e a melhor compra, e o custo de comprar e vender na hora. Ela abre "Ordem a mercado e limitada", e os dois ⓘ do livro de ofertas (`order-book-card.tsx`, `order-book-spread.tsx`) passam a abrir esse tópico.

**3. "Stop loss"** (`topics/stop-order.tsx`). A cena está boa; falta responder "por que não uma venda limitada a R$ 18,00?". Passo novo, com a ação a R$ 20,00: a **limitada** a R$ 18,00 quer dizer "R$ 18,00 ou mais", encontra comprador a R$ 20,00 e **vende na hora**; o **stop** a R$ 18,00 fica guardado e só vende se o preço cair até lá. O texto dá os nomes: stop loss é a saída que limita a perda; stop gain é a saída que realiza o ganho, e no jogo ela se chama **alvo**.

**4. "Stop a mercado ou limitada"** (tópico novo). O gatilho é o mesmo; muda a ordem que nasce dele. Cena com a ação abrindo em queda, já abaixo do gatilho: a stop a mercado vende na hora, por menos que o gatilho; a stop limitada só aceita o preço escolhido e pode ficar sem vender enquanto a ação cai. Conclusão: uma garante a saída, a outra garante o preço.

**5. "Alvo e proteção"** (`topics/target-and-stop.tsx`). A cena mostra como o par funciona, mas não o que se ganha e o que se perde com ele, e em nenhum lugar diz que é a **OCO** ("uma cancela a outra"), o nome que aparece em Suas ordens. O começo continua: os dois preços sobre o preço médio e o par armado, agora com o resultado combinado antes de executar, **+R$ 200 no alvo ou perto de −R$ 100 na proteção**. Depois vem "E se?", quatro finais num quadro de dois por dois, um de cada vez, cada um com o preço que continua andando depois da venda e a comparação com quem não tinha a ordem:

| | Ajudou | Atrapalhou |
| --- | --- | --- |
| **Proteção a R$ 19,00** | A ação segue até R$ 17,00: perdeu R$ 100 em vez de R$ 300 | A ação toca R$ 19,00 e volta a R$ 21,00: vendeu à toa, com a proteção perto demais |
| **Alvo a R$ 22,00** | A ação bate R$ 22,00 e volta a R$ 20,50: guardou R$ 200 em vez de R$ 50 | A ação segue até R$ 25,00: ganhou R$ 200 e deixou R$ 300 na mesa |

O "Bom e ruim" passa a falar dos dois lados: hoje o ruim só cita a proteção perto demais, e o alvo perto demais também custa. No fim, os quatro finais ficam juntos na tela, porque a comparação é a lição. O tópico passa a durar cerca do dobro de hoje (22 s).

**Decidido em 24/12/2026, a partir dos desenhos:**
- **Ordem a mercado e limitada:** o livro em linhas, como o da tela do ativo, com um quadradinho para cada 100 ações e o bilhete da ordem ao lado, com quatro lugares para encher. O fecho compara as duas ordens com o preço subindo e com o preço caindo.
- **Stop a mercado ou limitada:** um gráfico só e dois bilhetes, com o ponto da venda ligado ao bilhete que vendeu. Três dias: calmo (as duas vendem perto do gatilho), abre em queda e segue caindo, abre em queda e volta. A tabela no fim junta as perdas.
- **Alvo e proteção:** um gráfico só com os quatro caminhos e um placar embaixo, no lugar dos quatro quadros. O placar diz em palavras o que a ação fez, o que você ganhou ou perdeu com o par, e o que aconteceu por causa dele: "evitou perder mais R$ 200", "deixou de ganhar R$ 100", "garantiu R$ 150 a mais", "deixou de ganhar mais R$ 300".
- **Preço da venda do stop:** a stop a mercado vende na melhor compra do pregão, perto do preço típico, e não no gatilho. A vela do disparo em "Stop loss" muda para que a venda perto de R$ 18,00 seja a que o motor faria.

**Custo:** o desenho da cena 1, o do tópico novo e o dos quatro finais pela impeccable, com duas variantes; a implementação, a lista, os textos e os passos novos vão para o Sonnet.

**Aceite:** o grupo Operações aparece na ordem acima; a fila, a prioridade e o preço de execução de cada cena batem com `order_book.py` e `matching_engine.py`; nenhum ⓘ abre um tópico que não existe.

### F460 · arquivado em 2026-12-25

*Kanban:* Partida guiada que aponta sempre o próximo passo · Melhoria · ✅ Concluído · atende N25 · decisões D28 · marco M30

**F460 — Partida guiada que aponta sempre o próximo passo.** Serve N25; condicionado por D28. Do playtest de 23/12/2026, na partida guiada "Primeira partida".

**Decidido em 23/12/2026:** a partida guiada continua gravada. Ela toca os quadros de uma partida real no navegador de cada um, então qualquer jogador da sala abre a sua sem ser host, e o servidor não participa. O motor de verdade comporta uma partida por servidor, e o custo de mudar isso não se paga num tutorial de roteiro fixo.

1. **O destaque nunca some no meio do caminho.** Hoje o cartão verde de objetivo cumprido apaga o destaque, e o painel continua dizendo "Ocultar o destaque" (`guided-highlight-layer.tsx`). Enquanto o cartão verde está aberto, o destaque aponta para o play, com "Aperte o play para seguir".
2. **O destaque fica ligado até o jogador desligar.** Hoje ele é guardado por objetivo (`guided-highlight.ts`) e desliga a cada etapa. Vira uma escolha só, ligada desde o começo.
3. **Um alvo por ação.** Com a quantidade vazia, o destaque pede "Confirme a compra" num botão desligado. O campo Quantidade (`order-ticket-fields.tsx`) ganha um alvo: primeiro "Digite 10 na quantidade" e, com o 10 lá, "Confirme a compra". O mesmo vale para o valor do CDB.
4. **Contraste.** O balão é escuro em cima da barra lateral escura, e o contorno tem quase a cor dela. O `Highlight` do design system ganha a variante para fundo escuro (balão claro, contorno claro), e a dica "Fora deste tutorial" usa o mesmo balão. Conferir nos dois temas.
5. **Sugerir a velocidade.** No objetivo de virar o mês, depois do primeiro play, o destaque aponta para a velocidade (`speed-pips.tsx`): "Quer ir mais rápido? Aumente aqui". É sugestão: o objetivo se cumpre sem isso.
6. **Recusas com maiúscula.** "este tutorial pede 10 PETR4" e as irmãs em `first-match.ts` viram frases completas.
7. **Barra de rolagem no meio da tela.** É a do conteúdo, que termina onde começa o painel dos objetivos (`main-layout.tsx`). Ela fica fina e encostada numa borda do painel, para se ler como o fim do conteúdo.

**Aceite:** do início ao fim da partida guiada, com o destaque ligado, há sempre um alvo aceso, e ele é um controle que o jogador pode usar naquele momento.

### F461 · arquivado em 2026-12-25

*Kanban:* Gravador da partida guiada para qualquer roteiro · Manutenção · ✅ Concluído · atende N25 · decisões D28 · marco M30

**F461 — Gravador da partida guiada para qualquer roteiro.** Serve N25; condicionado por D28. O roteiro já mora em dados, mas criar outro exige mexer em código: o gravador (`scripts/guided/__main__.py`) tem as ações, as regras da partida e as rotas da "Primeira partida" escritas dentro dele, e os tipos de tela e de gesto (`script-types.ts`, `guided-engine.ts`) só conhecem ordem, CDB, virar o mês e abrir uma tela.

**O que muda.**
- Cada roteiro ganha a sua receita de gravação: a partida de onde partir, as ações por pregão e as rotas que as telas leem. O gravador recebe o nome do roteiro.
- O gesto do objetivo vira dado: a rota chamada, o corpo esperado e a recusa. Gesto novo não pede caso novo no motor.
- **Passagem rápida do tempo:** o trecho longo da gravação guarda quadros leves (a data, a carteira e o que a receita apontar), com as telas inteiras de tempos em tempos e no fim. O jogador aperta o play e vê os meses correrem. A primeira partida ocupa 1,4 MB para um mês porque cada pregão guarda todas as telas, uns 50 KB; o quadro leve fica em uns 3 KB.
- Os quadros carregam sob demanda, um arquivo por roteiro.

**Decidido em 24/12/2026:**
- **O tempo sempre passa à vista.** A data corre na tela depois do play, sem pular de uma vez e sem tela de passagem. Um trecho de até seis meses mostra um quadro por pregão, em uns 15 segundos; um mandato inteiro, um quadro por semana, em uns 25.
- **O nome que o jogador digita** (partido, gestora) é o que o tutorial pede; outro nome recebe a recusa com a explicação.
- **O motivo da pausa vem da gravação,** e o tempo para nele: é ele que abre o resultado da eleição.

**Aceite:** a "Primeira partida" regravada pelo gravador novo joga igual à de hoje; um roteiro de teste com outra rota e outro gesto grava e joga sem mudança no motor.

### F462 · arquivado em 2026-12-25

*Kanban:* Conquistas: topo da tela, termos explicados e comando de teste · Melhoria · ✅ Concluído · atende N15, N25 · marco M30

**F462 — Conquistas: topo da tela, termos explicados e comando de teste.** Serve N15 e N25. Do playtest de 23/12/2026.

1. **Topo da tela** (`achievements-list.tsx`). A busca é transparente, e ela, "Esconder desbloqueadas" e "84 de 84" parecem soltos.
   - O fundo se resolve no design system: o `InputGroup` (`ui/input-group.tsx`) passa a ter o fundo do `Input`. Isso acerta junto as buscas do jornal, da Central de dados e da lista de ações.
   - Os três itens viram uma barra só, alinhada à largura das seções: a busca à esquerda, a chave e a contagem à direita. Se ainda parecer solto na tela, vai para a impeccable.
2. **Termo do jogo explicado na descrição.** "Vença uma partida jogando de Auxílio do começo ao fim" não diz o que é Auxílio. O termo ganha o sublinhado pontilhado e, ao passar o mouse, um cartão curto com o que é e "Como jogar". Só entram os termos que o jogo inventou ou usa de um jeito próprio: as profissões (Auxílio, CLT, Aposentado, Locador, Empreendedor, Exportador, Bancário), a aquisição hostil, a taxa de performance, a isenção de IR e a operação com margem. Pontilhado em toda palavra vira ruído. O catálogo marca o termo na descrição, e o cartão reaproveita o `hover-card.tsx`. O `ConceptTerm` de hoje exige os números da partida, que o lobby não tem, então "Na partida agora" passa a ser opcional.
3. **Comando `reset_achievements`** no console do modo debug (`debug_console/commands.py`): apaga as conquistas e o progresso do próprio jogador, com confirmação, e limpa o que o avaliador guarda em memória. Aceita o código de uma conquista só, para testar o aviso dela de novo.

**Aceite:** depois do comando, a mesma conquista sai de novo na mesma partida; as buscas têm o mesmo fundo nos dois temas.

### F463 · arquivado em 2026-12-25

*Kanban:* Busca da docs numa janela centralizada · Melhoria · ✅ Concluído · atende N25 · decisões D21 · marco M30

**F463 — Busca da docs numa janela centralizada.** Serve N25; condicionado por D21. Do playtest de 23/12/2026: a busca abre uma lista pequena presa no canto direito. O desenho aprovado do visual novo da docs já tinha a janela no centro, e ela não chegou à implementação.

**O que muda.** O campo da barra de cima e o Ctrl+K abrem uma janela no centro, como a paleta de comandos do VS Code: véu atrás, campo no alto, resultados agrupados por página com o trecho encontrado, setas e Enter para navegar, Esc para fechar, e "Ver todos os resultados" no fim.

**Mecanismo.** O índice continua o do `@easyops-cn/docusaurus-search-local`, por versão da docs. Troca-se só a apresentação: um componente do tema (`swizzle` da `SearchBar`) consulta o mesmo índice e desenha a janela. Primeiro passo: confirmar que o plugin deixa consultar o índice de fora do componente dele. Se não deixar, a saída é centralizar a lista por CSS, com o véu.

**Aceite:** a janela abre no centro em 1920 e em 1366, funciona só pelo teclado, nos dois temas, e busca na versão da docs que está aberta.

### F464 · arquivado em 2026-12-25

*Kanban:* Contribuição começa por Issue ou Discussion · Docs · ✅ Concluído · atende N25 · marco M30

**F464 — Contribuição começa por Issue ou Discussion.** Do playtest de 23/12/2026: quem é de fora encontra dois caminhos simples, a Issue para reportar um bug e a Discussion para ideias, sugestões e dúvidas.

**O que muda.**
- `docs/docs/desenvolvimento/contribuindo.md` abre com os dois links, diz o que ajuda num reporte de bug e guarda as convenções do código (checagem e commits).
- `README.md` e a página de introdução ao desenvolvimento apontam para os mesmos dois lugares.
- `.github/`: modelo de Issue de bug (versão, o que fez, o que viu, o log) e a tela de escolha apontando ideias para as Discussions.

O tom é leve: reporte de bug e sugestão são sempre bem-vindos.

**Aceite:** quem lê o README ou a página de contribuição, ou abre uma Issue nova, encontra os mesmos dois caminhos.

### F465 · arquivado em 2026-12-25

*Kanban:* Catálogo de padrões de vela maior e à mão · Melhoria · ✅ Concluído · atende N25, N43 · marco M30

**F465 — Catálogo de padrões de vela maior e à mão.** Serve N25 e N43. Do playtest de 23/12/2026.

**Acesso.** O catálogo está a dois cliques, dentro da lista de padrões. Ele ganha um botão próprio no painel da camada Padrões de vela, na tela da ação, e um item fixo no grupo "Padrões de vela" do Como jogar.

**Mais padrões: de 11 para cerca de 32.**
- *Uma vela:* doji libélula, doji lápide, marubozu de alta e de baixa, pião.
- *Duas velas:* harami de alta e de baixa, linha de perfuração, nuvem negra, pinça de fundo e de topo, chute de alta e de baixa.
- *Três velas:* três por dentro de alta e de baixa, três por fora de alta e de baixa, bebê abandonado de alta e de baixa.
- *Cinco velas:* três métodos de alta e de baixa.

Antes de escrever os textos, a detecção roda na base inteira de ações: o padrão que quase não aparece sai da lista, e o que aparece o tempo todo (pião e marubozu são os candidatos) fica no catálogo, mas fora da camada do gráfico por padrão, para não cobrir as velas. Cada pregão continua com um padrão só, e o mais específico ganha: cinco velas, depois três, duas e uma.

**Um lugar por informação.** Um padrão novo passa a pedir só o código em `candle_patterns.py`, a regra em `patterns.py` e a ficha (nome, texto e desenho) em `PATTERN_INFO`. A ordem do catálogo, hoje uma lista à mão, sai da ficha. O `tsc` acusa a ficha que faltar, um teste acusa o código sem regra, e a lista da docs é conferida por teste. Desafio da vela, catálogo e gráfico já leem dessas fontes.

**Desempenho.** A detecção é vetorizada e, durante a partida, só relê os últimos pregões de quem está com a camada aberta. O alcance da releitura cresce com os padrões de cinco velas. Medir antes e depois: a carga do histórico inteiro de uma ação e a atualização por pregão.

**Aceite:** a atualização por pregão com os padrões novos fica no mesmo patamar de hoje, medida; o teste confere que a atualização incremental dá o mesmo resultado da leitura inteira; nenhum padrão existe em um lugar e falta em outro.

### F466 · arquivado em 2026-12-25

*Kanban:* Medidas a caminho redesenhado, com voto mais curto · Melhoria · ✅ Concluído · atende N34, N15 · decisões D29 · marco M30

**F466 — Medidas a caminho redesenhado, com voto mais curto.** Serve N34 e N15; condicionado por D29. Do playtest de 23/12/2026: o cartão (`queue-card.tsx`) incomoda sem que dê para apontar um motivo único, e votar exige abrir "Ver a votação" e decidir lá dentro.

**Hoje.** Votar custa três cliques por medida, e a linha não diz como o partido vai votar. A janela mostra o voto automático como se já fosse escolha, e quem concorda com ele não tem como confirmar: a pendência fica. São sete colunas, com a mesma data repetida em cada linha, e "Placar previsto" mostra três coisas diferentes. O cartão fica abaixo do Congresso, a mais de 600 px do topo.

**Decidido em 24/12/2026: a pauta.** Escolhida entre duas variantes desenhadas com a impeccable (a outra punha cada medida num cartão, com a chance dentro do botão).

- **Lugar e cabeçalho:** o cartão sobe para cima do Congresso. "A casa vota em 31 mar, daqui a 19 dias", com a regra da casa na dica ⓘ, e o selo "Falta orientar 2 de 3" ou "Tudo orientado", só para quem orienta.
- **Uma linha por medida:** o título, o selo "cumpre a promessa" e o efeito em reais por ano, com o % do PIB ao lado, e em pontos de inflação; a chance de passar em duas barras, "com Sim 88 em 100" e "com Não 34 em 100", com a do voto atual em destaque; e os botões Sim e Não.
- **A linha inteira abre a votação completa,** com uma seta ao lado do título e o fundo que muda ao passar o mouse; pelo teclado, o foco vai no título. Sim, Não, "Retirar" e "Propor de novo" fazem só a ação deles. Não há botão "Detalhes".
- **Nada vem marcado para o líder.** Embaixo dos botões, "Sem você, o PRL vota Não". Clicar em qualquer opção, mesmo igual à automática, conta como orientação e tira a pendência; dá para trocar até o dia da votação. A janela da votação segue a mesma regra.
- **Propor já vale como Sim:** a medida do presidente nasce com o Sim do partido dele marcado, sem pendência, e ele pode trocar até o dia.
- **Com acordo em vigor,** o Não abre a confirmação numa faixa sob a linha, com o que se perde, e as ações "Voltar para Sim" e "Orientar Não e romper". O voto só muda depois da confirmação.
- **Quem não orienta** vê o voto do próprio partido, só leitura, e quem decidiu ("O PRL vota Sim, orientado por Bia"; na federação, o partido que decide por ela), com uma barra só. Sem partido, só a chance de passar.
- **Embaixo:** "Se tudo passar, somado ao que já foi aprovado…" numa frase, e "Já votadas" em separado, com a espera das aprovadas e o placar das rejeitadas.

**No servidor,** o painel do governo passa a trazer o valor em reais por ano de cada medida e o nome de quem orientou.

### F467 · arquivado em 2026-12-25

*Kanban:* Tela da estatal revista, com o resultado por ano · Melhoria · ✅ Concluído · atende N34, N15 · marco M30

**F467 — Tela da estatal revista, com o resultado por ano.** Serve N34 e N15. Do playtest de 23/12/2026.

**Hoje.** O gráfico de barras e a rota trazem todos os meses desde a fundação: em 26 anos são 312, ilegíveis e cada vez mais pesados. O preço aparece em quatro lugares, e a política em três. Os dividendos somam desde a fundação, um número que só cresce e não se compara com um juro anual. "Política de dividendos" parece um conjunto de botões e é só leitura. "Por quê" repete a mesma frase em cada linha e erra quando o governo segura o preço: com 20% segurados, a política Normal paga 35% do lucro, e a tela diz 50%. A estatal vendida ainda mostra uma política "agora".

**Decidido em 24/12/2026: a página única.** Escolhida entre duas variantes desenhadas com a impeccable (a outra separava "Preço e ordens" e "A empresa" em abas).

- **Três indicadores no topo:** valor justo, com a distância do preço ("a ação está 4,3% abaixo dele"); dividendos em 12 meses, com o % do preço; e β. Saem o preço, que está no cabeçalho, e a política, que tem bloco próprio.
- **"Lucro e dividendo por mês", um ano por vez.** O seletor abre no ano do último mês fechado; com cinco anos ou mais, os antigos vão para "Anteriores". Em cima, os totais de lucro e de dividendo por ação no ano e os do ano anterior ao lado; no primeiro ano, no ano em andamento e no da venda, uma frase diz isso no lugar da comparação.
- **Uma barra por mês:** a altura é o lucro, a parte de baixo é o dividendo e a de cima, o resto do lucro; o prejuízo desce do zero em vermelho. Embaixo de cada barra, o lucro e o dividendo do mês em números, e uma faixa com a política de cada trecho do ano e a fração do lucro paga de fato ("Normal · 35%, preço segurado"). A tabela "Mês a mês" sai. O gráfico de barras nasce como componente comum, para a gestora usar igual.
- **"Preço e valor justo, desde a fundação"** fica num cartão só dele, em linha.
- **Política de dividendos em três linhas,** cada uma com a barrinha do quanto paga do lucro, a que está em vigor em destaque e o efeito na empresa. O presidente vê "Mudar", que abre o diálogo Comandar por cima da página; dada a ordem, um aviso diz o que muda e quando ("A partir de 01 out: Reinvestir. Setembro ainda paga 50% do lucro."). Os outros leem "Quem escolhe é o presidente."
- **Vendida:** sem valor justo, e o bloco da política diz que o governo não decide mais o dividendo dela.
- **A que já existia na bolsa:** dividendos em 12 meses e o bloco da política, com quanto cada uma paga dos dividendos da história (0,5×, 1× e 1,6×) e "Mudar" para o presidente, sem barras.
- **Sem mês fechado:** a tela diz quando sai o primeiro lucro. Trocar de ano mostra o esqueleto só no cartão, e o erro de um ano tem "Tentar de novo" sem derrubar o resto.

**No servidor,** a rota dos meses recebe o ano e devolve só ele, com os totais do ano anterior e os anos que existem; cada ano visto fica no cache. A história de preço e valor justo tem busca própria. O aviso de cada pregão leva o que muda no dia, sem os meses, e o fechamento do mês pede a releitura. O detalhe passa a dizer se quem olha pode mandar na estatal e qual ordem vale no mês seguinte, e cada mês leva o controle de preço e a fração paga.

### F468 · arquivado em 2026-12-25

*Kanban:* Telas da gestora pelo caminho de quem compra e de quem administra · Melhoria · ✅ Concluído · atende N23, N15 · marco M30

**F468 — Telas da gestora pelo caminho de quem compra e de quem administra.** Serve N23 e N15. Do playtest de 23/12/2026: para saber se uma gestora dá lucro é preciso cruzar várias telas, e quem está na tela de compra não vê o que decide a compra.

**O que está ruim.**
- O gráfico em destaque é o da cota e do patrimônio, e patrimônio cresce também quando entra dinheiro novo: não responde se ela lucra. O lucro mensal só aparece em tabela.
- O retorno contra o CDI é um número sem história, no Relatório, longe de onde se compra a cota.
- Visão geral, Relatório e Rendimentos repetem composição e rendimentos, e o Relatório é uma foto de um mês.

**Decidido em 24/12/2026,** entre duas variantes iteradas com a impeccable: cada bloco responde a uma pergunta, com a resposta curta na compra e o detalhe na gestora.

**Na compra da cota,** um quadro antes do gráfico, com quatro perguntas:
- **Dá lucro?** Em quantos dos 12 últimos meses houve lucro, quanto foi pago por cota e as barras do lucro por cota.
- **Ganha do CDI?** Quanto rendeu em 12 meses, a diferença em pontos e a linha de R$ 100 na gestora contra R$ 100 no CDI.
- **Onde o dinheiro está?** A rosca das classes, com o patrimônio e a data dele.
- **Quanto custa?** As duas taxas, o que elas levaram por cota em 12 meses e o preço contra o patrimônio.
- O link "Mês a mês na gestora" leva ao detalhe.

**Na página da gestora,** o gestor passa de 8 abas para 6 e o cotista de 6 para 5:
- **Resultado** junta Visão geral, Rendimentos e o desempenho do Relatório: lucro por cota mês a mês com troca de ano, retorno contra o CDI em 12 meses e desde a abertura, preço contra o patrimônio, próximo rendimento, taxas e públicos.
- **Carteira** vale para todos, com a composição de cada mês fechado; quem administra ganha o "Hoje", com a operação.
- Suas ações, Cotas, Assembleia e Configurações continuam, cada uma com o público que já tem.

**Regras.**
- O lucro aparece por cota, para a barra crescer quando a gestora ganha mais e não quando entra cotista; o total em reais fica na dica.
- O retorno conta o patrimônio por cota mais os rendimentos pagos, partindo de R$ 100.
- As barras são o componente da estatal, e a rosca é uma só, a mesma da carteira do jogador, inclusive com uma classe só (volta inteira).
- O patrimônio total sai do topo e fica junto da rosca.

**O servidor entrega de novo:** a série mensal do retorno e do CDI; os meses de um ano com lucro, pago e parte por cota, o total do ano anterior e a lista de anos; as taxas cobradas em 12 meses por cota.

**Aceito:** na compra não se troca de ano, e o quadro não existe na tela da estatal.

### F469 · arquivado em 2026-12-25

*Kanban:* Partida guiada "Ganhe a eleição" · Feature · ✅ Concluído · atende N25, N34 · decisões D28 · marco M30

**F469 — Partida guiada "Ganhe a eleição".** Serve N25 e N34; condicionado por D28. O presidente é o fluxo que mais pede partida guiada: passa por várias telas, leva meses de jogo e só existe para quem vence a eleição. Ele vira duas partidas, com o formato e a tela da "Primeira partida": esta termina na posse, e "Governe o país" já começa presidente. Cada uma cabe em 5 a 8 minutos, e quem já sabe se eleger pula para a segunda.

**De onde parte:** poucos meses antes da eleição, com caixa para a campanha.

**O roteiro:**
1. **Entrar na disputa:** fundar o partido e escolher a promessa de **aumentar o auxílio**. A dica diz quem ela agrada e que ela será cobrada.
2. **Fazer campanha:** um evento no grupo que mais ganha com o auxílio, e ler na pesquisa o que mudou nele.
3. **1º turno:** o jogador aperta o play e as semanas correm até a votação; ler no resultado quem passou e o que falta para a maioria.
4. **2º turno:** ler na pesquisa em que grupos há mais indecisos, contribuir com o que resta e vencer. A contribuição é uma só, vale para todos os grupos e ganha primeiro os indecisos.
5. **O fecho, na posse:** quanto a campanha custou, com quantos votos venceu e a promessa que agora é cobrada, com o convite para "Governe o país".

**A vitória é garantida pela gravação.** O resultado fica guardado com as respostas, então quem joga sempre vence. A receita confere que houve 2º turno e vitória, e recusa gravar a partida em que isso não aconteceu.

**Vem depois** do gravador para qualquer roteiro e do novo resultado da eleição: a gravação guarda o que as telas leem, e mudar a tela depois obriga a regravar.

**Aceite:** quem nunca abriu a tela de eleição termina seguindo só o destaque, em até 8 minutos.

### F470 · arquivado em 2026-12-25

*Kanban:* Partida guiada da gestora · Feature · ✅ Concluído · atende N25, N23 · decisões D28 · marco M30

**F470 — Partida guiada da gestora.** Serve N25 e N23; condicionado por D28. O jogador funda uma gestora e a conduz até uma emissão que vende, no formato da "Primeira partida".

**O roteiro:**
1. **Fundar** com capital próprio.
2. **Escolher as taxas** e a parte distribuída, lendo qual público a escolha atrai.
3. **Montar a carteira** da gestora: uma ação e uma aplicação de renda fixa.
4. **Abrir a oferta pública:** escolher quantas cotas vender, ao patrimônio por cota do dia, e ver a parte que os investidores compram e a gestora entrar na bolsa. É o que libera a emissão.
5. **O primeiro ano,** com os meses correndo depois do play: ler o desempenho contra o CDI e o rendimento pago.
6. **Emitir cotas:** ver quanto dinheiro os investidores têm livre, escolher o tamanho e acompanhar a venda.
7. **O fecho, com os dois lados:** mais dinheiro na gestora rendendo taxa, e uma parte menor dela na mão do fundador.

A assembleia fica fora: é o caso raro, e pediria concorrentes simulados.

**Vem depois** do balanceamento da gestora e do redesenho das telas dela: a gravação guarda os preços e o que as telas leem, e as duas coisas mudam nesta versão.

**Aceite:** quem nunca fundou uma gestora termina seguindo só o destaque, em até 8 minutos, e o fecho mostra a taxa ganha e a diluição com os números da própria partida.

### F471 · arquivado em 2026-12-25

*Kanban:* Tutoriais de operar alavancado refeitos · Melhoria · ✅ Concluído · atende N25, N43 · decisões D17, D27, D28 · marco M30

**F471 — Tutoriais de operar alavancado refeitos.** Serve N25 e N43; condicionado por D17, D27 e D28. Do playtest de 23/12/2026: quem assiste ao grupo inteiro sai sem saber quanto perde quando o preço anda, nem por que a margem e a venda a descoberto são mais perigosas que um empréstimo.

**A lição que liga o grupo:** alavancar multiplica o ganho e a perda pelo mesmo número. Todos os tópicos usam a mesma conta e as mesmas cores (o seu dinheiro, o emprestado, a perda). Ordem: Alavancagem → Comprar com margem → Vender a descoberto → Corte de perdas forçado → Empréstimo, margem ou descoberto (novo).

**1. "Alavancagem"** (`topics/leverage.tsx`). Hoje a cena começa em 100% sem mostrar a conta, a queda de 10% aparece sem a ação, e o ganho não aparece. Roteiro:
- **A conta primeiro:** o seu dinheiro é R$ 10.000. Pega R$ 5.000: 5 ÷ 10 = **50%**. Pega R$ 10.000: 10 ÷ 10 = **100%**.
- **Compra a ação** com os R$ 20.000 e aparece o gráfico dela. Ela sobe 10%: +R$ 2.000, ou **+20%** do seu dinheiro.
- **Volta e cai 10%:** os R$ 20.000 viram R$ 18.000. A dívida continua em R$ 10.000, então o seu dinheiro cai a **R$ 8.000 (−20%)**, e a mesma conta agora dá 10 ÷ 8 = **125%**, sem ter pegado nada a mais.
- **O perigo:** com 50% de alavancagem, a ação precisa cair 67% para zerar o seu dinheiro; com 100%, 50%; com 200%, 33%. Quanto mais alavancado, menor a queda que leva tudo, e depois dela vender não paga a dívida.

O "ruim" de hoje, "passar de 100%: você passa a dever mais do que tem", confunde: com R$ 18.000 em ações e R$ 10.000 de dívida, vender ainda paga tudo. O texto novo compara a dívida com **o seu dinheiro**, e não com tudo o que você tem, e diz a queda que zera.

**2. "Comprar com margem" e "Vender a descoberto".** Continuam passo a passo na boleta. O último passo, o do gráfico, passa a mostrar o preço andando e a perda ou o ganho em reais e em % da sua parte:

| O preço anda contra você | Comprado com margem (cai) | Vendido a descoberto (sobe) |
| --- | --- | --- |
| 10% | −20% da sua parte | −20% |
| Chamada de margem | na queda de 28,6%: −57% | na alta de 15,4%: −31% |
| 50% | −100% | −100% |
| 100% | −200%, e o preço não cai mais que isso | −200%, e pode continuar subindo |

As contas partem de metade própria e metade emprestada na margem, e da garantia de 50% na venda a descoberto, sem juros nem aluguel.

**3. Proventos na venda a descoberto,** no diálogo de confirmação e no tutorial. A regra do motor (`SHORT_DIVIDEND_PAID`): quem está vendido **paga** o provento do próprio caixa. Por isso "você não receberá os proventos" não serve, porque esconde um custo. O texto fica direto: "**Você paga os proventos**: as ações são de outra pessoa, e o que a empresa pagar enquanto a venda estiver aberta sai do seu caixa". Sai "esse valor vai para o dono das ações", que contradiz a docs (quem emprestou já recebe o provento dele normalmente).
- O diálogo fica mais curto (`leverage-confirm-dialog.tsx`, `leverage-text.ts`): as duas linhas de garantia viram uma, com a divisão embaixo, e a linha dos proventos some quando o ativo não pagou nada em 12 meses. O risco e a chamada de margem continuam em destaque.
- O tutorial usa o mesmo diálogo, então muda junto.

**4. "Corte de perdas forçado" refeito do zero** (`topics/forced-loss-cut.tsx`). A cena de hoje empilha gráfico, barra da operação, seis etiquetas e os números de baixo, e no quarto passo tudo aparece junto. Roteiro, uma ideia por passo e uma fala de cada vez na cena, sem cartões embaixo:
- a operação é um bloco só: a sua parte em cima da dívida;
- o preço cai, a dívida não muda e só a sua parte encolhe;
- a sua parte chega a 30%: chamada de margem, com o prazo "até a abertura do próximo pregão" e as duas saídas, reduzir a operação ou fechá-la;
- ninguém agiu: a venda acontece na abertura, a dívida é paga primeiro, e o que resta é seu: **R$ 700 dos R$ 2.000**;
- na venda a descoberto é o espelho: o corte vem com a alta, e a recompra é que acontece à força.

**5. "Empréstimo, margem ou descoberto"** (tópico novo, curto). Os três lado a lado, com a mesma ação andando contra o jogador:
- **Empréstimo:** tem parcela todo mês e juro, mas o preço da ação não obriga a vender. Dá para esperar a volta, enquanto houver caixa para a parcela.
- **Margem:** juro a cada pregão e venda forçada na chamada.
- **Descoberto:** aluguel e proventos a pagar, recompra forçada na chamada, que chega com uma alta menor, e perda sem teto.

Conclusão: a multiplicação é a mesma nos três; o que muda é quem decide a hora de sair.

**Decidido em 24/12/2026, a partir dos desenhos:**
- **Alavancagem:** o bloco e o gráfico. Um bloco com o seu dinheiro em cima do emprestado, ao lado do gráfico da ação; a conta da alavancagem se forma junto dele, e o fecho mostra a queda que zera em cada tamanho de dívida.
- **Corte de perdas forçado:** o espaço que encolhe. A distância entre o preço e a dívida é a sua parte, e ela diminui até a venda forçada; a venda a descoberto é a mesma figura de cabeça para baixo, com a recompra na alta.
- **Empréstimo, margem ou descoberto:** três pistas, uma para cada forma, com o mesmo preço andando contra você e o que sobra do seu dinheiro em cada uma. Juro, aluguel e parcela ficam fora do que sobra, e a cena diz isso.

**Custo:** as cenas 1, 4 e 5 são desenhadas pela impeccable, com duas variantes. Os passos e textos de 2 e 3 vão para o Sonnet.

**Aceite:** todo número das cenas sai de `concept-examples.ts`, coberto por teste, e a chamada de margem bate com `leverage.py`; nenhum passo mostra mais de uma fala nova por vez; nenhum texto diz que o provento vai para quem emprestou as ações.

### F472 · arquivado em 2026-12-25

*Kanban:* Tutoriais de indicadores e padrão de vela com compra, venda e o erro na cena · Melhoria · ✅ Concluído · atende N25 · decisões D17, D27, D28 · marco M30

**F472 — Tutoriais de indicadores e padrão de vela com compra, venda e o erro na cena.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 23/12/2026, com o grupo inteiro visto um a um. A queixa é a mesma em todos: o texto ao lado ensina mais do que a cena, e quem só assiste não vê quando comprar, quando vender nem quando o indicador engana.

**O molde.** Todas as cenas seguem o roteiro e as regras aprovados na cena piloto, "Médias móveis" (F473): a conta, quando compra e quando vende, o caso que dá certo, o que dá errado e o fecho com os dois resultados. O gráfico do preço é de velas quando a conta usa abertura, máxima ou mínima.

**O que os exemplos de hoje dão a quem segue a regra** (`indicator-examples.ts`, `concept-examples.ts`), no fechamento do dia do sinal:

| Indicador | Compra → venda | Resultado | O que isso diz da cena |
| --- | --- | --- | --- |
| Bollinger | R$ 29,40 (dia 21) → R$ 30,10 (dia 42) | +2,4% | a cena mostra a compra do dia 29, o nono dia seguido de sinal |
| IFR | R$ 25,50 (dia 27) → R$ 30,90 (dia 43) | +21% | ganhou, e deixou os 24,6% seguintes na mesa |
| Estocástico | R$ 29,40 (dia 21) → R$ 28,10 (dia 38) | −4,4% | a cena mostra como acerto a compra do dia 30 |
| MACD | R$ 26,20 (dia 34) → R$ 38,10 (dia 61) | +45% | falta o caso ruim, de lado |
| OBV | R$ 26,20 (dia 34) → R$ 37,30 (dia 60) | +42% | serve de caso bom |
| OBV, de lado no fim | 3 operações do dia 61 ao 70 | −2,4%, −2,9% e −1,9% | serve de caso ruim |
| Resumo técnico | Compra forte a R$ 27,50 (dia 37), ação a R$ 38,50 no dia 55 | +40% | serve de caso bom |
| Resumo técnico | Venda a R$ 25,60 (dia 32), ação a R$ 38,50 no dia 55 | ficou fora de +50% | serve de caso ruim |

O desenho pode trocar os preços do exemplo onde faltar o caso bom ou o ruim.

**1. "Bandas de Bollinger"** (`bollinger-bands.tsx`).
- **Erro no texto:** "uns 95% dos fechamentos ficam dentro da faixa" é a conta do sino (a distribuição normal), que preço de ação não segue. O número está escrito no texto e vale para qualquer jogador, com qualquer base de ações, então ele sai: "na maior parte do tempo o preço fica dentro da faixa", como a docs já diz. Nenhum número medido na base de uma instalação entra no lugar.
- A cena monta a faixa: a média de 20, o quanto o preço costuma se afastar dela e o dobro disso para cada lado. A agitação cresce e a faixa abre junto.
- O caso ruim é o preço andando colado na banda, na queda e na alta.

**2. "IFR"** (`rsi.tsx`). A conta que falta: de tudo o que o preço andou nos últimos pregões, quanto foi para cima. No dia 30, a média das altas é R$ 0,098 e a das baixas, R$ 0,344: 0,098 ÷ (0,098 + 0,344) = **22%**. Duas barras, altas em verde e baixas em vermelho, viram essa fração. A média é a de Wilder, que pesa mais os dias recentes e guarda um resto dos antigos: a média simples dos 14 dias daria 4, então o texto não diz "média simples". Um trecho curto mostra o preço oscilando de lado, com passos pequenos e grandes: nos dois o IFR fica perto de 50, porque conta a proporção, e não o tamanho.

**3. "Estocástico"** (`stochastic.tsx`).
- Abre sem símbolo: "de 0 a 100, em que altura da faixa dos últimos 14 pregões o preço fechou". O nome **%K** entra depois da conta, e o **%D** é apresentado como o que é, a média móvel de 3 dias do %K.
- O gráfico do preço passa a ser de **velas** (`Figure.Candles`), porque a conta usa a máxima e a mínima, que a linha de fechamento não tem. A faixa dos 14 pregões vira uma caixa sobre as velas, com 0 no chão e 100 no teto, e o fechamento marcado dentro dela.

**4. "MACD"** (`macd.tsx`).
- "Acima do sinal" se lê como "acima de zero". O sinal é outra linha, a média de 9 dias da própria linha do MACD; no dia 34 a linha está em −1,47 e o sinal em −1,50. A cena ganha as **barras** (linha menos sinal) que o painel do jogo já tem: nelas a regra é a intuitiva, acima de zero é compra e abaixo é venda.
- A ideia vem antes da conta: a linha mostra a velocidade do preço, e as barras, se ele está acelerando ou freando. Por isso dá compra com a linha ainda negativa: a queda está perdendo força.
- No dia 34 não há cruzamento: é o primeiro dia em que o sinal existe. O exemplo passa a ter pregões suficientes antes, para a compra nascer de um cruzamento que se vê.

**5. "IFR ou estocástico?"** (tópico novo, curto, depois dos dois). É a dúvida que sobra de quem lê os dois em sequência: ambos vão de 0 a 100 e falam em sobrecomprado. O IFR mede **força** (quanto do caminho foi para cima); o estocástico mede **posição** (onde o preço fechou dentro da faixa). A cena usa os dias 66 a 68, de lado: o estocástico vai de 14 a 52 e volta a 14, e o IFR quase não sai do lugar (58, 62 e 57). Conclusão: o estocástico avisa antes e dá mais alarme falso; o IFR é mais calmo. Os dois leem o mesmo preço, então os dois concordando não são duas provas.

**6. "ATR"** (`atr.tsx`). A ideia passa (baixo oscila pouco, alto oscila muito), mas a cena usa a linha do fechamento para uma conta de máxima e mínima.
- Velas no lugar da linha, com a amplitude de três ou quatro dias medida por uma régua da mínima à máxima, e a média delas virando o ATR.
- O que ele orienta, dito com todas as letras: a **distância da proteção**. Apertada, a oscilação normal do dia vende à toa; a 2 ATR, aguenta o vai e vem. O ATR não diz compra nem venda.
- O quarto passo hoje não acende nada. Ele passa a mostrar a falha: dias calmos, ATR baixo, uma notícia ruim, e a ação abre muito abaixo da proteção. A venda sai no preço da abertura, por menos que o preço escolhido.

**7. "OBV"** (`obv.tsx`), refeito do zero: é a cena que não se entendeu. Ela fala de volume e não o desenha. **Decidido em 24/12/2026, a partir dos desenhos:** o saldo em degraus.
- As velas em cima e, embaixo, alinhados no mesmo dia, os degraus: a barra de volume do dia **é** o degrau, verde para cima quando o preço subiu, vermelha para baixo quando caiu. Cada uma começa onde a anterior parou, e o topo da última é o saldo.
- A conta, em cinco pregões: −9, +12, +12, −9 e +12 milhões dão **+18 milhões**.
- O que ele conta: o preço diz para onde foi; o OBV, se teve gente comprando junto. O número em si não importa, só se o saldo sobe ou desce.
- Compra com o saldo acima do de 5 pregões atrás, venda abaixo. O gráfico começa no pregão 29 da série do exemplo, renumerado a partir de 1.
- **O caso bom:** compra no dia 6 a R$ 26,20 e venda no dia 32 a R$ 37,30: **+42,4%**, e R$ 1.000 viram R$ 1.424.
- **O caso ruim, de lado:** três compras e três vendas, −2,4%, −2,9% e −1,9%, que somadas dão **−6,9%**, e R$ 1.000 viram R$ 931. Um dia de 40 milhões, no dia 35, segura o saldo em cima por 5 pregões sozinho.
- A câmera abre em 6 dias, afasta para os 42, aproxima do trecho de lado e volta ao gráfico inteiro no fecho, com os dois resultados.

**8. "Resumo técnico"** (`technical-summary.tsx`). A votação e a régua da nota estão boas e continuam. Falta o caso em que ele erra, e o exemplo já o tem: no dia 27 dá Compra a R$ 25,50, e o preço ainda cai a R$ 24,30; no dia 32 dá **Venda** a R$ 25,60, no começo da alta que vai a R$ 38,50. O motivo cabe numa frase: a maioria dos votos vem de médias, que chegam atrasadas. O gráfico do preço, hoje espremido em cima, cresce para o espaço vazio de baixo, porque é nele que o erro se vê; nada de cartões ali.

**9. "Como ler um padrão de vela"** (`reading-candles.tsx`). O quarto passo diz que a forma não é promessa e, em vez de mostrar uma falha, transforma o martelo em enforcado diante do jogador. São duas lições, e viram dois passos:
- **Pode falhar:** outro martelo, depois de outra queda, e o preço continua caindo nos 5 pregões. O placar "acertou X de Y vezes" entra aqui.
- **O que veio antes muda o nome:** dois gráficos lado a lado, com a mesma vela no fim. Depois da queda é o **martelo**, que sugere alta; depois da alta é o **enforcado**, que sugere baixa. A vela é a mesma, e o que muda é a tendência antes dela.
- "Os 11 que o jogo reconhece" sai do texto e da cena: a contagem vem da lista do catálogo.

**Custo:** com o molde aprovado, Bollinger, IFR, estocástico, MACD, ATR, Resumo técnico e padrão de vela vão para o Sonnet, com desenho próprio só na parte da conta. O OBV já tem o desenho escolhido e é portado dele. O tópico Volume entra aqui só se perder sentido ao lado do OBV novo.

**Aceite:** com o texto lateral coberto, dá para dizer de cada cena quando comprar, quando vender e quando não confiar; cada resultado em % sai do primeiro sinal e está coberto por teste; a leitura da cena bate com a do Resumo técnico; nenhum texto traz número medido numa base de ações, e toda cena que cita volume, máxima ou mínima os desenha.

### F473 · arquivado em 2026-12-25

*Kanban:* Cena piloto do roteiro novo: Médias móveis · Melhoria · ✅ Concluído · atende N25 · decisões D17, D27, D28 · marco M30

**F473 — Cena piloto do roteiro novo dos tutoriais: "Médias móveis".** Serve N25; condicionado por D17, D27 e D28. Do playtest de 23/12/2026. As cenas dos indicadores repetem o mesmo molde (`indicator-price.tsx`: a linha do fechamento em cima, a linha do indicador embaixo e o texto ao lado), e a crítica a uma vale para todas: é o molde que não ensina. O roteiro novo é provado numa cena só, pronta no app e aprovada num playtest, antes de qualquer outra ser refeita.

**Por que esta cena:** ela tem as cinco partes do roteiro, e a mesma série de preços do exemplo já traz o caso bom e o ruim.

**O roteiro:**
1. **A conta**, montada na cena, com cada termo explicado antes de ser usado.
2. **Quando se lê compra e quando se lê venda**, marcado no preço no momento em que o sinal nasce.
3. **Quando dá certo:** compra no sinal, vende no sinal, e o resultado aparece.
4. **Quando dá errado:** a mesma regra, seguida à risca, em outro mercado, também com o resultado.
5. **O fecho com os dois resultados**, porque a troca é a lição.

**Regras da cena:** tudo o que o texto ao lado diz aparece nela; todo dia citado é apontado na hora, com uma linha até o eixo e o número do dia nele; falas curtas sobre a cena, sem cartões embaixo; o resultado conta do **primeiro** sinal. O gráfico do preço é de **velas** quando a conta usa abertura, máxima ou mínima, e de linha só quando ela usa apenas o fechamento, como aqui.

**Vale para toda cena do Como jogar:**
- O desenho nasce do conceito. O estilo de duas ou três barras paradas com cartões de número em cima ou embaixo está banido: ele encaixa qualquer conceito no mesmo molde e não ensina nenhum. Coluna continua valendo quando ela é o próprio conceito, como as parcelas da Tabela Price e o "Retorno sobre o aportado", as duas referências do que funciona.
- O número de passos segue a explicação. Uma cena mais longa e clara vale mais do que uma curta que junta duas ideias.
- A cena ensina o conceito da vida real. Regra que existe só para equilibrar o jogo fica na docs.

**A cena** (`moving-averages.tsx`), com a série de 70 pregões a partir do 20º, renumerada de 1 a 51:
- A de 3 é a curta e a de 5 é a longa: o que decide é o número de dias.
- A curta passa para cima da longa: compra. Passa para baixo: venda.
- **Certo:** compra a R$ 25,60 (dia 13), vende a R$ 37,40 (dia 39): **+46,1%**, e R$ 1.000 viram R$ 1.461.
- **Errado:** de lado, do dia 42 ao 51, são 5 compras e 5 vendas: **−10,8%** somadas, e R$ 1.000 viram R$ 892. A cena de hoje chama de sinal que funciona uma compra a R$ 31,00 com venda a R$ 28,00, que perde 9,7%.
- Uma frase sobre a terceira média: é opcional, costuma ser bem longa e serve de filtro (só comprar com o preço acima dela). Evita comprar no meio de uma queda, mas não resolve o preço de lado: nesta série, não barra nenhuma das 5 compras ruins.

**Decidido em 24/12/2026, com o desenho da cena:**
- **O fecho é o de dois quadros:** a mesma regra em dois mercados, um ao lado do outro, tocando ao mesmo tempo, com R$ 1.000 em cada um. Cada quadro mostra o dinheiro correndo, o número de compras e, no fim, o resultado: R$ 1.461 (+46,1%) contra R$ 892 (−10,8%).
- **A conta:** os fechamentos descem do gráfico para a coluna do próprio dia e viram soma ÷ 3 e soma ÷ 5; o resultado sobe e vira o ponto da média. No dia seguinte a janela da soma anda uma coluna.
- **O gráfico aproxima e abre:** de perto na conta, no cruzamento da venda e no trecho de lado; inteiro para mostrar o resultado.
- **Verde e vermelho são só do resultado.** Compra é a seta para cima num círculo cheio, venda é a seta para baixo num círculo vazado.
- **Quando não confiar:** as médias se cruzando todo dia, por centavos, são o sinal de preço de lado.
- São 5 passos, em 68 segundos.
- **Um tópico só:** a cena, com a conta e a leitura, fica com o nome "Médias móveis", e o tópico curto que só dizia o que elas são sai. A escolha do número de dias (3, 10 ou 20) fica fora.

**Custo:** o desenho está pronto e vira cena no app. Aprovada, a parte comum (marca de compra e venda, resultado, dia no eixo) vira peça de `figure/`, e as outras cenas a reaproveitam. Se for reprovada, o roteiro é corrigido aqui, e os cards das outras cenas mudam junto.

**Aceite:** o estilo foi aprovado num playtest da cena no app; com o texto ao lado coberto, dá para dizer quando comprar, quando vender e quando não confiar; os resultados estão cobertos por teste.

### F474 · arquivado em 2026-12-25

*Kanban:* Ajustes nos tutoriais que já ensinam bem: renda fixa, crédito, gestora, CLT e Auxílio · Melhoria · ✅ Concluído · atende N25 · decisões D17, D27, D28 · marco M30

**F474 — Ajustes nos tutoriais que já ensinam bem: renda fixa, crédito, gestora, CLT e Auxílio.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. A animação destes tópicos foi aprovada: o card conserta o pedaço apontado e mantém o resto da cena como está. Não espera a cena piloto.

1. **"Aplicar em renda fixa", o título do exemplo** (`topics/apply-fixed-income.tsx`). A cena aplica na oferta rara do mês (`STAGE_FI_RARE_OFFER`, 110% do CDI com teto de R$ 20.000 por jogador), que é exceção. Passa a usar um CDB comum, das ofertas sempre disponíveis, e a frase do teto sai do passo 1.
2. **O mesmo tópico, voltar do passo 5 ao 4.** O passo 4 reaparece já resgatado. A cena clica em "Resgatar tudo" na boleta de verdade, e a boleta guarda esse estado quando se volta. Cada resgate remonta a sua boleta ao entrar no passo, para a cena ser sempre a mesma, venha o jogador de onde vier.
3. **O mesmo tópico, os focos.** No fim aparecem "Seu CDB R$ 5.575,81" em cima e "R$ 5.475,04 no caixa" embaixo, e o realce vai para o número maior: o alvo é o primeiro negrito do cartão, e não o valor do caixa. A cena ganha uma fala curta por foco, na ordem da conta: quanto valia, o imposto que sai (R$ 100,77) e quanto caiu no caixa. Só a peça de que a fala trata fica acesa.
4. **"Emissão de cotas"** (`topics/fund-issuance.tsx`). São emitidas 500 cotas e o jogador também tem 500. A emissão muda de tamanho, e a parte dele continua sendo 10% das que existem, para um número não se passar pelo outro.
5. **"Pegar crédito"** (`topics/take-loan.tsx`). O diálogo "Revisar e assinar" passa da área da animação. Ele cabe inteiro no palco, com os botões à vista, em 1920 e em 1366×768.
6. **"Juro do empréstimo e Tabela Price"** (`topics/loan-rate.tsx`). O passo 2, do piso "renda fixa mais cara do dia mais 0,5 ponto", sai: é regra de equilíbrio do jogo e mora na docs. Do passo 1 a cena vai direto à Tabela Price, que passa a dizer **amortização** com todas as letras: a parte da parcela que abate a dívida. Na 1ª parcela de R$ 2.402, R$ 586 são juro e R$ 1.816 amortizam; na última, R$ 28 são juro e o resto amortiza.
7. **"Retorno sobre o aportado"**: só o texto do "Ruim"; a cena não muda. "Comparar com o retorno anual" não é um mau resultado. Entra o erro de leitura que custa caro: olhar a porcentagem sem o tempo. +10% em um ano é bom; os mesmos +10% em dez anos perdem para o CDI.
8. **"O regime CLT"** (`topics/clt-regime.tsx`): a cena é uma das melhores do Como jogar e não muda. O passo 4 fala em "40% de multa a seu favor" e não diz quem paga a quem. Passa a dizer: a multa é da **empresa**, que demitiu sem justa causa, e vai para **você**; aqui, 40% de R$ 42.548 = **R$ 17.019**. Quem sai do emprego por conta própria não a recebe: trocar de profissão no jogo devolve o FGTS sem ela.
9. **"O Auxílio e o Pé-de-Meia"** (`topics/welfare.tsx`): o visual fica, e os passos 1 e 2 mostram a conta.
   - **"Conta" vira "despesa do mês"**, no texto e no rótulo da coluna, que hoje se lê como uma conta de luz. A coluna começa em R$ 2.400, e a tarifa social tira 15% à vista: R$ 2.040. A dica diz que, na vida real, a tarifa social é o desconto na conta de luz.
   - **A sobra aparece antes do depósito:** entram R$ 3.800, saem R$ 2.040, sobram **R$ 1.760**; o governo põe 20% disso no cofre, **R$ 352**.
   - **O rendimento da renda fixa conta na sobra, até o teto.** Com mais R$ 300 de rendimento, a sobra vai a R$ 2.060, e 20% dariam R$ 412: o depósito para em **R$ 380**, 10% da renda. O teto entra na cena como a linha que o depósito não passa.

**Custo:** ajuste de cena pronta, para o Sonnet. O item 3 pede conferir a cena rodando, passo a passo, para a frente e para trás.

**Aceite:** ir e voltar por todos os passos de "Aplicar em renda fixa" mostra sempre a mesma cena; os números novos saem dos dados do exemplo e estão cobertos por teste.

### F475 · arquivado em 2026-12-25

*Kanban:* Tutoriais de imposto, marcação a mercado, amortização e juro real refeitos · Melhoria · ✅ Concluído · atende N25 · decisões D17, D27, D28 · marco M30

**F475 — Tutoriais de imposto, marcação a mercado, amortização e juro real com o dinheiro andando na cena.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. As cenas de IR e IOF e de quitar antes são duas ou mais barras com cartões, o estilo banido na cena piloto (F473): o conceito foi encaixado no molde, e a cena não ensina.

**1. "IR e IOF da renda fixa"** (`topics/fixed-income-tax.tsx`), refeita: um investimento só, em reais, com o tempo andando. **Decidido em 24/12/2026, a partir dos desenhos:** o rendimento que cresce. O investimento é o mesmo CDB de 100% do CDI de "Aplicar em renda fixa", com o CDI a 10% ao ano, então os números são os dele, e não os de um CDB de 110%.
- R$ 5.000 aplicados, e o rendimento cresce dia a dia sobre eles. Cada imposto é uma cor dentro do rendimento.
- **Só o IOF primeiro.** No 10º dia rendeu R$ 15,15, e o IOF leva 66%, **R$ 10,00**. O ponto anda pelos outros dias, e a mordida encolhe de 96% no 1º dia a zero no 30º.
- **Depois o IR, no mesmo resgate.** Ele incide junto, sobre o que o IOF deixou: 22,5% de R$ 5,15 = **R$ 1,16**. Sobram **R$ 3,99**. A conta em cima da figura diz a porcentagem e sobre qual valor: "IOF: 66% de 15,15", "IR: 22,5% de 5,15".
- **Depois do 30º dia só há IR.** A câmera afasta para dois anos, e a alíquota desce com o prazo: 22,5%, 20%, 17,5% e 15%. A mesma conta acompanha cada degrau (90, 270, 540 e 800 dias), com o que rendeu, a porcentagem, o que o IR leva e o que fica.
- **Em um ano** rendeu R$ 520,84, e o IR leva 17,5% disso, **R$ 91,15**.
- Fecho: o imposto sai só do que rendeu, nunca dos R$ 5.000.

**2. "Marcação a mercado"** (`topics/mark-to-market.tsx`): a cena está boa e fica. Entram dois complementos.
- **O porquê, na cena:** o seu título promete 11,80% ao ano, e o Tesouro vende hoje um de 13,52%. Lado a lado, ninguém paga o preço cheio pelo que rende menos, e o seu só sai com desconto: R$ 23.879,32 em vez de R$ 24.998,48.
- **O ganho,** que falta: a taxa cai para 10%, e agora é o seu que rende mais do que o novo. Ele vale **R$ 26.245,87**, R$ 1.247,39 acima da curva.
- Uma frase liga à vida real: o preço é esta conta; o que o mercado disputa todo dia é a taxa.

**3. "Quitar antes e custo da dívida"** (`topics/prepay.tsx`), refeita no visual da cena da Tabela Price, que é o que explica bem. **Decidido em 24/12/2026, a partir dos desenhos:** as duas linhas da dívida.
- **A mesma dívida da Tabela Price:** R$ 50.000 em 24 vezes a 15% ao ano, parcela de R$ 2.402.
- As 24 colunas ficam pequenas em cima, cada uma dividida em juro e **amortização**, a parte que abate a dívida. Embaixo, duas linhas: a soma das parcelas que faltam e o saldo. O vão entre elas é o juro que ainda vai correr, maior no começo: quanto antes se quita, mais se poupa.
- Passam 12 meses. Faltam 12 parcelas que somam R$ 28.824, e **quitar é amortizar de uma vez** o que falta, o saldo de R$ 26.744. A parte de juro some da cena: **R$ 2.080** que não chegam a correr.
- **Vale a pena?** Três barras comparam o juro que a dívida cobra com o que os R$ 26.744 renderiam aplicados, já sem o imposto. A 10% ao ano rendem R$ 1.376, e quitar deixa **R$ 704** a mais; a 18%, rendem R$ 2.507, e esperar deixa **R$ 427** a mais.
- O custo médio de vários empréstimos sai da cena e fica na dica do número.

**4. "Juro real e inflação"** (`topics/real-rate.tsx`), refeita com **linhas** no lugar das notas. **Decidido em 24/12/2026, a partir dos desenhos:** o vão entre as linhas. Roteiro:
- Selic a 10% e IPCA a 4%, duas linhas no mesmo gráfico. O **juro real** é o vão pintado entre elas, medido ao lado: 10 − 4 = 6%.
- A Selic sobe para 13%: meses depois, o IPCA desce a 3,1%, e o vão abre para 9,9%.
- **O custo:** o gráfico do PIB entra embaixo só nessa hora. A linha pontilhada é o caminho que ele faria com a Selic parada; a cheia cresce 1,2 ponto a menos no ano.
- **O espelho,** a partir do mesmo ponto: a Selic cai para 7%, o IPCA sobe a 4,9%, o vão fecha em 2,1%, e o PIB cresce 1,2 ponto a mais.
- Fecho com os dois casos lado a lado: Selic alta segura os preços e freia o país; Selic baixa faz o inverso.

**Custo:** 1, 3 e 4 têm o desenho escolhido e são portadas dele. O item 2 vai direto para a implementação.

**Aceite:** com o texto lateral coberto, dá para dizer quanto o IOF e o IR levaram de cada resgate, por que o título caiu e por que subiu, quanto se poupa ao quitar e o que a Selic faz com os preços e com o PIB; a parcela e o saldo são os mesmos nos dois tópicos do empréstimo; todo número está coberto por teste.

### F476 · arquivado em 2026-12-25

*Kanban:* Tutoriais da cota da gestora refeitos: ágio, taxas, rendimento e fusão · Melhoria · ✅ Concluído · atende N25 · decisões D17, D27, D28 · marco M30

**F476 — Tutoriais da cota da gestora refeitos: ágio, taxas, rendimento e fusão.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. Os roteiros têm o assunto certo, e a cena não o mostra: três delas tentam contar tudo de uma vez.

**1. "Ágio e P/VP"** (novo nome; `topics/fund-premium.tsx`). Hoje são três colunas com cartões, os rótulos de baixo se sobrepõem, e um trecho hachurado de "−R$ 1.000" não diz de onde saiu. A cena passa a seguir **uma cota**:
- **O que tem dentro:** a cota de R$ 100 aberta em R$ 60 de ações, R$ 37 de renda fixa e R$ 3 de caixa. Esse é o patrimônio por cota, o **valor justo**.
- **O preço é outra coisa:** no mercado, a cota é negociada entre jogadores, e o preço pode ser maior ou menor. Um gráfico com as duas linhas, o patrimônio e o preço, andando no tempo.
- **Ágio e deságio** são o vão entre elas: a R$ 110, ágio de 10%; a R$ 90, deságio de 10%.
- **P/VP** é só a divisão do preço pelo patrimônio: 110 ÷ 100 = 1,10; 90 ÷ 100 = 0,90.
- **O que isso custa:** quem paga R$ 110 e vê o preço voltar ao valor justo perde R$ 10 por cota, sem a gestora ter perdido nada.
- **Decidido em 24/12/2026, a partir dos desenhos:** a cota se abre, encolhe para a esquerda, e o topo dela vira a linha do patrimônio. O preço anda em volta, e o vão pintado entre as duas é o ágio ou o deságio, com a compra a R$ 110 e a compra a R$ 90 na mesma linha do tempo.
- O **preço de ranking** sai do tópico: é regra do jogo. Fica na dica do número e na docs, que já o explicam.

**2. As taxas viram dois tópicos** (`topics/fund-fees.tsx`). Hoje a de administração só aparece num cartão, e quem assiste sai achando que há uma taxa só.
- **"Taxa de administração":** 1,5% ao ano, cobrada todo mês, ganhe ou perca a gestora. Doze gotas de R$ 12,50 saem dos R$ 10.000, e no fim do ano a conta mostra quanto foi, no ano bom e no ruim. O caso de faltar caixa (a taxa a pagar) fica aqui.
- **Decidido em 24/12/2026, a partir dos desenhos:** doze gotas. Dois tanques lado a lado, o ano bom (+12% antes da taxa) e o ruim (−12%), e uma gota sai de cada um todo mês. O ano bom paga R$ 158,71 e termina em R$ 11.033,23; o ruim paga R$ 139,85 e termina em R$ 8.668,97. Sem caixa, a parte que falta dos R$ 12,50 vira taxa a pagar, e o próximo dinheiro a quita primeiro. No fecho, a gestora precisa render cerca de 1,5 ponto acima do CDI só para empatar com ele.
- **"Taxa de performance e marca d'água":** fica com o tanque, que explica bem. Só a parte acima da linha do CDI paga 20%; caiu e voltou, não paga de novo; só o que passa da marca paga.

**3. "Rendimento da gestora"** (`topics/fund-income.tsx`), refeita, com quantos passos a explicação pedir:
- **O lucro por cota:** a gestora lucrou R$ 20.000 e tem 10.000 cotas: R$ 2 por cota. A cota vai de R$ 100 a **R$ 102**.
- **A distribuição sai da cota:** ela paga 95% do lucro, R$ 1,90. O dinheiro anda da cota para o seu caixa: a cota fica em **R$ 100,10**, e o caixa ganha R$ 1,90. A soma continua R$ 102: mudou de bolso, e não de tamanho.
- **O preço no mercado** tende a cair o mesmo tanto no pregão seguinte, e pode desviar, porque ágio e deságio continuam valendo.
- **O ano inteiro:** os rendimentos somam R$ 6 por cota, e a cota subiu R$ 8.
- **Decidido em 24/12/2026, a partir dos desenhos:** a fatia de R$ 1,90 se solta da cota e anda até o caixa, o preço no mercado cai ao lado, e um gráfico empilha os rendimentos do ano sobre a cota.
- **Conclusão:** o retorno total é a soma dos dois, R$ 14 sobre R$ 100, **14%**. Olhar só o rendimento, ou só a cota, conta metade.

**4. "Controle e fusão" vira dois tópicos** (`topics/fund-control.tsx`). **"Controle da gestora"** fica com a cena do controle, como está; **"Fusão de gestoras"** é novo, com a cena refeita, e a dica de cada assunto aponta para o seu. Dois montes de R$ 50 virando um de R$ 100 parecem dizer que o valor das cotas se soma, e não é isso.
- **As duas gestoras na cena,** com nome e cota de valores diferentes: a que some tem 1.000 cotas de R$ 40; a que fica, 800 cotas de R$ 125. O patrimônio é que se soma: R$ 40.000 + R$ 100.000 = R$ 140.000. A cota da que fica continua em R$ 125.
- **As suas 100 cotas** da que some valem 100 × R$ 40 = R$ 4.000. A partir daí são dois caminhos, lado a lado:
  - **se você não votou contra,** vira cota da que fica: R$ 4.000 ÷ R$ 125 = **32 cotas**. O valor é o mesmo.
  - **se você votou contra,** as cotas são liquidadas pelo valor justo: **R$ 4.000 no caixa**, e você sai.
- **Decidido em 24/12/2026, a partir dos desenhos:** uma pilha de patrimônio sobe em cima da outra; depois as suas 100 cotas chegam a uma bifurcação, com 32 cotas de um lado e R$ 4.000 do outro.
- Sem caixa para pagar quem sai, não há fusão: 300 cotas pedem R$ 12.000, e as duas gestoras têm R$ 9.000.

**5. "Emissão de cotas"** (`topics/fund-issuance.tsx`), só as frases. O formador de mercado compra porque a gestora rendeu acima do CDI, e o ágio aumenta a quantidade: as duas legendas da cena que dão o ágio como motivo passam a dizer isso. As 136 cotas compradas continuam.

**Custo:** as quatro são desenhadas pela impeccable, com duas variantes. Os dois tópicos novos, o da taxa e o da fusão, entram na trilha, e a dica de cada assunto aponta para o seu.

**Aceite:** com o texto lateral coberto, dá para dizer por que se paga mais do que a cota vale, quanto cada taxa levou, de onde sai o rendimento e o que acontece com quem votou a favor e contra na fusão; nenhum rótulo se sobrepõe; o preço de ranking não aparece em tópico nenhum; todo número está coberto por teste.

### F477 · arquivado em 2026-12-25

*Kanban:* Tutoriais de Análise refeitos: retornos, Sharpe, giro e nota · Melhoria · ✅ Concluído · atende N25 · decisões D17, D27, D28 · marco M30

**F477 — Tutoriais de Análise refeitos: retornos, Sharpe, giro e nota.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. Quatro destes tópicos usam colunas paradas com cartões, o estilo banido na cena piloto (F473). "Retorno sobre o aportado", da mesma trilha, é a referência do que funciona, e a cena dele não muda.

**1. "Retorno anual e acumulado"** (`topics/portfolio-returns.tsx`), refeito para responder a pergunta que o relatório deixa: por que ele mostra dois retornos?
- Dois jogadores com as mesmas ações, que sobem 20% no ano, e os mesmos R$ 20.000 do bolso. Um põe tudo no começo; o outro põe R$ 2.000 no começo e R$ 18.000 perto do fim, quando a alta já tinha passado (faltava ir de +18% a +20%).
- O primeiro termina com R$ 24.000 (**+20%** sobre o aportado); o segundo, com R$ 20.705 (**+3,5%**).
- **Decidido em 24/12/2026, a partir dos desenhos:** três andares no mesmo tempo. Em cima, o preço da cota; embaixo, o dinheiro de cada jogador. No dia do aporte, uma linha corta os três: o segundo jogador dá um salto e a cota segue igual. Os dois retornos ficam juntos na tela.
- A linha da **cota** é a mesma para os dois, de 1,00 a 1,20: aporte não a move. O **acumulado** é ela, e mede a escolha dos investimentos; o "sobre o aportado" mede o bolso.
- **Anual** é o mesmo número no ritmo de um ano: +2% em 3 meses, repetidos por quatro trimestres, dão 8,2%.

**2. "Índices de Sharpe e Sortino"** (`topics/sharpe-sortino.tsx`), refeito com linhas. Duas carteiras com o mesmo retorno de 18% e CDI de 10%, uma calma e outra agitada.
- **Decidido em 24/12/2026, a partir dos desenhos:** lado a lado, uma coluna por carteira, com a linha em cima, um risquinho para o quanto andou em cada dia embaixo e a conta escrita. No Sortino, os dias de alta apagam.
- As duas chegam ao mesmo lugar, 8 pontos acima do CDI. A pergunta é quanto cada uma balançou no caminho.
- **Sharpe** divide o ganho pelo balanço: 8 ÷ 16 = 0,50 na agitada, 8 ÷ 8 = 1,00 na calma. O mesmo retorno, com metade do susto.
- **Sortino** apaga da linha os dias de alta e conta só as quedas: 8 ÷ 10 = 0,80 na agitada. Subir muito num dia não é risco.
- Como ler: abaixo de 0 perdeu para o CDI; perto de 1 é bom; acima de 2 é raro.

**3. "Giro da carteira"** (`topics/portfolio-turnover.tsx`). Os anéis de "1ª, 2ª e 3ª volta" saem, porque não dizem o que é uma volta. A cena parte da negociação:
- **Decidido em 24/12/2026, a partir dos desenhos:** o preço que se divide. A mesma linha de preço se abre em dois futuros, com a linha do empate entre eles.
- Você tem R$ 100 mil. Compra R$ 100 mil, vende por R$ 110 mil e recompra R$ 108,5 mil. **Tudo soma R$ 318,5 mil.** Dividido pelo patrimônio médio, perto de R$ 106 mil, o giro é **3,0**. O número da cena sai da conta feita, e não de um R$ 300 mil arredondado.
- **Vale para a carteira toda:** as mesmas três ordens em ações diferentes dão o mesmo giro.
- **Uma troca com motivo, e os dois finais.** Você vende a R$ 110 porque acha que vai cair, e paga R$ 1.500 de IR.
  - **Caiu:** recompra a R$ 99 e fica com 1.095 ações no lugar de 1.000.
  - **Não caiu:** recompra a R$ 115 e fica com 943.
  - O empate é R$ 108,50: a ação precisa cair 1,4% só para pagar o IR.
- **Correção na conta de hoje:** a cena compara R$ 121.000 parados com R$ 119.350 girados, e o parado ainda deve o IR dele. Vendendo os dois, sobram R$ 117.850 e R$ 117.722,50: girar à toa custa R$ 127,50, e não R$ 1.650. O IR foi adiantado, e o que decide a troca é acertar a queda.
- A régua (segura, moderado, ativo, muito ativo) continua no fim.

**4. "A nota da partida"** (`topics/score.tsx`), refeita. A nota se monta na frente do jogador, a partir de uma partida: a linha do patrimônio anda, e cada um dos quatro eixos (retorno, risco, consistência e eficiência) acende no pedaço dela que ele lê, com os seus pontos. No fim a soma, 122 + 59 + 75 + 54 = 310, e o que uma queda grande faz: com 33% de queda, o risco vai de 59 a 36 e o total, a 284. **Decidido em 24/12/2026, a partir dos desenhos:** quatro barras, uma por eixo, cada uma com a marca de 100, que é o bom.

**5. "De onde veio o retorno"** (`topics/return-sources.tsx`). Não foi criticado pelo nome, e usa as mesmas colunas paradas. Vira uma conta que anda: dos R$ 100.000 aportados, cada origem soma o seu pedaço (proventos, renda fixa, valorização), o imposto e o juro tiram o deles, e a carteira chega a R$ 112.480. **Decidido em 24/12/2026, a partir dos desenhos:** cada origem é um degrau que começa onde o anterior parou, e o imposto desce um, na ordem do relatório.

**6. "Setores da carteira" sai** (`topics/sector-spread.tsx`): repete a Diversificação e explica pior. O número efetivo de setores fica na dica, que já traz o exemplo (70% num setor e 10% em outros três dão ~1,9), e as dicas dele e do lucro por setor passam a abrir "Diversificação".

**Custo:** 1 a 5 são desenhadas pela impeccable, com duas variantes. O item 6 vai para o Sonnet.

**Aceite:** com o texto lateral coberto, dá para dizer por que os dois retornos diferem, qual das duas carteiras correu menos risco, quanto deu o giro e quando a troca compensa, e o que derrubou a nota; o giro e as métricas batem com as fórmulas do relatório; todo número está coberto por teste.

### F478 · arquivado em 2026-12-25

*Kanban:* Tutorial da carreira do Recém-formado, da formatura ao doutorado · Melhoria · ✅ Concluído · atende N25 · decisões D17, D27, D28 · marco M30

**F478 — A carreira do Recém-formado, da formatura ao doutorado.** Serve N25; condicionado por D17, D27 e D28. Do playtest de 24/12/2026. O tópico "O primeiro emprego" (`topics/first-job.tsx`) tem um nome que não diz do que trata e para no mestrado, sem o doutorado, que é o degrau mais alto. O jogador vê o começo da carreira e não vê aonde ela chega.

**O nome** passa a ser "A carreira do Recém-formado", com o Recém-formado também no resumo do tópico.

**O roteiro,** com a mesma sala do exemplo de hoje (salário de referência de R$ 4.000, valores de hoje), uma fase de cada vez:
1. **Formatura:** R$ 0 no caixa e salário de **R$ 3.400**, que sobe sozinho até R$ 5.200 em 10 anos. Quem não estuda mais para neste degrau.
2. **Casa dos pais:** a despesa de R$ 2.400 sai por **R$ 1.440** nos 3 primeiros anos.
3. **Especialização (1 ano):** trabalha junto e paga R$ 400 por mês. O salário passa a caminhar até **R$ 6.400**.
4. **Mestrado (2 anos):** a bolsa de **R$ 1.400** entra no lugar do salário, e faltam R$ 1.000 por mês: **R$ 24.000** da reserva. Depois, o salário caminha até **R$ 8.800**.
5. **Doutorado (4 anos):** a bolsa sobe para **R$ 2.000**, e faltam R$ 400 por mês: mais **R$ 19.200**. Depois, o salário caminha até **R$ 12.000**, o máximo da profissão.
6. **O fecho, com a troca:** até onde vale subir depende do tempo de partida. Somando tudo o que entrou, o mestrado passa a especialização no 13º ano, e o doutorado só passa o mestrado perto do **19º ano**. Em 15 anos, quem parou no mestrado recebeu cerca de R$ 1,01 milhão, contra R$ 879 mil de quem fez o doutorado; em 25 anos, R$ 2,07 milhões contra R$ 2,30 milhões.

**Decidido em 24/12/2026: a escada e a reserva.** Escolhida entre duas variantes desenhadas com a impeccable (a outra seguia a linha do salário num gráfico, com a câmera em cada fase). A cena tem 84 s, com os passos em 0, 9,6, 18,4, 30, 43,4 e 56,8 s:
- **Em cima, quatro degraus** (Formatura, Especialização, Mestrado e Doutorado), cada um com a sua figura e a duração. A altura do degrau é o salário, e um boneco de capelo sobe a escada. Os degraus que ainda não vieram ficam no contorno tracejado. Durante o mestrado e o doutorado, o degrau tem a altura da entrada e mostra a bolsa, em roxo; depois, ele cresce até o salário a que leva, escrito como "até R$ 8.800".
- **Embaixo, o mês:** a empresa ou a bolsa de um lado, a reserva num tanque no meio e a despesa do outro, com a casa dos pais nos 3 primeiros anos e os R$ 400 da especialização. O tanque enche em verde quando sobra e esvazia em vermelho com a bolsa, com a conta ao lado: R$ 1.000 × 24 meses = R$ 24.000 e R$ 400 × 48 meses = R$ 19.200. A reserva chega a R$ 75.210 no 3º ano, R$ 51.210 no 5º e R$ 32.010 no 9º.
- **O fecho:** a escada encolhe e quatro tanques, um por carreira, enchem juntos com tudo o que entrou. Eles param no 13º ano (o mestrado passa a especialização), nos 15 anos, no 19º ano (o doutorado passa o mestrado) e nos 25 anos, com "na frente" em cima do maior.
- **Embaixo da figura do fecho:** "Em valores de hoje, já sem a mensalidade e sem contar rendimento".

"Conta" vira "despesa do mês" no texto e nos números. Uma fala por vez, em cima da figura, sem cartões embaixo; com movimento reduzido, cada passo abre no quadro final.

**Dados:** `FIRST_JOB` e `firstJobPay` (`frontend/features/tutorial/lib/concept-examples.ts`) ganham o doutorado, pela regra de `backend/core/graduate.py`: 48 meses, bolsa de 50% e múltiplo final de 3,0.

**Aceite:** com o texto lateral coberto, dá para dizer quais são as fases, quanto dura e quanto custa cada uma, a que salário cada uma leva e quando o doutorado não compensa; todo número está coberto por teste.

### F479 · arquivado em 2026-12-25

*Kanban:* Partida guiada "Governe o país" · Feature · ✅ Concluído · atende N25, N34 · decisões D28 · marco M30

**F479 — Partida guiada "Governe o país".** Serve N25 e N34; condicionado por D28. A segunda metade do tutorial do presidente: o jogador já começa eleito, com a promessa de aumentar o auxílio, e governa até o fim do mandato.

**O roteiro:**
1. **Propor a medida:** aumentar o auxílio, lendo antes o efeito no orçamento e na inflação.
2. **Contar os votos** em Medidas a caminho: faltam votos para passar.
3. **Negociar:** oferecer uma emenda a uma bancada e ver a previsão virar.
4. **Ver a votação** e o prazo até a medida valer.
5. **Ler o efeito,** com alguns meses correndo depois do play: a aprovação sobe em quem recebe, e o gasto aparece no orçamento e na inflação.
6. **O resto do mandato, em passagem rápida:** os anos correm sozinhos, com paradas só no que ensina. A campanha e a eleição seguinte caem dentro dele, e o jogador concorre à reeleição com o que fez no governo.
7. **O fecho, no fim do mandato:** a promessa cumprida, o que ela valeu na aprovação e o que custou à economia. A troca é a lição.

**Vem depois** do gravador para qualquer roteiro e do redesenho de "Medidas a caminho", pelo mesmo motivo da partida da eleição.

**Aceite:** quem nunca foi presidente termina seguindo só o destaque, em até 8 minutos, e o fecho mostra o ganho e o custo da medida com os números da própria partida.

### F480 · arquivado em 2026-12-25

*Kanban:* Demonstração regravada para a 5.2 · Docs · ✅ Concluído · atende N25 · marco M30

**F480 — Demonstração regravada para a 5.2.** Serve N25. As imagens da docs e do README saem da gravação da demonstração, e as telas que a 5.2 mudou ainda aparecem na forma antiga. O caso já visto é o da aba Congresso (`government-congress.png`, em Como usar o Governo e em Congresso e impeachment), que mostra o cartão Medidas a caminho de antes. Fica no fim da versão, depois de todos os outros itens e antes do release, para gravar uma vez só.

**O que fazer.**
1. Rodar `pnpm demo` inteiro. O roteiro do Congresso já foi ajustado para o cartão novo, mas ainda não rodou: é o primeiro lugar a olhar se a gravação parar.
2. Comparar as imagens novas com as telas do app, com atenção a eleição, Governo, gestora e Como jogar, e conferir se a legenda de cada uma na docs ainda descreve o que ela mostra.
3. Publicar com `pnpm demo publish`.

**Aceite:** nenhuma imagem da docs nem do README mostra uma tela que a 5.2 trocou.

### F481 · arquivado em 2026-12-25

*Kanban:* Acertos do playtest no lobby, na votação e no gráfico · Melhoria · ✅ Concluído · atende N15 · marco M30

**F481 — Acertos do playtest no lobby, na votação e no gráfico.** Serve N15. Do playtest de 24/12/2026: quatro peças que incomodaram no uso, com a forma de cada uma escolhida entre duas variantes desenhadas.

- **Cartões do lobby:** Tutoriais, Testar estratégias, Padrões de vela e Simulações salvas saem com alturas diferentes. Passam a ter a mesma altura, três por linha, com uma linha de texto em cada um e o selo ("9 salvas", "Backtest", "desatualizadas") ao lado do título.
- **Alvos do Rebalanceamento:** o "i" ao lado do seletor do tipo de alvo fica atrás dele e sai da tela.
- **Chance de passar no Congresso:** as duas barras com "97 em 100" se leem como o placar da votação. Fica um número só, em porcentagem, contando com o voto marcado agora ("62%", "mais de 99%"). A frase embaixo aparece quando trocar o voto muda a chance em 10 pontos ou mais ("Votando Não, cai para 18%"). O diálogo da votação e os outros lugares que dizem "em 100" falam em porcentagem também.
- **Padrões de vela no gráfico:** as duas chaves e o livrinho quebram para a linha de baixo quando falta largura. Viram um botão "Padrões de vela" no estilo do Indicadores, que abre um painel com "Mostrar no gráfico", "Velas de indecisão" e "Catálogo de padrões", o mesmo que a tela cheia já usa. Os dois "i" saem, e a explicação de cada chave é a linha embaixo dela.

### F482 · arquivado em 2026-12-25

*Kanban:* Opções e futuros no Como jogar · Feature · ✅ Concluído · atende N43, N41, N25 · decisões D27 · marco M30

**F482 — Opções e futuros no Como jogar.** Serve N43, N41 e N25; condicionado por D27. Quem nunca operou esses instrumentos precisa ver a conta antes de abrir a boleta. São quatro cenas animadas, numa trilha nova da Renda variável, "Opções e futuros", logo depois de "Operar alavancado".

**Vale para as quatro.** O roteiro é o da cena "Médias móveis": a conta montada na frente do jogador, o que fazer com ela, o caso que dá certo, o caso que dá errado e os dois lados juntos no fim. Todo termo é explicado antes de ser usado, com a palavra comum primeiro e o nome do mercado depois. A figura nasce do conceito, e os números são os mesmos no texto e na cena.

**1. "Opções: call e put".** Paga-se um valor pequeno, o **prêmio**, pelo direito de comprar (**call**) ou de vender (**put**) uma ação a um preço combinado até uma data. A cena segue uma call até o vencimento em dois finais: a ação acima do preço combinado, e a opção paga a diferença; a ação abaixo, e ela vence valendo zero. A lição é que quem compra perde no máximo o prêmio.

**2. "Proteger as ações com uma put".** 100 ações a R$ 40,00 e uma put de R$ 38,00 para daqui a dois meses, a R$ 1,00 por ação: o seguro custa R$ 100.
- **A ação cai a R$ 30,00:** sem a put, perda de R$ 1.000. Com ela, R$ 200 da queda até R$ 38,00 mais os R$ 100 do seguro: perda de R$ 300.
- **A ação sobe a R$ 46,00:** sem a put, ganho de R$ 600. Com ela, R$ 500.
- **Fecho:** a queda para de doer a partir de R$ 38,00, a alta continua sua, e os R$ 100 do seguro saem do bolso mesmo quando nada acontece.

**3. "Vender opções: coberta e descoberta".** Quem vende recebe o prêmio e assume a obrigação. Uma call de R$ 42,00 vendida por R$ 1,00, com a ação a R$ 40,00.
- **Coberta (tem as 100 ações):** a R$ 41,00, a call vence sem valor e os R$ 100 ficam. A R$ 48,00, as ações ganham R$ 800, a call devolve R$ 600 e sobram R$ 300 contando o prêmio: o ganho para em R$ 42,00.
- **Descoberta (não tem as ações):** a R$ 48,00, a perda é de R$ 500; a R$ 60,00, de R$ 1.700. A perda cresce junto com a ação, e por isso a corretora prende uma garantia.

**4. "Futuro: o acerto de cada dia".** Um minicontrato da bolsa com o índice em 130.000 pontos vale R$ 26.000 e prende R$ 3.900 de garantia. Cada ponto vale R$ 0,20. Em três dias, +1.000, −1.500 e −800 pontos: entram R$ 200, saem R$ 300 e saem R$ 160. O caixa termina R$ 260 menor, sem nada ter sido vendido. O fecho mostra os dois usos: apostar com pouco dinheiro, e proteger a carteira vendendo o contrato.

**Ordem.** A cena 2 sai primeiro, em duas versões para escolher. A escolhida vira o molde das outras três.

**Ligações.** Os ⓘ da aba Opções, da página Futuros e da boleta abrem o tópico do conceito que explicam, e o "Saiba mais" leva à docs de opções e futuros.

**Aceite:** os números de cada cena têm teste, e cada resultado em reais que o texto cita aparece na figura.

### F5 · arquivado em 2026-12-26

*Kanban:* Spike: provider de túnel pela internet · Spike · ✅ Concluído · atende N2 · marco M27

**F5 — Spike: provider de túnel pela internet.** Origem: #77. Escolhido o Quick Tunnel da Cloudflare, pelo programa `cloudflared` 2026.12.2, medido em 26/12/2026 com um servidor Socket.IO de teste e a mesma configuração de uvicorn do app. (1) **Tamanho:** 53 MB no Windows; o executável do jogo não cresce, porque o programa é baixado no primeiro uso (embutido, somaria cerca de 18 MB comprimidos aos 115 MB). (2) **Conta:** não exige. (3) **Tempo real:** o WebSocket passa, com ida e volta mediana de 60 ms (p95 de 65 ms, ou seja, 95 em cada 100 trocas abaixo disso), e seguiu conectado parado por 130 s; o polling também passa, com 373 ms. Com 20 conexões trocando 20 KB por 15 s, nenhuma caiu em nenhum dos dois. O SSE não volta: esse túnel não o suporta. (4) **Origem da conexão:** o uvicorn lê o `X-Forwarded-For` que o túnel manda, e o visitante não aparece como `127.0.0.1` nem forjando o cabeçalho. (5) **Limites:** o link muda a cada abertura, são até 200 pedidos simultâneos por túnel e a Cloudflare não garante disponibilidade. (6) **Cuidado na implementação:** pedir o endereço antes de o DNS público responder deixou a máquina uns 25 s sem achar o link; esperando o DNS público (3 s), o primeiro acesso funcionou aos 4 s. **Descartados:** LocalTunnel (o visitante passa por uma página de senha), Playit (HTTPS só no plano pago), zrok (exige conta), Pinggy (reconecta a cada hora) e localhost.run (o plano grátis atrasava os pedidos no teste).

### F6 · arquivado em 2026-12-26

*Kanban:* Link de convite pela internet no lobby · Feature · ✅ Concluído · atende N2 · marco M27

**F6 — Link de convite pela internet no lobby.** Origem: #77. O host clica em gerar o link no lobby, copia e manda; o amigo entra só abrindo o endereço. Usa o Quick Tunnel da Cloudflare, escolhido no spike.

- **Botão no lobby, sem configuração:** o convite da rede local segue como está, e a mesma faixa ganha o link da internet, com os estados baixando, conectando, no ar e falhou. Só o host liga e desliga; todos na sala veem e copiam o link. A chave `[server] provider` do `config.toml` sai: o arquivo de quem já joga tem `provider = "lan"` gravado, e o link dependeria de editar o arquivo à mão. O valor antigo é ignorado.
- **Programa baixado no primeiro uso:** o `cloudflared`, numa versão fixa, vai para a pasta do app depois de conferido pelo SHA-256. Um arquivo diferente do esperado é apagado e não roda. Windows, Linux e macOS.
- **Vida do túnel:** fecha junto com o jogo, inclusive quando o jogo é morto. Se cair no meio, a faixa avisa e o host gera outro.
- **O link só aparece quando abre:** o servidor espera o DNS público responder antes de mostrá-lo.

**Aceite:** um amigo fora da rede local entra na partida só abrindo o link, sem instalar nada.

### F81 · arquivado em 2026-12-26

*Kanban:* CORS fora das rotas HTTP · Manutenção · ✅ Concluído · marco M27

**F81 — CORS fora das rotas HTTP.** O CORS é a lista de sites que o navegador deixa conversar com o servidor do jogo, e hoje ela libera todos, com credenciais. Nenhuma tela precisa disso: o front é servido pelo próprio backend e, no `pnpm dev`, chega pelo proxy do Vite. Sai o `CORSMiddleware` do `main.py`, e outro site deixa de ler as rotas sem dono e de mandar pedidos que mudam dados. O Socket.IO fica como está: a conexão já exige o cookie `client_id`, que o navegador não manda a partir de outro site (`SameSite=Lax`), e restringir a origem ali pediria uma exceção para o Vite sem ganho de proteção.

### F395 · arquivado em 2026-12-26

*Kanban:* README e docs revisados depois do jogo pela internet · Docs · ✅ Concluído · atende N25 · marco M27

**F395 — README e docs revisados depois do jogo pela internet.** Serve N25. Uma revisão geral do que apresenta o jogo, feita por último na versão, para mostrar o jogo pela internet que a versão traz. A versão de Ensino já reescreve o README, regrava a demonstração e reorganiza a docs, mas sai antes do convite pela internet existir. Esta passada confere o README, a página inicial da docs, o Como usar (lobby, convite, permissões) e o Como jogar contra o jogo da versão, e atualiza o que ficou para trás: textos, capturas e a demonstração, se o lobby mudou o bastante para ela parecer antiga. Fica no fim da versão, depois de todos os outros itens.

### F484 · arquivado em 2026-12-26

*Kanban:* Permissões por papel, com o jogador promovido · Feature · ✅ Concluído · atende N2 · decisões D30 · marco M27

**F484 — Permissões por papel, com o jogador promovido.** Serve N2; segue a D30. O link pela internet deixa a sala ao alcance de quem tiver o endereço, e hoje 19 rotas que mudam dados ou a partida não pedem identificação (a importação de dados quase inteira e a velocidade), além de o apelido do host poder ser assumido por qualquer um com ele desconectado.

- **Papéis:** host, promovido e jogador. Cada papel é um conjunto de permissões num lugar só, e a rota declara a permissão que exige. Um papel novo é uma entrada nesse conjunto.
- **Promovido:** edita as regras e os presets, mexe nos bots e nas equipes, seleciona, cria, continua e encerra a partida, remove jogador da sala e usa a importação de dados.
- **Só o host:** apagar partida salva, abrir o link pela internet, backtest e rodadas de futuros, ferramentas de debug, pastas do app e promover ou rebaixar alguém. Ninguém remove nem rebaixa o host, e o promovido não remove outro promovido.
- **Promoção:** o host promove na lista de jogadores do lobby. Vale até o servidor fechar e não vai para o banco. A tela do promovido muda na hora.
- **Velocidade e pausa:** só quem joga a partida.
- **Host no próprio computador:** registrar ou recuperar a conta com o apelido do host só funciona de uma conexão da própria máquina. Quem vem pela rede local ou pelo túnel recebe a recusa com o motivo.

**Aceite:** com o host desconectado, nenhum outro jogador vira host; um teste percorre todas as rotas e falha se uma que muda dados não declarar quem pode usá-la.

### F453 · arquivado em 2026-12-27

*Kanban:* Expansão Banco: fundar um banco, captar e emprestar ao público · Feature · ✅ Concluído · atende N23, N41 · decisões D29, D31 · marco M32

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

### F483 · arquivado em 2026-12-27

*Kanban:* Ícones das conquistas revisados, com desenho próprio · Melhoria · ✅ Concluído · atende N15 · marco M32

**F483 — Ícones das conquistas revisados, com desenho próprio onde o Lucide não tem o bicho ou o objeto.** Serve N15.

**Como é hoje.** Cada conquista do catálogo (`backend/features/achievements/catalog.py`, 84 conquistas) aponta um `AchievementIcon`, e o front troca esse nome por um ícone do Lucide em `frontend/shared/lib/achievement-icons.ts`. Quando o Lucide não tem o desenho que o nome pede, a conquista fica com um ícone vizinho que não conta a mesma coisa. Exemplo e primeiro caso: a conquista "Camaleão" (levar o Administrador a sênior em 3 setores) faz pensar num camaleão, mas mostra a paleta de pintor (`Palette`), porque o Lucide não tem camaleão.

**O que muda.** Cada conquista passa a ter um ícone que conta o que o nome diz. Onde o Lucide não tem, entra um ícone próprio em SVG no mesmo estilo de linha do Lucide, para não destoar dos outros.

**Plano.**

1. **O camaleão primeiro, como teste.** Desenhar o camaleão em SVG no padrão do Lucide: `viewBox` 24×24, traço `currentColor` de 2 px, pontas e cantos arredondados, sem preenchimento. Vira um componente com as mesmas props de um `LucideIcon` (tamanho, `strokeWidth`, `className`), e o `CHAMELEON` passa a apontar para ele em `achievement-icons.ts` e no `AchievementIcon` do catálogo. Conferir no aviso de conquista desbloqueada e na lista de conquistas, ao lado dos ícones do Lucide. Se ficar bom, segue para o passo 2; se não ficar, o card volta para avaliação com o motivo.
2. **Revisão do catálogo.** Passar pelas 84 conquistas e listar neste card as que têm ícone que não combina com o nome, com o desenho que cada uma pede: ícone do Lucide melhor, quando existe, ou SVG próprio.
3. **Refazer os da lista**, no molde do camaleão.
4. **Ícones das expansões na mesma passada.** Vida e profissão usa a mão com moedas (`HandCoins`), que conta o salário e não a vida nem o trabalho, e é a mesma da página Vida financeira. Gestoras (`Briefcase`) e Profissão (`BriefcaseBusiness`) são duas maletas quase iguais no menu. Escolher um ícone para cada uma que se reconheça sem ler o nome, já com o da expansão Banco, que entra no menu na mesma versão.

**Aceite:** o camaleão aparece com um ícone de camaleão no estilo dos outros, e cada conquista da lista do passo 2 mostra um ícone que bate com o nome; no menu e no lobby, Vida, Profissão, Gestoras e Banco têm ícones que não se confundem.

### F485 · arquivado em 2026-12-27

*Kanban:* Parte comum de gestora, banco e empresa: fundar, abrir capital, assembleia e quebra · Manutenção · ✅ Concluído · atende N23 · decisões D31 · marco M32 · dependência de F454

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

### F486 · arquivado em 2026-12-27

*Kanban:* Quebra de banco, corrida para sacar e FGC · Feature · ✅ Concluído · atende N23, N41 · decisões D29, D31 · marco M32

**F486 — Quebra de banco, corrida para sacar e FGC.** Serve N23 e N41.

**Decidido.**
- **Dois degraus da Basileia.** Abaixo de 10,5%, o público e os bots sacam 1% por dia do CDB de liquidez diária. Abaixo de 8%, 5% por dia, e o dono tem 3 meses para recompor o capital, senão o Banco Central liquida o banco. Sem caixa para pagar um saque, o banco quebra na hora. Na medição, com 2% e 10% o banco quebrava em 1 a 3 meses; com 1% e 5%, leva de 2 a 5, e o dono tem tempo de aportar.
- **FGC:** devolve até R$ 250 mil por pessoa em cada banco, 2 meses depois da quebra e sem juros no período. O que passa disso entra no rateio do que sobrou. Exemplo: R$ 400 mil no banco e sobra de 40% dão 250 + 60 = R$ 310 mil. Os títulos do dono não têm cobertura.
- **Quem deve ao banco continua devendo,** e o que for pago vai para o rateio.
- **O dono** perde o capital e fica 6 meses sem fundar outro banco, como na gestora.

**Plano.** O saque diário e o prazo no fechamento do pregão; a liquidação pela parte comum das entidades de jogador; o pagamento do FGC gravado com a data; o aviso na tela de quem tem título do banco e na manchete do jornal; a docs com a Lei 6.024/1974 e o regulamento do FGC.

**Aceite:** os dois degraus disparam nos limites exatos; o exemplo de R$ 400 mil paga R$ 310 mil; fechar e abrir a partida no meio da corrida ou da espera do FGC dá o mesmo resultado.

### F487 · arquivado em 2026-12-27

*Kanban:* Empréstimo do banco de um jogador aos amigos · Feature · ✅ Concluído · atende N23 · marco M32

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

### F488 · arquivado em 2026-12-27

*Kanban:* Ranking dos bancos com os bancões e conquistas da expansão · Feature · ✅ Concluído · atende N23, N15 · marco M32

**F488 — Ranking dos bancos com os bancões e conquistas da expansão.** Serve N23 e N15.

**Decidido.** O mercado de crédito da sala tem um tamanho que acompanha a economia. Os bancos dos jogadores ficam com a fatia do que emprestaram, e os bancões, com os nomes que já emitem CDB no jogo, dividem o resto em proporções próximas das reais. Eles não têm balanço nem quebram.

**Plano.** A lista de emissores (`ISSUERS`, repetida em `cdb_factory.py`, `lci_factory.py` e `lca_factory.py`) passa a morar num lugar só, com a proporção de cada um e a fonte na docs; o ranking entra na tela Banco; conquistas novas para fundar um banco, passar o primeiro do ranking e atravessar uma recessão sem cair abaixo de 10,5% de Basileia.

**Aceite:** as fatias somam 100%; o banco de jogador que empresta mais que o maior bancão aparece em primeiro e ganha a conquista.

### F489 · arquivado em 2026-12-27

*Kanban:* Ações do banco na bolsa e assembleia · Feature · ✅ Concluído · atende N23 · decisões D31 · marco M32

**F489 — Ações do banco na bolsa e assembleia.** Serve N23.

**Decidido.**
- O dono abre o capital do banco e emite ações novas para levantar capital, que sobe a Basileia e libera mais crédito. O preço disso é dividir o lucro e, talvez, o comando: em assembleia, os votos trocam o controlador, e o antigo dono fica com as ações dele e segue na partida. Quem já tem um banco não pode assumir outro.
- De fora da sala compram os mesmos investidores do público das gestoras, com o mesmo dinheiro: o que uma gestora leva falta para o banco, e o contrário.
- A ação vale o patrimônio por ação com um prêmio de duas vezes a distância entre o ROE de 12 meses e a SELIC, até 20% para cima ou para baixo. Patrimônio de R$ 100, ROE de 20% e SELIC de 12% dão R$ 116.

**Plano.** O banco implementa o contrato da parte comum: preço de referência, dinheiro dos investidores, dividendo pela parcela do lucro que o dono distribui e pauta de trocar o comando. A tela Banco ganha a aba Ações, com os componentes das cotas de gestora numa pasta comum às duas.

**Aceite:** os testes de contrato da parte comum passam para o banco; o capital de uma emissão sobe o índice de Basileia no mesmo dia; a troca de comando passa os controles ao novo dono.

### F490 · arquivado em 2026-12-27

*Kanban:* Bots que fundam banco e compram os títulos dos jogadores · Feature · ✅ Concluído · atende N8, N23 · marco M32

**F490 — Bots que fundam banco e compram os títulos dos jogadores.** Serve N8 e N23.

**Decidido.**
- Regra do lobby "Bots fundam bancos", de 0 a 3. Quem funda são bots que já estão na sala, com parte do caixa, e o resto segue na estratégia deles. Com menos bots que o número, o lobby avisa.
- A política é adaptativa: mira um índice de Basileia acima do mínimo, vai para notas melhores quando o desemprego sobe, reduz o crédito e segura o lucro quando o índice cai, e ajusta a taxa da captação pelo caixa.
- O banco do bot abre o capital depois de um ano com lucro, e um jogador sem banco pode tomar o comando em assembleia.
- Os bots compram CDB, LCI e LCA de banco da sala até o limite do FGC por banco e no máximo 20% de cada emissão, e saem quando o banco fica abaixo da Basileia.

**Plano.** A política como função pura, chamada todo mês pelo mesmo serviço da rota; calibração por script que compara variantes em muitos futuros gerados e separa os de ajuste dos de conferência.

**Aceite:** nos futuros de conferência, o banco do bot rende de 15% a 25% ao ano sobre o capital em economia normal e sobrevive à maioria das recessões, com o tamanho da amostra registrado; com a regra desligada, nenhum bot funda banco.

### F491 · arquivado em 2026-12-27

*Kanban:* Conquistas de opções e contratos futuros · Feature · ✅ Concluído · atende N15 · marco M32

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

## Itens descartados

### F15 · arquivado em 2026-10-17

*Kanban:* Cliente desktop em Tauri · feature · 🚫 Descartado

**F15 — Descartado.** 🚫 O núcleo do Tauri é Rust: o backend Python iria como sidecar (o executável do PyInstaller dentro do pacote Tauri), o que dá dois executáveis, toolchain Rust nas três plataformas da CI e um WebView diferente em cada SO. O ganho — janela própria em vez de aba do navegador — é o mesmo da F14, que faz isso em Python dentro do executável atual. Electron daria o mesmo resultado com ~150 MB de Chromium a mais. Em qualquer dos dois, os convidados do multiplayer continuam no navegador.

### F59 · arquivado em 2026-10-17

*Kanban:* Separar em dois executáveis: cliente e servidor · feature · 🚫 Descartado · atende N2

**F59 — Descartado.** 🚫 Separar o app em dois executáveis, um cliente e um servidor. Hoje o app já é cliente e servidor: o executável é o servidor, e o navegador é o cliente, que o próprio servidor entrega pronto. Separar não traz nada que isso não dê, e custa três coisas: (1) os convidados do multiplayer teriam de baixar um programa em vez de abrir um link, o que fere a N2; (2) quem hospeda passaria a abrir dois programas, e a versão do cliente teria de combinar com a do servidor, coisa que hoje é garantida porque o front vai dentro do servidor; (3) a CI geraria o dobro de artefatos nos três sistemas. O Tauri não muda a conta: o Rust nas três plataformas e o motor web diferente em cada sistema continuam (F15), e o ganho de uma janela própria é o da F14, em Python, dentro do executável atual. O que a ideia buscava, um servidor sem jogador na frente, é a F60.

### F99 · arquivado em 2026-10-22

*Kanban:* Partidos na expansão Governo · feature · 🚫 Descartado

**F99 — Descartado.** 🚫 Juntada ao núcleo da expansão Governo (F95): os partidos deixaram de ser camada opcional por cima da eleição e viraram a única forma de concorrer, com fundador, filiados, contribuições, expulsão e ranking de partidos decididos no card da F95.

### F109 · arquivado em 2026-10-23

*Kanban:* Estratégia em .py do usuário carregada pelo host · feature · 🚫 Descartado · atende N4

**F109 — Descartado.** 🚫 Estratégia em `.py` do usuário carregada pelo host: pasta ao lado do `config.toml`, processo filho com timeout por tick, cópia do código no banco ao iniciar a partida e contrato de bibliotecas no build. Descartada pela D16: quem desenvolve acrescenta a estratégia como classe do app, e ela vale no automático, nos bots e no backtest; quem tem só o executável usa o bot pela API (F108). O único caso que sobraria, estratégia própria no backtest sem mexer no código, não paga o custo de manter processo filho, timeout, pasta, cópia no banco e lista de bibliotecas, nem o risco de executar código de fora no PC do host. As medições desse caminho estão na D5.

### F171 · arquivado em 2026-10-31

*Kanban:* Ordens de abertura na preparação do lobby · feature · 🚫 Descartado

**F171 — Descartado.** 🚫 A partida nasce pausada no 1º dia: ligar o automático, com os parâmetros salvos no perfil (F170), ou comprar na mão custa um clique antes de soltar o relógio. Executar pelo lobby exigiria guardar a escolha na partida, aplicá-la no 1º pregão e tratar quem saiu da sala, só para economizar esse clique.

### F172 · arquivado em 2026-10-31

*Kanban:* Meta pessoal na preparação do lobby · feature · 🚫 Descartado

**F172 — Descartado.** 🚫 A meta é da partida. Com meta por jogador, numa corrida à meta ganha quem escolhe a menor; e a preparação do lobby existe para tirar o que o jogador refaz igual a cada partida, não para mudar a regra da vitória.

### F183 · arquivado em 2026-11-04

*Kanban:* Como jogar sem cobrir a tela · Melhoria · 🚫 Descartado · atende N15, N25

**F183 — Descartado.** 🚫 Sem problema na tela: o usuário avaliou os retratos de 03/11 e não vê a aba do Como jogar nem o balão cobrindo conteúdo que justifique um desenho. A F179 segue com a topbar, e o palco do Como jogar fica para depois da avaliação dele.

### F72 · arquivado em 2026-12-09

*Kanban:* Gráficos padronizados sobre o ChartContainer do shadcn · Manutenção · 🚫 Descartado · atende N15

**F72 — Descartado.** 🚫 O jogador não veria diferença: as cores dos gráficos já vêm das variáveis do tema, então o tema escuro funciona sem a padronização, e o que sobrava era deixar os arquivos parecidos entre si (5 tooltips próprios e o mesmo esqueleto em 17 gráficos), ao custo de uma sessão de canvas e da migração de todos. O componente de gráfico do shadcn, sem nenhum uso, saiu do código.

### F14 · arquivado em 2026-12-19

*Kanban:* Janela desktop nativa · Feature · 🚫 Descartado

**F14 — Descartado.** 🚫 Descartado em 16/12/2026: não atende necessidade nenhuma; o ganho seria só parecer app, e os convidados continuam entrando pelo navegador.

### F37 · arquivado em 2026-12-19

*Kanban:* Tema escuro · Feature · 🚫 Descartado · atende N15

**F37 — Descartado.** 🚫 Medido em 16/12/2026: são 293 tokens no index.css para redesenhar, 71 classes de cor fixa em 20 arquivos, 47 cores escritas no código (gráfico, notícias, avisos) e as 32 cores de jogador e partido validadas só contra o fundo claro. O contraste no escuro não se garante só pelo CSS: pediria conferir tela por tela, e o jogo é jogado no tema claro.

### F90 · arquivado em 2026-12-19

*Kanban:* Cenários · Feature · 🚫 Descartado · atende N22

**F90 — Descartado.** 🚫 Com o período real fixo, a segunda partida do mesmo cenário vira decoreba: o jogador já sabe quais ações se recuperaram, e o jogo não esconde nome nem data. A medalha, que existia para dar motivo de jogar de novo, deixa de medir decisão. Decidido em 16/12/2026.

### F110 · arquivado em 2026-12-19

*Kanban:* Combinar estratégias · Feature · 🚫 Descartado · atende N4

**F110 — Descartado.** 🚫 Descartado em 16/12/2026: dividir caixa e posições por estratégia mexe no motor inteiro, e o uso nunca pediu mais de uma estratégia ao mesmo tempo.

### F285 · arquivado em 2026-12-19

*Kanban:* Modo daltonismo: limitar as cores às que um daltônico distingue · Feature · 🚫 Descartado · atende N20

**F285 — Descartado.** 🚫 Descartado em 16/12/2026: ninguém do grupo que joga precisa do modo daltonismo.

### F386 · arquivado em 2026-12-19

*Kanban:* Visão geral das Estatísticas sem um objeto validado por linha do histórico · Performance · 🚫 Descartado · atende N40

**F386 — Descartado.** 🚫 Medido em 12/12 na partida do playtest (35 mil linhas): model_construct custa o mesmo que validar no pydantic 2, sem ganho no relógio. A validação pesa ~160 ms dos ~750 ms da visão geral; o ganho restante pede trocar o tipo da linha do histórico em ~8 módulos e na API, e a rota da partida aberta já tem cache.

### F132 · arquivado em 2026-12-23

*Kanban:* Tópico "Entrar na sala" do Como jogar · Feature · 🚫 Descartado · atende N25

**F132 — Descartado.** 🚫 O Como jogar ensina o que se faz dentro da partida; entrar na sala, ajustar as regras e iniciar acontecem antes dela e se explicam na própria tela do lobby.

### F380 · arquivado em 2026-12-23

*Kanban:* Reavaliar o stop avulso depois do Como jogar · Spike · 🚫 Descartado · atende N43, N25

**F380 — Descartado.** 🚫 Decidido em 22/12/2026 não reavaliar o stop avulso: ele continua na boleta como está, e quem o explica é o Como jogar.

### F414 · arquivado em 2026-12-23

*Kanban:* Tópicos de conceito do lobby, dos bots e do modo automático · Feature · 🚫 Descartado · atende N25

**F414 — Descartado.** 🚫 O Como jogar ensina o que se faz dentro da partida; as regras da sala, os bots e o modo automático ficam com as dicas curtas de hoje.

### F418 · arquivado em 2026-12-23

*Kanban:* Tópico "Avançar o tempo" do Como jogar · Feature · 🚫 Descartado · atende N25

**F418 — Descartado.** 🚫 Avançar o tempo virou um objetivo da primeira partida guiada (F422): o controle do tempo se aprende jogando, com o mês virando de verdade.

### F420 · arquivado em 2026-12-23

*Kanban:* Tópico "Ler as estatísticas" do Como jogar · Feature · 🚫 Descartado · atende N25

**F420 — Descartado.** 🚫 Ler as estatísticas virou um objetivo da primeira partida guiada (F422): o jogador abre o relatório da própria partida para ver se bateu o CDI.

### F60 · arquivado em 2026-12-26

*Kanban:* Modo servidor dedicado (--headless) · Feature · 🚫 Descartado

**F60 — Descartado.** 🚫 Ninguém pediu uma sala sempre ligada, e com o link pela internet o host já hospeda do próprio computador. O modo sem tela pediria também um PIN no login, para o host administrar de longe. O pedido volta como item novo se aparecer quem use.

## Marcos

### M1 · arquivado em 2026-10-17

*Marco:* Números confiáveis · serve N3

> **Objetivo:** O que aparece na tela é o que está no banco, e retomar uma simulação dá o mesmo resultado que rodar direto.

### M2 · arquivado em 2026-10-17

*Marco:* Baixar e jogar · serve N1, N14

> **Objetivo:** Abrir o executável numa máquina limpa e chegar ao lobby sem instalar nada, e atualizar de versão sem perder os saves.

### M5 · arquivado em 2026-10-17

*Marco:* Análise de desempenho · serve N5, N6

> **Objetivo:** Ver o risco por trás do retorno e comparar simulações lado a lado.

### M7 · arquivado em 2026-10-17

*Marco:* Relatório de fim de partida · serve N5, N6, N9

> **Objetivo:** Ver o desempenho por dimensão ao longo do tempo e numa nota geral, na partida e na comparação.

### M10 · arquivado em 2026-10-17

*Marco:* Custos do mercado real · serve N7

> **Objetivo:** Operar paga o que pagaria fora do simulador: impacto de preço e imposto.

### M12 · arquivado em 2026-10-17

*Marco:* Interface nova · serve N15

> **Objetivo:** O app inteiro no visual novo, sobre componentes padronizados e dependências em dia.

### M13 · arquivado em 2026-10-22

*Marco:* Mais jeitos de jogar · serve N21, N22, N23

> **Objetivo:** Partidas com outras regras e objetivos: sem assistências, em equipes, com conquistas.

### M6 · arquivado em 2026-10-25

*Marco:* Estratégia contra estratégia · serve N4, N8, N10

> **Objetivo:** Pôr bots na sala e rodar uma partida só de estratégias, do começo ao fim, sem esperar.

### M4 · arquivado em 2026-10-26

*Marco:* Estratégias automáticas · serve N4

> **Objetivo:** Escrever ou escolher uma estratégia e deixar o simulador operar com ela.

### M17 · arquivado em 2026-10-31

*Marco:* Eleição disputada · serve N34

> **Objetivo:** Uma eleição decidida por grupos de eleitores que lembram promessas e traições, com campanha de ações, 2º turno com virada e a aprovação medida pelos grupos; sai na versão 3.1.

### M19 · arquivado em 2026-10-31

*Marco:* Governo com conta a fechar e Congresso · serve N34

> **Objetivo:** Um governo com orçamento e dívida, em que gastar e isentar têm preço, e um Congresso eleito, em que cada partido orienta a própria bancada; sai na versão 3.2.

### M16 · arquivado em 2026-10-31

*Marco:* Partida sem tropeços · serve N4, N8, N15, N33, N34, N40 · itens F144, F146, F147, F148, F149, F155, F156, F162

> **Objetivo:** Repetir uma partida com amigos, do lobby ao fim, sem os erros e as travas que o playtest mostrou; sai na versão 3.1, junto da eleição disputada.

### M20 · arquivado em 2026-11-04

*Marco:* Preparação no lobby · versão 3.3 · serve N39, N15, N40, N24 · itens F143, F168, F178, F184, F189, F188, F187, F185, F209, F207, F213, F214, F215, F181, F182, F203, F190, F204, F205, F206, F208, F210, F173, F174, F169, F170, F212, F157, F186, F180

> **Objetivo:** Cada jogador chega à partida já preparado no lobby, e as telas que mudaram desde a 3.0 voltam a formar um conjunto.

### M21 · arquivado em 2026-11-07

*Marco:* Juros e Tesouro · versão 3.4 · serve N34, N39 · itens F191, F217, F216, F218, F97, F165, F177, F222, F192, F219, F223, F224, F228, F230, F231, F229

> **Objetivo:** O governo decide a SELIC, e os títulos do Tesouro rendem pelo risco que ele cria.

### M23 · arquivado em 2026-11-07

*Marco:* Congresso e eleição · versão 3.5 · serve N34 · itens F195, F164, F175

> **Objetivo:** As bancadas, as regiões e as federações viram decisões de governo e de campanha.

### M22 · arquivado em 2026-11-08

*Marco:* Dividendos · versão 4.0 · serve N3, N7 · itens F22, F100, F233, F234, F235, F236, F237, F238, F239, F240, F241, F242, F243, F244, F245, F220

> **Objetivo:** O preço é o negociado na época, e o ativo desdobra e paga dividendo na partida, no real e no futuro gerado.

### M26 · arquivado em 2026-11-13

*Marco:* Câmbio e Poder · versão 4.1 · serve N15, N34, N23, N11, N31, N41 · itens F250, F252, F253, F232, F254, F256, F251, F69, F257, F226, F259, F194, F260, F261, F258, F262, F263, F264, F265, F266, F267, F268, F269, F270, F271, F272, F273, F274, F275, F276, F277, F278, F280, F281, F282, F283

> **Objetivo:** O governo ganha impostos de verdade, cortes com preço e programas com nome; o crescimento sente o rombo; o mapa da eleição percorre o tempo; o viver de renda sente a economia, ganha imprevistos novos e a profissão de cada jogador; a economia traz o Focus e o dólar reage, com os ativos de fora cotados em real, protegendo a carteira, e o caixa em dólar rendendo o juro americano. Abre com os consertos e os atalhos que o playtest de 08/11 pediu.

### M18 · arquivado em 2026-11-20

*Marco:* Expansão Gestoras · versão 4.2 · serve N23, N34, N41 · itens F249, F101, F211, F44, F179, F102, F103, F55, F104, F105, F255, F292, F287, F288, F289, F290, F293, F291, F294, F295, F296, F297, F298, F299, F310, F300, F312, F301, F302, F304, F306, F307, F308, F309, F303, F305, F313, F311, F314

> **Objetivo:** Fundar a própria gestora, abrir capital e disputar as cotas na sala; o governo também funda estatais, segura o preço, privatiza e investe pelo Fundo Soberano; a preparação ganha profissões novas.

### M29 · arquivado em 2026-12-01

*Marco:* Profissões · versão 4.3 · serve N39, N23, N4, N40, N15, N34 · itens F316, F317, F318, F337, F319, F320, F315, F321, F322, F323, F324, F340, F325, F326, F327, F328, F329, F330, F331, F332, F333, F111, F286, F341, F342, F343, F344, F334, F338, F339

> **Objetivo:** Cada profissão ganha uma mecânica própria ligada à macroeconomia, como uma classe de RPG: nenhuma é ruim e cada uma tem como sair na frente se bem jogada; chega o Administrador, que troca de setor, os bots usam as mecânicas e tomam crédito, o modo debug ganha comandos para testar, e a calibração confere três alarmes contra o poupador da sala.

### M24 · arquivado em 2026-12-09

*Marco:* Mesa do trader · versão 4.4 · serve N19, N15, N4 · itens F221, F34, F197, F167, F345, F346, F335, F336, F349, F350, F351, F352, F353, F354, F355, F356, F357, F348, F362, F363, F364, F366, F367, F370, F368, F369, F371, F372, F373, F374, F375, F376

> **Objetivo:** O detalhe do ativo vira mesa de operação: a lista de ações aguenta muitas ações, o gráfico abre em tela cheia com as notícias marcadas, o livro de ofertas e o rebalanceamento por meta chegam, e os gráficos seguem um molde só.

### M25 · arquivado em 2026-12-19

*Marco:* Futuros e estratégias · versão 5.0 · serve N4, N8, N10, N12, N31, N40 · itens F365, F358, F359, F360, F377, F378, F381, F382, F383, F384, F385, F387, F202, F361, F28, F388, F389, F390, F391, F279, F392, F93, F379, F393, F394, F398, F399, F400, F401, F402, F403, F404, F405, F406, F407, F408, F409

> **Objetivo:** A versão que quebra a compatibilidade e aproveita a quebra inteira: o banco é redesenhado, a retrocompatibilidade sai, os recálculos caros viram cópias gravadas aos poucos e o backtest corre rápido. Sobre essa base, a partida testa a carteira em muitos futuros, e as estratégias dos bots são revistas e medidas nesses futuros, cada uma com nível e nota. A mesa ganha a ordem OCO nos dois lados e as linhas das ordens no gráfico.

### M28 · arquivado em 2026-12-23

*Marco:* Ensino · versão 5.1 · serve N25, N19, N22, N15, N41 · itens F158, F133, F424, F422, F425, F426, F427, F428, F429, F430, F419, F421, F410, F423, F411, F412, F413, F415, F416, F193, F131, F123, F431, F438, F432, F433, F434, F435, F436, F437, F159, F227, F140, F444, F417, F225, F139, F141, F439, F440, F441, F442, F443

> **Objetivo:** O Como jogar ensina o jogo e os conceitos sobre as telas mais recentes, e a docs, a demonstração e o README mostram o jogo com tudo que entrou.

### M30 · arquivado em 2026-12-25

*Marco:* Vida e Carreira · versão 5.2 · serve N23, N8, N4, N14, N15, N25, N34, N41, N43 · itens F457, F473, F474, F458, F459, F471, F472, F475, F476, F477, F478, F460, F462, F464, F463, F465, F450, F446, F447, F448, F449, F451, F466, F467, F468, F445, F461, F469, F479, F470, F481, F56, F452, F456, F482, F480

> **Objetivo:** A profissão, o salário e as contas do mês viram uma expansão que liga em qualquer tipo de partida, e a bolsa ganha opções e futuros. A cota da gestora oscila, a emissão disputa um dinheiro finito, e as telas do governo, da estatal e da gestora mostram o que decide a compra e o voto. Os tutoriais ensinam as ordens, a presidência e a gestora, e o lobby mostra as novidades da versão.

### M27 · arquivado em 2026-12-26

*Marco:* Jogo pela internet · versão 5.3 · serve N2, N25 · itens F5, F484, F81, F6, F395

> **Objetivo:** Amigos de longe entram na sala por um link de convite, cada um só mexe no que o papel dele permite, e o README e a docs mostram o jogo pela internet.

### M32 · arquivado em 2026-12-27

*Marco:* Expansão Banco · versão 5.4 · serve N23, N41, N15, N8 · itens F485, F453, F486, F487, F488, F491, F489, F490, F483

> **Objetivo:** Dá para fundar um banco, captar com CDB, LCI e LCA, emprestar ao público e aos amigos respeitando a Basileia, abrir o capital dele na bolsa e disputar o ranking com os bancões e com bancos de bots; e cada expansão e cada conquista tem um ícone que se reconhece sem ler o nome.

## Decisões

### D5 · arquivado em 2026-10-23

*Glossário:* Onde roda o código de estratégia escrito pelo usuário · 🔁

### D5 — Onde roda o código de estratégia escrito pelo usuário
**Status:** 🔁 Revista (ver D16)

**Decisão:** os dois lugares, com a mesma classe base. A estratégia recebe a cada tick um contexto (data, caixa, posições, renda fixa, histórico de preços, setor e segmento, indicadores) e emite ordens por ele; o que muda de um lugar para o outro é só quem implementa o contexto.
1. **No host, num processo filho por estratégia.** O simulador carrega o `.py` de uma pasta da máquina do host e chama `next()` a cada tick, esperando a resposta até um tempo máximo. Estourou o tempo, o host mata o processo e desliga a estratégia, e o jogador volta ao manual. É onde rodam a estratégia do próprio host, os bots (F16) e o backtest (F19).
2. **Como cliente da API, na máquina do jogador remoto.** O mesmo arquivo roda contra as rotas HTTP e o tick do Socket.IO que a interface já usa.

O código mora numa pasta, para editar no editor de sempre; ao iniciar a partida, o texto de cada estratégia usada é gravado no banco junto da simulação, e retomar usa essa cópia. A estratégia importa o que o executável empacota: numpy, pandas e a biblioteca padrão.

**Por quê:** o spike (F7) mediu as duas opções no app real.
- **Carregar um `.py` de fora do executável funciona.** Num executável de teste com o mesmo conjunto de módulos do app (a mesma análise do spec, em arquivo único), o `importlib` carregou um arquivo solto em 0,8 ms. numpy, pandas, requests e os 30 módulos da biblioteca padrão testados importaram; scipy, scikit-learn, statsmodels, matplotlib (excluído no spec), ta e httpx não existem lá dentro. `assert` e docstrings da estratégia continuam valendo, apesar do `optimize=2` do spec.
- **Só um processo separado corta qualquer travamento.** Com 0,5 s de orçamento por tick: uma thread com exceção injetada corta um laço Python em 0,55 s, mas um laço que roda dentro de C (`sum(range(10**12))`) segura o GIL e congela o servidor inteiro, inclusive o código que aplicaria o timeout; e, enquanto um laço fugitivo vive em outra thread, o tick normal dobra de tempo (188 → 362 ms). O `sys.monitoring` na mesma thread corta o laço Python, custando 27% a mais no código da estratégia (0,60 → 0,76 ms), mas não corta laço em C nem `time.sleep`. O processo filho é morto em 0,51 s em todos os casos. Ele sobe em 115 ms (228 ms no executável), uma vez por estratégia, e a ida e volta de cada tick custa 0,07 ms mandando só o dia novo, ou 5 ms mandando o mercado inteiro (40 ativos × 200 pregões, 352 KB).
- **O cliente da API funciona sem mudar o servidor, mas o tick não o espera.** Um bot em Python pegou o cookie em `/api/session/init`, entrou na partida, assinou o tick no Socket.IO e mandou uma ordem a mercado por dia, numa segunda instância do app com o mercado sintético dos testes. Na mesma máquina, a ordem foi aceita 6 a 9 ms depois do tick, em 100% dos ticks, a ×1, ×10 e ×100. Com 80 ms de atraso simulado (rede ou estratégia pesada), ×1 e ×10 seguiram em 100%; a ×100, com um tick a cada 36 ms, o bot agiu em 73 de 210 ticks (35%), e 72 dessas 73 ordens caíram num dia posterior ao que ele analisou. Com o mercado real o tick leva 0,6 a 0,9 s (D4), então um jogador remoto com menos de 100 ms de rede acompanha; o backtest, que não espera entre ticks, não comporta estratégia remota.
- **Nenhum dos dois lugares é sandbox.** O processo filho lê disco e rede como o próprio host. Por isso o host roda só o código da pasta dele, e o jogador remoto roda o dele na própria máquina. A pasta é o único caminho do código até o host: ser host é ter o nickname do `config.toml`, e com o host desconectado qualquer jogador assume esse nickname por `/api/user/claim` (o bot do spike fez isso), então uma rota de envio de estratégia restrita ao host executaria código de qualquer um.
- **Pasta mais cópia no banco.** A pasta deixa editar no editor; a cópia faz a partida retomada decidir com o mesmo código que a jogou até ali, em vez de seguir com o arquivo editado depois.

**Consequências:** a classe base ganha o contexto e o jogador dono da estratégia (hoje ela só recebe o `MatchingEngine`, sem `client_id`). O `MarketData` guarda só os 30 últimos candles, então o histórico longo (a média de 200 dias da F9) vem do banco, na versão de séries da partida (D7). A renda fixa só volta ao caixa no vencimento, então uma estratégia não tira dinheiro dela antes da F71. O estado interno da estratégia (atributos do objeto) não sobrevive à retomada: a estratégia deriva o que precisa do contexto, que tem o histórico. O PyInstaller só empacota o que o app importa, então a lista de bibliotecas prometidas é conferida no build da release. Reabre se o custo por tick do processo filho pesar no backtest ou se as estratégias pedirem com frequência uma biblioteca que o executável não traz.

## Necessidades

### N5 · arquivado em 2026-11-13

*Glossário:* Saber quanto risco foi corrido para chegar num resultado · —

**N5. Saber quanto risco foi corrido para chegar num resultado**
Retorno sozinho não diz se a estratégia foi boa: ganhar 20% passando por uma queda de 50% no meio do caminho é diferente de ganhar 20% de forma estável.

### N6 · arquivado em 2026-11-13

*Glossário:* Comparar resultados de simulações diferentes · —

**N6. Comparar resultados de simulações diferentes**
Pôr lado a lado o desempenho de partidas distintas (a mesma pessoa em duas simulações, duas estratégias em períodos iguais).

### N16 · arquivado em 2026-11-13

*Glossário:* Ver a carteira e o mercado por setor e segmento · —

**N16. Ver a carteira e o mercado por setor e segmento**
Saber quanto está em bancos, em energia, em varejo; e poder escrever estratégias que decidem por setor.

### N17 · arquivado em 2026-11-13

*Glossário:* Enxergar a estrutura do banco e esboçar mudanças nela · —

**N17. Enxergar a estrutura do banco e esboçar mudanças nela**
Ter uma visão do schema atual — tabelas, colunas, relações — para entender o que existe e conversar sobre uma modelagem nova ("e se fosse 1-N aqui?") antes de virar código.

### N18 · arquivado em 2026-11-13

*Glossário:* Saber quanto os ativos andam juntos antes de montar uma carteira ou estratégia · —

**N18. Saber quanto os ativos andam juntos antes de montar uma carteira ou estratégia**
Diversificar só funciona entre ativos que não caem juntos. Sem medir isso, duas posições "diferentes" podem ser a mesma aposta.

### N27 · arquivado em 2026-11-13

*Glossário:* Entrar numa partida que já começou · —

**N27. Entrar numa partida que já começou**
Quem chega depois do início, ou volta a uma partida salva sem ter jogado nela, precisa poder participar sem estragar a conta de quem já está jogando: com depósito inicial, cor própria e o mesmo ranking.

### N28 · arquivado em 2026-11-13

*Glossário:* Liberar uma vaga sem depender de o jogador sair · —

**N28. Liberar uma vaga sem depender de o jogador sair**
Com a sala cheia, ou com uma partida salva que não comporta quem está nela, o host precisa poder abrir a vaga sozinho, em vez de pedir pelo chat para alguém fechar a aba.

### N29 · arquivado em 2026-11-13

*Glossário:* Saber o que cada jogador está fazendo enquanto a partida não começa · —

**N29. Saber o que cada jogador está fazendo enquanto a partida não começa**
Na espera do lobby, "Online" diz só que a pessoa está lá. Saber que ela está na Central de dados ou olhando o resultado da última partida dá vida à sala e explica a demora de quem ainda não está pronto, como o "Navegando nos menus" dos jogos online.

### N30 · arquivado em 2026-11-13

*Glossário:* Repetir uma configuração de partida sem montá-la de novo · —

**N30. Repetir uma configuração de partida sem montá-la de novo**
A cada feature nova a partida ganha mais o que configurar (período, capital, regras, modo de jogo, o futuro gerado). O host quer salvar a combinação que gosta e voltar a ela num clique, em vez de refazer tudo a cada partida.

### N32 · arquivado em 2026-11-13

*Glossário:* Saber como foi o mês sem montar a conta · —

**N32. Saber como foi o mês sem montar a conta**
Com o tempo correndo, um mês passa em segundos. Quanto o patrimônio andou, se bateu o CDI, o que rendeu e o que afundou, quanto entrou de provento e saiu de imposto: tudo isso existe espalhado pelas telas, e ninguém para a partida para juntar.

### N35 · arquivado em 2026-11-13

*Glossário:* Tirar da lista as partidas que não interessam mais · —

**N35. Tirar da lista as partidas que não interessam mais**
Partidas de teste, abandonadas no começo ou repetidas se acumulam em "Simulações salvas" e na comparação de partidas, e hoje não há como apagar nenhuma: a lista só cresce, e achar a partida que importa fica cada vez mais difícil.

### N36 · arquivado em 2026-11-13

*Glossário:* Encontrar rapidamente os menores e maiores valores nos dados do jogo · —

**N36. Encontrar rapidamente os menores e maiores valores nos dados do jogo**
Comparar preços, taxas, quantidades e resultados sem procurar linha por linha. O usuário pediu essa capacidade em todas as tabelas de dados, incluindo estatísticas e telas de manutenção, e precisa que as atualizações da partida preservem a escolha de comparação.

### N37 · arquivado em 2026-11-13

*Glossário:* Comprar bitcoin do jeito que dá na vida real, em frações · —

**N37. Comprar bitcoin do jeito que dá na vida real, em frações**
Um bitcoin custa dezenas de milhares de reais, e hoje o jogo só vende ativo em quantidade inteira: ou se compra 1 bitcoin inteiro, ou nenhum. Na vida real se compra 0,5 ou 0,001, pelo valor que o investidor quer aplicar. Sem isso, o bitcoin fica fora do alcance de quem joga com uma carteira normal, e a partida perde um dos ativos mais conhecidos do mundo real.

### N38 · arquivado em 2026-11-13

*Glossário:* Saber quando as estatísticas vão mudar, sem achar que travaram · —

**N38. Saber quando as estatísticas vão mudar, sem achar que travaram**
As estatísticas fecham uma vez por mês de jogo, e entre uma virada e outra os números ficam parados. Sem a tela dizer isso, parece defeito; o jogador precisa saber que a atualização é mensal e quanto falta para a próxima.

### N1 · arquivado em 2026-12-23

*Glossário:* Baixar o executável e jogar, sem instalar nem configurar nada ⭐ · —

**N1. Baixar o executável e jogar, sem instalar nem configurar nada ⭐**
É a promessa do projeto. Cada pré-requisito (instalar Postgres, criar senha, editar `.env`) é um ponto em que um amigo convidado desiste antes da primeira partida.

### N3 · arquivado em 2026-12-23

*Glossário:* Confiar que os números do simulador são exatos e reprodutíveis · —

**N3. Confiar que os números do simulador são exatos e reprodutíveis**
O valor mostrado na tela tem que ser o valor guardado, e uma simulação pausada e retomada outro dia tem que chegar ao mesmo resultado que rodada de uma vez. Num simulador, número que não bate invalida o resto.

### N7 · arquivado em 2026-12-23

*Glossário:* Que o simulador cobre os custos de operar do mercado real · —

**N7. Que o simulador cobre os custos de operar do mercado real**
Uma ordem enorme num ativo pouco negociado move o preço contra quem compra. Sem isso, a estratégia que ganha no simulador pode não valer nada fora dele.

### N9 · arquivado em 2026-12-23

*Glossário:* Saber num número só quem jogou melhor, pesando retorno e risco — e entender de onde vem esse número · —

**N9. Saber num número só quem jogou melhor, pesando retorno e risco — e entender de onde vem esse número**
Ranking por patrimônio ignora o risco corrido. Uma nota geral resume, e a decomposição por dimensão (rentabilidade, risco...) mostra por que a nota é aquela, como a tela de fim de partida de um RTS.

### N11 · arquivado em 2026-12-23

*Glossário:* Que o cenário econômico simulado seja o histórico real · —

**N11. Que o cenário econômico simulado seja o histórico real**
CDI, SELIC e IPCA de cada dia têm que ser os que de fato vigoravam. Com indicador constante, a renda fixa, o Sharpe e qualquer comparação contra o CDI medem um mundo que não existiu.

### N12 · arquivado em 2026-12-23

*Glossário:* Continuar jogando depois do último dia com dado real · —

**N12. Continuar jogando depois do último dia com dado real**
Hoje, passado o último pregão importado, o preço congela no último fechamento. O mercado deveria continuar se mexendo de forma plausível, para a partida poder ir além do presente.

### N13 · arquivado em 2026-12-23

*Glossário:* Saber que dados a base tem e mantê-los atualizados, fora da partida · —

**N13. Saber que dados a base tem e mantê-los atualizados, fora da partida**
Ver de onde vem cada série (ativo, indicador), até quando ela é real e até quando é gerada, e atualizar uma ou todas — antes de jogar, sem que os dados de uma partida mudem por baixo dela.

### N19 · arquivado em 2026-12-23

*Glossário:* Analisar um ativo com as ferramentas de um trader · —

**N19. Analisar um ativo com as ferramentas de um trader**
Quem decide pelo gráfico precisa dos indicadores (MACD, IFR, médias móveis, Bandas de Bollinger) e das ferramentas de desenho (linha de tendência, suporte e resistência, Fibonacci) que sites como o Investing.com oferecem. Sem eles, quem usa análise técnica joga em desvantagem — e a estratégia automática não tem com o que decidir.

### N20 · arquivado em 2026-12-23

*Glossário:* Reconhecer cada jogador, de relance, pela mesma cor e sigla em todo lugar · —

**N20. Reconhecer cada jogador, de relance, pela mesma cor e sigla em todo lugar**
Numa sala com vários jogadores, a cor é o que separa as linhas do gráfico e os nomes do ranking. Para valer como identidade, é do jogador: ele a escolhe, nenhum outro a tem na mesma partida, e é a mesma, junto com uma sigla de duas letras, no lobby, no ranking e nos gráficos.

### N21 · arquivado em 2026-12-23

*Glossário:* Jogar "na unha", sem a interface apontar a melhor escolha · —

**N21. Jogar "na unha", sem a interface apontar a melhor escolha**
Ordenar a renda fixa pela taxa equivalente e mostrar quanto o dinheiro vira no vencimento ensina, mas também decide pelo jogador: ele tende a pegar sempre o primeiro da lista. Quem já entende quer provar o próprio julgamento, fazendo as contas por conta própria.

### N22 · arquivado em 2026-12-23

*Glossário:* Ter objetivos para buscar além de vencer a partida · —

**N22. Ter objetivos para buscar além de vencer a partida**
Conquistas dão o que perseguir numa partida perdida ou jogada sozinho, e marcam o que já se aprendeu a fazer, como atravessar uma crise ou bater o CDI um ano inteiro.

### N24 · arquivado em 2026-12-23

*Glossário:* Saber onde está a lentidão durante uma partida · —

**N24. Saber onde está a lentidão durante uma partida**
Quando a partida trava, saber qual rota ou evento está custando caro, para depois investigar só aquele ponto.

### N26 · arquivado em 2026-12-23

*Glossário:* Achar a causa de um erro sem vasculhar o log inteiro · —

**N26. Achar a causa de um erro sem vasculhar o log inteiro**
Quando algo dá errado, na máquina de quem hospeda ou na de um amigo, o erro precisa estar num lugar curto para ler e para mandar, em vez de perdido entre as linhas de uma partida inteira.

### N39 · arquivado em 2026-12-23

*Glossário:* Chegar ao primeiro dia da partida com as próprias escolhas já feitas · —

**N39. Chegar ao primeiro dia da partida com as próprias escolhas já feitas**
Na espera do lobby, só o host mexe em alguma coisa: o resto da sala espera. Tudo o que é de cada jogador (partido, campanha, estratégia) só se faz depois do início, com o relógio andando, e quem demora a configurar larga atrás. Pior: boa parte disso é igual de uma partida para a outra (o mesmo partido, os mesmos parâmetros de estratégia, a mesma contribuição) e é refeita do zero a cada vez. O jogador quer usar a espera para se preparar, deixar salvo o que se repete e começar jogando.

### N40 · arquivado em 2026-12-23

*Glossário:* Jogar partidas longas e na velocidade máxima sem a tela travar · —

**N40. Jogar partidas longas e na velocidade máxima sem a tela travar**
No playtest, a tela de estatísticas demorou a abrir numa partida longa e o x100 andou quase como o x1. Atravessar anos de mercado depressa é parte do jogo, e uma partida longa não pode ficar mais pesada a cada mês jogado.

### N42 · arquivado em 2026-12-23

*Glossário:* Chegar a um estado da partida sem jogar até ele · —

**N42. Chegar a um estado da partida sem jogar até ele**
Para conferir uma tela, desenhar o antes de um redesenho ou testar uma regra, é preciso um jogador com dinheiro, um cargo, uma data ou um imprevisto específico. Hoje isso só se alcança jogando até lá ou mexendo no banco à mão.
