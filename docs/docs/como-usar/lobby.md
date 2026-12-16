---
sidebar_position: 2
---

# Lobby

O lobby é onde você configura os parâmetros da simulação antes de iniciá-la.
É aqui que são definidos tanto os **valores da simulação** quanto **quem tem permissão para controlá-la**.

Esta página explica o que cada campo faz e como eles influenciam a simulação.


![O lobby, com as regras da partida e o convite para a sala](/demo/screens/lobby.png)

## Configuração do Host (Obrigatória)

Antes de qualquer simulação — **singleplayer ou multiplayer** — é obrigatório configurar corretamente o **host**.

:::warning Atenção
O host **não é definido automaticamente**  
e **não é necessariamente quem está hospedando o servidor**.
:::

O host funciona como um **administrador da simulação**:

- pode iniciar a simulação
- pode configurar a simulação
- controla a simulação

Se o host não estiver corretamente configurado, a simulação **não poderá ser iniciada**, mesmo simulando sozinho.

---

### O que o Host é (e o que ele NÃO é)

**O host é:**
- Um **papel lógico** dentro da simulação
- Um **admin da sessão**
- Definido manualmente no `config.toml`

**O host NÃO é:**
- Automaticamente quem roda o servidor
- Automaticamente quem cria a sala
- Um conceito exclusivo do multiplayer

👉 Justamente por isso ele precisa ser configurado manualmente.

---

### Como configurar o Host

No arquivo `config.toml`, defina o nickname do host:

```toml
[host]
nickname = "host"
````

Esse nickname deve ser **exatamente o mesmo utilizado pelo jogador** no lobby.

---

### Como funciona internamente

1. O jogador entra no lobby com um nickname.
2. O backend compara esse nickname com `host.nickname` definido no `config.toml`.
3. Se forem diferentes, ações administrativas são bloqueadas.

Essas ações incluem:

* iniciar simulação
* controlar a simulação
* alterar configurações

---

## Campos de Configuração

As regras ficam na janela **Regras da partida**, aberta pelo botão **Editar regras** (para quem não é host, **Ver regras**). O lobby lembra as últimas regras usadas: ao fechar e abrir o app, a próxima partida nasce com elas (o nome é gerado de novo). O botão **Restaurar padrões**, no rodapé da janela, esquece as lembradas e volta aos valores de fábrica. Os campos são:

### Início

**O que é:**  
A data de início da simulação no histórico de mercado.

**Influência:**

* Define a partir de qual ponto histórico os dados de preços de ativos serão utilizados
* Permite simular diferentes períodos econômicos e cenários históricos
* Dados históricos geralmente disponíveis de 2000 até hoje

---

### Fim

**O que é:**  
A data de término da simulação.

**Influência:**

* Define quando a simulação será encerrada automaticamente
* Deve ser posterior à data inicial

### Alertas de cobertura dos dados

O lobby confere se os dados guardados cobrem o período escolhido. Os alertas aparecem embaixo das ações e também dentro da janela **Regras da partida**, ao lado das datas.

**Alerta vermelho: "Não dá pra começar em" uma data**

Aparece quando CDI, SELIC ou IPCA não tem dado na data inicial. Ex.: uma data inicial em 1970, ou uma base sem indicadores porque o app nunca conseguiu acessar a internet. O alerta diz quais séries não têm dado e, quando existe, a primeira data coberta. Nesse caso, o botão **Iniciar nova simulação** fica desabilitado, e o servidor também recusa a partida.

Para resolver, use **Mudar a data**, ou **Abrir Central de dados** para atualizar os indicadores.

**Alerta amarelo: "Depois de" uma data "não há preço real"**

Aparece quando a data final passa do último dado real de alguma série. O alerta cita a data e as séries que passam a repetir o último valor conhecido, a mesma regra usada para os preços das ações. Ex.: se o último CDI real é de 30/09/2026 e a partida vai até 31/12/2026, o CDI de outubro a dezembro repete o último valor conhecido. O link **Ver séries** abre a Central de dados.

Este alerta é apenas um aviso: a partida continua podendo ser iniciada.

---

### Saldo inicial

**O que é:**  
O capital inicial disponível para cada jogador na simulação.

**Influência:**

* Determina quanto dinheiro você tem disponível para investir no início
* Em multiplayer, todos os jogadores começam com o mesmo valor
* Valores mais altos permitem diversificar mais rapidamente

---

### Aporte mensal

**O que é:**  
Valor adicionado automaticamente ao saldo todo mês simulado.

**Influência:**

* Simula aportes recorrentes 
* Em multiplayer, todos os jogadores recebem o mesmo valor mensalmente
* Pode ser configurado como R$ 0 se não desejar aportes

---

### Impacto de preço das ordens

**O que é:**  
Liga o deslocamento de preço causado pelas ordens dos jogadores. Desligado, os preços seguem exatamente o histórico.

**Influência:**

* Uma compra empurra o preço do ativo para cima nos pregões seguintes, e uma venda empurra para baixo
* O desvio volta sozinho ao preço histórico se ninguém operar de novo naquele ativo
* Vale para todos os jogadores: a ordem de um move o preço que os outros veem
* Fica gravado na simulação, então ela é retomada com a mesma configuração

O impacto tem quatro modos:

* **Desligado** (padrão): os preços seguem o histórico
* **Realista:** k = 0,02 e T = 20
* **Forte:** k = 0,05 e T = 40
* **Personalizado:** libera os dois campos abaixo

Os campos aparecem no modo **Personalizado**:

* **Intensidade (k):** quanto uma ordem move o preço. Com 0,02, comprar 10% do volume médio diário do ativo sobe o preço cerca de 0,63%
* **Volta ao histórico (T, em pregões):** em quantos pregões o desvio some. Com 20, o desvio some em cerca de um mês

O cálculo está detalhado em [Impacto de preço](/como-usar/investimentos/renda-variavel#impacto-de-preço).

#### Rumores

Logo abaixo do impacto de preço fica a opção **Rumores**, desligada por padrão. Ligada, o [Jornal](/como-usar/jornal#rumores) avisa de 3 a 10 pregões antes de um movimento forte de uma ação ou de uma decisão do Copom fora do esperado. O rumor não é uma promessa: pode se cumprir, ser alarme falso ou virar para o outro lado. A opção vale para a sala inteira, fica gravada na partida e independe das assistências e do Modo Especialista.

---

### Alavancagem

**O que é:**  
As três taxas da [venda a descoberto e da compra com margem](/como-usar/investimentos/renda-variavel#venda-a-descoberto-e-compra-com-margem), em **Editar regras › Alavancagem**. Só o host muda, e valem para todos da sala.

**Campos:**

* **Aluguel da venda a descoberto** (padrão 3% ao ano, de 0 a 100%): o que o vendido paga sobre o valor vendido, por pregão. Com 3%, R$ 10.000 vendidos custam cerca de R$ 25 em 21 pregões
* **Ganho de quem empresta** (padrão 1% ao ano, de 0 a 100%, no máximo o aluguel): o que recebe quem empresta as ações de uma posição. Com 1%, R$ 10.000 emprestados rendem cerca de R$ 8 em 21 pregões
* **Acréscimo da compra com margem** (padrão 4 pontos ao ano, de 0 a 20): somado à Selic do dia no juro do empréstimo. Com a Selic a 10%, o empréstimo custa 14% ao ano

As taxas fazem parte do preset da partida (grupo **Alavancagem**) e ficam gravadas na simulação.

---

### Modo de jogo

**O que é:**
Como a sala compete. É uma regra da partida, e só o host muda, nas regras (**Editar regras › Modo de jogo**).

**Opções:**

* **Todos contra todos** (padrão): cada um por si, vence a melhor carteira.
* **Em equipes:** cada um opera a própria carteira, mas o placar é da equipe e vence a equipe com a melhor média dos membros.

Em equipes:

* Cada jogador escolhe a equipe no próprio card, numa lista de 10 equipes, ao lado da cor. A equipe tem cor própria (escudo e faixa), e a cor do jogador continua sendo a dele.
* Ao ligar o modo, todo mundo começa **sem equipe** e o botão **Iniciar** fica travado. O host tem **Distribuir quem falta**, que põe cada um sem equipe na equipe com menos gente.
* A partida precisa de pelo menos duas equipes. Equipes desiguais valem, com um aviso: a equipe maior não ganha por somar mais, porque o que conta é a **média**.
* O valor da equipe em cada critério de vitória é a média simples dos membros. Quem ainda não tem o valor no critério (ex.: a nota antes de 63 pregões) fica fora daquela média, e a equipe mostra "2 de 3". Se duas equipes empatam, vence a de maior patrimônio médio. Equipe de uma pessoa vale o valor dela.
* **Nome das equipes** muda só o rótulo: pelo nome da cor (Índigo, Carmim, Floresta...) ou pelo número (Equipe 1, Equipe 2...).
* Numa partida salva, quem já jogou não troca de equipe. Quem é novo, ou entra com a partida rodando, escolhe a equipe antes de entrar.
* Voltar para **Todos contra todos** apaga as equipes: nada foi jogado ainda.

---

### Tipo de partida

**O que é:**
Como a partida se decide. A partida pode terminar na data final, decidida pelo critério de vitória, ou quando alguém chega a uma meta de patrimônio. A escolha fica gravada na simulação.

#### Clássica

É o jogo de sempre: a partida vai até a **data final**, e quem vence é decidido pelo [critério de vitória](#critério-de-vitória) escolhido. Esse critério só existe na Clássica: nas outras duas modalidades a vitória vem da meta.

#### Corrida à meta

Vence quem chega primeiro a um **patrimônio-alvo**, a meta. O host escolhe a meta com atalhos de **5×, 10× e 20× o saldo inicial** (o padrão é 10×). Ex.: com saldo inicial de R$ 10.000 e meta de 10×, a meta é R$ 100.000. A meta precisa ser maior que o saldo inicial.

- A partida termina sozinha no dia em que alguém chega à meta.
- Se dois chegam no mesmo dia, vence o maior patrimônio.
- Se ninguém chega até a data final, vence quem ficou mais perto, ou seja, quem tem o maior **% da meta** (patrimônio ÷ meta). Ex.: meta de R$ 100.000 e patrimônio de R$ 62.000 dão 62%, e falta R$ 38.000.

Em equipes, conta a média do patrimônio dos membros: a equipe chega à meta quando a média chega. O aporte mensal continua valendo.

Na **topbar** aparece a trilha da corrida, com um marcador por jogador (ou um escudo por equipe) e o seu percentual. Clicar nela abre a lista. No menu, a página [Meta](./meta.md) mostra o seu progresso e a corrida de todos.

#### Viver de renda

É uma corrida à meta em que a meta é a **independência financeira**: ter um patrimônio que paga a sua despesa do ano retirando só uma fração dele por ano.

**Como a meta é calculada:** meta = 12 × despesa mensal ÷ taxa de retirada.

A **taxa de retirada** é a porcentagem do patrimônio que você tira por ano (padrão 4%, aceita de 1% a 10%). Ex.: despesa de R$ 5.000 por mês são R$ 60.000 por ano. Com taxa de 4%, a meta é R$ 1.500.000 (25× a despesa anual). Com taxa de 3%, a meta sobe para R$ 2.000.000 (cerca de 33× a despesa anual). Taxa menor deixa a meta maior e mais segura.

:::info A regra dos 4%
Ela vem do estudo **Trinity**, feito com dados dos EUA. O estudo viu que retirar 4% do patrimônio no primeiro ano, e corrigir essa retirada pela inflação nos anos seguintes, durou 30 anos na maior parte dos períodos analisados. É uma referência histórica, não uma garantia.
:::

**Sem aporte.** Nesta modalidade o host define o **salário** e a **despesa** mensais (padrão R$ 8.000 e R$ 5.000). No primeiro pregão de cada mês, o salário entra e a despesa sai; a sobra é o que dá para investir. Despesa maior que o salário é permitida, só aparece um aviso.

**Salário (opcional).** O **modo de salário** do host define quem ganha o quê:

- **Todos iguais** (padrão): todos são CLT e ganham o salário do host.
- **Profissões:** cada jogador escolhe a sua na tela de entrada ou na aba **Profissão** do botão [**Minha preparação**](#minha-preparação), e todos a veem no cartão dele na sala. A escolha fica no seu perfil e vale nas próximas salas. Quem já jogou a partida salva volta com a sua; ao adicionar um bot, o host escolhe a profissão dele ou deixa em **Sortear** (num lote, a profissão escolhida vale para todos e **Sortear para cada bot** dá uma a cada um). A meta e a despesa continuam as do host: a profissão muda só a renda e o risco. Ao trocar de profissão no meio da partida, o patrimônio travado da antiga vira caixa pela regra de saída dele: o FGTS do CLT cai inteiro, sem a multa de 40% que é só da demissão, o capital do Empreendedor é vendido inteiro com o desconto de 20% (Ex.: R$ 38.000 de capital viram R$ 30.400 no caixa) e a previdência do Aposentado é resgatada inteira com o IR regressivo do dia, enquanto a renda que ele já converteu acaba.

| Profissão | Renda por mês | O que ela sente |
| --- | --- | --- |
| CLT | 1,0× o salário | Demissão pelo desemprego; reajuste de IPCA + metade do PIB; imposto de renda das pessoas |
| Servidor | 0,95× | Nunca é demitido; no aniversário o salário sobe o IPCA mais **1% ao ano** de reajuste real, e o governo da sala soma ou tira o reajuste real dos servidores que ele aprovar (Ex.: com IPCA de 4%, o salário sobe 5% na virada do ano) |
| Empreendedor | 1,1×, corrigido pelo PIB | A renda é o lucro e sobe e cai com o PIB dos últimos 12 meses; sente o imposto de renda das empresas. Você escolhe, de 0% a 100%, quanto do lucro volta para a empresa e vira **capital da empresa**, que conta no patrimônio como patrimônio travado e rende pelo PIB: com PIB positivo o rendimento cai no caixa, com PIB negativo o capital encolhe. O capital só vira caixa vendendo 10%, 25%, 50% ou 100% dele, com desconto de 20% na venda (Ex.: vender 25% de R$ 38.000 tira R$ 9.500 do capital e põe R$ 7.600 no caixa) |
| Aposentado | 0,95× | O imprevisto de saúde custa o dobro; reajuste de IPCA + o reajuste real dos aposentados. Entra com uma **previdência** de 24 rendas do mês, que conta no patrimônio como patrimônio travado e rende o CDI menos 1% ao ano, sem IR. Dela você faz duas coisas: **converter em renda**, de R$ 0,01 até o saldo, que vira uma renda mensal para sempre pelo juro real do dia, que é (1 + SELIC) ÷ (1 + IPCA esperado) − 1 (Ex.: com SELIC de 13,76% e IPCA esperado de 5,2%, o juro real é 1,1376 ÷ 1,052 − 1 = 8,1% ao ano) e sai do saldo para não voltar, sem IR e fora do reajuste; ou **resgatar** para o caixa, com IR regressivo sobre o valor inteiro que cai com o tempo no plano: 35% até 2 anos, 30%, 25%, 20%, 15% e 10% depois de 10 anos (Ex.: resgatar R$ 20.000 com 3 anos e 4 meses no plano paga 30%, R$ 6.000 de IR, e põe R$ 14.000 no caixa) |
| Auxílio | bico de 0,5× + auxílio | O bico some no sorteio de demissão; o auxílio cresce com o gasto do governo com auxílio; sente o imposto sobre consumo. A **tarifa social** faz a despesa que você paga ser 15% menor (a meta e os imprevistos seguem pela despesa cheia). O **Pé-de-Meia** recebe todo mês do governo 20% da sobra do caixa e da renda fixa (sem as ações), até 10% da sua renda líquida; o fator do gasto do governo com auxílio, de metade ao dobro, multiplica a fração e o teto. O saldo conta no patrimônio como patrimônio travado e cai no caixa a cada 2 anos de partida, se o caixa não ficou negativo em nenhum dia do período; do contrário a liberação pula para a data seguinte. O **curso técnico**, em **Matricular** na página Profissão, dura 12 meses com a renda do bico pela metade; ao concluir você vira CLT, perde a tarifa social e o benefício, e o saldo do Pé-de-Meia cai inteiro no caixa (o mesmo vale se trocar de profissão antes). Os bots Auxílio se matriculam no primeiro mês nas partidas de 10 anos ou mais |
| Locador | 1,1×, um quinto de aluguel e o resto de salário | Começa com 3 imóveis alugados, que valem 20% da renda; os outros 80% são salário, que sobe com o IPCA (Ex.: com salário de R$ 8.000, a renda é R$ 8.800: R$ 1.760 de aluguel e R$ 7.040 de salário). O aluguel de cada imóvel é 0,5% do preço ao mês, fixado no contrato e reajustado pelo IGP-M a cada 12 meses (sem PIB). O preço dos imóveis acompanha o IVG-R. Cada imóvel pode ficar **vago** na virada do mês, com chance de 5% × (desemprego ÷ 9%) mais 1 ponto percentual por ponto de queda do PIB de 12 meses, entre 2% e 20%; o vago não paga aluguel e tem 60% de chance por mês de voltar. Nunca é demitido. Todo mês saem 3 ofertas, uma kitnet, um 2 quartos e uma casa, no preço do dia com variação de até 10%; **comprar** e **vender** custam 5% (ITBI e corretagem) e a venda conclui em 1 mês, com o imóvel rendendo até lá. Sem imóvel alugado a renda é só o salário; imposto de renda das pessoas. Só aparece em sala que começa em março de 2001 ou depois, quando o IVG-R começa (Ex.: aluguel de R$ 800 num imóvel de R$ 160.000 é 0,5% do preço, e 12 meses de aluguel sobre o valor dão 6% ao ano, contra o CDI) |
| Exportador | 1,05×, corrigido pelo dólar | A renda sobe e cai com a variação do dólar em 12 meses (de metade ao dobro); nunca é demitido; sente o imposto de renda das empresas |
| Bancário | 1,1×, corrigido pela SELIC | A renda sobe quando a SELIC passa de 12% ao ano e cai quando fica abaixo (de metade ao dobro); demissão pelo desemprego. Todo mês ganha um CDB da casa de 1, 2 e 3 anos, só dele, a juro prefixado 1 ponto acima do Tesouro prefixado do mesmo prazo (Ex.: com a SELIC em 12%, o Tesouro de 3 anos paga 11,45% e o CDB da casa paga 12,45%); sem liquidez diária, com limite de 1 salário líquido por CDB, e a oferta some do catálogo no fim do mês |
| Autônomo | 1,4× | O sorteio de demissão vira um mês sem cliente; a renda é o preço por atendimento vezes os clientes do mês: você muda o preço uma vez por mês contra a referência do mercado, que sobe com o IPCA, e o preço parado perde para a inflação. Só existe com a correção pela inflação ligada |
| Corretor | 1,05× de parte fixa, mais a comissão | Nunca é demitido. A **comissão** é 0,05% de tudo que a sala negociou no mês (compras e vendas de ações, FIIs, ETFs e BDRs, de jogadores e bots), dividido em partes iguais entre os Corretores da sala, e no máximo igual à parte fixa (a renda chega a 2,1×). A comissão do mês que fechou entra com o salário do mês seguinte, com o imposto de renda das pessoas (Ex.: a sala negociou R$ 20.000.000 em abril e há 4 Corretores: cada um recebe 0,05% × R$ 20.000.000 ÷ 4 = R$ 2.500 em maio). No 5º dia útil de cada mês a casa manda o **relatório**, visto só pelos Corretores: de 3 a 5 ações, cada uma com compra ou venda, preço-alvo e prazo de 1 a 3 meses. A casa acerta cerca de 62% das recomendações, mais que o acaso (50%), mas erra; o placar conta só as de prazo vencido. As ações do relatório ganham um selo na Renda variável |
| Administrador | 1× do setor, com a experiência | Começa no setor CLT e leva a renda, o imposto e a demissão do setor onde trabalha (CLT, Empreendedor, Exportador, Bancário, Autônomo ou Corretor), sem a mecânica dele. A **experiência** em cada setor sobe em 12 meses e não se perde ao sair: o júnior leva 0,85× a renda do setor, e o sênior, 1,00×. **Trocar de setor** leva 1 mês, com a renda pela metade. O **concurso para Servidor** tem edital em abril e outubro (e em julho, se o gasto do governo está acima do normal): são 6 meses de estudo com a renda 20% menor e 18% de chance de aprovação; aprovado, vira Servidor (Ex.: júnior num setor de R$ 6.000 leva R$ 5.100; com 12 meses, R$ 6.000) |
| Herdeiro | sem renda de trabalho | Começa com o capital da sala mais uma herança; a despesa sai do patrimônio; nunca é demitido |
| Recém-formado | de 0,85× a 1,3× em 10 anos | Começa sem capital; a chance de demissão é o dobro da do CLT no começo e cai até a dele em 10 anos. Sobe a **escada acadêmica**, um degrau por vez: especialização (1 ano, trabalha junto e paga mensalidade de 10% da renda base, fim da carreira em 1,6×), mestrado (2 anos, bolsa de 35% da renda base no lugar do salário, 2,2×) e doutorado (4 anos, bolsa de 50%, 3,0×). A bolsa não paga imposto de renda e não tem demissão; matricular com o desemprego acima do neutro dá mensalidade 30% menor e bolsa 20% maior até o fim do degrau. Ao concluir, o salário sobe em linha reta até o múltiplo novo, sem salto (Ex.: renda base de R$ 3.000 e doutorado concluído → o salário caminha até R$ 9.000). **Mora com os pais** nos 3 primeiros anos de carreira, ou até sair de casa (sem volta): a despesa paga fica 40% menor (Ex.: R$ 1.600 viram R$ 960) |
| Comissionado | 1,5× com o partido no governo, 0,6× fora | Só com o Governo & Política. Ao escolher, você indica um partido (do computador ou fundado na sala); a renda é 1,5× enquanto ele está na presidência ou na base do governo e 0,6× fora (Ex.: com salário de R$ 8.000, R$ 12.000 com o partido no governo e R$ 4.800 fora). A troca de governo vale a partir do mês seguinte. Bots não são Comissionados |
| Banqueiro de ofertas | 1,05× + 1% das captações | Só com as Gestoras. Ganha 1% de toda oferta pública e emissão de cotas da sala, descontado do que a gestora capta (Ex.: uma oferta de R$ 100 mil paga R$ 1 mil ao Banqueiro e deixa R$ 99 mil no caixa da gestora); com vários Banqueiros, o 1% é dividido em partes iguais. Demissão pelo desemprego |

**Variáveis de mercado.** A renda das profissões novas segue o dado da partida de cada dia. O fator que multiplica a renda é 1 + sensibilidade × (valor − neutro), limitado entre o piso e o teto. Ex.: o Bancário, com a SELIC em 16% ao ano, tem fator 1 + 4 × (16% − 12%) = 1,16, e a renda de R$ 8.800 vira R$ 10.208. O Exportador usa a variação do dólar em 12 meses, com neutro em 0%.

**Herdeiro.** A herança é o valor presente dos salários que faltam até o fim da partida, a uma taxa que depende da sala: **4,8% ao ano** com a correção pela inflação (o salário sobe com o IPCA, então o patrimônio só precisa render juro real) e **10% ao ano** sem ela (o salário fica parado e o patrimônio rende perto do CDI). Ex.: com salário de R$ 8.000 e uma partida de 10 anos, a herança é de cerca de R$ 749 mil com a correção e de cerca de R$ 590 mil sem ela, somada ao capital da sala. Quem entra com a partida rodando recebe a herança só pelos anos que faltam.

**Meta mínima.** Com um Herdeiro na sala, jogador ou bot, a meta precisa passar do capital com que ele começa; abaixo disso ele venceria no primeiro dia. Ex.: se o Herdeiro começa com R$ 1.580.000 e a despesa de R$ 5.000 com taxa de retirada de 5% dá uma meta de R$ 1.200.000, o lobby avisa **Meta mínima de R$ 1.580.000 por causa do Herdeiro**, sugere subir a despesa para R$ 6.600 ou baixar a taxa de retirada para 3,7%, e o botão de iniciar fica travado até a meta passar. Sem Herdeiro, a meta só precisa passar do saldo inicial. O servidor confere a mesma regra ao iniciar a partida, e ela vale para a sala toda: se o Herdeiro entra depois, a meta é conferida de novo.

**Autônomo e a correção pela inflação.** Sem a correção pela inflação nas regras, o Autônomo não aparece para escolha nem é sorteado para os bots, e quem estava com ele volta a ser CLT.

Ex.: salário do host de R$ 8.000 e Servidor: a renda é R$ 7.600 por mês. O sorteio de imprevistos é um só para a partida, então o mesmo dia que demite o CLT tira o bico do Auxílio; o Servidor, o Empreendedor, o Aposentado e o Locador ignoram essa perda. O cartão de Vida financeira mostra a profissão e o que ela sente agora.

**Imprevistos.** Eles são sorteados iguais para todos os jogadores, nos mesmos dias. A frequência define quantos imprevistos caem em cada ano:

| Frequência | Quantos por ano |
| --- | --- |
| Nenhum | 0 |
| Raros | 1 |
| Normais (padrão) | 3 |
| Frequentes | 6 |

O catálogo tem 21 tipos, em três famílias:

- **Despesas (12 tipos):** conserto do carro, despesa de saúde, conserto da casa, eletrodoméstico queimado, celular quebrado, multa de trânsito, veterinário, dentista de urgência, golpe no cartão, viagem de emergência, rateio extra do condomínio e ajuda a um parente. Tiram do caixa de 0,25× a 2× a despesa mensal. Ex.: com despesa de R$ 5.000, a multa tira R$ 1.250 e a saúde, R$ 10.000.
- **Renda e emprego (2 tipos):** a **demissão**, em que o salário do mês seguinte não entra, e o **revés da profissão**, que tira 1× a despesa mensal com o nome da sua profissão (máquina quebrada para o Empreendedor, reforma entre inquilinos para o Locador, curso pago do bolso para o CLT). A chance da demissão segue o desemprego da partida: com o desemprego no neutro (9%), é a de sempre; com 18%, é o dobro; com 4,5%, a metade. Ex.: com imprevistos normais e desemprego de 18%, a demissão chega o dobro de vezes que com 9%.
- **Eventos bons (7 tipos):** restituição do imposto de renda, bônus do trabalho, prêmio de sorteio, herança pequena, venda de um bem usado, presente de família e a **boa fase da profissão**. Põem dinheiro no caixa de cada jogador, de 0,5× a 3× a despesa mensal. O bônus e a boa fase têm o texto da profissão (PLR para o CLT, gratificação para o Servidor, cliente que pagou adiantado para o Empreendedor, 13º adiantado para o Aposentado, bico extra para o Auxílio, reajuste do aluguel para o Locador, bônus por metas de gestão para o Administrador). Com tudo em Normal, 1 em cada 4 imprevistos é bom.

O sorteio é um só para a partida: o mesmo dia traz o mesmo tipo para todos, e cada jogador lê o texto da própria profissão. Cada imprevisto aparece num aviso na tela, e o bom aparece em verde.

**Tipos de imprevisto.** O host regula os imprevistos no lobby, por família:

- A **frequência da família** é Desligado, Raro, Normal ou Frequente. Raro sorteia metade das vezes do Normal e Frequente, o dobro. Ex.: com os eventos bons em Frequente, eles caem o dobro de vezes, e as despesas seguem como estavam.
- O valor de cada tipo é em despesas mensais, de 0 a 24. Ex.: com despesa de R$ 5.000 e conserto em 2, cada conserto tira R$ 10.000 do caixa de cada jogador.
- Cada tipo liga e desliga. Tipo desligado não é sorteado, e a frequência por ano continua a mesma: os imprevistos que sobram ficam mais frequentes.
- O lobby não cria tipos novos. Uma partida salva com tipo próprio continua abrindo e jogando, e esse tipo aparece na família do efeito dele.

A lista e as frequências valem para a partida salva e entram no preset, no grupo de regras de vida.

**Caixa negativo.** Se o caixa ficar no negativo, ele cai no **cheque especial**: juros cobrados a cada pregão até o caixa voltar ao positivo. O juro mensal é a **SELIC** da partida (a taxa básica de juros) mais um adicional fixo de 7 pontos; na SELIC média da história, dá cerca de 8% ao mês. Ex.: com a SELIC em 1% ao mês, o cheque especial cobra uns 8% ao mês, e R$ 1.000 no vermelho custam cerca de R$ 80 em juros; com a SELIC em 2%, são uns 9%. Para sair, venda ou resgate algo.

**Correção pelo IPCA (opcional).** O IPCA é o índice oficial de inflação: mede a alta média dos preços para o consumidor. Quando a correção está ligada, uma vez por ano, no aniversário da partida, salário e despesa sobem pela inflação dos 12 meses anteriores, como um reajuste, e a meta sobe junto. O salário ainda ganha metade do crescimento do **PIB** (a soma de tudo que o país produz) nos 12 meses, quando ele é positivo; na recessão, só a inflação. Ex.: inflação de 5% e PIB de 3% fazem o salário de R$ 8.000 virar R$ 8.520 (alta de 6,5%), e a despesa de R$ 5.000 virar R$ 5.250. Desligada, tudo fica nos reais do início.

**Imposto de renda das pessoas.** Se o governo da partida muda a alíquota do IR das pessoas contra a referência de 15%, o salário que cai no caixa muda na mesma proporção. Ex.: alíquota de 20% (5 pontos acima) desconta 5% do salário, e R$ 8.000 viram R$ 7.600; alíquota de 10% soma 5%, e viram R$ 8.400.

**Retorno.** Salário, despesa e imprevistos contam como dinheiro que você colocou ou tirou (o **capital aportado**), e não como ganho ou perda dos investimentos. Já os juros do cheque especial contam como perda.

**A página [Meta](./meta.md)** mostra:

- **Vida financeira:** salário, despesa e sobra do mês, e a **reserva de emergência**, que é quantos meses de despesa o seu caixa cobre. Ex.: despesa de R$ 5.000 e caixa de R$ 15.000 dão uma reserva de 3 meses. Zero é ruim, 3 é razoável e 6 ou mais é confortável.
- **Histórico:** imprevistos, demissões (com o desemprego do dia), entrada e saída do cheque especial, os juros de cada mês e cada mudança de salário, despesa, imposto e juro do cheque especial com a origem na economia da partida, com a data na partida e o seu caixa depois de cada evento. Dá para filtrar por tipo.

#### Política

Tipo da expansão [Governo & Política](./governo.md), disponível só com ela ligada na aba **Expansões**. Os jogadores se organizam em partidos e disputam eleições; vence o partido com mais [capital político](./governo.md#o-capital-político) (pontos de cadeiras, presidência e promessas cumpridas), então o critério de vitória não se aplica e o modo de jogo fica individual.

#### Aquisição hostil

Tipo da expansão [Gestoras](./gestoras.md), disponível só com ela ligada na aba **Expansões**: ao escolher o tipo, a chave da expansão fica ligada e travada até você escolher outro. Todos começam com a carteira dentro da própria gestora, e quem perde para a [assembleia](./gestoras.md#troca-de-gestor-pela-assembleia) a gestora que fundou sai da partida e passa a assistir. Vence o **último jogador de pé**; se a data final chegar com mais de um de pé, vence o maior patrimônio. O critério de vitória não se aplica e o modo de jogo é individual (em equipes o tipo fica desabilitado). Se um bot estiver na frente na data final, ninguém vence; se só um humano ficou de pé, ele vence.

Embaixo do tipo aparecem duas regras:

- **Carência:** quantos meses a partida espera antes de aceitar uma assembleia de troca de gestor. Ex.: com início em 01/01 e carência de 12 meses, a primeira assembleia abre em 01/01 do ano seguinte.
- **Mínimo de cotas no mercado:** a fatia que os gestores, somados, não podem passar. Ex.: com 50%, o gestor de 1.000 cotas fica com até 500; se tinha 800, as 300 a mais vão à venda.

---

### Critério de vitória

**O que é:**
O que decide quem vence a partida [Clássica](#clássica). Ordena o ranking durante a partida e o pódio do fechamento. Na Corrida à meta e no Viver de renda o campo some: quem vence é quem chega à meta. Na Política e na Aquisição hostil ele também some.

**Opções:**

* **Nota geral** (padrão): retorno, risco, consistência e eficiência num número só (ver [Como a nota é calculada](./estatisticas#como-a-nota-é-calculada)). Quem ainda não tem nota, nos primeiros 63 pregões, fica atrás
* **Rentabilidade:** o maior retorno sobre o capital aportado, sem olhar o risco
* **Patrimônio final:** o maior patrimônio no último dia. Com aportes iguais para todos, dá o mesmo resultado que a rentabilidade
* **Índice de Sharpe:** o maior retorno acima do CDI por unidade de oscilação. Premia ganhar sem sobressaltos

Em todos, o retorno desempata. O critério fica gravado na simulação.

---

### Assistências (Modo Especialista)

**O que é:**
Ajudas da interface que já dão a resposta. Ligar o **Modo Especialista** esconde todas e obriga o jogador a fazer as próprias contas. É uma regra da partida: só o host muda, vale para todos da sala, e a pausa e a visão dos outros jogadores seguem como no modo normal.

**Opções** (em **Editar regras › Assistências**):

* **Modo Especialista:** o interruptor esconde todas as ajudas de uma vez. Em **Ajustar uma a uma**, cada ajuda tem o próprio interruptor; com só parte delas escondida, o modo aparece como **Personalizado**
* **Esconder taxa equivalente:** some a coluna e o card **Equivale hoje** (a taxa por ano de cada título, já combinada com CDI e IPCA do dia). A lista de [Renda fixa](./investimentos/renda-fixa) passa a ser ordenada por vencimento
* **Esconder projeção no vencimento:** some o bloco **Quanto R$ X viram no vencimento** e o **Resgate líquido** da boleta de investimento. Ficam a rentabilidade, o vencimento, o IR e a tabela de IR por prazo
* **Esconder dicas de análise técnica:** somem os [padrões de vela](./investimentos/analise-tecnica#padrões-de-vela) e as legendas dos indicadores. O [desafio da vela](#desafio-da-vela) do lobby não é ajuda de partida e continua disponível. Ficam o gráfico, os indicadores e o Resumo técnico

Durante a partida, o menu lateral mostra o selo **Especialista** sob o nome da partida. Os números escondidos não saem do servidor, então abrir as ferramentas do navegador não os revela. As ajudas ficam gravadas na simulação, que é retomada com a mesma configuração.

---

### Presets de partida

**O que é:**
Um preset guarda as regras da partida com um nome, para carregar de novo com um clique em vez de remontar tudo. Fica no topo de **Editar regras**, no seletor **Preset**. Só o host escolhe e salva presets; os outros jogadores veem o nome do preset da sala (com o selo **modificado** quando o host mexeu depois).

**Prontos** (vêm com o app, não se renomeiam nem se apagam):

* **Iniciante:** 5 anos, R$ 10 mil de saldo e R$ 500 por mês, vence o maior patrimônio
* **Clássico:** 15 anos, R$ 100 mil de saldo e R$ 1.000 por mês, vence a maior nota geral
* **Realista:** 25 anos, **Viver de renda**, impacto de preço ligado e Modo Especialista

**Como usar:**

* **Carregar:** escolher um preset aplica as regras na hora, para todos da sala, sem confirmação
* **Salvar como preset:** dá um nome (até 60 letras, sem repetir) às regras de agora. O diálogo mostra o que entra antes de salvar
* **Modificado:** mexeu em alguma regra depois de carregar? O seletor mostra **modificado** e a lista do que mudou. Num preset seu, **Salvar alterações** grava por cima; **Salvar como novo** cria outro. Nos prontos, só **Salvar como novo**
* **Renomear ou apagar meus presets…** fica no fim da lista do seletor. Apagar um preset não muda nenhuma partida já criada

**O que entra no preset:** período (as datas, não a duração), saldo e aporte, modo de jogo (inclusive o modo em equipes), tipo de partida e suas regras, quem vence, assistências, impacto de preço e rumores. **Não entram** o nome da partida (gerado a cada uma), quem está em cada equipe e o futuro gerado, que continua na Central de dados.

Com uma partida salva selecionada, o seletor fica desabilitado (as regras dela não mudam), mas **Salvar como preset** continua disponível.

---

### Cenários históricos

**O que é:**
Um cenário é uma partida montada sobre um momento real do mercado brasileiro, com texto de abertura, regras fixas e medalhas de bronze, prata e ouro. Fica logo abaixo do seletor de presets em **Editar regras**, no seletor **Cenário**. Todos os cenários estão liberados e aparecem do mais fácil para o mais difícil, cada um com a melhor medalha que você já conquistou nele. Não há campanha.

**Os cenários:**

* **Crise de 2008:** de setembro de 2008 a dezembro de 2010, com R$ 100 mil
* **Pandemia:** de janeiro de 2020 a dezembro de 2021, com R$ 100 mil
* **Juros nas alturas:** de 2015 a 2016, com a SELIC a 14,25% ao ano e R$ 50 mil

Nos três não há aporte mensal, a partida é **Clássica** pelo maior patrimônio e ficam desligados o impacto de preço, os rumores e as expansões.

**Regras fixas:** ao escolher um cenário, só o nome da partida e as **Assistências** continuam editáveis; o resto aparece desabilitado e o servidor recusa outra combinação. O número de jogadores e de bots é livre. **Sair do cenário** destrava as regras, que ficam como estavam; carregar um preset também sai do cenário.

**Medalhas:** são um desafio de cada jogador, por cima da partida, que continua vencida pelo ranking. Cada degrau pede uma ou mais condições, todas cumpridas no fim:

* **Patrimônio acima de um valor**
* **Bater o CDI:** o retorno da sua cota acima do CDI acumulado no período
* **Queda máxima de até um percentual:** a maior queda do patrimônio desde o pico. Ela nunca vem sozinha, porque ficar parado no caixa a cumpriria: o degrau que a usa pede também uma condição de ganho

A partida abre com o texto do cenário e as medalhas à vista. No fim, a medalha de cada jogador aparece ao lado da posição no ranking, e a melhor de cada um fica guardada (uma medalha menor nunca apaga uma maior). Os bots não ganham medalha.

---

### Minha preparação

O botão **Minha preparação**, no topo do lobby, abre o que você deixa pronto antes de a partida começar. Ele mostra a sua profissão e o seu partido e conta os convites de vice sem resposta. Tudo é salvo sozinho, um instante depois de você mexer: o rodapé diz **Salvando…** e depois **Salvo automaticamente**, e se algo falhar aparece **Tentar de novo**. Não há botão Salvar.

* **Profissão** (com as profissões ligadas nas regras): a grade mostra as quinze profissões (treze sem as expansões e doze sem a correção pela inflação, que esconde o Autônomo; o Comissionado só aparece com o Governo & Política e o Banqueiro de ofertas só com as Gestoras), com a renda de cada uma em reais por mês (Ex.: com salário de R$ 8.000, o Servidor, a **0,95× o salário**, recebe R$ 7.600), o que ela ganha e perde em relação às outras e as etiquetas **Afetado por**, que mostram numa tabela como cada coisa mexe na renda. Só aparece o que vale nas regras da sala: sem o Governo, saem os impostos e os aumentos de servidores e aposentados. Clicar escolhe e salva na hora. Com as profissões desligadas, a aba fica desabilitada com a etiqueta **desligada nas regras**; com uma partida salva selecionada, quem já jogou volta com a sua e a escolha fica travada

Com a expansão [Governo & Política](./governo.md) ligada numa partida nova, a aba **Partido** diz o que você faz no começo da partida, sem precisar estar com o relógio andando:

* **Fundar o meu partido** usa o **Meu partido**, que fica salvo no seu perfil: nome, sigla, cor e as 3 bandeiras. O partido é salvo sozinho e reaproveitado em toda partida nova. Aqui também se escolhem o **candidato** (você ou alguém que entrou no seu partido) e o **vice**; a chapa é gravada sozinha, e o convite do vice sai pelo botão **Convidar** (com o estado aguardando, aceito ou recusado e **Retirar convite**)
* **Entrar no partido de outro** lista os partidos que outros jogadores já prepararam; você se filia a ele no 1º dia da partida
* **Nada por enquanto** deixa tudo como hoje: você decide dentro da partida

Quem foi convidado para vice vê **"X te convidou para vice"** com **Aceitar** e **Recusar**, um aviso para cada convite: dá para receber de várias chapas, e aceitar um recusa os outros. O vice vale só para aquela partida e não fica no perfil.

O fundador também pode propor uma [federação](./governo.md#federações) a outro fundador da sala, escolhendo o partido, o candidato da chapa e o nome. O outro fundador vê **"X propõe federação"** com **Aceitar** e **Recusar**: cada fundador envia uma proposta por vez, mas pode receber várias, e aceitar uma recusa as outras. Os dois podem desfazer antes da partida começar. A federação combinada vale no 1º dia da partida.

Os partidos e as filiações valem no 1º dia da partida, com contribuição zero (dá para ajustar depois, como sempre); a chapa e o vice entram quando a campanha abre. Quem não estiver na sala quando a partida começar não tem a preparação aplicada, e bots não têm preparação.

Se dois partidos preparados repetem **sigla, nome ou cor**, ou usam a sigla ou o nome de um partido do computador, a preparação avisa na hora e o **Iniciar** do host fica bloqueado até alguém trocar. Com uma partida salva selecionada, ou com a expansão desligada, a aba **Partido** fica travada e mostra o motivo.

---

### Simulações salvas

O card **Simulações salvas** lista as partidas salvas. Na sala, o host também tem **Escolher partida salva** (e **Trocar partida**, depois de escolher uma). Em cada partida da lista:

* **Resultado** abre a tela de fechamento daquela partida, com o pódio e as estatísticas. Qualquer jogador pode abrir
* **Selecionar** escolhe a partida para continuar, e depois **Continuar** retoma de onde parou. Só o host pode fazer isso. Se a sala não tem vaga para todos os jogadores da partida, o botão vira **Indisponível**

---

### Correlação entre ativos

O card **Correlação entre ativos** mede o quanto os ativos importados andam juntos, em qualquer período com dado. Ver [Correlação entre Ativos](./correlacao).

---

### Comparar simulações

O card **Comparar simulações** põe partidas lado a lado, com o mesmo relatório das [Estatísticas](./estatisticas).

---

### Central de dados

O card **Central de dados** importa ações e atualiza os indicadores. Ver [Importação de Ativos](./importacao-ativos).

---

### Desafio da vela

Um minijogo de **sobe ou desce?** para jogar com a sala enquanto a partida não começa. O cartão **Desafio da vela**, entre o cabeçalho e as colunas, deixa qualquer jogador **Começar**; os outros recebem o convite **Entrar** (ou **Agora não**).

- **A pergunta:** um recorte de 30 velas de um ativo e uma época sorteados da base, que termina num padrão de vela com lado (o doji fica fora). Ativo, data e escala de preço ficam escondidos: o eixo mostra quanto o preço andou, em %, desde a primeira vela. Passar o mouse no nome do padrão abre o desenho, o que ele significa e quantas vezes acertou na base.
- **A rodada:** 10 perguntas, cada uma aberta por uns 8 segundos. Dá para trocar a resposta até fechar, com os botões **▲ Sobe** e **▼ Desce** ou as teclas ↑ e ↓. Durante a pergunta o placar só mostra quem já respondeu; ao fechar, as 5 velas seguintes entram no gráfico, o resultado aparece em palavras, o ativo e a data são revelados e cada voto surge no placar.
- **Pontos:** 1 por acerto. Preço igual ao do padrão anula a pergunta, que não conta entre as 10. Quem não responde não perde ponto, mas a pergunta conta no total dele. No fim, o pódio, a tabela com o acerto de cada pergunta e as vitórias da sala; empate divide a vitória. **Jogar de novo** vale para qualquer um.
- **Entrar no meio:** quem chega com a pergunta aberta assiste e joga a partir da próxima.
- **Minimizar:** a janela recolhe num cartão no canto, onde ainda dá para responder. O host precisa minimizá-la para configurar a partida.
- **Sozinho na sala:** o desafio vira treino, com a sequência de acertos e o recorde.
- **Iniciar a partida:** com um desafio rolando, o host vê um aviso ao lado do botão. Iniciar mesmo assim encerra a rodada sem vencedor, e os acertos já feitos contam para as conquistas.

---

### Conquistas

O botão **Conquistas** do cabeçalho abre a lista de [Conquistas](./conquistas), com o total já desbloqueado. **Primeira leitura** (1 acerto) e **Leitor de velas** (10 acertos) contam os acertos do desafio da vela, somando todas as rodadas do lobby e as respostas que você já tinha gravadas em partidas.

---

### Link Compartilhável

**O que é:**  
O cabeçalho do lobby, em **Convide pelo link**, mostra o endereço da sala para compartilhar com outros jogadores.

**Características:**

* Exibe o endereço da rede local (`http://seu-ip:8000`)
* Pode ser copiado com o botão **Copiar**
* Veja mais em [Link Copiável na Interface](/como-usar/multiplayer#link-copiável-na-interface)
