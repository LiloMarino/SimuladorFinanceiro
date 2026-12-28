import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayPercent } from "@/shared/lib/utils/display";

export const BASEL: MetricInfo = {
  label: "Basileia",
  description: "Quanto do que o banco emprestou é dinheiro dele mesmo",
  definition:
    "De cada R$ 100 emprestados, já pesados pelo risco, quanto é dinheiro do próprio banco. O resto é dinheiro de quem aplicou nele.",
  example: "Ex.: R$ 150 de patrimônio para R$ 1.000 de crédito pesado pelo risco é Basileia de 15%.",
  reading:
    "15% é folgado. Abaixo de 10,5% o banco para de emprestar e de pagar lucro. Muito alta, sobra dinheiro parado que poderia estar emprestado.",
  format: (value) => displayPercent(value, 1),
  topic: "bank-basel",
};
