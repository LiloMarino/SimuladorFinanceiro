---
sidebar_position: 6
---

# Carteira

A **Carteira** é a tela inicial da partida: ela reúne tudo o que você tem, quanto isso vale e quanto ainda falta pagar de imposto.

![A carteira com o patrimônio, a alocação e os indicadores do dia](/demo/screens/portfolio.png)

## Patrimônio e alocação

No topo, o **Patrimônio líquido** soma o caixa e tudo o que está investido e desconta o que você deve em [Crédito](./credito.md). Sem dívida, é o total do que você tem.

Nas [operações alavancadas](./investimentos/renda-variavel#venda-a-descoberto-e-compra-com-margem), o patrimônio conta cada parte pelo que ela vale: a **venda a descoberto subtrai** o valor das ações que você deve, a **garantia soma** e a **compra com margem** entra pelo valor da posição menos o empréstimo. A faixa de alocação mostra só o que você possui, e uma posição vendida aparece na tabela com a quantidade negativa e a coluna **Sua parte**. Cada posição de ações, FIIs, ETFs e BDRs traz a chave de empréstimo na coluna **Empréstimo** do card de posições.

A faixa **Alocação** mostra quanto está investido e em que parte do patrimônio isso pesa. Ela divide o patrimônio em três: **Renda variável**, **Renda fixa** e **Caixa**, cada uma com o valor e o percentual.

Ao lado do patrimônio, **Proventos recebidos** mostra o total que as ações, os FIIs e os ETFs já pagaram no seu caixa na partida inteira, e, abaixo dele, quanto disso veio nos últimos 12 meses. Ex.: R$ 5.610,20 na partida e R$ 3.100,00 nos últimos 12 meses.

Nas partidas de corrida à meta e de viver de renda, o patrimônio mostra também quanto da meta você já cumpriu (por exemplo, "42% da meta de R$ 1.000.000"). A tela [Meta](./meta.md) detalha essa corrida.

## Indicadores do dia

Um card com as taxas de referência do dia simulado. Cada indicador tem um ícone **i** que mostra a explicação resumida.

- **CDI**: taxa diária dos empréstimos entre bancos, base de muitos CDBs. O card mostra a taxa **anual equivalente** à do dia: quanto o CDI renderia em um ano se a taxa do dia se repetisse em todos os 252 dias úteis do ano, com os ganhos rendendo também no dia seguinte (juros compostos). Ex.: a taxa diária de 0,0551% equivale a 14,9% ao ano.
- **SELIC**: taxa básica de juros da economia, definida pelo Banco Central. Aparece do mesmo jeito que o CDI.
- **IPCA 12m**: inflação acumulada nos últimos 12 meses até o mês simulado. Ex.: 4,5% significa que o que custava R$ 100 doze meses antes passou a custar R$ 104,50.

Ex.: em 02/01/2020, o card mostra **CDI 4,40%**, **SELIC 4,40%** e **IPCA 12m 4,19%**.

## Evolução do patrimônio

Um gráfico de área com o patrimônio ao longo do tempo simulado. Cada faixa é uma classe (**Caixa**, **Renda fixa** e **Renda variável**), e o topo da pilha é o patrimônio total.

Por cima das faixas passa uma linha tracejada com o que você aportou. Enquanto o topo do gráfico está acima dela, você está no ganho; abaixo, no prejuízo. Nas partidas de meta, uma linha pontilhada marca a meta de cada dia.

Antes do primeiro pregão simulado o gráfico fica vazio: cada dia que passa vira um ponto.

## Distribuição dos investimentos

Uma pizza que separa o que está em renda variável e em renda fixa. O caixa fica de fora: o gráfico mostra só o dinheiro investido.

## Renda variável

A tabela lista cada ação, FII ou ETF da carteira:

| Coluna | O que mostra |
|---|---|
| **Ativo** | O ticker do papel, o selo "vendida" ou "com margem" nas operações alavancadas e o nome embaixo |
| **Qtd.** | A posição total |
| **Preço atual** | A cotação do dia simulado e, embaixo, o seu preço médio de compra |
| **Valor** | O valor de mercado da posição e, embaixo, quanto ela pesa no total investido |
| **Resultado** | O ganho ou a perda **de preço** em R$ e em %, em verde ou vermelho. Os proventos ficam de fora |
| **Proventos** | Em âmbar: o quanto a posição já pagou em R$ e, embaixo, o DY e o YoC. "não paga" quando o ativo não distribuiu nada |
| **Sua parte** | Só aparece quando há operação alavancada: a parte da posição que é do seu dinheiro |
| **Empréstimo** | A chave de emprestar as ações livres e o que ela rende por mês. Veja [Emprestar minhas ações](investimentos/renda-variavel.md) |

**Como ler o DY e o YoC.** Uma ação que pagou R$ 1,20 por ação em 12 meses, cotada hoje a R$ 20,00, tem DY de 6,0% (1,20 ÷ 20,00). Se você comprou a R$ 12,00, o YoC é de 10,0% (1,20 ÷ 12,00): o preço médio é o seu custo, então o YoC mede o quanto a sua compra rende. Quanto mais o preço sobe depois da sua compra, mais o DY fica abaixo do YoC. Acima de uns 6% ao ano o DY é de um pagador alto; perto de 0% a ação quase não paga. Ativo que não pagou nada nos 12 meses aparece com 0,0%. A cripto não paga proventos e mostra "—". Quando houve desdobramento ou grupamento no período, o provento de antes é ajustado para a quantidade de hoje, para a conta não ficar torta.

Clicar numa linha abre a página do ativo, onde você negocia. Sem nenhuma posição, a tabela mostra "Nenhuma ação na carteira".

## Proventos nos últimos 12 meses

Um card com o que as suas posições pagaram: barras mês a mês (ou ano a ano, no seletor), empilhadas por classe de ativo (ação, FII, ETF, BDR). Mostra também o **Recebido nos últimos 12 meses**, a **Média por mês** (o recebido em 12 meses dividido por 12, contando os meses sem provento) e a lista **Quem mais pagou**, com a parte de cada ativo. Ex.: R$ 3.100,00 em 12 meses dão média de R$ 258,33 por mês.

Os 12 meses do card são os 12 meses do calendário até o mês de hoje da partida. O DY e o YoC da tabela usam 12 meses corridos até hoje.

## Renda fixa

A tabela lista cada título aplicado:

| Coluna | O que mostra |
|---|---|
| **Título** | O nome do título |
| **Aplicado** | O valor que você aplicou |
| **Valor atual** | O valor corrigido até o dia simulado |
| **Taxa** | A rentabilidade contratada |
| **% carteira** | A participação no patrimônio |
| **Resultado** | O ganho ou a perda em R$ e em % |

Clicar numa linha abre a página do título. Sem nenhuma aplicação, a tabela mostra "Nenhum título na carteira".

## Renda variável por setor

Barras com a fração da renda variável em cada setor, e uma tabela com o valor e a fração de cada setor e de cada segmento dentro dele. Um selo no topo resume quantos setores a carteira tem e o grau de diversificação.

- Ex.: R$ 6.000 em bancos e R$ 4.000 em mineração → Financeiro 60%, Materiais Básicos 40%.
- Ações sem classificação aparecem como **Sem setor**; a classificação se edita na [Central de dados](./importacao-ativos#setor-e-segmento-das-ações).

## Imposto de renda

O card **Imposto de renda** acompanha o imposto sobre o lucro das suas vendas em renda variável:

- **Já pago**: o imposto que já saiu do seu caixa.
- **A pagar**: o imposto que ainda vai sair. Quando há valor, o card diz em que dia ele sai do caixa e de qual mês são as vendas.
- **Vendas de ações no mês**: uma régua com o quanto você já vendeu em ações. O lucro com ações é isento enquanto as vendas do mês somarem até R$ 20.000.
- **Vendas de cripto no mês**: uma régua igual, que aparece no mês em que você vendeu cripto. O lucro com cripto é isento enquanto as vendas do mês somarem até R$ 35.000.

As regras são as do Brasil: 15% do lucro em ações (isento até a régua acima), 20% em FIIs e em day trade, 15% em ETFs e BDRs, sem isenção, e 15% em cripto (isento até a régua de cripto; cripto não tem day trade distinto e o prejuízo dela só abate lucro de cripto). O botão **Como funciona** abre esse resumo.

## Próximos passos

- [Estatísticas da simulação](./estatisticas): métricas de desempenho e ranking
- [Importação de ativos](./importacao-ativos): adicionar novos ativos à simulação
