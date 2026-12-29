import { displayNumber } from "@/shared/lib/utils/display";
import { amountOf, moneyToBody, moneyToField } from "@/shared/lib/utils/money-field";
import type { CompanyFactory, CompanyPanel, CompanyPlan, CompanyPlanRequest } from "@/types";

/** O plano como o dono o digita: dinheiro e unidades em texto, a retirada em pontos de 0 a 100. */
export type PlanFields = {
  price: string;
  production: string;
  qualityBudget: string;
  payout: number;
};

/** O plano gravado, nos campos do formulário. */
export function planFieldsOf(plan: CompanyPlan): PlanFields {
  return {
    price: moneyToField(plan.price),
    production: String(plan.production),
    qualityBudget: moneyToField(plan.quality_budget),
    payout: Math.round(Number(plan.payout) * 100),
  };
}

const unitsOf = (text: string) => Number(text.replace(/\D/g, "")) || 0;

/** O corpo do plano; nulo enquanto o preço está vazio, porque o servidor pede preço acima de zero. */
export function planRequestOf(fields: PlanFields): CompanyPlanRequest | null {
  if (amountOf(fields.price) <= 0) return null;
  return {
    price: moneyToBody(fields.price),
    production: unitsOf(fields.production),
    quality_budget: moneyToBody(fields.qualityBudget || "0"),
    payout: (fields.payout / 100).toFixed(4),
  };
}

/** Os valores se comparam como número: "95.5" e "95.50" são o mesmo plano. */
export const samePlan = (a: CompanyPlanRequest, b: CompanyPlanRequest) =>
  Number(a.price) === Number(b.price) &&
  a.production === b.production &&
  Number(a.quality_budget) === Number(b.quality_budget) &&
  Number(a.payout) === Number(b.payout);

/** Se o formulário mudou alguma coisa do plano que vale no mês seguinte. */
export function planChanged(fields: PlanFields, plan: CompanyPlan): boolean {
  const request = planRequestOf(fields);
  return request === null || !samePlan(request, plan);
}

/** O plano que vai valer no mês seguinte: o marcado, ou o de agora quando não há mudança. */
export const upcomingPlan = (panel: CompanyPanel) => panel.next_plan ?? panel.plan;

/** As fábricas que já produzem. */
const readyFactories = (panel: CompanyPanel) => panel.factories.filter((factory) => factory.ready);

/** Quantas unidades por mês as fábricas prontas fazem. */
export const capacityOf = (panel: CompanyPanel) => readyFactories(panel).length * panel.sector_info.factory_capacity;

/** Quantas fábricas prontas o plano deixa sem nada para fazer. */
export function idleFactories(panel: CompanyPanel, production: number): number {
  const ready = readyFactories(panel).length;
  const busy = Math.ceil(production / panel.sector_info.factory_capacity);
  return Math.max(0, ready - busy);
}

/** O aviso do campo de produção quando o plano passa do que as fábricas fazem; nulo quando cabe. */
export function productionWarning(panel: CompanyPanel, production: number): string | null {
  const capacity = capacityOf(panel);
  if (production <= capacity) return null;
  return `As fábricas prontas fazem ${displayNumber(capacity, 0)} unidades por mês: a produção para aí.`;
}

/** O que fechar a fábrica faz com o caixa: metade do valor contábil volta, e a que já produz paga 3 folhas de rescisão. */
export function closingOutcome(factory: CompanyFactory, wages: string) {
  const refund = Number(factory.book_value) / 2;
  const severance = factory.ready ? Number(wages) * 3 : 0;
  return { refund, severance, net: refund - severance };
}

/** Por que a empresa não abre uma fábrica agora; nulo quando abre. */
export function openFactoryBlock(panel: CompanyPanel): string | null {
  if (Number(panel.balance.cash) < Number(panel.sector_info.factory_cost)) return "O caixa não paga a fábrica.";
  return null;
}
