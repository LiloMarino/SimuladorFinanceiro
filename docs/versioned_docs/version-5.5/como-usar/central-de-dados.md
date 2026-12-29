---
description: A Central de dados guarda os preços e os indicadores que as partidas usam; aqui você importa ativos, atualiza as séries e gera o futuro.
---

# Central de dados

A **Central de dados** é a tela onde você importa ações e outros ativos e acompanha quais séries estão guardadas no banco. Ela é aberta pelo botão **Central de dados** no lobby e só abre **fora de uma partida**: durante uma partida, o sistema leva você de volta para a tela principal.

Importar, apagar, classificar e gerar dados futuros é do host e dos [jogadores promovidos](./lobby.md#quem-pode-o-quê). Os outros abrem a tela e consultam a base, com os botões travados.

![A Central de dados, com as abas de indicadores e de ativos](/demo/screens/import-assets.png)

O simulador usa **dados históricos OHLCV** de cada ativo, que são cinco números por dia: **Open** (abertura), **High** (máxima), **Low** (mínima), **Close** (fechamento) e **Volume** (quantidade negociada no dia). É com eles que a partida reproduz o movimento do mercado.

## A tela

A tela tem o resumo da base no topo (os cartões **Período com dado real pra todos**, **Na base**, **Futuro gerado** e **Precisam de atenção**) e, abaixo dele, duas abas: **Indicadores e expectativas**, com as séries do mercado e da economia, e **Ativos**, com as ações, FIIs, ETFs, BDRs, cotas e criptos importados. A aba **Ativos** traz ao lado o painel **Adicionar ativo** (veja [Métodos de importação](#métodos-de-importação)) e a legenda da barra. Cada aba mostra a quantidade de séries, e a aba **Ativos** avisa quantas pedem atenção.

Nas duas abas a barra de cada série usa a mesma régua de tempo, de 1980 até 20 anos depois de hoje, então dá para comparar quais séries cobrem mais anos. O trecho com dado real aparece em uma cor, a linha vertical marca hoje, e o que vem depois do último dado real depende da série:

- **Futuro gerado** é o trecho montado pelo gerador, em outra cor. A partida o usa como o dado real, e só repete o último valor depois que ele acaba. O aviso de dado que acaba antes do fim, no lobby, conta até esse ponto.
- **Sem futuro gerado ainda: repete o último valor** aparece listrado: a partida repete o último valor da série (veja [Gerar dados futuros](#gerar-dados-futuros)).
- **Calculado na partida** vale para o PIB, o desemprego e a PTAX: elas não recebem futuro gravado, e a partida as calcula mês a mês a partir da Selic, da inflação e da bolsa.
- As séries do Focus terminam na última pesquisa, sem nada depois.

Passe o mouse sobre a barra para ver as datas e o que a partida faz depois do último dado.

## Aba Indicadores e expectativas

A aba tem três grupos, cada um com a regra do que a partida faz depois do último dado: **Indicadores do mercado** (CDI, Selic, IPCA e Ibovespa), **Economia do país e do exterior** (crescimento do PIB, desemprego, PTAX, juro americano e os índices de imóveis, aluguel e poupança) e **Expectativas do mercado** (as quatro séries do Focus). O botão **Atualizar todas** baixa tudo de uma vez.

Cada linha mostra o nome da série, com o código e uma frase curta sobre o que ela é, as datas do primeiro e do último dado real, a barra de tempo e a **situação**: **Em dia**, **Sem dado** (nunca foi baixada) ou **Atualizando…** enquanto a série é buscada na fonte. O botão **Atualizar** da linha busca a série na hora.

O Focus vem do Banco Central e não ganha futuro gerado: a barra termina na última pesquisa. Se a última pesquisa tem até 30 dias, a partida a usa; se é mais antiga, a partida usa a Selic da história como o que o mercado espera. Entre as séries da economia, o juro americano (Fed Funds) e os três índices de imóveis, aluguel e poupança ganham futuro gerado.

## Aba Ativos

O filtro **Todas** / **Precisam de atenção** deixa só os ativos que pedem uma olhada: sem dado real, desatualizados ou sem setor. Cada linha traz:

- O código e o nome do ativo, com dois selos: a **classe** (Ação, FII, ETF, BDR, Cripto ou Cota) e a **origem** (**Nacional**, com a bandeira do Brasil, ou **Internacional**, com a dos Estados Unidos). Clicar num selo abre um menu, e a troca vale na hora (veja [Origem do ativo](#origem-do-ativo)).
- O **setor** e o **segmento** da ação. Um ativo sem setor mostra o botão **Classificar** (veja [Setor e segmento das ações](#setor-e-segmento-das-ações)).
- As datas do dado real, a barra e, embaixo dela, o que acontece depois do último preço: **Depois: repete o último preço** ou **Futuro gerado até** a data.
- A **situação**: **Em dia**, **Parou em** com a data do último preço, **Sem dado**, **Sem setor** ou **Atualizando…**.
- Os botões **Atualizar** e **Apagar**, sempre à direita. O **Atualizar** ganha destaque quando o ativo parou.

A lixeira remove o ativo da base com os preços, o perfil e a classificação, depois de uma confirmação, e é a saída para um ativo importado com dado errado. Um ativo negociado em alguma partida salva não pode ser apagado: a Central avisa em quantas partidas ele aparece, e é preciso excluir essas partidas no lobby antes. Depois de apagar, o futuro gerado passa a pedir recálculo.

Acima da lista ficam os botões **Corrigir erros de dado** e **Atualizar desatualizadas**.

## Origem do ativo

Todo ativo é **Nacional** ou **Internacional**. Na importação, o ativo cotado em dólar (`AAPL`, `BTC-USD`) ou da classe BDR nasce Internacional, e o resto nasce Nacional. O Yahoo Finance não separa um ETF de índice de fora (`IVVB11`, que replica o S&P 500) de um de índice daqui (`BOVA11`), então a Central deixa trocar: o selo de origem da linha abre um menu com a bandeira de cada lado, e a escolha vale na hora. Uma origem escolhida à mão não é trocada nas próximas atualizações do ativo.

Sem a expansão Governo, a origem não muda nada nos preços: eles são os da história. Com ela, o ativo internacional anda só com o dólar da partida e o nacional com a bolsa daqui (veja [A economia interligada](../como-funciona/governo-medidas-e-economia.md)). Na listagem de [Renda variável](./renda-variavel.md), a bandeira aparece ao lado do código e um filtro separa os dois grupos.

## Setor e segmento das ações

Cada ação pertence a um **setor** (por exemplo, Financeiro) e, dentro dele, a um **segmento** (por exemplo, Bancos). A carteira mostra quanto da renda variável está em cada setor, e as estatísticas comparam os setores entre os jogadores.

Ao importar uma ação pelo Yahoo Finance, ou ao atualizar uma que ainda não tem classificação, o setor e a indústria que o Yahoo informa viram a sugestão. O setor chega traduzido para os nomes da B3 (*Financial Services* vira Financeiro); o segmento chega como o Yahoo escreve (*Banks - Regional*). Uma classificação feita à mão não é trocada pela sugestão nas próximas atualizações.

Para editar, use o botão **Classificar** (numa ação ainda sem setor) ou clique no setor e segmento da linha, e a edição abre ali mesmo. Escolha um setor e, se quiser, um segmento da lista, ou digite nomes novos, e use **Salvar**. **Tirar classificação** deixa a ação como "Sem setor", e **Cancelar** fecha sem mudar nada.

A mesma edição tem o campo **Controle**, que marca a empresa como estatal. Ele mostra "Sem participação estatal" ou "Estatal · 51%", e abre o painel **Empresa estatal**: o governo da partida passa a ser dono dessa fatia da empresa, que paga dividendo ao Tesouro e, com a alavanca, deixa o presidente segurar o preço dela (veja [Governo](./governo.md)). O painel pede a **Fatia do governo (%)** (51 por padrão), as **Ações da empresa** e a **Alavanca do preço**, que pode ser Combustíveis, Energia ou Banco. Sem alavanca, a estatal paga dividendo mas não tem preço a segurar. **Tirar marcação** desfaz a marca, e **Salvar** grava.

Em **Ações da empresa** vai a quantidade de hoje. Cada pregão da partida usa a quantidade daquele dia, desfazendo os [desdobramentos](#preço-bruto-desdobramentos-e-dividendos) que vieram depois dele, porque o preço e o dividendo de cada dia são os daquela época. Ex.: uma empresa com 1.000 ações hoje, que fez um 2 para 1 em junho, tinha 500 em maio. Com 50% do governo, a fatia é de 250 ações a R$ 20,00 na véspera e de 500 ações a R$ 10,00 no dia do desdobramento: R$ 5.000,00 nos dois. O Tesouro recebe o dividendo sobre a quantidade do dia, e a oferta de privatização vende a fatia do dia do fechamento. A reserva feita na oferta antes do desdobramento é convertida: 100 ações a R$ 20,00 viram 200 a R$ 10,00, e o gasto segue R$ 2.000,00.

## Indicadores econômicos

O **CDI** é a taxa de juros dos empréstimos entre bancos, publicada por dia, e serve de base para muitos CDBs. Um CDI de 0,0551% em um dia quer dizer que R$ 1.000 viram R$ 1.000,55 na noite. A **Selic** é a taxa básica de juros da economia, definida pelo Banco Central e também publicada por dia. O **IPCA** é a inflação oficial, medida por mês: um IPCA de 0,5% no mês significa que os preços subiram 0,5% naquele mês. O **Ibovespa** é o índice das ações mais negociadas da B3, a bolsa brasileira: de 100.000 para 101.000 pontos é uma alta de 1%.

A economia do país aparece num grupo próprio.

A **PTAX** é a cotação oficial do dólar em reais, publicada pelo Banco Central por dia útil, desde 1º de julho de 1994 (o nascimento do real). PTAX de 5,50 quer dizer que US$ 1 custa R$ 5,50. Ela converte para real o preço dos ativos cotados em dólar (veja [Yahoo Finance](#1-yahoo-finance-yfinance)) e é a história do dólar da partida. Depois do último dado real a partida a calcula mês a mês pela paridade do poder de compra: o dólar sobe pela diferença entre o IPCA da história e os 2,5% ao ano de inflação dos Estados Unidos. Com IPCA de 6%, o dólar sobe uns 3,5% ao ano, e R$ 5,00 viram R$ 5,17 em um ano. Como o crescimento do PIB e o desemprego, ela não tem futuro gerado.

O **Fed Funds** é o juro básico dos Estados Unidos, o que a [conta em dólar](./renda-fixa.md) rende, publicado por dia e guardado em % ao ano como o FRED o publica, desde 1º de julho de 1994 para cobrir o mesmo período da PTAX. Um valor de 5,25% quer dizer que US$ 1.000 rendem uns US$ 52,50 em um ano. Depois do último dado real a série ganha futuro gerado: volta para 3% ao ano, o patamar de longo prazo que o jogo adota, perdendo metade da distância a cada 2 anos. Ela não limita o período da partida.

O **Crescimento do PIB** mostra quanto o país produziu a mais nos últimos 4 trimestres, contra os 4 trimestres anteriores, já descontada a inflação, com um valor por trimestre desde o fim de 1997. Um valor de 2% quer dizer que a economia produziu 2% a mais do que no ano anterior; 2020 marca −3,3% (a pandemia) e 2021, +4,8%. Perto de 2% é o ritmo normal do Brasil, e abaixo de zero é recessão. O **Desemprego** é a parcela de quem procura trabalho e não acha, pela PNAD Contínua do IBGE, com um valor por mês desde março de 2012. Um valor de 8% quer dizer que, de cada 100 pessoas que querem trabalhar, 8 estão sem vaga. Até uns 8% é um bom nível, e acima de 12% é ruim.

Na partida, essas duas séries são a história do crescimento e do desemprego: a página **Economia** parte delas e soma o que o governo muda (veja [A economia interligada](../como-funciona/governo-medidas-e-economia.md)). Onde não há dado real (o PIB antes de 1997, o desemprego antes de 2012 e as duas depois do último dado), a partida segue o modelo do jogo, que anda com o juro real e a bolsa. Elas não limitam o período da partida, não entram no aviso de "dado acaba antes do fim" do lobby e não ganham futuro gerado.

Três índices do mercado imobiliário e da poupança completam o grupo, todos mensais e vindos do Banco Central:

- **IVG-R (preço dos imóveis)** mostra quanto o valor dos imóveis residenciais financiados subiu em cada mês, numa série de base 100 em março de 2001. Um índice que vai de 100 para 110 quer dizer imóveis 10% mais caros.
- **IGP-M (reajuste do aluguel)** é a inflação da FGV que reajusta os contratos de aluguel, mês a mês, desde 1989. Um IGP-M de 0,8% no mês reajusta em 0,8% um aluguel que seguiria essa taxa.
- **TR (Taxa Referencial)** é a taxa que rende o FGTS, mês a mês, desde 1991.

Os três ganham futuro gerado: o valor de cada mês futuro segue o mesmo mês da história sorteado para o IPCA, e o IVG-R usa o IPCA onde o histórico dele não cobre o mês sorteado. Eles não limitam o período da partida.

**Expectativas do mercado (Focus).** O Focus é a pesquisa semanal em que o Banco Central pergunta a bancos e consultorias o que eles esperam da economia. Cada série guarda a **mediana**, o valor do meio: metade das projeções passa dele e metade fica aquém, então um palpite fora da curva não a puxa. É um valor por dia de pesquisa, em % como publicada.

- **Focus: SELIC da próxima reunião**, desde 18 de nov. de 2004. Um valor de 13,25% quer dizer que o mercado espera a Selic a 13,25% ao ano depois da próxima reunião do Copom. É a base do **Mercado espera** do cartão de [Selic no Copom](../como-funciona/governo-medidas-e-economia.md).
- **Focus: IPCA dos próximos 12 meses**, desde 7 de nov. de 2001. Um valor de 4,50% quer dizer que o mercado espera os preços 4,5% mais altos em um ano; perto da meta (3%) é tranquilo, e acima de 6% o mercado teme perder o controle da inflação.
- **Focus: PIB do ano**, desde 1999. Um valor de 2,00% é o crescimento que o mercado espera para o ano da pesquisa.
- **Focus: câmbio do fim do ano**, desde 2000. Um valor de 5,20 quer dizer R$ 5,20 por dólar esperados para dezembro do ano da pesquisa.

Cada linha da tabela mostra uma dica com isso. As quatro séries são só informação: não limitam o período da partida, não entram no aviso de "dado acaba antes do fim" do lobby e não ganham futuro gerado. Hoje só a Selic esperada entra na conta da bolsa, pela surpresa do Copom.

**Fontes.** CDI, Selic, IPCA e PTAX vêm do Banco Central, pelo sistema SGS (Sistema Gerenciador de Séries Temporais), nas séries 12 (CDI diário), 11 (Selic diária), 433 (IPCA mensal) e 1 (PTAX, o dólar comercial de venda). O IVG-R (série 21340), o IGP-M (série 189) e a TR (série 7811) vêm do mesmo sistema. O Ibovespa vem do Yahoo Finance (ticker `^BVSP`). O crescimento do PIB e o desemprego são do IBGE e chegam pelo mesmo SGS, que os republica: o PIB sai do índice do PIB real trimestral (série 22099, sem ajuste sazonal), somando os 4 últimos trimestres contra os 4 anteriores, e o desemprego é a taxa de desocupação da PNAD Contínua (série 24369). O Focus vem da API de expectativas do Banco Central (Olinda), com a mediana da pesquisa inteira. O Fed Funds vem do [FRED](https://fred.stlouisfed.org/series/DFF), a base de dados do banco central de St. Louis (série `DFF`, a taxa efetiva diária).

## Gerar dados futuros

Serve para continuar jogando depois do último dia com dado real. O futuro é montado com trechos reais da bolsa desde 2000 e fica gravado como dado gerado; as partidas o leem como leem o histórico. A explicação completa de como ele é montado está em [Como o futuro é gerado](../como-funciona/futuro-gerado.md).

![O diálogo Gerar dados futuros, com a prévia dos preços e a escolha da temperatura](/demo/gifs/future-data.gif)

O botão **Gerar dados futuros** (depois da primeira geração, **Gerar outro futuro**) abre um diálogo com os controles à esquerda e a prévia à direita.

**Controles:**

- **Até quando**: cada série continua do dia útil seguinte ao seu último dado real.
- **Semente**: um número que fixa o sorteio. A mesma semente com os mesmos controles gera sempre o mesmo futuro. **Sortear** escolhe outra semente, e outro futuro igualmente plausível.
- **Temperatura**, de 0 a 3, padrão 1: mede o quanto o futuro se parece com as piores crises do histórico. Em 1, o futuro respeita o histórico como foi. Em 2, a maior queda do Ibovespa dentro de um ano (do topo até o fundo) passa de 30% em 64 de cada 100 anos; uma queda assim leva, por exemplo, de 100.000 para 65.000 pontos. Em 3, é crise permanente.
- **Nível da inflação**, de −5 a +20 pontos, padrão 0: soma pontos permanentes à inflação de 12 meses, isto é, quanto os preços subiram nos últimos 12 meses (4% quer dizer que algo que custava R$ 100 passou a custar R$ 104). Com +10, a inflação média fica em uns 16% ao ano e a Selic em 24%.
- **Frequência dos surtos**, de 0 a 5 por década, padrão 0. Um surto é uma alta de inflação que passa em poucos anos. Com 1, em média um ano em dez abre um surto.
- **Intensidade dos surtos**, de 2 a 20 pontos, padrão 6: o pico médio de cada surto. Fica desligada com 0 surtos.

**Prévia.** Gera o futuro sem gravar nada. Mostra o Ibovespa e um ativo à escolha, Selic, inflação, crescimento do PIB e desemprego, além de quatro números. O PIB e o desemprego são calculados na hora a partir da Selic, da inflação e da bolsa do futuro gerado, pela mesma conta da partida, sem os gastos do governo do jogo; só a prévia os mostra, e gravar não os grava.

- **Quanto o Ibovespa termina acima ou abaixo de hoje.** De 100.000 para 120.000 pontos é uma alta de 20%.
- **A maior queda do pico ao fundo.** A maior queda do Ibovespa entre o ponto mais alto e o ponto mais baixo que vem depois dele. Se ele sobe de 100.000 para 120.000 e depois cai para 90.000, a queda é de 25% (de 120.000 para 90.000).
- **A Selic no pico.** A taxa mais alta que chega no futuro. Hoje ela está em 13,65% ao ano e no pico chega a 28%, por exemplo.
- **A inflação de 12 meses no pico.** A mais alta do futuro. Um valor de 14% quer dizer que, em 12 meses, os preços subiram 14%.

O botão **Gerar e gravar** grava o futuro de todas as séries. Gravar de novo pede a confirmação **Trocar e gravar** e substitui o futuro anterior: não há como apagar o futuro sem gerar outro. Cancelar no meio, ou um erro, não muda nada na base.

Depois de gravar, a Central mostra o cartão **Futuro gerado**, com a semente e os controles usados. O botão **Gerar de novo** abre o diálogo com esses valores.

**Partidas salvas.** Quem já jogou dias do futuro gerado guarda a própria cópia deles antes de qualquer troca. Por isso, uma partida salva continua igual ao que foi jogado.

## Atualização

**Atualizar**, em uma série, busca essa série na fonte na hora; **Atualizar todas**, na aba de indicadores, busca todos eles. **Atualizar desatualizadas** atualiza as ações cujo último preço tem mais de 2 dias úteis, e o número entre parênteses diz quantas são. Uma ação desatualizada aparece com o selo **Parou em** e o botão de atualizar em destaque.

Quando o dado real chega, pelo **Atualizar** de uma série ou pela atualização automática dos indicadores ao abrir o app, ele ocupa o lugar do gerado nos dias que cobre, e um aviso diz quantos pregões entraram. O gerado que sobra continua do ponto antigo, então pode haver um salto no dia da emenda. O cartão **Futuro gerado** passa a avisar até onde o real chegou e sugere **Gerar de novo** com os mesmos controles, o que emenda todas as séries a partir do real novo.

Ao iniciar, o app também busca os indicadores sozinho, no máximo uma vez a cada 6 horas. Sem internet, os dados já guardados continuam valendo e o app segue funcionando normalmente.

## Erros de dado do Yahoo Finance

Às vezes o Yahoo Finance traz um dia com preço absurdo: uma ação que cai 99% e, poucos pregões depois, volta ao preço de antes. Isso é erro da fonte, não mercado, mas na partida pareceria uma oportunidade de comprar a quase zero.

O simulador reconhece esse padrão quando o fechamento se afasta mais de 50% do último pregão bom e volta ao nível de antes em até 5 pregões. Nesses dias o fechamento vira uma linha reta entre o último pregão bom e o primeiro que volta, a abertura, a máxima e a mínima ficam iguais a ele e o volume zera, para o dia não desenhar uma vela falsa. Um salto que não volta (um desdobramento, por exemplo) não é tocado, e a cripto fica de fora, porque um pico real que some no dia seguinte é mercado.

O preço desses dias é inventado: a troca é essa. A linha da série mostra o selo **N dias corrigidos**, e passar o mouse sobre ele explica o que mudou.

A chave **Corrigir erros de dado ao importar**, no topo da tabela, vem ligada: a importação já corrige os dias de erro. Desligada, o dado entra como o Yahoo Finance mandou, e isso vale para as próximas importações. O botão **Corrigir erros de dado** aplica a correção ao que já está na base e mostra quantos dias foram trocados e em quantos ativos; rodar de novo não acha mais nada. A correção sobrescreve o preço original, então, para voltar ao dado da fonte, é preciso desligar a chave e importar o ativo de novo com **Substituir o que já existe**.

## Preço bruto, desdobramentos e dividendos

A importação pelo Yahoo Finance guarda o **preço que o mercado negociou na época**, e não o preço ajustado que o Yahoo devolve por padrão. O Yahoo desfaz os desdobramentos no passado: depois de um desdobramento de 2 para 1, ele divide por dois todos os preços anteriores. A série fica contínua, mas mostra preços que nunca existiram. O simulador desfaz esse ajuste.

Os desdobramentos e os dividendos viram **eventos** da ação, cada um na sua **data ex**, o primeiro dia em que quem compra a ação já não tem direito ao provento. Na partida, o desdobramento muda a quantidade da posição e o dividendo cai no caixa (veja [Dividendos e desdobramentos](./renda-variavel.md)).

Num **desdobramento**, a razão é de novos para antigos. Um 2 para 1 vale `2`: quem tinha 100 ações passa a ter 200, e o preço cai pela metade. Um agrupamento de 10 para 1 vale `0,1`: 100 ações viram 10, e o preço sobe dez vezes. O **dividendo** é o valor bruto pago por ação: R$ 0,45 por ação, com 150 ações, são R$ 67,50 no caixa.

O CSV do Investing.com não traz eventos: o ativo importado por CSV tem só os preços, e o preço é o que o arquivo trouxer. Um ativo importado antes de o preço bruto existir precisa ser importado de novo, com **Substituir o que já existe**, para ganhar o preço bruto e os eventos.

## Métodos de importação

Os dois métodos usam o painel **Adicionar ativo**, na aba **Ativos**, onde o campo **Fonte dos preços** escolhe entre **yFinance** e **Arquivo CSV**.

### 1. Yahoo Finance (yfinance)

O simulador busca os dados direto do **Yahoo Finance**, pela biblioteca `yfinance`.

1. Abra a **Central de dados**, pelo botão no lobby.
2. No painel **Adicionar ativo**, deixe a fonte em **yFinance**.
3. Informe o **Código do ativo** (`PETR4`, `VALE3`, `BTC-USD`) ou vários separados por vírgula (`BBDC4, WEGE3, VALE3`).
4. Se quiser, marque **Substituir o que já existe**.
5. Clique em **Importar**.

Exemplos de códigos brasileiros: ações como `VALE3`, `PETR4`, `BBAS3` e `ITUB4`; FIIs como `XPML11`, `HGLG11` e `MXRF11`; ETFs como `BOVA11` (Ibovespa) e `SMAL11` (Small Caps).

Com vários códigos, o simulador baixa tudo numa chamada só ao Yahoo Finance e mostra a lista do resultado no próprio painel: as ações que entraram, cada uma com o período de dado real e o setor sugerido (o link **Conferir classificação →** abre a linha para ajustar o setor), e as que ficaram de fora, com o código e o motivo (código que o Yahoo Finance não conhece, ativo cotado em outra moeda, falha ao gravar). Uma ação que falha não impede as seguintes. O botão **Tentar de novo com estes** devolve os códigos que ficaram de fora ao campo, para você corrigir e importar de novo. A lista de sugestões do campo aparece só enquanto há um código.

O campo sugere os códigos da B3 enquanto você digita. O simulador guarda o código da B3 sem o sufixo `.SA` do Yahoo Finance e o acrescenta sozinho ao buscar; se você digitar `PETR4.SA`, ele vira `PETR4`. Cripto e ativos de outras bolsas (`BTC-USD`, `AAPL`) seguem o código do Yahoo Finance; uma criptomoeda entra com a classe **Cripto**, a única negociada em fração de unidade.

O ativo cotado em dólar (`AAPL`, `MSFT`, `BTC-USD`) entra na base já convertido para real: o preço e o dividendo de cada dia são multiplicados pela [PTAX](#indicadores-econômicos) daquele dia, e fim de semana e feriado usam a última PTAX publicada. Uma ação a US$ 200 num dia de PTAX 5,50 entra a R$ 1.100,00. Os pregões anteriores a julho de 1994 ficam de fora, porque a PTAX começa ali. Ativo cotado em outra moeda (`VOD.L`, em libras) é recusado, com o motivo. Ao atualizar um ativo que já estava na base em real, o histórico inteiro é refeito com a conversão.

A importação depende da API externa do Yahoo Finance, que pode limitar requisições simultâneas, ficar fora do ar, trazer dados incompletos para alguns períodos ou atrasar um dia. Se der problema, tente de novo mais tarde ou use a importação por CSV.

### 2. Arquivo CSV customizado

Você pode importar dados de qualquer fonte com um **arquivo CSV** no formato aceito.

1. Prepare o arquivo no formato descrito abaixo.
2. Abra a **Central de dados**, pelo botão no lobby.
3. No painel **Adicionar ativo**, troque a fonte para **Arquivo CSV**.
4. Arraste o arquivo para a área de upload ou escolha-o no computador. O limite é de 5 MB.
5. Confira o **Código do ativo**: o painel o preenche com o nome do arquivo.
6. Se quiser, marque **Substituir o que já existe**.
7. Clique em **Importar**.

#### Formato do CSV

O arquivo segue o formato de exportação do **Investing.com** (histórico de preços, em CSV), com estas colunas obrigatórias e estes nomes:

```csv
"Data","Último","Abertura","Máxima","Mínima","Vol."
"20.02.2026","25,00","24,88","25,48","24,86","30,94K"
"19.02.2026","25,00","24,78","25,30","24,62","23,22K"
"18.02.2026","24,74","24,79","25,00","24,30","26,93K"
```

| Coluna | O que traz |
| --- | --- |
| `Data` | A data no formato `dd.mm.aaaa`, como `20.02.2026`. |
| `Último` | O preço de fechamento. |
| `Abertura` | O preço de abertura. |
| `Máxima` | O preço máximo do dia. |
| `Mínima` | O preço mínimo do dia. |
| `Vol.` | O volume negociado; aceita os sufixos `K` (mil), `M` (milhão) e `B` (bilhão), como `30,94K`. |

A primeira linha precisa ser o cabeçalho, com o nome das colunas, e os valores numéricos usam a vírgula como separador decimal. O arquivo precisa ser um CSV de até 5 MB; outro tipo de arquivo é recusado com um aviso. O arquivo sem uma dessas colunas, separado por ponto e vírgula ou salvo fora do UTF-8 também é recusado, e o aviso diz o que corrigir. Uma data fora do formato ou um preço vazio, zerado ou ilegível recusa o arquivo inteiro, com um aviso que diz a linha do problema. Volume vazio vale zero.

Há um [arquivo de exemplo](/csv/exemplo-importacao-ohlcv.csv) para baixar.

## Dicas rápidas

Use **Substituir o que já existe** quando quiser trocar os preços de um código que já está na base: desmarcado, só entram os pregões que ainda não estão lá. A importação só pede confirmação quando vai substituir dados que já existem. Antes de escolher o período no lobby, confira na Central de dados até quando cada série tem dado, real ou gerado.
