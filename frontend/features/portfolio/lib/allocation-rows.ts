import type { PortfolioState } from "@/types";
import { lockedLabel } from "@/shared/lib/locked-assets";

export type AllocationRow = {
  label: string;
  value: string;
  /** Fração do patrimônio, como string decimal */
  pct: string;
  /** Cor do trecho, como classe de fundo ("bg-chart-1") */
  color: string;
  /** Regra de saída do patrimônio de profissão; ausente nas classes comuns */
  exitRule?: string;
};

/** Cada patrimônio de profissão fora do caixa é uma linha com o nome do tipo, a cor do patrimônio travado e o percentual que o servidor calcula para ele. */
export function allocationRows(portfolio: PortfolioState): AllocationRow[] {
  return [
    {
      label: "Renda variável",
      value: portfolio.variable_income_value,
      pct: portfolio.variable_income_networth_pct,
      color: "bg-chart-1",
    },
    {
      label: "Renda fixa",
      value: portfolio.fixed_income_value,
      pct: portfolio.fixed_income_networth_pct,
      color: "bg-chart-2",
    },
    // A linha existe quando a conta tem opção ou contrato futuro
    ...(portfolio.derivatives
      ? [
          {
            label: "Opções e futuros",
            value: portfolio.derivatives.value,
            pct: portfolio.derivatives.networth_pct,
            color: "bg-chart-5",
          },
        ]
      : []),
    { label: "Caixa", value: portfolio.cash, pct: portfolio.cash_pct, color: "bg-input" },
    ...portfolio.locked_assets.map((asset) => ({
      label: lockedLabel(asset.kind),
      value: asset.value,
      pct: asset.networth_pct,
      color: "bg-chart-7",
      exitRule: asset.exit_rule,
    })),
  ];
}

/** Tudo o que está fora do caixa: o investido, as opções e os futuros e o patrimônio travado da profissão, com a fração do patrimônio que pesam juntos. */
export function outsideCash({
  invested_value,
  invested_pct,
  locked_value,
  locked_networth_pct,
  derivatives,
}: PortfolioState) {
  return {
    value: Number(invested_value) + Number(locked_value) + Number(derivatives?.value ?? 0),
    pct: Number(invested_pct) + Number(locked_networth_pct) + Number(derivatives?.networth_pct ?? 0),
  };
}
