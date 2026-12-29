import { displayNumber } from "@/shared/lib/utils/display";
import type { CompanyPanel } from "@/types";
import { capacityOf, idleFactories, upcomingPlan } from "./company-plan";

/** Abaixo disto, o caixa vira aviso. */
const LOW_CASH_MONTHS = 3;

type CompanyAlert = {
  key: "cash" | "idle" | "capacity";
  title: string;
  detail: string;
  /** O que resolve: pôr dinheiro, mexer na produção do plano ou abrir uma fábrica */
  action: "contribute" | "plan" | "factory";
};

/** O que na empresa pede uma decisão: caixa curto, fábrica sem o que fazer e venda perdida por falta de produto. */
export function companyAlerts(panel: CompanyPanel): CompanyAlert[] {
  const alerts: CompanyAlert[] = [];
  const months = panel.months_of_cash === null ? null : Number(panel.months_of_cash);
  const { production } = upcomingPlan(panel);
  if (months !== null && months < LOW_CASH_MONTHS) {
    const shown = displayNumber(months, 1);
    alerts.push({
      key: "cash",
      title: `O caixa paga ${shown} ${shown === "1,0" ? "mês" : "meses"} no ritmo de agora.`,
      detail:
        "Se faltar dinheiro para a folha ou a dívida na virada do mês, a empresa quebra. Um aporte ou um plano mais enxuto dão fôlego.",
      action: "contribute",
    });
  }
  const idle = idleFactories(panel, production);
  if (idle > 0) {
    alerts.push({
      key: "idle",
      title: idle === 1 ? "1 fábrica vai ficar parada." : `${idle} fábricas vão ficar paradas.`,
      detail:
        "O plano produz menos do que as fábricas prontas fazem. A folha delas continua e encarece cada unidade: produza mais ou feche uma.",
      action: "plan",
    });
  }
  // Com fábrica em obra, a capacidade nova já está a caminho e só resta usar a de hoje
  if (panel.last_month?.limit === "CAPACITY" && idle === 0) {
    const room = production < capacityOf(panel);
    if (room || panel.factories.every((factory) => factory.ready)) {
      alerts.push({
        key: "capacity",
        title: "A fábrica segurou a venda no último mês.",
        detail: room
          ? "Havia quem comprasse e faltou produto. As fábricas prontas fazem mais do que o plano pede."
          : "Havia quem comprasse e faltou produto. Produzir mais pede uma fábrica nova.",
        action: room ? "plan" : "factory",
      });
    }
  }
  return alerts;
}
