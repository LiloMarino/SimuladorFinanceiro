# Decisões e necessidades — Simulador Financeiro

> Companion do [`ROADMAP.md`](ROADMAP.md). Aqui mora o **porquê**: as necessidades (`N#`) que motivam o trabalho e as decisões transversais (`D#`) que condicionam as features. O **o quê** — features (`F#`), marcos (`M#`) e o estado de cada uma — mora no `ROADMAP.md`, gerado por script.
>
> **IDs:** `N#` necessidade · `D#` decisão transversal · `F#` feature · `M#` marco.
> **Sincronização:** criar ou alterar um `N#`/`D#` aqui exige espelhar no `ROADMAP.md` (`upsert-ref`) na mesma mudança.
>
> **Última mudança (2026-12-23):** Registrada a D29 (cada conceito real é explicado na docs com a fonte e a data-base) e ajustada a D23: as profissões viram expansão, junto com o salário e as despesas.

---

## Contexto

Simulador de investimentos do mercado brasileiro em formato de jogo (inspirado em Capitalism Lab / Victoria 3): o tempo avança em ticks diários sobre dados históricos reais, e o jogador opera renda variável (ações, FIIs, ETFs, via book de ordens com liquidez simulada) e renda fixa (CDB, LCI, LCA, Tesouro). Um jogador hospeda a partida e os outros entram pelo navegador; o ranking é pelo patrimônio.

**O que já existe** (as issues fechadas): backend FastAPI + Socket.IO servindo um SPA React; multiplayer com host/cliente e ranking; renda variável com matching engine e market maker; renda fixa com indexadores reais (CDI, IPCA); aporte mensal; controles de tempo; importação de ativos (yfinance/CSV) com atualização de defasados; histórico de simulações salvas; executável multiplataforma com release por CI; documentação Docusaurus.

**Filosofia do produto:** baixar o executável e jogar — *out-of-the-box*, sem instalar nem configurar nada. Hoje ela está quebrada num ponto: o executável exige PostgreSQL instalado (o suporte a SQLite foi removido no PR #82 porque manter os dois dialetos custava caro).

**Para que serve, no fundo:** testar estratégias *hands-off* e checar hipóteses de investimento antes de acreditar nelas. A inspiração é o [backtrader](https://www.backtrader.com/) — backtest por código — com a diferença de que aqui a simulação também se joga, por uma interface amigável.

**Escopo:** mercado brasileiro; o host roda tudo localmente, sem servidor central.

---

## Necessidades

**N1. Baixar o executável e jogar, sem instalar nem configurar nada ⭐**
É a promessa do projeto. Cada pré-requisito (instalar Postgres, criar senha, editar `.env`) é um ponto em que um amigo convidado desiste antes da primeira partida.

**N2. Jogar com amigos pela internet sem que cada um instale uma VPN**
Hoje o multiplayer fora da rede local depende de todos instalarem a mesma VPN (Radmin). O host deveria conseguir mandar um link e pronto.

**N3. Confiar que os números do simulador são exatos e reprodutíveis**
O valor mostrado na tela tem que ser o valor guardado, e uma simulação pausada e retomada outro dia tem que chegar ao mesmo resultado que rodada de uma vez. Num simulador, número que não bate invalida o resto.

**N4. Testar uma estratégia de investimento automática e ver como ela se sai**
Escrever a lógica de decisão (quando comprar, quando vender) e deixar o simulador executá-la enquanto o tempo passa, sem operar na mão.

**N7. Que o simulador cobre os custos de operar do mercado real**
Uma ordem enorme num ativo pouco negociado move o preço contra quem compra. Sem isso, a estratégia que ganha no simulador pode não valer nada fora dele.

**N8. Jogar contra oponentes controlados pelo computador**
Ter adversários na sala sem precisar de amigos online, escolhendo o "tipo" de cada um — como o seletor de IA de um jogo de estratégia, ou as IAs baixáveis do OpenTTD, em que cada IA é uma heurística diferente.

**N9. Saber num número só quem jogou melhor, pesando retorno e risco — e entender de onde vem esse número**
Ranking por patrimônio ignora o risco corrido. Uma nota geral resume, e a decomposição por dimensão (rentabilidade, risco...) mostra por que a nota é aquela, como a tela de fim de partida de um RTS.

**N10. Testar uma hipótese de estratégia num período inteiro sem esperar o tempo do jogo**
Rodar uma ou mais estratégias automáticas de ponta a ponta, sem interação, e ver o resultado comparado em minutos — o uso de backtest, com a interface do simulador.

**N11. Que o cenário econômico simulado seja o histórico real**
CDI, SELIC e IPCA de cada dia têm que ser os que de fato vigoravam. Com indicador constante, a renda fixa, o Sharpe e qualquer comparação contra o CDI medem um mundo que não existiu.

**N12. Continuar jogando depois do último dia com dado real**
Hoje, passado o último pregão importado, o preço congela no último fechamento. O mercado deveria continuar se mexendo de forma plausível, para a partida poder ir além do presente.

**N13. Saber que dados a base tem e mantê-los atualizados, fora da partida**
Ver de onde vem cada série (ativo, indicador), até quando ela é real e até quando é gerada, e atualizar uma ou todas — antes de jogar, sem que os dados de uma partida mudem por baixo dela.

**N14. Atualizar para uma versão nova sem perder as partidas salvas**
Hoje toda mudança no banco (F11, F13) obriga a começar de um banco novo: a release nova não abre o banco da anterior. Cada feature que mexe no schema custa os saves de quem já joga.

**N15. Usar uma interface agradável e coerente, à altura de um jogo**
A interface amigável é metade da proposta — é o que separa o simulador de um backtest por código. Cada tela nova (bots, backtest, fechamento, central de dados) precisa nascer no mesmo visual.

**N19. Analisar um ativo com as ferramentas de um trader**
Quem decide pelo gráfico precisa dos indicadores (MACD, IFR, médias móveis, Bandas de Bollinger) e das ferramentas de desenho (linha de tendência, suporte e resistência, Fibonacci) que sites como o Investing.com oferecem. Sem eles, quem usa análise técnica joga em desvantagem — e a estratégia automática não tem com o que decidir.

**N20. Reconhecer cada jogador, de relance, pela mesma cor e sigla em todo lugar**
Numa sala com vários jogadores, a cor é o que separa as linhas do gráfico e os nomes do ranking. Para valer como identidade, é do jogador: ele a escolhe, nenhum outro a tem na mesma partida, e é a mesma, junto com uma sigla de duas letras, no lobby, no ranking e nos gráficos.

**N21. Jogar "na unha", sem a interface apontar a melhor escolha**
Ordenar a renda fixa pela taxa equivalente e mostrar quanto o dinheiro vira no vencimento ensina, mas também decide pelo jogador: ele tende a pegar sempre o primeiro da lista. Quem já entende quer provar o próprio julgamento, fazendo as contas por conta própria.

**N22. Ter objetivos para buscar além de vencer a partida**
Conquistas dão o que perseguir numa partida perdida ou jogada sozinho, e marcam o que já se aprendeu a fazer, como atravessar uma crise ou bater o CDI um ano inteiro.

**N23. Jogar com os amigos de outras formas além de cada um por si**
Hoje toda partida é todos contra todos. Equipes, objetivos diferentes e laços econômicos entre os jogadores, como investir no amigo ou disputar o controle da empresa dele, mudam a conversa da sala.

**N24. Saber onde está a lentidão durante uma partida**
Quando a partida trava, saber qual rota ou evento está custando caro, para depois investigar só aquele ponto.

**N25. Entender o que é o simulador e como se joga, sem ler um manual**
Quem chega pelo GitHub decide em segundos se baixa, e decide pelo que vê funcionando. Quem abre o jogo pela primeira vez precisa aprender os passos básicos vendo, não lendo.

**N26. Achar a causa de um erro sem vasculhar o log inteiro**
Quando algo dá errado, na máquina de quem hospeda ou na de um amigo, o erro precisa estar num lugar curto para ler e para mandar, em vez de perdido entre as linhas de uma partida inteira.

**N31. Saber o que está movendo o mercado da partida, como quem lê o noticiário**
Hoje o preço só se mexe: a SELIC sobe, uma ação despenca, e nada na tela diz que aconteceu algo. Quem investe de verdade decide lendo o que acontece no mundo, e um mercado que conta a própria história também ensina a ligar o fato ao preço.

**N33. Investir com dinheiro emprestado, pagando o juro do momento**
Pegar crédito para aproveitar uma oportunidade é uma decisão real de quem investe, e a mais perigosa: com a SELIC alta, o juro come o ganho; com a carteira caindo, a dívida continua lá. Sem crédito, o jogo não deixa errar (nem acertar) nessa decisão.

**N34. Disputar o poder de mudar as regras da economia da partida**
Em vez de só reagir aos impostos e ao cenário, chegar ao governo e mexer neles, como nos jogos em que o empresário vira prefeito. É outro jeito de ganhar e de atrapalhar os amigos, e precisa custar caro o bastante para o governo não virar o jogador mais forte da sala.

**N39. Chegar ao primeiro dia da partida com as próprias escolhas já feitas**
Na espera do lobby, só o host mexe em alguma coisa: o resto da sala espera. Tudo o que é de cada jogador (partido, campanha, estratégia) só se faz depois do início, com o relógio andando, e quem demora a configurar larga atrás. Pior: boa parte disso é igual de uma partida para a outra (o mesmo partido, os mesmos parâmetros de estratégia, a mesma contribuição) e é refeita do zero a cada vez. O jogador quer usar a espera para se preparar, deixar salvo o que se repete e começar jogando.

**N40. Jogar partidas longas e na velocidade máxima sem a tela travar**
No playtest, a tela de estatísticas demorou a abrir numa partida longa e o x100 andou quase como o x1. Atravessar anos de mercado depressa é parte do jogo, e uma partida longa não pode ficar mais pesada a cada mês jogado.

**N41. Aprender como a economia real funciona, jogando**
Na partida com governo, juro, inflação, desemprego, bolsa e dívida reagem pelos mecanismos que os economistas usam: a curva de Phillips, a regra de Taylor, o juro real neutro, a espiral da dívida. Quem joga quer sair da partida sabendo o nome de cada mecanismo e por que a economia reagiu daquele jeito, aprendendo brincando, sem abrir um livro de economia.

**N42. Chegar a um estado da partida sem jogar até ele**
Para conferir uma tela, desenhar o antes de um redesenho ou testar uma regra, é preciso um jogador com dinheiro, um cargo, uma data ou um imprevisto específico. Hoje isso só se alcança jogando até lá ou mexendo no banco à mão.

**N43. Operar como numa corretora de verdade: proteger a posição e ganhar também na queda**
A boleta só tem a ordem a mercado e a limitada: não dá para deixar uma venda automática que limita a perda nem lucrar com uma ação que cai. Na corretora real, o stop e a venda a descoberto com aluguel de ações existem para qualquer um, e quem tem ações pode emprestá-las e receber a taxa. O jogador quer essas ferramentas sem que a boleta do dia a dia fique confusa.

---

## Decisões

### D1 — Eventos são a fonte da verdade; snapshots são derivados
**Status:** ✅ Decidida

**Decisão:** Toda operação (compra, venda, resgate, aporte, rendimento) é gravada como evento imutável. O patrimônio por dia (snapshot) é calculado a partir dos eventos e pode ser reprocessado.
**Por quê:** é o modelo adotado na #50 e já implementado. Snapshot com bug se recalcula; evento perdido não se recupera. Mudar uma fórmula de cálculo não corrompe o histórico.
**Consequências:** qualquer estado que precise sobreviver a uma retomada (juros acumulados de renda fixa, por exemplo) tem que ser reconstruível a partir de eventos, nunca só existir em memória. Métricas e comparações leem snapshots.

### D2 — Cálculo financeiro acontece só no backend; o frontend exibe
**Status:** ✅ Decidida

**Decisão:** Montante, juros, projeções, retorno e métricas de risco são calculados no backend e entregues prontos. O frontend formata e exibe; não recalcula.
**Por quê:** a #85 descreve o sintoma de ter duas implementações: o JS do front projeta juros de um jeito e o backend credita de outro, e "cada um tem uma verdade sobre o dado". Uma fórmula só não diverge.
**Consequências:** toda tela nova que precisa de um número derivado ganha um campo no DTO em vez de uma função no front. O custo é um round-trip a mais em telas que poderiam calcular localmente.

### D3 — Dinheiro e quantidade trafegam como Decimal serializado em string
**Status:** ✅ Decidida

**Decisão:** Valores `Decimal` do backend chegam ao frontend como string e são formatados a partir da string, sem passar por `number`.
**Por quê:** o banco guarda `NUMERIC(20,6)`; converter para `float` no backend (ou `number` no JS) perde casas decimais e acumula erro (#86). Formatar a partir da string preserva exatamente o que foi persistido.
**Consequências:** formatadores do front (`formatMoney` e afins) passam a aceitar string; cálculo com esses valores no front deixa de existir (ver D2).

### D4 — Banco de dados embarcado no executável
**Status:** ✅ Decidida

**Decisão:** Postgres oficial embarcado no executável do Windows, sem trocar de motor e sem fork. O release baixa o zip de binários oficiais (versão e hash fixados no CI) e leva só `postgres`, `initdb`, `pg_ctl`, as DLLs, `lib`, `share` e os textos de licença que acompanham o zip. O banco vazio é gerado uma vez no CI e vai no executável como template: o `initdb` não roda no computador do jogador. Na abertura o app copia o template para a pasta de dados do usuário, sobe o servidor com `pg_ctl` numa porta livre, só em `127.0.0.1`, e o derruba ao fechar. `POSTGRES_DATABASE_URL` continua valendo: definida, usa o Postgres externo e não sobe nada. Linux e macOS seguem com Postgres externo; a EDB publica o zip oficial para Windows e macOS, e o macOS pode entrar depois pelo mesmo caminho.

**Por quê:** o spike (F3) mediu o app real, com 10 jogadores e threads gravando em paralelo.
- **Velocidade não decide.** Na carga realista (≈35 pedidos/s em paralelo, 3 ações, 250 ticks, 3 repetições), o tick levou 898 a 952 ms no Postgres e 599 a 634 ms no SQLite com a mesma garantia de durabilidade; com 100 ações (664 mil preços, 1 repetição), 1.640 contra 653 ms. Desligar a espera de disco no Postgres (`synchronous_commit=off`) não mudou o tick. Sob sobrecarga extrema (16 threads, ≈450 pedidos/s) o SQLite perdeu gravações (`database is locked`, 4 erros e um tick perdido com 3 ações) e o Postgres não deu erro. O laço da simulação dorme `1/velocidade` depois de cada tick, então com ~0,5 s por tick as velocidades ×10 e ×100 entregam cerca de 2 dias por segundo em qualquer motor: o gargalo é o custo do tick, não o banco.
- **Fidelidade dos dados decide.** O SQLite guarda `Numeric` como número aproximado (`12345678901.123456` volta como `12345678901.123455`), devolve datas sem fuso, não checa `ENUM` e recusa `NaN` (2 das 19.919 linhas de preço importadas hoje). O Postgres preserva tudo isso.
- **SQLite como reserva inverte o público.** Quem baixa o executável não tem Postgres, então rodaria no motor de menor fidelidade, diferente do de desenvolvimento, com dois conjuntos de migrations e testes. Foi esse custo que motivou a remoção do SQLite no PR #82.
- **Binários oficiais, não o pacote que os embala.** O pacote `pixeltable-pgserver` (único com Python 3.13) é mantido por uma empresa para uso próprio, traz o Postgres 18.4 enquanto o oficial está no 18.6 e não deixa escolher a versão. O zip oficial da EDB, que o [postgresql.org indica](https://www.postgresql.org/download/windows/) "para quem quer incluir o Postgres como parte do instalador de outra aplicação", entrega a versão que o projeto fixar. A [licença do PostgreSQL](https://www.postgresql.org/about/licence/) permite redistribuir para qualquer fim, desde que o aviso de copyright e o texto da licença acompanhem as cópias. O Karaoke Mugen, aplicativo desktop de código aberto, também embarca o Postgres por padrão e aceita um externo por configuração.
- **Custo medido no app completo.** O executável do Windows passa de 60,4 para 112,1 MB. A primeira abertura numa máquina limpa leva cerca de 10 s até o lobby responder, porque extrai os binários e o banco; as seguintes levam 6,8 s, o mesmo tempo do mesmo executável com banco externo, porque o servidor sobe em cerca de 0,4 s. O subconjunto mínimo de binários tem 140 MB descompactado e 49 MB comprimido, e o template do banco vazio tem 5 MB comprimido.

**Consequências:** o executável do Windows engorda cerca de 52 MB, e o formato de arquivo único extrai tudo a cada abertura (a maior parte dos ~7 s de abertura, com ou sem banco embarcado). Os binários oficiais exigem o runtime do Visual C++ da Microsoft, que um Windows limpo não traz (verificado no Windows Sandbox): a release publica o `vc_redist.x64.exe` oficial, com versão e hash fixados no workflow, e o app avisa com o link quando o servidor não abre por DLL ausente. O Postgres recusa rodar com permissão de administrador, então o executável precisa abrir sem "Executar como administrador"; o config.toml, o .env e os logs ficam na pasta do usuário. O servidor roda de pastas com caracteres fora do ASCII (testado com binários e dados em pasta acentuada); só o `initdb`, que roda no CI, falha nesses caminhos. O servidor é filho do app dentro de um Job Object do Windows, que o encerra junto com o app em qualquer queda; o encerramento limpo roda no fim normal e nos eventos do console que matam o processo sem `atexit`. O binário embutido não gera alerta de segurança automático: a versão fica fixada em `scripts/build_postgres.py` e o workflow `postgres-version.yml` a compara toda semana com a mais recente. Reabre a decisão se o servidor embarcado se mostrar instável em máquinas limpas.

### D6 — A retomada continua no dia seguinte ao último evento
**Status:** ✅ Decidida

**Decisão:** Uma simulação retomada continua no dia útil seguinte à data mais recente entre os eventos e os snapshots dela. Os eventos pendentes são gravados ao parar a simulação.
**Por quê:** segue da D1 — um dia sem evento não mudou nada persistido, então reprocessar os dias depois do último registro chega ao mesmo estado em que o jogador parou, sem coluna nova no banco. A alternativa (gravar o último dia simulado numa coluna de `simulations`) exigiria `ALTER TABLE` nos bancos existentes, sem mecanismo de migração no executável.
**Consequências:** ao retomar, a data da simulação pode voltar alguns dias (até o último evento). Todo estado que precise sobreviver à retomada tem que ser reconstruível pelos eventos, e toda alteração de estado persistido tem que gerar evento.

### D7 — O simulador lê as séries sem saber a origem
**Status:** ✅ Decidida

**Decisão:** Dado real e dado gerado moram nas mesmas tabelas, no mesmo formato. A origem (canônica ou gerada) é um metadado da linha que só a gestão de dados lê; o motor da simulação lê as séries da partida e não distingue uma origem da outra. Partida salva que jogou sobre dado gerado congela esse trecho por **cópia na troca**: antes de o gerado ser trocado (pelo real que chegou ou por uma nova geração), as linhas geradas que cada partida salva cobre, de `start_date` até o último dia simulado, são copiadas para uma versão das séries daquela partida. A partida lê a própria versão onde ela existe e a comum no resto.
**Por quê:** é o contrato comum entre quem produz série e quem a consome — a "interface" entre o gerador e o simulador. Cada gerador novo (outro método, outro indicador) entra sem tocar no motor, e a simulação continua sendo uma só. O congelamento segue a N13: os dados de uma partida não mudam por baixo dela. A cópia na troca não custa nada a quem joga só sobre dado real nem sobre um gerado que nunca é trocado; copiar ao criar a partida pagaria umas 50 mil linhas por partida (37 ativos × 5 anos) mesmo quando o real nunca chega.
**Consequências:** a origem existe em toda tabela de série (preços e indicadores), e as tabelas de série ganham uma dimensão de versão: a comum e a de cada partida que congelou um trecho. A leitura do motor passa a ser "a versão da partida, senão a comum", implementada pela F24. Os futuros de Monte Carlo (F28) moram nessa dimensão: cada um é uma versão descartável, gravada, lida e apagada um por vez, e a semente do gerador o recria igual quando for preciso.

### D8 — Bot, modo automático e backtest são o mesmo mecanismo
**Status:** ✅ Decidida

**Decisão:** Um jogador automático é um jogador cuja estratégia não é a `ManualStrategy`. O modo automático (F8) liga a estratégia num jogador humano; um bot (F16) é um jogador sem pessoa por trás, com a estratégia escolhida na criação; o backtest (F19) é uma partida só de bots, sem espera entre ticks.
**Por quê:** as três ideias são o mesmo "estratégia roda a cada tick" visto de lados diferentes. Um mecanismo só faz cada estratégia escrita valer nos três lugares e faz o resultado de qualquer um deles cair no mesmo relatório (estatísticas, comparação).
**Consequências:** o tick não pode depender de haver um cliente conectado por jogador. As telas de estatística, comparação e resultado de backtest são a mesma família de tela — o que importa para o redesign.

### D9 — De onde nasce uma mudança de schema
**Status:** ✅ Decidida

**Decisão:** em aberto entre dois ciclos, decidido no início da F25:
1. **Código primeiro** — `models.py` é a fonte; a mudança começa no model, e o `alembic revision --autogenerate` compara o model com o banco e escreve a migration, revisada antes de aplicar. O `sqlacodegen` sai do projeto. É o ciclo do Finance Manager.
2. **Banco primeiro** (o ciclo citado na F3) — a mudança começa no banco de desenvolvimento, o `sqlacodegen` regenera o `models.py`, e o autogenerate compara o model regenerado com uma cópia do banco na versão anterior. Mantém o hábito atual, mas exige guardar essa cópia a cada mudança.

**Por quê está aberto:** com o Alembic, o autogenerate parte dos models por construção; o ciclo atual parte do banco. Os dois funcionam, mas um vira o caminho natural e o outro um contorno.

**Atualização (2026-10-09):** decidido o ciclo 1, código primeiro. O `sqlacodegen` existia para editar o banco direto, sem passar pelo SQLAlchemy; com as migrations geradas dos models, esse caminho perde a razão de ser e sai junto. A visão do schema que o banco-primeiro dava passa a vir de um diagrama (F31).

### D10 — Como a nota geral é calculada
**Status:** ✅ Decidida

**Decisão:** a nota é a soma de quatro eixos de peso igual — Retorno, Risco, Consistência e Eficiência —, cada um a média dos pontos das suas métricas. Cada métrica vira pontos por uma reta com dois níveis fixos (o que vale 0 e o que vale 100), com chão 0 e sem teto. As métricas: retorno anual acima do CDI e do Ibovespa; queda máxima, volatilidade, maior tempo abaixo do pico e pior mês; meses acima do CDI e meses no positivo; Sharpe e Sortino. A nota só existe a partir de 63 pregões.
**Por quê:** a avaliação olha cada dimensão por vários ângulos (o risco não é só a queda máxima), e o eixo, e não a métrica, é a unidade de peso: com quatro métricas de risco e duas de retorno, o risco não vale o dobro. As faixas são absolutas, iguais em toda partida, para que a nota compare partidas diferentes e funcione jogando sozinho, o que uma nota relativa à sala não permite. Sem teto, como placar de jogo, mas decomponível eixo a eixo e métrica a métrica, para mostrar o que puxou a nota. Abaixo de ~3 meses, anualizar engana (10 dias com +2% viram ~64% ao ano).
**Consequências:** risco e consistência têm máximo natural perto de 100 e retorno e eficiência não, então retorno muito alto compensa risco; uma carteira parada em caixa fica com ~100, quase tudo do eixo Risco. Mudar uma faixa muda a nota de todas as partidas salvas, porque a nota é recalculada dos snapshots a cada leitura.

**Atualização (2026-11-10):** um bot tirou 9 milhões de pontos com o patrimônio indo a R$ 0,01 e voltando. O teto de pontos por métrica foi considerado e recusado: a nota segue sem teto. O conserto fica na medida (F264): volatilidade, Sharpe e Sortino passam a sair do retorno diário em escala logarítmica, em que uma queda e uma alta do mesmo tamanho se anulam. Uma carteira só de renda fixa acima do CDI continua podendo tirar nota muito alta em eficiência.

### D11 — Sobre qual base o shadcn monta os componentes: Radix ou Base UI
**Status:** 🔍 Em aberto

**Decisão:** em aberto entre as duas bases que o shadcn oferece, decidido no começo da F36:
1. **Radix** — o que o projeto usa hoje (estilo `new-york`). Maduro e com muitos componentes; a troca de estilo é só recriar os componentes. Compõe com `asChild`.
2. **Base UI** — a biblioteca feita por parte de quem criou o Radix e o Material UI, estável desde a v1 e num pacote só. Compõe com a prop `render`. É a base do Finance Manager e do EconomicStatistics (preset `base-nova`), então componentes e padrões passam de um projeto ao outro sem adaptação.

**Por quê está aberto:** a padronização (F36) recria todos os componentes de qualquer forma, então trocar de base custa quase o mesmo que ficar — sobra a conversão dos 13 `asChild` fora de `ui/`. A recomendação é o Base UI, pela coerência com os projetos irmãos de finanças; falta conferir, recriando dois ou três componentes nos dois presets, que nada do que o app usa hoje fica sem equivalente.

**Atualização (2026-10-14):** decidida pelo **Base UI**, preset `base-nova`, na F36. Todos os componentes que o app usava têm equivalente, e os `asChild` viraram a prop `render`.
**Status:** ✅ Decidida

### D12 — Como numerar as versões
**Status:** ✅ Decidida

**Decisão:** SemVer daqui em diante, com a próxima release em 2.0.0. O número diz compatibilidade, não maturidade: maior quando partidas salvas ou o `config.toml` deixam de valer, menor para feature nova, correção no último. A maturidade vai num rótulo à parte, "Acesso antecipado", no README e no título da release.
**Por quê:** a v1.0.0 saiu em fevereiro de 2026 com uma fração das features de hoje, e o número passa a impressão de produto acabado. Os bancos da v1.0.0 não migram (a F25 partiu do schema atual), então pelo próprio SemVer a próxima já é maior. Recomeçar em 0.x inverteria a ordem (0.2.0 depois de 1.0.0) e prometeria instabilidade justo quando as migrations passaram a garantir que as partidas salvas sobrevivem; versão por data (2026.10.0) deixaria de avisar quando uma atualização quebra algo.
**Consequências:** a release que não mantém as partidas salvas é sempre maior, e o changelog de cada versão diz se elas continuam valendo (F51). Sair do "Acesso antecipado" é uma decisão de produto, separada do número.

**Atualização (2026-10-16): quando sobe cada número.** O número responde a uma pergunta sobre quem já tem o app instalado:

| Sobe | Quando | Exemplo |
| --- | --- | --- |
| **Correção** (2.0.1) | corrige bug, sem feature nova | uma tela que errava um número |
| **Menor** (2.1.0) | feature nova e nada quebra: as partidas salvas abrem e o `config.toml` antigo funciona | bots, modo Especialista, indicadores técnicos |
| **Maior** (3.0.0) | algo deixa de funcionar para quem atualiza: partida salva que não abre, chave do `config.toml` removida ou renomeada, troca de banco sem migrar os dados | trocar o Postgres pelo SQLite sem importar os dados |

Migration que acrescenta tabela ou coluna não é maior, porque a F25 a aplica sozinha nas partidas salvas. Ritmo: um marco concluído vira uma versão menor, correção solta vira correção, e a maior só com quebra de compatibilidade.

O número sai dos commits, que seguem o Conventional Commits: `feat:` pede a menor, `fix:`, `docs:`, `refactor:` e os demais pedem a correção, e um `!` depois do tipo (`feat!: Removido o campo X do config.toml`) pede a maior. O `!` é a única marca de quebra de compatibilidade, e quem faz o commit que quebra é quem o coloca. Commit sem tipo não conta. O escopo (`feat(lobby):`) é opcional e não entra na conta, então o projeto segue sem ele. A conta é do `git-cliff --bumped-version` (F51), conferida antes de cada release.

**Atualização (2026-10-24): fim do "Acesso antecipado".** O rótulo saiu do README, da introdução dos docs e do título da release, a partir da 2.3.0. O número continua regido só pela compatibilidade: sair do rótulo não move a versão.

**Atualização (2026-10-27): nome da versão.** Versão menor e maior saem com nome; correção sai só com o número. O nome é o tema principal da versão, normalmente o título do marco que ela fecha ("Eleição disputada"); quando a versão fecha mais de um marco, vale o do tema principal. O nome entra pela primeira linha do `--message-file` do `pnpm release` e aparece no título da release e no CHANGELOG. O nome não acompanha a maior porque ela sobe por quebra de compatibilidade, não por conteúdo: uma maior que só troca o banco ficaria com nome, e uma menor cheia de conteúdo, sem.

**Atualização (2026-11-04): a maior não se fabrica.** A maior sai só de uma quebra que o trabalho exige; a expansão grande se destaca pelo nome da versão, como qualquer menor, e nunca por uma quebra criada para justificar o número. A 3.0 foi uma maior sem quebra necessária, decidida antes de existir o nome da versão para dar destaque à expansão do governo. A próxima maior é a 4.0 Dividendos, porque o preço bruto invalida as partidas salvas; a expansão das gestoras, que não quebra nada, sai como menor, na 4.2. Quando o trabalho de um marco pede uma quebra, o commit com `!` entra na main junto com o marco que vai sair como maior, e as quebras desse marco saem todas na mesma maior.

### D13 — Um canal de tempo real só: Socket.IO, com fallback de polling
**Status:** ✅ Decidida

**Decisão:** o app mantém só o Socket.IO. O SSE foi removido (broker, rota `/api/stream`, `/api/update-subscription`, cliente do front e `use_sse` do `config.toml`), e o cliente do Socket.IO passou a usar `transports: ["websocket", "polling"]`: tenta o WebSocket primeiro e cai no polling HTTP quando um proxy ou túnel barra o upgrade.
**Por quê:** o spike (F66) leu o código e achou o SSE sem uso e sem conserto. O front fixava o modo WebSocket e nenhuma tela, config ou detecção escolhia o SSE; ligar `use_sse = true` desmontava o Socket.IO do servidor e o front seguia falando Socket.IO, então o tempo real parava. O broker não tinha teste e tinha defeitos: a fila sem limite, o gerador síncrono que ocupa uma thread por conexão, e o fechamento de uma aba que apagava a inscrição da outra do mesmo cliente. O único argumento a favor, atravessar o que barra WebSocket, não se sustenta: o Quick Tunnel da Cloudflare, candidato da F5, não suporta SSE, e o polling do Socket.IO cobre o proxy que barra o upgrade sem um segundo canal para manter.
**Consequências:** a interface `RealtimeBroker` fica com uma implementação só (`SocketBroker`), e a escolha de modo some do `main.py`. A chave `use_sse` que sobrar num `config.toml` antigo é ignorada, então não quebra a atualização. A F5 passa a verificar, para cada túnel candidato, se ao menos o polling do Socket.IO atravessa; se algum não passar nem isso, a decisão se revê e o SSE volta pelo histórico do git.

### D14 — Como o futuro é gerado: bootstrap em blocos conjunto, com biomas e encaixe de nível
**Status:** ✅ Decidida

**Decisão:** o gerador (`backend/features/import_data/synthetic.py`) monta o futuro com trechos reais de 60 pregões do histórico desde 2000, e o mesmo trecho vale para todos os ativos e indicadores no mesmo dia. A escolha de cada trecho tem três camadas:
- **Biomas.** Os trechos se encadeiam por bioma (calmo, normal e agitado, pelo tercil da volatilidade do Ibovespa no trecho), com as transições medidas no histórico: depois de um trimestre agitado, 61% das vezes vem outro agitado. A cadeia começa no bioma do mercado de hoje ou no que o usuário escolher.
- **Encaixe de nível.** Entre os trechos do bioma, o sorteio favorece os que começam com SELIC, IPCA de 12 meses e tendência do IPCA (variação em 3 meses) parecidos com os do momento gerado. É uma média pesada pela distância nesse estado, com largura de meio desvio-padrão.
- **Temperatura**, de 0 a 3, padrão 1: o peso de cada trecho é (volatilidade dele ÷ volatilidade mediana) elevado a 2·(T − 1), e o mesmo peso inclina a troca de bioma.

Os indicadores saem do caminho: a SELIC soma as variações dos trechos ao último valor real, presa ao mínimo e ao máximo desde 2000; o CDI segue a SELIC com o spread do último dia real; o IPCA de cada mês é o do mês sorteado. O **nível da inflação**, de −5 a +20 pontos e 0 por padrão, é uma camada por cima dos mesmos trechos: sobe em seis meses e fica, soma X pontos à inflação anual e, à SELIC, 1,5·X na subida, assentando em 1·X (princípio de Taylor: o Banco Central sobe o juro mais do que a inflação subiu). A bolsa leva o tombo do juro (−2,9% no trimestre por ponto de alta da SELIC, medido em trimestres desde 2000, aplicado a cada ativo pelo beta dele) e depois sobe com a inflação nominal, porque a empresa repassa preço. Os **surtos** são altas que passam: sorteados ano a ano pela semente (frequência de 0 a 5 por década, intensidade de 2 a 20 pontos, amplitude entre metade e uma vez e meia a intensidade), sobem em meio ano e perdem metade da força a cada ano; a SELIC os acompanha em 1,5× e a bolsa leva só o tombo, sem repasse nominal. Ativo sem pregão no dia sorteado (abriu capital depois) usa o movimento dos pares do segmento, depois do setor, depois do Ibovespa, com o beta e um resíduo sorteado do próprio ativo. Dia com alta acima de 100% ou queda abaixo de 50% é erro da fonte e conta como dia sem pregão. O trecho de cada data depende só da semente, da temperatura e da data, então gerar um ativo sozinho dá as mesmas linhas que gerá-lo com todos, e o nível e os surtos mudam os níveis sem mudar os trechos.
**Por quê:** medido nos spikes (F23 e F88) com 37 ativos de 10 setores, gerando 100 futuros por variante e comparando com o histórico:
- **Dias bruscos** (curtose: 0 numa curva sem dias extremos, maior com mais quedas e altas bruscas): real 53, gerado 23, passeio aleatório com volatilidade constante 0.
- **Memória da agitação** (correlação entre o tamanho do movimento de hoje e o de daqui a 20 pregões; 0 é sem memória): real 0,08, gerado 0,07, trechos de 20 dias 0,00, passeio aleatório 0.
- **Setores andando juntos** (correlação média dos retornos diários; 1 é idêntico, 0 é sem relação): real 0,38 dentro do setor e 0,25 entre setores; gerado 0,35 e 0,20; passeio aleatório 0 e 0.
- **Queda máxima anual do Ibovespa** (do pico ao fundo dentro do ano): real com mediana −20%, pior −60% e queda acima de 30% em 6 de 26 anos (23%); gerado −20%, −71% e 28% de 500 anos.
- **Indicadores reagindo uns aos outros** (correlações por trimestre, real em 309 meses desde 2001, gerado em 100 futuros de 10 anos): o IPCA acelerar e a SELIC subir no trimestre seguinte, real 0,37, gerado 0,33 (sem o encaixe, 0,01; com uma regra fixa do Copom, 0,57, reação mais robótica que a real); a SELIC subir e o Ibovespa cair no mesmo trimestre, real −0,31, gerado −0,24 (com a regra do Copom, −0,07, porque a SELIC deixa de vir do mesmo trecho que a bolsa). O juro real (SELIC menos IPCA de 12 meses) fica negativo em 4% dos meses, contra 6% no real e 11% sem o encaixe, e nunca com a regra do Copom.
- **Nível** (50 futuros de 10 anos por marca, surtos desligados): com +20 pontos, inflação média de 26% ao ano e SELIC média de 35%; com +10, 16% e 24%; com 0, 6% e 14%; com −5, 1% e 9%. A bolsa reage ao juro real, e não à SELIC inteira: descontada a inflação, fica 24% abaixo do futuro sem nível no sexto mês com +20 e 13% com +10 (7% acima com −5) e volta a menos de 1% dele em 3 a 4 anos, quando a SELIC assenta. Em 10 anos a bolsa real fica em uns +19% em qualquer nível: inflação que só infla os preços não muda o poder de compra da carteira. Reagir à SELIC inteira deixava o tombo da subida para sempre (−23% em 10 anos com +20), e o crescimento do PIB lia a bolsa nominal, que a inflação inflava; o alvo do crescimento passou a descontar a inflação da bolsa como já descontava do juro. Sem a camada, o encaixe não acha trechos com inflação de 30% e sorteia ao acaso.
- **Surtos** (50 futuros de 10 anos, intensidade 6): anos com inflação de 12 meses acima de 10% em média 0,8 com 0 surtos por década, 1,8 com 1, 3,1 com 3 e 4,9 com 5.
- **Biomas:** no realismo medido empatam com o sorteio sem regra de vizinhança, porque um trecho de 60 dias já carrega a transição dentro dele. O bioma do primeiro trecho é o do mercado de hoje.
- **Temperatura:** anos com queda acima de 30% em 5% dos casos com T = 0, 28% com T = 1, 64% com T = 2 (volatilidade mediana de 43%, perto do pior ano real, 52%) e 96% com T = 3, o "apocalipse", acima de qualquer ano real por escolha.
- **Alternativas:** o passeio aleatório não tem dia brusco, memória nem correlação; o GARCH não foi medido, porque o bootstrap passou nos critérios; a rede neural tende a prever a média e gerar uma curva lisa; os geradores de ruído suave dos jogos (Perlin, seno) têm o mesmo defeito do passeio aleatório.
**Consequências:** o futuro sem nível e sem surtos nunca traz um tipo de crise que não aconteceu desde 2000. No teste fora da amostra (2020–2024 gerado só com o histórico até 2019), o que aconteceu caiu dentro da faixa do 5º ao 95º futuro em 23 de 36 séries no retorno e 26 de 36 na queda máxima: o encaixe deixa os futuros coerentes com o momento de partida e também mais estreitos, e o ciclo de 2020–2022 (SELIC a 2% e depois a alta mais rápida desde o Plano Real) ficou fora de todos os futuros em qualquer variante. Futuro fora do que já aconteceu é escolha explícita, pela temperatura, pelo nível ou pelos surtos. Gerar 37 ativos × 5 anos leva cerca de 1 s e o preview de poucos ativos cerca de 0,1 s, então o preview pode refazer a geração a cada mudança de parâmetro. A F24 usa o `SeriesGenerator` como está. A metodologia para quem joga está na página "Como o futuro é gerado" dos docs.

### D15 — Lint com oxlint, formatação com oxfmt e o TypeScript 7 com a API do 6 ao lado
**Status:** ✅ Decidida

**Decisão:** o frontend checa tipos com o TypeScript 7, o `tsc` reescrito em Go, e faz lint com o oxlint (`frontend/.oxlintrc.json`): as regras do React Compiler nativas dele, a categoria `correctness` inteira como erro (inclui as que olham os tipos pelo `oxlint-tsgolint`, como `no-floating-promises`), as regras de tipo que barram `any` vazando, API obsoleta, conversão e asserção mortas e `switch` que esquece um caso da união, e o `@shadcn/lint` como `jsPlugin`. Aviso não se acumula: toda regra ligada é erro. A formatação é do oxfmt, da mesma família, com 120 colunas e LF fixado pelo `frontend/.gitattributes`. O `openapi-typescript` recebe a API do TypeScript 6 (`@typescript/typescript6`, publicado pela Microsoft para isso) por um hook do pnpm em `frontend/.pnpmfile.cjs`.
**Por quê:** o pacote `typescript` 7 não exporta mais a API de compilador, e duas ferramentas dependiam dela: o `typescript-eslint`, que até a 8.72 aceita só TypeScript abaixo de 6.1, e o `openapi-typescript`, que monta os tipos gerados com `ts.factory`. O oxlint não usa o pacote `typescript`, e o tsgolint é construído sobre o próprio TypeScript 7. Medido no projeto: o `tsc` caiu de 30,7 s para 6,5 s, e o lint de 15 s (ESLint) para 9 s, já com `no-floating-promises`, `no-misused-promises` e `await-thenable`, que o ESLint não rodava. O oxfmt segue a saída do Prettier e formata o frontend inteiro em menos de 0,5 s. Das 16 regras do `eslint-plugin-react-hooks` 7, o oxlint tem 14 nativas; ficam de fora `config` e `gating`, que validam a configuração do React Compiler, que o projeto não usa. O pnpm resolve peer dependency pelo `typescript` da raiz e ignora `overrides` e `packageExtensions` nela, por isso o hook reescreve o manifesto do `openapi-typescript` na instalação.
**Consequências:** o `.pnpmfile.cjs` sai quando o `openapi-typescript` aceitar o TypeScript 7 (hoje declara `typescript ^5.x`). Promise sem `await` é erro de lint: `navigate` do react-router e `invalidateQueries` disparados sem esperar levam `void`.

### D16 — Estratégias do app no host, personalização pela API
**Status:** ✅ Decidida

**Decisão:** o host roda só as estratégias que vêm no próprio app: as prontas, com parâmetros editáveis na tela, escritas como classes no código do projeto. Quem quer uma estratégia própria escreve um bot que joga pelas rotas HTTP e pelo Socket.IO que a interface usa, na própria máquina e em qualquer linguagem. Carregar um `.py` do usuário no host está descartado (F109).

**Por quê:** a D5 decidiu onde rodaria o código do usuário, mas a necessidade de testar uma estratégia automática (N4) se resolve antes disso.
- O que a F9, a F16 e a F19 precisam é a máquina de estratégias: estratégia por jogador, contexto e página. Código de fora não é pré-requisito de nenhuma delas.
- Quem desenvolve escreve a estratégia como uma classe no projeto, ao lado das prontas, e roda pelo código-fonte.
- Para quem tem só o executável, a API dá a mesma liberdade sem que o PC do host execute código de outra pessoa, sem processo filho, timeout, pasta nem cópia no banco, e sem ficar preso às bibliotecas empacotadas. O spike mostrou o bot funcionando com as rotas de hoje.
- Bots (F16) e backtest (F19) rodam as estratégias do app: as prontas e as que quem desenvolve acrescenta. O `.py` no host só cobriria um caso a mais, estratégia própria no backtest para quem tem só o executável. É um público pequeno para o custo de processo filho, timeout, pasta, cópia no banco e contrato de bibliotecas, e para o risco de executar código de fora no PC do host.

**Consequências:** bot pela API não entra no backtest, que não espera entre ticks, e com o tick mais rápido que a reação dele as ordens caem dias depois (números na D5). As estratégias do app rodam no processo do servidor, sem timeout: são código do projeto, testado como o resto. Reabre se aparecer quem queira backtest de estratégia própria sem mexer no código do app; o que o spike mediu para esse caminho está na D5.

### D17 — Os tópicos do tutorial se animam em código, com o `motion`
**Status:** ✅ Decidida

**Decisão:** o movimento dos tópicos da janela "Como jogar" (F126) é escrito em código com o `motion` (o pacote que sucedeu o `framer-motion`): os componentes reais do app com dados de exemplo e um cursor roteirizado, no mesmo lugar da ilustração estática. Vídeo gravado pelo Playwright e Remotion ficam descartados para esse uso.

**Por quê:** o spike (F49) fez o tópico "comprar uma ação" dos três jeitos (amostra de um tópico).
- Tamanho: o `motion` soma 49,6 kB gzip (de 68,6 para 118,1 kB num app mínimo), cerca de 7% sobre o chunk principal de 669 kB, uma vez só, e não traz arquivo de mídia. O vídeo do Playwright custa 1,65 MB por tópico em 1080p (0,6 MB em 720p); o do Remotion, 0,25 MB.
- Nitidez e tema: o código é vetorial, nítido em qualquer tamanho, e segue o tema. Os dois vídeos têm pixel fixo, e o do Playwright borra o texto no zoom da câmera.
- Manutenção: com os componentes reais, a animação acompanha uma mudança de tela sem regravar nada, e o `tsc` acusa quando o componente muda. O Playwright regrava a demo inteira (não há opção de uma cena; pede banco de gravação, ffmpeg e Chromium). O Remotion é um projeto à parte (254 pacotes, 253 MB de dependências de desenvolvimento), e cada mudança de tela pede regravar e versionar o MP4.
- A F126 já precisa de componente real com dados de exemplo para a ilustração estática; o `motion` aproveita esse palco.

**Consequências:**
- Mostrar o `OrderTicket` com dados de exemplo exige o contexto de autenticação, o de tempo real e um `fetch` simulado (cerca de 40 linhas). A F126 monta esse palco uma vez, e todo tópico o reaproveita.
- Cada tópico animado são ~110 linhas de coreografia: o cursor mede os alvos no DOM, e o texto é digitado por eventos de input sobre o componente real.
- O `motion` entra no `package.json` do front junto com a F126.
- Reabre se a coreografia por tópico pesar mais que o previsto, com muitos tópicos animados.

### D18 — Uma migration por versão; caminho antigo só cai numa major
**Status:** ✅ Decidida

**Decisão:** no release de cada versão, as migrations que nasceram nela se juntam numa só. A linha de revisões começa na migration inicial, que é o banco da última versão que o jogador ainda pode ter, e cada versão acrescenta uma. O caminho de atualização de uma versão antiga só é cortado numa major: quem vem de uma versão que a linha não cobre mais é recusado, com a instrução de abrir o app uma vez na versão que a cobre e depois voltar. A regra nova da partida é um campo do DTO com valor padrão, guardado no JSON `simulations.rules`, e não pede migration.
**Por quê:**
- Juntar no release não quebra ninguém de fora: quem está na versão anterior atualiza do mesmo jeito, e o banco de desenvolvimento que já estava no último passo se reconhece na revisão juntada, porque ela leva o ID da última.
- Cortar caminho é perda para quem atualiza, e o guia de versionamento (D12) define perda assim como major.
- Sem a junção, cada feature com banco deixaria um arquivo para sempre, e a linha cresceria sem que o jogador de uma versão recente precisasse de nada dela.
- Regra de partida em colunas pedia migration a cada regra; no JSON a regra nova é só um campo com padrão, e a leitura estrita recusa chave desconhecida, então regra removida pede uma migration `rules - 'chave'`.
**Consequências:** cada junção se confere com o `pg_dump --schema-only` de um banco feito pela cadeia antiga igual ao de um banco feito pela nova.

**Atualização (2026-10-29):** a trava que recusava a migration quando uma tabela perdia linha ou célula preenchida, e o ensaio numa cópia que a alimentava, foram retirados; o backup antes do upgrade fica. Migration de remoção e de renomeio é comum, e a trava travava o desenvolvimento a cada uma; o backup já devolve o banco como estava.

**Atualização (2026-11-07): na major que corta o caminho, a linha recomeça numa migration só.** Quem vem de uma versão que a linha não cobre não é mais recusado: o banco antigo vai para o backup, é recriado vazio e sobe pela migration inicial, que leva os dados de catálogo (os presets embutidos). As partidas e os ativos da versão anterior não passam, e o terminal diz isso e dá o nome do backup. A 4.0 é a primeira a fazer isso. A 5.0 recomeça a linha do mesmo jeito.
- Sem conversão de dados: sem banco antigo para converter, a migration inicial é só o schema e o catálogo, e o histórico de preços se importa de novo, já no formato da versão.
- A conferência do `pg_dump --schema-only` cobre o conteúdo (colunas, tipos, restrições, índices, valores de enum). A ordem das colunas e dos valores de enum da migration nova segue os models, e não a ordem em que a cadeia antiga as acrescentou.

### D19 — O eleitorado são grupos, cada um com apoio e rejeição por partido
**Status:** ✅ Decidida

**Decisão:** a eleição e o governo da expansão Governo & Política se apoiam num eleitorado dividido em grupos (por exemplo: quem vive de investimento, empreendedores, trabalhadores com carteira, servidores, aposentados e quem depende de auxílio), no molde dos grupos de interesse do Victoria 3. Cada grupo tem um peso no eleitorado, o que exige (resultados como inflação, juro e bolsa, e o emprego quando o jogo tiver PIB; medidas como auxílio ou isenção) e, por partido, um apoio e uma rejeição. O apoio sobe e desce com o que o partido faz; a rejeição é a memória das traições e do governo ruim, e só cai com reparação (promessa cumprida, governo aprovado pelo grupo, evento de campanha com ele). O voto, a aprovação do governo, a transferência do 2º turno e as cadeiras do Congresso saem todos desse mesmo modelo. A identidade do partido nasce de 3 valores amplos escolhidos na fundação (Mercado livre, Justiça social, Estabilidade, Desenvolvimento, Proteção ao poupador e Serviço público) e depois passa a ser o histórico: o que prometeu, o que aprovou e como a bancada votou.
**Por quê:**
- Hoje a eleição é "quem põe mais dinheiro ganha", e o governo é ganha-ganha: isentar imposto só soma aprovação. Com grupos, a mesma medida agrada um grupo e irrita outro, e nenhuma combinação agrada todo mundo.
- Um modelo só no lugar de quatro regras soltas (a régua da promessa, a aprovação por fatores, a transferência pela proximidade e o Congresso por sorteio), que hoje não conversam.
- A rejeição dá consequência à promessa quebrada e ao governo ruim, que voltam a pesar na eleição seguinte.
- Região é só uma mistura de grupos: o mapa por região sai depois, sem mudar o modelo.
**Consequências:** a régua de promessa por faixas sai; a promessa vira medida da lista, cobrada no mandato. Os partidos do computador passam a existir sempre no Congresso, com perfil próprio por grupo. Os números (grupos, pesos, quanto cada medida mexe em cada grupo) se calibram jogando, antes de o Congresso e as promessas serem montados em cima.

### D20 — A economia da partida é a história mais o desvio que o governo causa
**Status:** ✅ Decidida

**Decisão:** na partida com governo, toda ligação econômica age sobre a diferença entre duas economias calculadas lado a lado: a da partida, com as medidas aprovadas, e a da história, que lê as séries guardadas com os impostos e o gasto padrão. Desemprego, prêmio de risco, nível do PIB e impulso fiscal entram nas ligações como "partida menos história". O crescimento do PIB e o desemprego da história são as séries reais do IBGE, e o modelo do jogo só cobre onde elas não têm dado. Cada mês fechado vale a partir do primeiro dia do mês seguinte. A reação do Banco Central à inflação somada é uma função só, que a SELIC do governo substitui.
**Por quê:**
- Sem nenhuma ação do governo o desvio é zero e a partida é exatamente a história: o jogador que não governa vê o Brasil real, e a régua do placar não muda.
- O efeito do governo fica mensurável e explicável: cada número da tela de Economia se abre em "na história" mais o que cada medida e cada ligação somaram.
- O mês de defasagem corta o laço "o fechamento lê a série ajustada, e a série ajustada depende do fechamento", e o resultado não depende de quem leu primeiro.
**Consequências:** custa calcular o orçamento e a macroeconomia duas vezes por mês. Toda ligação nova (o dólar, o juro real decidido pelo governo) entra no mesmo molde, como mais uma parcela do desvio. A espiral da dívida não tem teto: o prêmio cresce sem limite e só um superávit primário a segura. O que a espiral derruba é a bolsa, e a bolsa tem piso: o nível dela contra a história segue a exponencial das forças até 30% e, abaixo disso, a queda se comprime rumo a 5%, que nunca é cruzado (a calibragem de 10 anos com o governo que gasta sem parar termina em 5,1%). O provento acompanha o preço: cada dividendo e JCP vale o histórico vezes o fator da bolsa do dia da data ex, o mesmo que escala o preço, e o rendimento fica na escala do preço. As estatais (F255) entram no mesmo molde: o PIB da estatal é mais uma ligação, e os dividendos e a alavanca de preço são parcelas do desvio; o dividendo normal de uma estatal importada é história, e só o que o governo muda nele é desvio. O preço da estatal fundada anda todo dia em volta do valor justo (F307): o desvio em log segue o Ibovespa da partida com β 0,8, soma um ruído próprio de 1,2% ao dia e cai pela metade a cada 30 pregões; o valor justo ganha 2 pontos no ano por ponto de crescimento do PIB acima da tendência de 2%, com o sorteio anual a 6% de desvio. Na calibragem de 10 anos sobre a história (34 janelas × 40 sementes), 84% dos dias ficam a até 12% do valor justo; com meia-vida de 60 pregões eram 69%.

### D21 — O jogo ensina a jogar, a docs explica o modelo
**Status:** ✅ Decidida

**Decisão:** o que se lê sobre o simulador fica em duas camadas, e a interseção tem um sentido só.
- **No jogo** (a janela "Como jogar", as dicas das métricas, os textos de cada tela e a partida guiada, divididos pela D28): o que é preciso para jogar aquela tela. É curto, traz o exemplo numérico e o "bom e ruim" de cada métrica e diz o mecanismo em palavras ("desemprego abaixo do normal empurra a inflação"), sem os coeficientes do modelo. Funciona sem internet, como o executável, e termina num "Saiba mais" que abre a página da docs.
- **No site da docs** (um site só, no GitHub Pages, para vários leitores): a primeira partida, o guia de cada tela, a referência campo a campo, a explicação de como o simulador calcula (com a fórmula, os números e a fonte), o caminho de quem contribui e a API.
- Os números do modelo (o 0,35 da curva de Phillips, o 1,5 da reação do Banco Central) moram num lugar só: a página de explicação da docs, que muda junto com o código que os define.
- A docs aprofunda tudo o que o jogo diz; o jogo não repete a explicação da docs, aponta para ela.

**Por quê:**
- O site mistura leitores: o guia do lobby tem 3 mil palavras com a metodologia no meio, e o app já manda o jogador para três leituras diferentes no mesmo site (a metodologia do futuro gerado, a configuração de rede do multijogador e a investigação de lentidão de quem desenvolve).
- O jogador no meio da partida quer saber o que fazer na tela; quem quer entender o modelo quer a fórmula e a fonte. O texto que tenta servir os dois fica longo para um e raso para o outro.
- Um coeficiente escrito em dois lugares diverge calado no dia em que o playtest o recalibra.

**Consequências:** a dica do jogo aponta para o tópico do Como jogar (D27), e o tópico que cita um conceito nasce com o "Saiba mais" para a página da docs, que nasce junto. A reorganização da docs ganha uma categoria de explicação, que é a wiki do projeto. Sem internet, só o "Saiba mais" deixa de abrir; o resto do jogo se basta.

### D22 — O k do impacto de preço fica sem teto, avisa acima de 0,10, e o impacto vale só do pregão seguinte
**Status:** ✅ Decidida

**Decisão:** a faixa realista do k (a intensidade do impacto de preço das ordens, `k·√(quantidade ÷ volume médio de 20 pregões)`) é de 0,01 a 0,04, centrada em 0,02. O campo do k no lobby segue sem teto; acima de 0,10 mostra um aviso (não bloqueia) com a compra de exemplo de 4 vezes o volume médio: k 0,10 sobe 20%, k 1 sobe 200%, e o aviso diz que o histórico real fica entre 0,01 e 0,04. As ações cujo preço nasce do livro de ofertas (cota de gestora e estatal fundada) ficam fora do fator das ordens. O impacto continua valendo só a partir do pregão seguinte à ordem.
**Por quê:**
- **Faixa medida:** com 81 ativo-anos de 8 séries reais (21.315 pregões), o desvio-padrão diário do preço (σ) tem mediana de 2,06% e quartis de 1,70% e 2,61%. Na lei da raiz quadrada do impacto, k = Y·σ, com Y entre 0,5 e 1,5 na literatura; isso dá k de 0,008 a 0,039. O teste com preço e volume reais confirma o formato: o movimento do dia cresce com a raiz do volume (de 0,40σ com volume baixo a 2,85σ com 3 vezes a média, em 92 dias), e o ajuste dá Y = 0,77, ou k ≈ 0,016, que é um teto, porque o volume total é maior que o desequilíbrio entre compra e venda.
- **Presets:** o Realista (0,02) é o centro da faixa; o Forte (0,05) fica logo acima do limite superior.
- **Limiar do aviso:** 0,10 é cerca de 2,5 vezes o topo da faixa. Nele, comprar 1 vez o volume médio sobe 10% (4,8σ) e 4 vezes sobe 20% (9,6σ), movimentos que o histórico real não mostra num dia. O playtest rodou com k 3: a compra de 4 vezes sobe 600%, e o preço foi de 1.837 a 237.871 (fator 129,5, o equivalente a ~1.800 vezes o volume médio comprado num dia, sem teto no fator).
- **O gráfico que saltava ao pausar** não era o k: a vela criada no fechamento da cota e da estatal fundada ia crua pelo tempo real, e a leitura de detalhes a multiplicava pelo fator das ordens. O preço desses ativos já nasce do livro, então o fator os ignora e os dois caminhos concordam por construção.
- **Impacto dentro do pregão como opção da sala:** é viável sem tocar no backtest, que só lê `price_impact_enabled`, `k` e `T`: um flag novo da sala, separado deles, mantém o modelo realista. Fica de fora agora porque o tick é um pregão inteiro e muda a conta do fator por dia, os caches, a publicação de preço a cada ordem e a liquidez do livro, além de seis testes do impacto.
**Consequências:** a medição não tem dado real de ordens (só preço e volume) e a amostra tem poucos ativos, então a faixa vale como ordem de grandeza, não como calibração fina. Reabre se: o playtest sentir falta de ver o preço reagir no mesmo dia (aí o flag da sala entra, com o backtest intacto); a amostra crescer com mais ativos e o Y medido sair de 0,5 a 1,5; ou um k acima de 0,10 virar uso comum e o aviso precisar de teto.

### D23 — A profissão é uma classe: cada uma tem uma ação própria ligada à macroeconomia
**Status:** ✅ Decidida

**Decisão:** a profissão deixa de ser só um multiplicador de salário com um risco macro. Cada uma ganha uma mecânica própria, como as classes de um RPG: nenhuma é ruim, e cada uma tem como sair na frente se for bem jogada. A mecânica pode ser uma ação do jogador, um bônus passivo ou os dois, decidido por profissão; imita o que a profissão faz na vida real e reage à economia da partida (o Locador compra imóveis, e a vacância sobe quando o PIB cai e o desemprego sobe). Cada classe tem um formato de curva próprio: o Herdeiro começa forte e pode quebrar, o Recém-formado é fraco no começo e o de maior salário numa partida longa, e o Administrador troca de setor seguindo a economia.

A calibragem não enquadra as profissões numa faixa. A régua é o poupador da sala, um perfil que ninguém joga (ganha o salário da sala, reajusta igual à sala, nunca é demitido, não tem mecânica e guarda a sobra no CDI), e a medição soa cinco alarmes, em 5, 10, 20 e 26 anos, nas salas com e sem correção pelo IPCA: a mecânica não vale a pena (a profissão jogando a política razoável não termina acima dela mesma sem a mecânica), uma profissão é a primeira em todos os horizontes nas duas salas, uma profissão é a última em todos, uma profissão termina abaixo de 0,8 do poupador (o piso) ou acima de 3 vezes ele (o teto) em algum horizonte. A política razoável é a mesma regra que os bots seguem para usar a mecânica. O Comissionado entra em todos os alarmes pela média das duas fases, começando dentro e fora do governo, porque o lado em que ele começa é sorte da partida.

Na calibração da 4.3, o único alarme aceito é o teto do Locador na sala sem correção aos 5 anos (3,1 vezes o poupador): com 20% da renda vinda de aluguel, os imóveis iniciais pesam muito contra os poucos anos de sobra do poupador, e um corte maior o transformaria num assalariado com aluguel simbólico.

**Por quê:**
- No playtest de 17/11, as profissões que começam atrás não tinham como recuperar: sem caixa no começo, o Recém-formado nunca alcança os juros compostos de quem começa ganhando, e o Aposentado não tem nada a fazer além de esperar.
- Ajustar só o multiplicador nivela a média, mas deixa todas as profissões iguais de jogar; a mecânica própria dá a cada uma um jeito de vencer.
- A faixa de 0,8× a 1,25× o CLT, pensada quando a profissão era só um multiplicador, amarra as classes com mecânica: uma classe de fim de jogo fica fora dela por definição. Com o CLT ganhando mecânica própria (FGTS e hora extra), ele também deixa de servir de régua fixa.

**Consequências:** a 4.2 saiu com as profissões como estavam, com a meta mínima acima do capital de todos e um ajuste de números só nas muito fora da curva. A versão 4.3 (Profissões) traz a página Profissão (desenhada no canvas antes), uma mecânica por profissão, a profissão nova Administrador, a troca de profissão no meio da partida, as séries do preço de imóvel, do IGP-M e da TR, a política razoável dos bots, o crédito nas estratégias e os comandos de trapaça do modo debug para testar e calibrar. As profissões passam a fazer parte de uma expansão, a Vida e profissão, com o salário, as despesas, os imprevistos e a vitória "Viver de renda". Ela liga em qualquer tipo de partida, porque o playtest de 23/12 mostrou que a classe só se joga por inteiro numa partida longa e a meta de renda a encerra cedo. Dentro dela, a sala ainda escolhe entre mesmo salário para todos e profissões; com ela desligada, a partida tem só o aporte mensal fixo. A venda a descoberto e as ordens novas, pensadas para o Corretor, vão para todos os jogadores na Mesa do trader, porque prender ao modo de profissões uma mecânica do mercado real esconde dela quase todos os jogadores.

### D24 — Os eventos são a fonte da verdade; o que é caro de derivar vira cópia gravada aos poucos
**Status:** ✅ Decidida

**Decisão:** o que aconteceu na partida mora nos eventos (operações, fluxos de caixa, eventos do governo e do crédito). Todo dado que se deriva deles e que custa caro refazer vira uma **cópia derivada**: gravada aos poucos, no mesmo momento em que a fonte é gravada, e reconstruível a qualquer hora a partir da fonte. Os snapshots já seguem isso: se fossem apagados, os eventos os refazem; eles existem só para ninguém recalcular o patrimônio dia a dia. O estado político e o crédito são o replay dos seus eventos, pelo mesmo princípio.

A cópia derivada segue quatro regras:
- **Atualiza junto da fonte:** no mesmo flush e na mesma transação em que o motor grava os eventos ou os snapshots do dia, e nunca no pedido de quem lê.
- **Atualiza pelo incremento:** o pregão novo mexe só no que mudou (a classificação de hoje parte do último valor de cada jogador, sem reler o histórico).
- **O cálculo completo continua existindo como reconstrutor:** é o que preenche a cópia que falta e o que os testes usam para conferir que a cópia bate com a fonte.
- **Ler a cópia é a consulta barata:** uma linha, uma chave, sem varrer a tabela de eventos.

Ela vale quando a mesma resposta é pedida muitas vezes e o custo de refazê-la cresce com o tamanho da partida (histórico, eventos, snapshots). Não vale quando o recálculo já é barato, ou quando gravar a cópia pesa no dia do motor mais do que ela poupa: nesse caso, a medição do dia (o `profile:match`) decide.

**Por quê:**
- A lista de partidas salvas refazia o relatório Geral inteiro, com todos os snapshots, só para saber o líder e as colocações: ~6 s por chamada para a partida em andamento, contra ~1 ms para ler uma linha pronta.
- Achar o último dia de cada partida varre ~775 mil eventos de caixa e ~922 mil snapshots a cada leitura, um custo que só cresce com cada partida jogada.
- Cache em memória (como o relatório guardado por mês de jogo) some na retomada e precisa de regra de invalidação; a cópia gravada junto da fonte nasce certa e sobrevive à retomada.

**Consequências:** a 5.0 grava a classificação da partida a cada pregão e varre os outros recálculos caros, que viram cópias derivadas um a um. O banco redesenhado da 5.0 já nasce com essas cópias no lugar. A docs de desenvolvimento explica o padrão para quem contribui.

### D25 — Uma versão maior junta todas as quebras e remove a retrocompatibilidade
**Status:** ✅ Decidida

**Decisão:** complementa a D12 e a D18. A maior continua nascendo de uma quebra que o trabalho exige, e nunca de uma fabricada para subir o número. Quando ela acontece, o marco dela aproveita a quebra inteira:
- remove **toda** a retrocompatibilidade acumulada, isto é, o código que só existe para ler dado, formato ou configuração de versões anteriores;
- traz as otimizações e as remodelagens que ficaram de fora porque quebrariam algo, inclusive o banco redesenhado sem migration a partir da versão anterior (pela D18, as partidas e os ativos da versão anterior não passam, e o banco antigo vai para o backup);
- vale para o que estava pendente desde melhorias passadas que, para não quebrar, ficaram só com a solução compatível.

Entre duas maiores tudo segue compatível. O que só fica limpo quebrando vira card anotado para o marco da próxima maior, em vez de ganhar mais uma camada de compatibilidade.

**Por quê:**
- Para quem atualiza, a quebra custa a mesma coisa uma vez só (as partidas salvas não passam). Quebrar de novo na versão seguinte cobra esse preço duas vezes.
- O código de compatibilidade é custo permanente: cada leitura tolerante, cada valor padrão para partida antiga e cada ramo "se veio da versão X" fica no caminho de quem lê e de quem otimiza.
- A otimização agressiva do backtest e a materialização dos recálculos caros (D24) rendem muito mais com o banco livre para mudar.

**Consequências:** a 4.4 é a última versão compatível da série 4. O marco que era a 4.5 vira a 5.0 e recebe o banco redesenhado, a varredura dos recálculos caros, a classificação gravada a cada pregão e a remoção da retrocompatibilidade; as versões seguintes passam a 5.1 e 5.2. O changelog da 5.0 diz o que deixou de valer para quem atualiza.

### D26 — O gerador sempre gera um futuro plausível
**Status:** ✅ Decidida

**Decisão:** complementa a D14, que diz como o futuro é gerado. Dentro dos parâmetros que o jogador escolhe (temperatura, nível da inflação, surtos), o futuro gerado é algo que o mercado real poderia ter feito. Toda mudança no gerador mostra o antes e o depois nas medidas da D14 (dias bruscos, memória da agitação, setores andando juntos, queda máxima anual, indicadores reagindo uns aos outros) e no retorno e na oscilação de cada ativo, e entra só se não deixar nenhuma delas mais longe do real. Futuro extremo é escolha explícita do jogador pelos parâmetros, e nunca efeito colateral de uma mudança.

**Por quê:** o jogador decide em cima do futuro gerado, e os bots são calibrados nele (F279). Um futuro implausível ensina a estratégia errada aos dois: a busca de presets da F279, rodada no gerador que repetia a vantagem inteira de cada ação, achou como melhor regra quase sempre a que comprava a NVDA, porque o futuro repetia para sempre os 35% ao ano dela.

**Consequências:** a primeira mudança medida por esta regra é a da F391, a metade da vantagem de cada ação sobre as outras ações da mesma moeda, medida em 20 futuros de 5 anos. A oscilação de cada ativo ficou igual (diferença de 0,00%), a correlação não muda (o desconto é constante por ativo) e a média das ações da mesma moeda fica igual, porque as vantagens somam zero. O retorno anual gerado foi de 37,2% para 26,5% na NVDA (histórico 35,5%, as outras ações 14,1%), de 28,9% para 22,2% na AAPL e de 8,8% para 12,0% na KO. Quem foi melhor que os pares continua melhor, com metade da folga.

### D27 — A dica lê o número, o Como jogar ensina o conceito
**Status:** ✅ Decidida

**Decisão:** complementa a D21. A explicação de um conceito no jogo tem três degraus, e cada um aponta para o seguinte.
- **Dica** (passar o mouse ou focar o ⓘ): até ~30 palavras, com o que o número é e como lê-lo ("acima de 1, a carteira usa dinheiro emprestado"). O exemplo longo e a regra do motor ficam no tópico.
- **Tópico do Como jogar** (clicar no ⓘ): um tópico por conceito não trivial, com o exemplo numérico, a ilustração e o "Bom e ruim". O clique abre a janela direto no tópico, e a dica avisa que o clique leva a ele.
- **Docs** (o "Saiba mais" no fim do tópico): a fórmula, os coeficientes e a fonte, como a D21 já diz.
- Conceito trivial (patrimônio, caixa) fica só com a dica. O ⓘ sem tópico continua mostrando só a dica, no mouse e no clique.

**Por quê:**
- O mapeamento de 19/12 contou ~265 dicas no jogo, e só uma aponta para o Como jogar (Alavancagem). Em governo, economia e profissão, 131 de 135 dicas passam de 50 palavras, e a maior tem 174. Na boleta, conceitos como o Máx, o preço médio e a corretagem não têm explicação nenhuma.
- Textão em popover não se lê: some quando o mouse sai, não tem exemplo visual e não guarda o lugar. O tópico tem espaço para o exemplo animado e mora na janela que o jogador já conhece.
- Abrir o Como jogar pausa a partida solo, então passar o mouse não pode abri-lo. O mouse fica com a dica curta, e só o clique, que é intenção, abre o tópico.

**Consequências:** a dica longa de hoje migra para o tópico do conceito, e a dica encolhe para ~30 palavras com o `topic`. O `InfoHint` ganha o mesmo `topic` que o `MetricInfo` já tem. Cada área do jogo ganha um card de tópicos de conceito na versão de ensino, e a D21 passa a ter o tópico entre a dica e a docs.

### D28 — O ensino tem quatro camadas, e o que se ensina decide a camada
**Status:** ✅ Decidida

**Decisão:** complementa a D21 e a D27. O jogo ensina em quatro camadas. Cada uma tem um trabalho, um formato e um momento em que o jogador a encontra, e aponta para a seguinte em vez de repetir a explicação dela.

| Camada | Ensina | Formato | O jogador encontra |
| --- | --- | --- | --- |
| Dica | a ler um número ou um termo da tela | até ~30 palavras: o que é e como ler | passando o mouse ou focando o ⓘ |
| Como jogar | um conceito, ou um gesto feito numa tela só | cena curta e revisável com os componentes reais do app, no estilo do Ponder do Create e das dicas e truques do Factorio: o tópico de conceito traz o exemplo numérico e o "Bom e ruim"; o passo a passo, o cursor fazendo o gesto | clicando no ⓘ, pelo aviso da tela ou abrindo a janela |
| Partida guiada | um fluxo que passa por várias telas e precisa de tempo de partida | cenário próprio, de um jogador, que já começa no ponto que o fluxo pede, com objetivos num canto, destaque onde fazer e o passo completado pelo estado do jogo, como o tutorial jogável do Factorio | escolhendo o cenário, fora da partida de verdade |
| Docs | o modelo e a regra inteira | a fórmula, os coeficientes e a fonte | pelo "Saiba mais" no fim do tópico |

O critério de onde vai cada coisa são cinco perguntas, nesta ordem, e a primeira que responde sim decide:
1. **É ler um número ou um termo que está na tela?** Dica.
2. **É um conceito que só se entende com um exemplo numérico** (alavancagem, IR regressivo, Sharpe)? Tópico de conceito no Como jogar, e a dica do número aponta para ele.
3. **É um gesto feito numa tela só, que cabe numa cena de até ~30 segundos** (comprar uma ação, aplicar num CDB, contratar um empréstimo)? Tópico de passo a passo no Como jogar.
4. **O fluxo passa por mais de uma tela, precisa de meses de partida para mostrar o resultado, ou depende de um estado difícil de alcançar** (o presidente propondo, votando e acompanhando uma medida; as parcelas do empréstimo sendo pagas; o IR caindo com o tempo)? Partida guiada.
5. **É a regra inteira** (a fórmula, o coeficiente, de onde vem o número)? Docs.

Um mesmo assunto pode ter um pedaço em cada camada, e cada pedaço fica onde o critério manda: o gesto de aplicar num CDB é tópico do Como jogar, ver o rendimento correr e o IR cair ao longo de um ano é partida guiada, e a tabela do IR regressivo é docs. A partida guiada abre o tópico do gesto ou do conceito quando o passo precisa dele, em vez de explicar de novo.

**Por quê:**
- O Factorio separa as duas coisas: as dicas e truques são cenas curtas de uma mecânica, e o tutorial jogável ensina a jogar fazendo, com objetivos num mapa limitado. O Ponder do Create mostra a mecânica com as peças reais, que é o que a animação do Como jogar já faz.
- A cena curta não mostra meses passando, e o jogador comum não chega a certos estados para ver o fluxo: propor uma medida exige ganhar a eleição.
- A partida de verdade é multijogador e o tempo corre, então o fluxo guiado não cabe dentro dela: precisa de um cenário com o tempo andando quando o passo pede.
- Sem critério, cada feature nova escolhe a camada pelo que o autor lembrou, e a mesma explicação aparece em duas camadas e diverge.

**Consequências:** a partida guiada nasce como card em avaliação na versão de ensino. Os roteiros dos tópicos de passo a passo passam pelo critério antes de ser aprovados, e o que atravessa meses sai da cena e vai para um cenário. Toda feature que ensina algo diz em que camada cada pedaço mora. Na lista "No jogo" da D21, a partida guiada entra ao lado do Como jogar e das dicas.

### D29 — Cada conceito real é explicado com a fonte e a data-base
**Status:** ✅ Decidida

**Decisão:** quando o jogo imita uma regra ou um conceito do mundo real (o limite de garantia de um fundo, o IR regressivo, o FGC, a reação do Banco Central), a página da docs que o explica cita a fonte: a norma com o artigo, a publicação oficial, o artigo ou o livro-texto, com link quando houver, e a data-base, que é o dia em que o texto foi conferido.
- O jogo segue a regra como ela era na data-base. Uma mudança posterior na lei não obriga a mudar o jogo: atualizar é uma escolha, e a data-base muda junto.
- Onde o jogo simplifica ou se afasta da regra real, a página diz em quê.
- A fonte e a data-base moram na docs. A tela explica o conceito em palavras e aponta para lá pelo "Saiba mais" (D21).

**Por quê:**
- O jogo tem viés educativo, e quem aprende uma regra por ele precisa saber de onde ela veio e distinguir o que é lei do que é simplificação.
- Lei e norma mudam todo ano, e acompanhar a vigente seria trabalho sem fim. A data-base deixa a página correta sobre o dia que ela declara.
- Só parte das páginas de explicação tem a seção "Referências", e o leitor não sabe se o resto é regra real ou invenção do jogo.

**Consequências:** o limite de alavancagem da gestora parte dos percentuais da norma da CVM, citada na docs. As páginas de explicação sem fonte ganham a seção "Referências" junto com as páginas dos conceitos de economia. Toda feature nova que imita uma regra real já nasce com a fonte na página dela.
