import { displayNumber, displayPercent } from "@/shared/lib/utils/display";
import type { MetricInfo } from "@/shared/lib/metric-info";

/** A coluna "Ganhou do 100% CDI": em quantos dos futuros o patrimônio final passou o do CDI. */
export const FUTURES_WINS: MetricInfo = {
  label: "Ganhou do 100% CDI",
  description: "Em quantos futuros terminou com mais dinheiro que o CDI",
  definition: "Em quantos futuros o patrimônio final passou o do bot que deixa tudo no CDI.",
  example: "Ex.: 77 de 100 futuros → em 23, o CDI terminou na frente.",
  reading: "Bem acima de 50% costuma passar o CDI; perto de 50% é cara ou coroa.",
  format: (value) => displayPercent(value, 0),
  topic: "backtest-futures",
};

/** A coluna "Razão mediana": o patrimônio dividido pelo do CDI, no futuro do meio. */
export const FUTURES_MEDIAN_RATIO: MetricInfo = {
  label: "Razão mediana contra o CDI",
  description: "Quantas vezes o patrimônio do CDI, no futuro do meio",
  definition: "Patrimônio final dividido pelo do 100% CDI no mesmo futuro, no futuro do meio.",
  example: "Ex.: 1,24 = terminou com 24% a mais que o CDI.",
  reading: "Acima de 1 ganhou do CDI; abaixo de 1, perdeu para ele.",
  format: (value) => displayNumber(value, 2),
  topic: "backtest-futures",
};

/** As colunas "Pior", "Do meio" e "Melhor": o resultado nos três futuros que contam a história. */
export const FUTURES_OUTCOMES: MetricInfo = {
  label: "Pior, do meio e melhor futuro",
  description: "Patrimônio final e retorno sobre o aportado em três futuros",
  definition: "O resultado no futuro mais desfavorável, no do meio e no mais favorável.",
  example: "Ex.: +20% no pior, +60% no do meio e +160% no melhor.",
  reading: "O pior é o que você aguentaria se a sorte virasse; o retorno é sobre tudo o que entrou.",
  format: (value) => displayPercent(value, 0),
  topic: "backtest-futures",
};
