import { useNavigate } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { useNotificationPreferences } from "@/shared/hooks/useNotificationPreferences";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { INCOME_LOSS_NAMES } from "@/shared/lib/professions";
import { queryKeys } from "@/shared/lib/queryKeys";
import { hasIndependenceGoal } from "@/shared/lib/game-types";
import { displayMonthName, displaySignedMoney } from "@/shared/lib/utils/display";

/** Dono único dos avisos da vida financeira: renova o que mudou e avisa de cada um. */
export function LifeNotifications() {
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  const { simulation } = useSimulation();
  const { isToastOn } = useNotificationPreferences();
  const current = simulation?.active ? simulation.simulation : null;
  const simulationId = current?.id ?? 0;
  const lifeEnabled = !!current?.life_enabled;
  // O histórico mora na Meta no viver de renda e na página da vida financeira nos demais
  const historyPath = current && hasIndependenceGoal(current.game_type) ? "/goal" : "/life";

  const showHistory = (highlightDate: string) => ({
    label: "Ver histórico",
    onClick: () => navigate(historyPath, { state: { highlightDate } }),
  });

  useRealtime(
    "life_event",
    (event) => {
      void queryClient.invalidateQueries({
        queryKey: queryKeys.lifeHistoryAll(simulationId),
      });

      if (!isToastOn("LIFE_EVENT")) return;

      // O imprevisto que corta o salário não tira dinheiro do caixa: o aviso fala do mês seguinte
      if (event.effect === "SKIP_NEXT_SALARY") {
        const lost = event.income_loss ? INCOME_LOSS_NAMES[event.income_loss] : null;
        toast.warning(`Imprevisto: ${(lost?.event ?? event.label).toLowerCase()}`, {
          description: `${lost ? lost.missing.charAt(0).toUpperCase() + lost.missing.slice(1) : "O salário"} de ${displayMonthName(event.event_date, 1)} não entra; a despesa continua`,
          action: showHistory(event.event_date),
        });
        return;
      }
      // O imprevisto bom põe dinheiro no caixa de todos
      if (event.effect === "CASH_IN") {
        toast.success(`Imprevisto bom: ${event.label.toLowerCase()}`, {
          description: `${displaySignedMoney(Number(event.amount))} no caixa · todos receberam o mesmo`,
          action: showHistory(event.event_date),
        });
        return;
      }
      toast.warning(`Imprevisto: ${event.label.toLowerCase()}`, {
        description: `${displaySignedMoney(-Number(event.amount))} do caixa · todos receberam o mesmo`,
        action: showHistory(event.event_date),
      });
    },
    lifeEnabled,
  );

  useRealtime(
    "thirteenth_salary",
    (event) => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.lifeHistoryAll(simulationId) });

      if (!isToastOn("LIFE_EVENT")) return;

      const period =
        event.months === 12 ? "ano inteiro" : `${event.months} ${event.months === 1 ? "mês" : "meses"} do ano`;
      toast.success("13º salário", {
        description: `${displaySignedMoney(Number(event.amount))} no caixa · ${period} na profissão`,
      });
    },
    lifeEnabled,
  );

  useRealtime(
    "overtime_available",
    () => {
      void queryClient.invalidateQueries({
        queryKey: queryKeys.lifeHistoryAll(simulationId),
      });
      void queryClient.invalidateQueries({ queryKey: queryKeys.profession(simulationId) });

      if (!isToastOn("LIFE_EVENT")) return;

      toast.info("A hora extra pode voltar", {
        description: "O PIB de 12 meses voltou a zero: você pode ligar a hora extra de novo",
        action: { label: "Ver a profissão", onClick: () => void navigate("/profession") },
      });
    },
    lifeEnabled,
  );

  useRealtime(
    "exam_result",
    (event) => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.lifeHistoryAll(simulationId) });
      void queryClient.invalidateQueries({ queryKey: queryKeys.profession(simulationId) });
      void queryClient.invalidateQueries({ queryKey: queryKeys.lifeStatusAll() });

      if (!isToastOn("LIFE_EVENT")) return;

      const action = { label: "Ver a profissão", onClick: () => void navigate("/profession") };
      if (event.passed) {
        toast.success("Passou no concurso", {
          description: "Você virou Servidor, com estabilidade",
          action,
        });
        return;
      }
      toast.warning("Não passou no concurso", {
        description: "Você volta à renda do setor; dá para se inscrever no próximo edital",
        action,
      });
    },
    lifeEnabled,
  );

  useRealtime(
    "house_report_issued",
    () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.housePicks(simulationId) });
      void queryClient.invalidateQueries({ queryKey: queryKeys.profession(simulationId) });
    },
    lifeEnabled,
  );

  return null;
}
