import type { FundDetails } from "@/types";

type HoldingClass = FundDetails["composition"][number]["asset_class"];

/** Nome e cor (classe de fundo e valor CSS para gráficos) de cada classe de ativo da carteira da gestora. */
export const HOLDING_CLASSES: Record<HoldingClass, { label: string; color: string; fill: string }> = {
  cash: { label: "Caixa", color: "bg-chart-3", fill: "var(--chart-3)" },
  stocks: { label: "Ações", color: "bg-chart-1", fill: "var(--chart-1)" },
  fixed_income: { label: "Renda fixa", color: "bg-chart-2", fill: "var(--chart-2)" },
  treasury: { label: "Tesouro", color: "bg-chart-4", fill: "var(--chart-4)" },
  reserved: { label: "Caixa reservado em ordens", color: "bg-chart-7", fill: "var(--chart-7)" },
  collateral: { label: "Garantia das vendas a descoberto", color: "bg-chart-6", fill: "var(--chart-6)" },
};
