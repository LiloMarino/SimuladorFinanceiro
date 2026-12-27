---
description: O histórico do caixa da partida, com cada entrada e saída de dinheiro, os filtros por período, tipo e ativo e o resumo do que entrou e saiu.
---

# Extrato

O **Extrato** é o histórico do seu caixa: cada vez que o dinheiro entrou ou saiu da sua conta aparece como uma linha, com a data do pregão, o que aconteceu e quanto sobrou no caixa depois. Ele mostra só a sua carteira pessoal, e o caixa de uma gestora que você administra e o do seu [banco](./bancos.md) ficam de fora.

![O Extrato, com o total que entrou e saiu, os filtros e a tabela de lançamentos](/demo/screens/statement.png)

Abra pelo item **Extrato** do menu lateral, na seção **Você**, ou pelo link **Ver extrato →** da [Carteira](./carteira.md).

## Como ler a tabela

Os lançamentos vêm do mais novo para o mais antigo, agrupados por dia ("15/03/2026 · quarta"), e a lista carrega mais conforme você rola. Cada linha tem seis colunas.

| Coluna | O que mostra |
|---|---|
| **Data** | O dia do pregão em que o dinheiro mexeu |
| **Lançamento** | O que aconteceu, como "Compra de 100 ações", "Venda de 50 cotas" ou "Salário" |
| **Ativo** | O ticker, quando o lançamento é de um ativo; na opção e no contrato futuro, o código dele (`PETRL275`, `WINZ26`), com a ação da opção embaixo |
| **Tipo** | Um selo com o grupo do lançamento |
| **Valor** | Em verde o que entrou no caixa, em vermelho o que saiu |
| **Saldo depois** | O caixa logo depois daquele lançamento |

Ex.: com R$ 1.000 em caixa, uma compra de R$ 100 mostra saldo depois de R$ 900. O saldo é sempre o do caixa inteiro, mesmo com filtros ligados: filtrar esconde linhas, não muda a conta. O último saldo é o mesmo caixa que a Carteira mostra.

Os lançamentos se dividem em grupos, que são também as opções do filtro de tipo.

| Grupo | O que reúne |
|---|---|
| **Negociação** | Compras, vendas e reservas de caixa para ordens abertas |
| **Renda fixa** | Aplicação, resgate, vencimento, resgate automático para cobrir o caixa e o que o FGC e o rateio pagam de um banco quebrado |
| **Proventos** | Dividendos |
| **Vida** | Caixa inicial, aportes, salário, despesas, imprevistos e o imposto de renda sobre vendas |
| **Crédito e cheque especial** | Empréstimo recebido, parcelas do empréstimo e do consignado, juro do cheque especial |
| **Alavancagem** | Garantia, empréstimo e juro da margem, aluguel das ações e cortes forçados |
| **Gestora e profissão** | Taxas, ofertas e fusões de gestora, e o que vem da profissão, da campanha e do capital da empresa |
| **Banco** | O capital que você põe no seu banco, na fundação e nos aportes |
| **Outros** | Ajustes do modo debug e movimentos do fundo soberano |

O imposto de renda sobre as vendas aparece como um lançamento mensal, **Imposto de renda**, no grupo Vida, no dia em que sai do caixa. A regra de cálculo está em [Impostos](../referencia/impostos.md).

### Encargos somados por mês

O aluguel das ações vendidas, o aluguel recebido de quem empresta ações e o juro da margem são cobrados todo pregão. Para o extrato não virar centenas de linhas, cada um aparece como uma só por mês e por ativo, como "Aluguel recebido de PETR4 em abril · 21 pregões".

### Lançamentos sem efeito no caixa

Alguns lançamentos só registram uma mudança de situação e não mexem no dinheiro: a renda fixa que ficou bloqueada ou foi liberada como garantia, o juro da margem somado ao empréstimo e a marca do corte forçado. Eles aparecem com o valor em cinza, sem sinal, com a nota **sem efeito no caixa** e o mesmo saldo da linha de cima. Entram na visão **Tudo**, mas não em **Entradas** nem em **Saídas**.

### Corte forçado

Quando a corretora zera uma posição por falta de garantia, a compra ou a venda que ela fez leva o selo **corte forçado**, para você separar o que foi decisão sua do que foi imposto. A [chamada de margem](../referencia/tipos-de-ordem.md#venda-a-descoberto-e-compra-com-margem) explica quando isso acontece.

## Resumo

Acima da tabela, quatro números seguem os filtros: **Entrou** (o dinheiro que chegou ao caixa), **Saiu** (o que deixou o caixa), **Variação do caixa** e **Lançamentos**. A variação é o que entrou menos o que saiu. Ex.: entrou R$ 8.000 e saiu R$ 3.000, então o caixa subiu R$ 5.000. Os lançamentos sem efeito no caixa não entram na conta. O último card mostra quantos lançamentos passam pelos filtros em relação ao total da carteira, como "142 de 1.318".

## Filtros

Os filtros ficam na coluna da esquerda. Cada bloco tem o seu **limpar**, e **Limpar todos os filtros** fica no fim da coluna.

O bloco **Período** aceita um mês, escolhido na lista **Escolher um mês**, ou um intervalo livre nos campos **De** e **Até**. O bloco **Entrou ou saiu** alterna entre **Tudo**, **Entradas** e **Saídas**. O bloco **Tipo** lista os grupos com os seus subtipos, como Compras, Vendas e Reservas dentro de Negociação: marcar o grupo marca todos os subtipos, marcar só alguns deixa o grupo parcialmente marcado, e sem nenhum marcado vale todos os tipos. O bloco **Ativo** tem uma busca pelo ticker ou pelo código, em que marcar a ação traz também as opções dela, e a opção **Sem ativo**, para o que não é de nenhum ativo, como salário, renda fixa e imposto. Ao lado de cada tipo e de cada ativo aparece quantos lançamentos ele tem.

Se nada passa pelos filtros, a tabela diz "Nenhum lançamento passa pelos filtros. Afrouxe um deles para ver mais."

## Lançamentos novos

O extrato acompanha a partida. Quando entram lançamentos novos enquanto a tela está aberta, aparece o aviso **N lançamentos novos · Atualizar**, sem mexer na lista que você está lendo. Ao clicar em **Atualizar**, a lista é lida de novo com os filtros que você escolheu e o aviso some.
