---
sidebar_position: 12
---

# Dados derivados: a fonte e as cópias

O que aconteceu na partida mora nos **eventos**: operações, fluxos de caixa, eventos do governo e do crédito. Todo o resto se calcula a partir deles. Quando refazer essa conta custa caro, o resultado vira uma **cópia derivada**, gravada aos poucos e reconstruível a qualquer hora a partir da fonte.

## Onde o projeto já faz isso

| Fonte | Cópia derivada | O que ela poupa |
| --- | --- | --- |
| Eventos de operação e de caixa | Snapshots diários do patrimônio de cada jogador | Refazer o patrimônio dia a dia a cada gráfico ou relatório |
| Snapshots diários | `player_daily_stats`, a série da pontuação de cada jogador, com a mesma chave do snapshot | Refazer a pontuação varrendo todos os snapshots |
| Snapshots e estatísticas do dia | `simulation_results`, uma linha por partida com a classificação (líder, posições, quem sobrou) e o dia a que ela vale | Montar o relatório Geral inteiro só para listar a partida ou abrir uma tela |
| Parcelas do snapshot | `total_equity` e `total_networth`, colunas geradas pelo Postgres | Somar as parcelas em cada leitura e em cada gravação |
| Evento de ação | `event_equity.impact_factor`, o fator de impacto do dia gravado no evento | Reler o dia do preço para separar o preço histórico do executado |
| Eventos do governo | Estado político em memória, pelo replay | Reler a história política a cada pregão |
| Eventos de crédito | Empréstimos em memória, pelo replay | Reler os contratos a cada operação |

Se os snapshots fossem apagados, os eventos os refariam: eles existem só para ninguém recalcular. O `player_daily_stats` é gravado na mesma transação do snapshot, e `backend/features/statistics/score.py` o reconstrói a partir deles; o teste `test_daily_stats` confere que a linha do motor e a reconstruída são iguais. O `simulation_results` é gravado no flush do pregão, a partir do estado do motor, e `backend/features/statistics/standing.py` guarda a regra da classificação que o flush e o relatório Geral compartilham; `saved_simulation.compute_result` é o reconstrutor, e o `test_match_standing` confere a linha do motor contra ele a cada dia. As colunas geradas dispensam o reconstrutor: o banco recalcula a soma a cada escrita das parcelas.

## Quando vale uma cópia

Vale quando os dois pontos se juntam:

- **a mesma resposta é pedida muitas vezes**: uma lista, um ranking, o último dia de cada partida;
- **o custo de refazê-la cresce com a partida**: a conta varre o histórico, os eventos ou os snapshots.

Exemplo: o ranking da partida em andamento, refeito pelo relatório Geral com todos os snapshots, leva ~6 s por pedido. Lido de uma linha pronta, leva ~1 ms.

Não vale quando o recálculo já é barato, ou quando gravar a cópia pesa no dia do motor mais do que ela poupa. Nesse caso decide a medição do dia (`pnpm profile:match`, em [Investigando lentidão](./investigando-lentidao.md)).

## Como a cópia se mantém certa

1. **Atualiza junto da fonte.** A cópia é gravada no mesmo flush e na mesma transação em que o motor grava os eventos ou os snapshots do dia. Quem lê nunca grava.
2. **Atualiza pelo incremento.** O pregão novo mexe só no que mudou: a classificação de hoje parte do último valor de cada jogador, sem reler o histórico.
3. **O cálculo completo continua existindo, como reconstrutor.** Ele preenche a cópia que falta (uma partida antiga, uma tabela recriada) e é a referência dos testes: a cópia lida e a reconstruída têm de bater, valor a valor.
4. **Ler a cópia é a consulta barata.** Uma linha por chave, sem varrer a tabela de eventos.

Um cache em memória (como o relatório das Estatísticas guardado por mês de jogo) resolve pedidos repetidos dentro da mesma sessão, mas some na retomada e depende de uma regra de invalidação. A cópia gravada junto da fonte nasce certa e sobrevive à retomada.
