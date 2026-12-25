import type { FundDetails } from "@/types";

type Composition = FundDetails["composition"];
type HoldingClass = Composition[number]["asset_class"];
type Positions = NonNullable<FundDetails["last_report"]>["positions"];

/** Nome e cor (classe de fundo e valor CSS para gráficos) de cada classe de ativo da carteira da gestora. */
export const HOLDING_CLASSES: Record<HoldingClass, { label: string; color: string; fill: string }> = {
  cash: { label: "Caixa", color: "bg-chart-3", fill: "var(--chart-3)" },
  stocks: { label: "Ações", color: "bg-chart-1", fill: "var(--chart-1)" },
  fixed_income: { label: "Renda fixa", color: "bg-chart-2", fill: "var(--chart-2)" },
  treasury: { label: "Tesouro", color: "bg-chart-4", fill: "var(--chart-4)" },
  derivatives: { label: "Opções e contratos futuros", color: "bg-chart-5", fill: "var(--chart-5)" },
  reserved: { label: "Caixa reservado em ordens", color: "bg-chart-7", fill: "var(--chart-7)" },
  collateral: {
    label: "Garantia das vendas a descoberto, opções e futuros",
    color: "bg-chart-6",
    fill: "var(--chart-6)",
  },
};

/** As posições de um relatório somadas por classe, na ordem em que as classes aparecem nelas. */
export function compositionOf(positions: Positions): Composition {
  const classes = [...new Set(positions.map((position) => position.asset_class))];
  return classes.map((assetClass) => {
    const held = positions.filter((position) => position.asset_class === assetClass);
    return {
      asset_class: assetClass,
      value: String(held.reduce((sum, position) => sum + Number(position.value), 0)),
      fraction: String(held.reduce((sum, position) => sum + Number(position.fraction), 0)),
    };
  });
}
