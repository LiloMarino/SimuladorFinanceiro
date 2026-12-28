import { normalizeNumberString } from "@/shared/lib/utils";
import { displayPercent } from "@/shared/lib/utils/display";
import type { BankCreditRequest, BankPanel, BankPlan } from "@/types";
import { percentToShare, shareToPercent, splitFromPlan, splitTotal, splitToBody, type Split } from "./bank-split";

type Cell = BankPanel["cells"][number];
type Grade = Cell["grade"];

export type CreditDraft = {
  grades: Split;
  lines: Split;
  targetBasel: string;
  cashReserve: string;
  /** O juro do banco em pontos ao ano sobre o de mercado */
  adjustment: number;
};

/** As notas que o banco atende, da melhor para a pior. */
export const GRADES = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC"] as const satisfies readonly Grade[];

/** Divisões prontas do dinheiro novo entre as notas, na ordem de `GRADES`. */
export const CREDIT_PRESETS = {
  safe: { label: "Seguro", shares: [30, 30, 25, 15, 0, 0, 0] },
  balanced: { label: "Equilibrado", shares: [10, 15, 25, 30, 20, 0, 0] },
  risky: { label: "Arriscado", shares: [0, 0, 10, 20, 30, 25, 15] },
} as const;

export type CreditPreset = keyof typeof CREDIT_PRESETS;

/** O valor de um campo de percentual como número. */
export const percentOf = (text: string | undefined) => Number(normalizeNumberString(text ?? "")) || 0;

export const presetGrades = (preset: CreditPreset): Split =>
  Object.fromEntries(GRADES.map((grade, index) => [grade, String(CREDIT_PRESETS[preset].shares[index])]));

/** O perfil pronto igual à divisão de hoje; nulo quando ela é do jeito do dono. */
export const presetOf = (grades: Split): CreditPreset | null =>
  (Object.keys(CREDIT_PRESETS) as CreditPreset[]).find((preset) =>
    GRADES.every((grade, index) => percentOf(grades[grade]) === CREDIT_PRESETS[preset].shares[index]),
  ) ?? null;

/** Quanto a divisão está longe de 100%: positivo falta, negativo passou. */
export const splitGap = (split: Split) => Math.round((100 - splitTotal(split)) * 100) / 100;

export const creditDraft = (plan: BankPlan): CreditDraft => ({
  grades: splitFromPlan(plan.grades),
  lines: splitFromPlan(plan.lines),
  targetBasel: shareToPercent(plan.target_basel),
  cashReserve: shareToPercent(plan.cash_reserve),
  adjustment: Math.round(Number(plan.credit_adjustment) * 10_000) / 100,
});

/** Por que o crédito ainda não pode ser salvo; nulo quando pode. */
export function creditReason(draft: CreditDraft, minimumBasel: string): string | null {
  if (splitGap(draft.grades) !== 0) return "Reparta 100% entre as notas para salvar.";
  if (splitGap(draft.lines) !== 0) return "Reparta 100% entre as linhas para salvar.";
  if (Number(percentToShare(draft.targetBasel)) < Number(minimumBasel)) {
    return `A Basileia alvo começa em ${displayPercent(minimumBasel, 1, { trim: true })}.`;
  }
  return null;
}

export const creditBody = (draft: CreditDraft) =>
  ({
    grades: splitToBody(draft.grades),
    lines: splitToBody(draft.lines),
    target_basel: percentToShare(draft.targetBasel),
    cash_reserve: percentToShare(draft.cashReserve),
    credit_adjustment: (draft.adjustment / 100).toFixed(4),
  }) as BankCreditRequest;

/** A procura ao juro do banco, em relação à do juro de mercado (1 = igual), da tabela que o servidor manda. */
export function demandAt(prices: BankPanel["credit_prices"], adjustment: number): number {
  const distance = (price: BankPanel["credit_prices"][number]) => Math.abs(Number(price.adjustment) * 100 - adjustment);
  const nearest = prices.reduce<BankPanel["credit_prices"][number] | undefined>(
    (best, price) => (best === undefined || distance(price) < distance(best) ? price : best),
    undefined,
  );
  return nearest === undefined ? 1 : Number(nearest.demand);
}

/** O crédito que a nota e a linha ainda pedem aos bancos ao juro do banco. */
export const roomFor = (cell: Pick<Cell, "market_cap" | "market_lent">, demand: number) =>
  Math.max(0, Number(cell.market_cap) * demand - Number(cell.market_lent));

/**
 * O que a divisão rende e perde em um ano, por real emprestado: a média das notas e linhas pelo peso de cada uma.
 * Nulo sem nada repartido.
 */
export function creditEffect(cells: readonly Cell[], draft: Pick<CreditDraft, "grades" | "lines" | "adjustment">) {
  let weights = 0;
  let interest = 0;
  let losses = 0;
  for (const cell of cells) {
    const weight = percentOf(draft.grades[cell.grade]) * percentOf(draft.lines[cell.line]);
    weights += weight;
    interest += weight * (Number(cell.rate) + draft.adjustment / 100);
    losses += weight * Number(cell.default_rate);
  }
  if (weights === 0) return null;
  return { interest: interest / weights, losses: losses / weights, net: (interest - losses) / weights };
}

/** O juro médio dos empréstimos em aberto; nulo sem crédito. */
export function averageLoanRate(cells: readonly Pick<Cell, "current" | "contract_rate">[]): number | null {
  const lent = cells.reduce((total, cell) => total + Number(cell.current), 0);
  if (lent <= 0) return null;
  return cells.reduce((total, cell) => total + Number(cell.current) * Number(cell.contract_rate), 0) / lent;
}
