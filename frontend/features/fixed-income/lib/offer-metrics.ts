import type { MetricInfo } from "@/shared/lib/metric-info";

/** A rentabilidade do título: como o rendimento entra no saldo e volta a render. */
export const OFFER_RATE: MetricInfo = {
  label: "Rentabilidade",
  description: "Quanto o título rende por ano",
  definition: "O rendimento entra no saldo todo dia útil e passa a render junto: são juros compostos.",
  example: "Ex.: R$ 10.000 a 100% do CDI, com o CDI a 10% → R$ 11.000 em um ano, antes do IR.",
  reading: "Abaixo de 100% do CDI rende menos que a régua do jogo.",
  format: (value) => String(value),
  topic: "compound-interest",
};

/** O resgate da liquidez diária: o dinheiro volta ao caixa no mesmo pregão. */
export const OFFER_REDEMPTION: MetricInfo = {
  label: "Resgate",
  description: "Quando o dinheiro volta ao caixa",
  definition: "Com liquidez diária, o dinheiro volta ao caixa no pregão em que você pede, pelo valor do dia.",
  example: "Ex.: precisou de R$ 3.000 no 8º mês → resgata no mesmo dia, sem esperar o vencimento.",
  reading: "Serve de reserva; títulos que travam até o vencimento costumam pagar mais.",
  format: (value) => String(value),
  topic: "liquidity",
};

/** O IR do resgate: a tabela que cai com o tempo, e o IOF dos primeiros 30 dias. */
export const OFFER_TAX: MetricInfo = {
  label: "IR nesse prazo",
  description: "A alíquota sobre o rendimento no vencimento",
  definition:
    "A alíquota cai quanto mais tempo o dinheiro fica aplicado, e vale só sobre o rendimento. O governo pode trocar a tabela por uma alíquota única.",
  example: "Ex.: de dois resgates com o mesmo rendimento, o mais demorado deixa uma fatia menor no imposto.",
  reading: "Antes de 30 dias ainda há IOF, que leva quase todo o rendimento.",
  format: (value) => String(value),
  topic: "fixed-income-tax",
};
