import { displayPercent } from "@/shared/lib/utils/display";
import type { MetricInfo } from "@/shared/lib/metric-info";

/** A parte do jogador na venda a descoberto ou na compra com margem. */
export const OWN_SHARE_METRIC: MetricInfo = {
  label: "Sua parte na operação",
  description: "o quanto da operação é seu de verdade",
  definition:
    "É o que sobra para você depois de pagar o que é emprestado, dividido pelo valor da posição: (garantia + valor comprado − empréstimo − valor vendido) ÷ valor da posição.",
  example:
    "Você compra R$ 4.000 em ações com R$ 2.000 seus e R$ 2.000 emprestados: sua parte é 50%. Se as ações caem para R$ 3.000, sobram R$ 1.000 seus: 33%.",
  reading:
    "A operação abre em 50%. Abaixo de 30% no fechamento vem a chamada de margem: você tem até o pregão seguinte para repor, ou o sistema fecha parte da operação até voltar a 50%. Quanto mais alta, mais folga.",
  format: (value) => displayPercent(value, 0),
};

/** O preço de fechamento que dispara a chamada de margem. */
export const CALL_PRICE_METRIC: MetricInfo = {
  label: "Preço da chamada de margem",
  description: "o fechamento que chama a margem",
  definition: "É o preço de fechamento em que a sua parte na operação cai a 30%, o limite antes da chamada de margem.",
  example:
    "Na venda a descoberto de 100 ações a R$ 40 com a garantia de 150%, a chamada vem se a ação fechar acima de R$ 46,15.",
  reading:
    "Quanto mais longe do preço de hoje, mais folga você tem. A chamada dá até o pregão seguinte para repor; sem reposição, o sistema fecha só a parte que devolve a operação a 50%.",
  format: (value) => String(value),
};
