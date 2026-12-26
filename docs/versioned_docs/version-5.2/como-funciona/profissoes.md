---
description: Como cada profissão calcula a renda, o risco, o 13º salário e as regras próprias, com as fórmulas e os exemplos.
---

# Profissões

Com a expansão [Vida e profissão](../referencia/regras-da-partida.md#vida-e-profissão) ligada e o modo de salário **Uma profissão por jogador**, cada pessoa escolhe uma profissão, em qualquer tipo de partida. Ela muda três coisas: quanto entra por mês, o que pode tirar essa renda (demissão, mês sem cliente, queda do PIB) e um conjunto de regras próprias. A despesa continua a do host, e a meta, quando o tipo de partida tem uma, é a mesma para todos.

Esta página explica a mecânica de cada profissão. Para escolher a sua, veja a tela [Profissão](../como-usar/profissao.md); para o passo a passo da escolha no lobby, veja [Minha preparação](../como-usar/lobby.md#minha-preparação). A calibragem dos números fica em [Calibrando profissões](../desenvolvimento/notas-internas/calibrando-profissoes.md).

## A renda de cada profissão

A renda é o **salário do host** vezes o múltiplo da profissão. Com salário de R$ 8.000, o Servidor, a 0,95×, recebe R$ 7.600 por mês.

![A página do Servidor, com renda de R$ 7.600 por mês](/demo/screens/profession.png)

| Profissão | Renda por mês | O que mexe nela |
| --- | --- | --- |
| CLT | 1,0× | Demissão pelo desemprego; reajuste de IPCA mais metade do crescimento do PIB; imposto de renda das pessoas |
| Servidor | 0,95× | Nunca é demitido; reajuste de IPCA mais 1% ao ano, com o aumento real que o governo da sala aprovar; imposto de renda das pessoas |
| Empreendedor | 1,1×, corrigido pelo PIB | Lucro que sobe e cai com o PIB de 12 meses; imposto de renda das empresas |
| Aposentado | 0,95× | Reajuste de IPCA mais o aumento real dos aposentados; o imprevisto de saúde custa o dobro |
| Auxílio | bico de 0,5× mais o auxílio | O bico some no sorteio de demissão; o auxílio acompanha o gasto do governo com auxílio; imposto sobre consumo |
| Locador | 1,1×, um quinto de aluguel | Vacância dos imóveis; imposto de renda das pessoas |
| Exportador | 1,05×, corrigido pelo dólar | Variação do dólar em 12 meses; imposto de renda das empresas; nunca é demitido |
| Bancário | 1,1×, corrigido pela Selic | Selic em relação a 12% ao ano; demissão pelo desemprego |
| Autônomo | 1,4× | Preço por atendimento e clientes do mês; só existe com a correção pela inflação |
| Corretor | 1,05× de parte fixa, mais a comissão | Volume negociado na sala; nunca é demitido |
| Administrador | 1× do setor, com a experiência | Regras do setor onde trabalha |
| Herdeiro | sem renda de trabalho | Capital da sala mais a herança; nunca é demitido |
| Recém-formado | de 0,85× a 1,3× em 10 anos | Carreira que sobe em linha reta; demissão com peso dobrado no começo |
| Comissionado | 1,5× com o partido no governo, 0,6× fora | Só com a expansão Governo & Política; o governo da sala decide |
| Banqueiro de ofertas | 1,05× mais 1% das captações | Só com a expansão Gestoras; demissão pelo desemprego |

Nem todas aparecem em toda sala. O Comissionado só existe com o Governo & Política e o Banqueiro de ofertas só com as Gestoras. O Autônomo some quando a correção pelo IPCA está desligada, e o Locador pede uma sala que comece em março de 2001 ou depois, quando o índice de preços de imóveis (IVG-R) passa a existir. Quem estava com uma profissão que saiu das regras volta a ser CLT.

### Variáveis de mercado

A renda das profissões que seguem um dado da economia (PIB, dólar, Selic) usa o valor do dia. O fator que multiplica a renda é

> 1 + sensibilidade × (valor do dia − valor neutro)

limitado entre um piso e um teto.

| Variável | Profissão | Neutro | Sensibilidade | Piso | Teto |
| --- | --- | --- | --- | --- | --- |
| PIB de 12 meses | Empreendedor | 2% | 3 | 0,5 | sem teto |
| Variação do dólar em 12 meses | Exportador | 0% | 1 | 0,5 | 2,0 |
| Selic | Bancário | 12% ao ano | 4 | 0,5 | 2,0 |

Exemplo do Bancário: com a Selic a 16% ao ano, o fator é 1 + 4 × (16% − 12%) = 1,16, e uma renda de R$ 8.800 vira R$ 10.208. O piso de 0,5 quer dizer que a renda nunca cai a menos da metade, mesmo com a Selic muito baixa.

### Reajuste anual

No aniversário da partida, com a correção pelo IPCA ligada, o salário sobe pela inflação dos 12 meses anteriores. Cada profissão soma o seu reajuste real:

- **CLT:** metade do crescimento do PIB de 12 meses, quando ele é positivo. Na recessão, só a inflação.
- **Servidor:** 1% ao ano, mais o aumento real que o governo da sala aprovar para os servidores.
- **Aposentado:** o aumento real dos aposentados que o governo da sala aprovar.

Exemplo do CLT: inflação de 5% e PIB de 3% levam um salário de R$ 8.000 a R$ 8.520 (alta de 6,5%). Com o Servidor e a inflação de 4%, o salário sobe 5% na virada do ano.

### Demissão e imprevistos da profissão

As profissões com demissão pelo desemprego entram no sorteio de imprevistos da partida, que é um só para todos: o mesmo dia que demite o CLT tira o bico do Auxílio e deixa um mês sem cliente para o Autônomo. A chance segue o desemprego do dia, com neutro em 9%: com 5,5% a chance cai a 60% do normal, e com 18% ela dobra. O Servidor, o Empreendedor, o Aposentado, o Locador, o Exportador, o Corretor, o Herdeiro e o Comissionado ignoram essa perda.

Cada imprevisto também ganha texto e valor próprios por profissão: o revés (máquina quebrada para o Empreendedor, reforma entre inquilinos para o Locador, curso pago do bolso para o CLT), o bônus do trabalho (PLR para o CLT, gratificação para o Servidor, cota antiga do PIS/Pasep para o Aposentado) e a boa fase da profissão. A lista completa e os valores estão em [Imprevistos](../referencia/regras-da-partida.md#imprevistos).

### Troca de profissão no meio da partida

O patrimônio travado da profissão antiga vira caixa pela regra de saída dela:

- o FGTS do CLT cai inteiro, sem a multa de 40%, que é só da demissão;
- o capital do Empreendedor é vendido inteiro, com o desconto de 20% (R$ 38.000 de capital viram R$ 30.400 no caixa);
- a previdência do Aposentado é resgatada inteira, com o imposto de renda regressivo do dia;
- a renda que o Aposentado já converteu acaba.

## 13º salário

Em dezembro, no primeiro pregão do mês, quem tem vínculo com 13º recebe um salário líquido a mais, num lançamento próprio do extrato: CLT, Servidor, Aposentado, Bancário, Banqueiro de ofertas e o Administrador enquanto o setor dele é CLT ou Bancário. As outras profissões recebem 12 salários por ano, e no modo **Salário igual** não há 13º.

O valor é proporcional aos meses do ano na profissão atual, e o mês de entrada conta quando tem 15 dias ou mais. Com salário líquido de R$ 6.000 e a profissão desde 1º de abril (9 meses), o 13º é de R$ 4.500. Quem troca de profissão no meio do ano leva só os meses da profissão nova. A renda vitalícia da previdência fica fora do cálculo, e o FGTS é depositado só sobre os salários do mês.

## Regras por profissão

### CLT e FGTS

Todo mês com salário pago, o empregador deposita **8% do salário bruto** no FGTS. O saldo conta no patrimônio como patrimônio travado e rende 3% ao ano mais a TR do mês. Na demissão, o saldo mais a **multa de 40%** sobre ele, paga pela empresa, caem no caixa.

A **hora extra** soma 25% à renda bruta e dobra o custo do imprevisto de saúde. Ela só existe enquanto o PIB de 12 meses está em zero ou acima e se desliga sozinha na recessão; volta a poder ser ligada quando o PIB volta a zero.

### Empreendedor e capital da empresa

A renda é o lucro. Você escolhe, de 0% a 100% em passos de 1%, quanto dele volta para a empresa e vira **capital da empresa**. A escolha vale a partir do próximo pagamento. O capital conta no patrimônio como patrimônio travado e rende pelo PIB de 12 meses, por uma reta que passa pelo zero:

- com PIB positivo, o rendimento cai no caixa: PIB de 1,4% rende 0,9% ao mês (R$ 342 sobre R$ 38.000);
- com PIB negativo, o capital encolhe: PIB de −1,2% rende −1,2% ao mês (R$ 456 a menos sobre os mesmos R$ 38.000);
- com PIB em zero, não rende nada.

O capital só vira caixa por venda de **10%, 25%, 50% ou 100%** dele, com **desconto de 20%**: vender 25% de R$ 38.000 tira R$ 9.500 do capital e põe R$ 7.600 no caixa.

### Servidor e consignado

O Servidor pode contratar o **consignado**, um empréstimo com parcela descontada do salário. O juro é a Selic mais 2 pontos ao ano, a soma das parcelas não passa de 35% do salário líquido e a primeira parcela vem depois de 30 dias de carência. A tela de [Crédito](../como-usar/credito.md) mostra o que está contratado.

### Aposentado e previdência

O Aposentado entra com uma **previdência** de 24 rendas do mês. O saldo conta no patrimônio como patrimônio travado e rende o CDI menos 1% ao ano (a taxa de administração), sem imposto de renda enquanto está no plano. Dela saem duas ações, em qualquer valor de R$ 0,01 até o saldo:

- **Converter em renda:** o valor sai do saldo e vira uma renda mensal vitalícia, pelo juro real do dia, que é (1 + Selic) ÷ (1 + IPCA esperado) − 1. Com Selic de 13,76% e IPCA esperado de 5,2%, o juro real é 1,1376 ÷ 1,052 − 1 = 8,1% ao ano. A renda convertida não paga imposto de renda, sobe com o IPCA na partida que corrige pela inflação e não recebe o reajuste anual do salário.
- **Resgatar:** o valor vai para o caixa com imposto de renda regressivo sobre o valor inteiro, que cai com o tempo no plano.

| Tempo no plano | Imposto de renda |
| --- | --- |
| até 2 anos | 35% |
| 2 a 4 anos | 30% |
| 4 a 6 anos | 25% |
| 6 a 8 anos | 20% |
| 8 a 10 anos | 15% |
| mais de 10 anos | 10% |

Exemplo: resgatar R$ 20.000 com 3 anos e 4 meses no plano paga 30%, ou R$ 6.000 de imposto, e põe R$ 14.000 no caixa.

### Exportador e dólar travado

A renda tem uma parte exportada, que segue o dólar, e uma parte local, que segue o PIB. O **mix exportado** vai de 0% a 100% e muda no máximo uma vez por trimestre do calendário (a primeira mudança é livre).

A **trava de câmbio futuro** fixa o dólar de uma fatia da receita exportada, de 1% a 100%, por 6 ou 12 meses, uma trava por vez. O dólar travado é o dólar do dia multiplicado por ((1 + CDI) ÷ (1 + juro dos EUA)) elevado a meses ÷ 12. Exemplo: dólar a R$ 1,79 e razão de juros de 1,1366 ÷ 1,0025 dão um dólar travado de R$ 2,0294 para 12 meses.

### Autônomo e tabela de preços

A renda é o **preço por atendimento** vezes os **clientes do mês**. Você muda o preço no máximo uma vez por mês, entre −20% e +50% da referência do mercado, que sobe com o IPCA. Preço parado perde para a inflação, e o aviso aparece a partir de 5% de atraso.

A referência são 34 clientes e 2% de chance de mês vazio ao preço de referência. Preço acima da referência afasta clientes; abaixo, atrai:

| Preço acima da referência | Clientes | Chance de mês vazio |
| --- | --- | --- |
| 0% | 34 | 2% |
| 9% | 32 | 3% |
| 21% | 27 | 6% |
| 33% | 21 | 11% |

Cada 4% de desconto traz mais 1 cliente. No sorteio de demissão, o Autônomo tem o **mês sem cliente** no lugar: a perda é multiplicada pelo desemprego em relação ao neutro (de metade ao dobro).

### Auxílio

A renda é um bico de 0,5× mais o **benefício** de 0,45× do salário, escalado pelo gasto do governo com auxílio (de metade ao dobro). O bico some no sorteio de demissão; o benefício não. A **tarifa social** faz a despesa que você paga ser 15% menor, enquanto a meta e os imprevistos seguem pela despesa cheia.

O **Pé-de-Meia** recebe todo mês 20% da sobra do caixa e da renda fixa (sem as ações), até 10% da renda líquida; o fator do gasto do governo com auxílio multiplica a fração e o teto. O saldo conta como patrimônio travado e cai no caixa a cada 2 anos de partida, se o caixa não ficou negativo em nenhum dia do período; do contrário a liberação pula para a data seguinte.

O **curso técnico** dura 12 meses, com a renda do bico pela metade. Ao concluir, o jogador vira CLT, perde a tarifa social e o benefício, e o saldo do Pé-de-Meia cai inteiro no caixa (o mesmo vale se trocar de profissão antes).

### Recém-formado

Começa sem capital, com renda de 0,85× que sobe em linha reta até 1,3× em 10 anos, e com chance de demissão dobrada no começo, caindo até a do CLT. Sobe a **escada acadêmica**, um degrau por vez:

| Degrau | Duração | Durante o degrau | Fim da carreira |
| --- | --- | --- | --- |
| Especialização | 12 meses | trabalha junto e paga mensalidade de 10% da renda base | 1,6× |
| Mestrado | 24 meses | bolsa de 35% da renda base no lugar do salário | 2,2× |
| Doutorado | 48 meses | bolsa de 50% da renda base | 3,0× |

A bolsa não paga imposto de renda e não tem demissão. Matricular com o desemprego acima do neutro dá mensalidade 30% menor e bolsa 20% maior até o fim do degrau. Ao concluir, o salário sobe em linha reta até o múltiplo novo, sem salto: com renda base de R$ 3.000 e doutorado concluído, o salário caminha até R$ 9.000.

Nos 3 primeiros anos de carreira, ou até sair de casa (sem volta), o Recém-formado **mora com os pais**: a despesa paga fica 40% menor (R$ 1.600 viram R$ 960).

### Bancário e CDB da casa

Todo mês o banco emite, só para o Bancário, CDBs prefixados de 1, 2 e 3 anos que pagam **1 ponto ao ano acima** do prefixado do Tesouro de mesmo prazo. Exemplo: com a Selic a 12%, o IPCA a 4,5% e as contas do governo em dia, o Tesouro de 3 anos paga 10,36% e o CDB da casa paga 11,36%. Quando a dívida do governo faz o Tesouro pagar prêmio de risco, o CDB da casa sobe junto. Eles não têm liquidez diária, aceitam no máximo 1 salário líquido do mês por CDB e a oferta some do catálogo no fim do mês. O emissor aparece como "Banco da casa".

### Corretor e relatório da casa

A **comissão** é 0,05% de tudo que a sala negociou no mês em ações, FIIs, ETFs e BDRs (jogadores e bots), dividida em partes iguais entre os Corretores e limitada ao valor da parte fixa (a renda chega a 2,1×). Ela entra com o salário do mês seguinte. Exemplo: a sala negociou R$ 20.000.000 em abril e há 4 Corretores; cada um recebe 0,05% × R$ 20.000.000 ÷ 4 = R$ 2.500 em maio.

No 5º dia útil de cada mês a casa manda o **relatório**, visto só pelos Corretores: de 3 a 5 ações, cada uma com compra ou venda, preço-alvo e prazo de 1 a 3 meses. A casa acerta cerca de 62% das recomendações, contra 50% do acaso. O placar conta só as de prazo vencido, e as ações do relatório ganham um selo em [Renda variável](../como-usar/renda-variavel.md).

### Locador

Começa com 3 imóveis alugados (Apartamento de 1 quarto, Apartamento de 2 quartos e Casa de 3 quartos, com aluguéis na proporção 2 : 3 : 4), que valem 20% da renda. Os outros 80% são salário, que sobe com o IPCA. Com salário de R$ 8.000, a renda é R$ 8.800: R$ 1.760 de aluguel e R$ 7.040 de salário.

- **Aluguel:** 0,5% do preço do imóvel por mês, fixado no contrato e reajustado pelo IGP-M a cada 12 meses. Um imóvel de R$ 160.000 rende R$ 800 por mês, ou 6% ao ano, para comparar com o CDI.
- **Preço:** o imóvel acompanha o IVG-R.
- **Vacância:** em cada virada de mês, cada imóvel pode ficar vago, com chance de 5% × (desemprego ÷ 9%) mais 1 ponto percentual por ponto de queda do PIB de 12 meses, entre 2% e 20%. O vago não paga aluguel e tem 60% de chance por mês de voltar a alugar.
- **Compra e venda:** todo mês saem 3 ofertas (uma kitnet, um apartamento de 2 quartos e uma casa) no preço do dia, com variação de até 10%. Comprar e vender custam 5% (ITBI e corretagem), e a venda conclui em 1 mês, com o imóvel rendendo até lá. Os preços de partida são múltiplos do salário: kitnet 30×, apartamento de 2 quartos 60× e casa 100×.

### Administrador e concurso

Começa no setor CLT e leva a renda, o imposto e a demissão do setor onde trabalha (CLT, Empreendedor, Exportador, Bancário, Autônomo ou Corretor), sem a mecânica própria dele. A **experiência** em cada setor sobe em 12 meses e não se perde ao sair: o júnior leva 0,85× a renda do setor, e o sênior, 1,00×. **Trocar de setor** leva 1 mês, com a renda pela metade.

O **concurso para Servidor** tem edital em abril e outubro (e em julho, se o gasto do governo está acima do normal). São 6 meses de estudo com a renda 20% menor e 18% de chance de aprovação por inscrição, e o resultado sai na primeira virada de mês depois do estudo. Exemplo: júnior num setor de R$ 6.000 leva R$ 5.100; com 12 meses de experiência, R$ 6.000.

### Herdeiro

Começa com o capital da sala mais uma **herança**, e a despesa sai do patrimônio. A herança é o valor presente dos salários que faltam até o fim da partida, a uma taxa que depende da sala: **4,8% ao ano** com a correção pela inflação (o salário sobe com o IPCA, então o patrimônio só precisa render juro real) e **10% ao ano** sem ela (o salário fica parado e o patrimônio rende perto do CDI). Com salário de R$ 8.000 e partida de 10 anos, a herança é de cerca de R$ 749 mil com a correção e de cerca de R$ 590 mil sem ela, somada ao capital da sala. Quem entra com a partida rodando recebe a herança só pelos anos que faltam.

Com um Herdeiro na sala, jogador ou bot, a meta precisa passar do capital com que ele começa; abaixo disso ele venceria no primeiro dia. O lobby avisa **Meta mínima de R$ X por causa do Herdeiro**, sugere subir a despesa ou baixar a taxa de retirada, e o botão de iniciar fica travado até a meta passar. A regra vale para a sala toda: se o Herdeiro entra depois, a meta é conferida de novo.

### Comissionado

Só com o Governo & Política. Ao escolher, o jogador indica um partido (do computador ou fundado na sala). A renda é 1,5× enquanto o partido está na presidência ou na base do governo e 0,6× fora: com salário de R$ 8.000, são R$ 12.000 com o partido no governo e R$ 4.800 fora. A troca de governo vale a partir do mês seguinte. Bots não são Comissionados. O efeito da eleição sobre essa renda está em [Profissão de Comissionado](../como-usar/governo.md#a-profissão-de-comissionado).

### Banqueiro de ofertas

Só com as Gestoras. Ganha 1% de toda oferta pública e emissão de cotas da sala, descontado do que a gestora capta: uma oferta de R$ 100 mil paga R$ 1 mil ao Banqueiro e deixa R$ 99 mil no caixa da gestora. Com vários Banqueiros, o 1% é dividido em partes iguais.

## Caixa negativo, imposto e retorno

Três regras valem para todas as profissões e para o salário igual: o que acontece quando o caixa fica negativo, como o imposto de renda das pessoas mexe na renda e como a vida real entra na conta do retorno.

### Caixa negativo

Se uma despesa ou um imprevisto deixa o caixa abaixo de zero, o jogador entra no cheque especial. Todo pregão cobra juros sobre o saldo negativo até ele voltar ao positivo. A taxa é a Selic do mês da partida mais um adicional fixo de cerca de 7 pontos ao mês, o que dá perto de 8% ao mês com a Selic na média.

Exemplo: com a Selic a 1% ao mês, a taxa fica perto de 8% ao mês, e R$ 1.000 no vermelho custam cerca de R$ 80 de juros ao mês. Com a Selic a 2% ao mês, a taxa sobe para cerca de 9%. Os juros contam como perda no [Retorno](#retorno-e-a-página-meta).

### Imposto de renda das pessoas

Se o governo da sala muda a alíquota do imposto de renda das pessoas (veja [Governo](../como-usar/governo.md)) em relação à referência de 15%, o salário que cai no caixa muda na mesma proporção. Vale para as profissões com essa etiqueta, como o CLT e o Servidor. Uma alíquota de 20% desconta 5% da renda: R$ 8.000 viram R$ 7.600. Uma alíquota de 10% soma 5%: R$ 8.000 viram R$ 8.400.

### Retorno e a página Meta

O salário, a despesa e os imprevistos são capital aportado ou retirado, e não ganho ou perda de investimento. Por isso o retorno da partida não os conta: receber o salário não é rentabilidade, e pagar a despesa também não é prejuízo. Os juros do cheque especial contam como perda, porque nascem de uma decisão de caixa.

A página [Meta](../como-usar/meta.md) mostra a vida financeira do jogador: salário, despesa, sobra do mês e a **reserva de emergência**, que é quantos meses de despesa o caixa cobre. Com despesa de R$ 5.000 e caixa de R$ 15.000, a reserva é de 3 meses. Zero meses é ruim, 3 meses é razoável e 6 meses ou mais é confortável. O histórico lista imprevistos, demissões, uso do cheque especial, juros e mudanças de salário, despesa e imposto, com filtro por tipo.

## Os bots e as profissões

O bot tem profissão própria e segue uma política simples para cada uma:

- **CLT:** liga a hora extra com o PIB acima do neutro e o caixa cobrindo o imprevisto de saúde em dobro.
- **Empreendedor:** reinveste 30% do lucro com o PIB acima do neutro e vende 25% do capital depois de dois trimestres negativos seguidos.
- **Servidor:** contrata o consignado quando o Ibovespa está 30% ou mais abaixo do topo de 12 meses (prazo de 24 meses, parcela de metade da margem livre) e quita quando a distância cai abaixo de 5%.
- **Aposentado:** converte metade do saldo da previdência, uma vez, quando o juro real passa de 6%.
- **Auxílio:** faz o curso técnico no primeiro mês, nas partidas de 10 anos ou mais.
- **Exportador:** trava 50% da receita por 12 meses com o dólar acima da média de 12 viradas, e usa mix de 50/50, 85/15 (só dólar acima do neutro) ou 30/70 (só PIB).
- **Autônomo:** reajusta o preço pelo IPCA de 12 meses a cada 12 meses, com 5% a mais quando o desemprego está abaixo do neutro.
- **Administrador:** troca de setor quando o ganho é de pelo menos 20%.
- **Bancário:** aplica no CDB de 3 anos quando a Selic está acima da média de 24 meses.
- **Corretor:** põe 20% do patrimônio nas recomendações de compra.

## Referências

Conferidas em 23/12/2026. O que não está na lista é calibragem do jogo.

- Brasil. *Lei 8.036/1990* (FGTS), arts. 13, 15 e 18. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l8036consol.htm). Depósito de 8% do salário, multa de 40% na demissão sem justa causa e correção da poupança mais 3% ao ano.
- Brasil. *Lei 14.509/2022*, art. 2º. [Planalto](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/lei/l14509.htm). No servidor federal, o desconto em folha vai até 45% do salário, dos quais 10% só para cartões: sobram 35% para empréstimos.
- Brasil. *Lei 11.053/2004*, art. 1º. [Planalto](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/lei/l11053.htm). A tabela regressiva da previdência, de 35% a 10% conforme o tempo no plano.
- Brasil. *Lei 14.818/2024* (Pé-de-Meia). [Planalto](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/L14818.htm). Na vida real é um incentivo para o estudante de escola pública de família do Cadastro Único concluir o ensino médio. No jogo, o nome vale para a poupança do Auxílio, com regra própria.
- Banco Central do Brasil. *IVG-R*, série 21340. [Dados abertos](https://dadosabertos.bcb.gov.br/dataset/21340-indice-de-valores-de-garantia-de-imoveis-residenciais-financiados-ivg-r). O índice do preço dos imóveis que o Locador usa.
- FGV IBRE. *Metodologia do IGP-M*. [Página](https://portalibre.fgv.br/metodologia/metodologia-igp-m-1). O índice que reajusta os aluguéis do Locador.
