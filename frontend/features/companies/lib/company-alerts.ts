import { displayNumber } from "@/shared/lib/utils/display";
import type { CompanyPanel } from "@/types";
import { idleFactories, upcomingPlan } from "./company-plan";

/** Abaixo disto, o caixa vira aviso. */
const LOW_CASH_MONTHS = 3;

type CompanyAlert = { key: "cash" | "idle"; title: string; detail: string };

/** Os avisos do painel: caixa curto e fábrica sem o que fazer. */
export function companyAlerts(panel: CompanyPanel): CompanyAlert[] {
  if (panel.broken_on !== null) return [];
  const alerts: CompanyAlert[] = [];
  const months = panel.months_of_cash === null ? null : Number(panel.months_of_cash);
  if (months !== null && months < LOW_CASH_MONTHS) {
    const shown = displayNumber(months, 1);
    alerts.push({
      key: "cash",
      title: `O caixa paga ${shown} ${shown === "1,0" ? "mês" : "meses"} no ritmo de agora.`,
      detail:
        "Se faltar dinheiro para a folha ou a dívida na virada do mês, a empresa quebra. Um aporte ou um plano mais enxuto dão fôlego.",
    });
  }
  const idle = idleFactories(panel, upcomingPlan(panel).production);
  if (idle > 0) {
    alerts.push({
      key: "idle",
      title: idle === 1 ? "1 fábrica vai ficar parada." : `${idle} fábricas vão ficar paradas.`,
      detail:
        "O plano produz menos do que as fábricas prontas fazem. A folha delas continua e encarece cada unidade: produza mais ou feche uma.",
    });
  }
  return alerts;
}
