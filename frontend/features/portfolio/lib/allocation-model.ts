import type { PortfolioState } from "@/types";
import { lockedLabels } from "@/shared/lib/locked-assets";

export type ClassKey = "variable" | "fixed" | "claims" | "defaults" | "derivatives" | "cash" | "locked";

const CLASS_META: Record<ClassKey, { label: string | undefined; color: string }> = {
  variable: { label: "Renda variável", color: "var(--chart-1)" },
  fixed: { label: "Renda fixa", color: "var(--chart-2)" },
  claims: { label: "A receber de banco", color: "var(--chart-5)" },
  defaults: { label: "Créditos de calote", color: "var(--chart-6)" },
  derivatives: { label: "Opções e futuros", color: "var(--chart-4)" },
  cash: { label: "Caixa", color: "var(--input)" },
  // O nome da conta travada vem dos tipos que o jogador tem (patrimônio travado da profissão)
  locked: { label: undefined, color: "var(--chart-7)" },
};

/** Quantos ativos a lista mostra antes de juntar o resto em "Outros". */
const ASSET_LIMIT = 8;

export type ClassSlice = {
  key: ClassKey;
  label: string;
  color: string;
  value: number;
  /** Parte do que o jogador tem (caixa, investido e conta travada), de 0 a 1 */
  fraction: number;
};

export type AssetRow = {
  name: string;
  color: string;
  value: number;
  fraction: number;
  /** Quantos ativos o "Outros" reúne; ausente nos ativos individuais */
  count: number | undefined;
};

const fractionOf = (value: number, total: number) => (total > 0 ? value / total : 0);

/** As classes com dinheiro, na ordem renda variável, renda fixa, a receber de banco, créditos de calote, opções e futuros, caixa e conta travada (o FGTS ou o capital da empresa). */
export function classSlices(portfolio: PortfolioState): ClassSlice[] {
  const total = Number(portfolio.assets_value);
  const values: Record<ClassKey, number> = {
    variable: Number(portfolio.variable_income_value),
    fixed: Number(portfolio.fixed_income_value),
    claims: Number(portfolio.bank_claims?.value ?? 0),
    defaults: Number(portfolio.debenture_claims?.value ?? 0),
    derivatives: Number(portfolio.derivatives?.value ?? 0),
    cash: Number(portfolio.cash),
    locked: Number(portfolio.locked_value),
  };
  return (Object.keys(CLASS_META) as ClassKey[])
    .filter((key) => values[key] > 0)
    .map((key) => ({
      key,
      label: CLASS_META[key].label ?? lockedLabels(portfolio),
      color: CLASS_META[key].color,
      value: values[key],
      fraction: fractionOf(values[key], total),
    }));
}

/** Quantos ativos o jogador tem, de qualquer classe. */
export function assetCount(portfolio: PortfolioState) {
  return [...portfolio.variable_income, ...portfolio.fixed_income].filter((p) => Number(p.current_value) > 0).length;
}

/** Os maiores ativos de qualquer classe, do maior para o menor; o que passa do limite vira uma linha "Outros". */
export function topAssets(portfolio: PortfolioState, limit = ASSET_LIMIT): AssetRow[] {
  const total = Number(portfolio.assets_value);
  const assets = [
    ...portfolio.variable_income.map((p) => ({
      name: p.ticker,
      value: Number(p.current_value),
      color: CLASS_META.variable.color,
    })),
    ...portfolio.fixed_income.map((p) => ({
      name: p.asset.name,
      value: Number(p.current_value),
      color: CLASS_META.fixed.color,
    })),
  ]
    .filter((a) => a.value > 0)
    .sort((a, b) => b.value - a.value);

  const rows = assets
    .slice(0, limit)
    .map((a): AssetRow => ({ ...a, fraction: fractionOf(a.value, total), count: undefined }));
  const rest = assets.slice(limit);
  if (rest.length === 0) return rows;

  const restValue = rest.reduce((sum, a) => sum + a.value, 0);
  return [
    ...rows,
    {
      name: "Outros",
      color: "var(--faint-foreground)",
      value: restValue,
      fraction: fractionOf(restValue, total),
      count: rest.length,
    },
  ];
}
