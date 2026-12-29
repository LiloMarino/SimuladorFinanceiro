import { TrendingUp } from "lucide-react";
import { toast } from "sonner";
import { CreditGradeChange } from "@/shared/components/credit-grade-change";
import { useNotificationPreferences } from "@/shared/hooks/useNotificationPreferences";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { displaySelicSpread, displayWholePercent, isDowngrade } from "@/shared/lib/credit";
import { displayMoney, displayMonthName } from "@/shared/lib/utils/display";

/**
 * Dono único dos avisos de crédito em tempo real: cada evento avisa do que aconteceu. O dado da tela de
 * crédito chega por `credit_update` e o da carteira por `portfolio_update`.
 */
export function CreditNotifications() {
  const { isToastOn } = useNotificationPreferences();

  useRealtime("credit_installment_paid", (event) => {
    if (!isToastOn("CREDIT_PAYMENTS")) return;
    toast.success("Parcela paga", {
      description: `${event.loan_number === null ? "Consignado" : `Empréstimo ${event.loan_number}`} · ${displayMoney(event.amount)} · ${event.installment_number} de ${event.total_installments}`,
    });
  });

  useRealtime("credit_monthly_summary", (event) => {
    if (!isToastOn("CREDIT_PAYMENTS")) return;
    toast.success(`Parcelas de ${displayMonthName(event.month)} pagas`, {
      description: `${event.installments} ${event.installments === 1 ? "parcela" : "parcelas"} · ${displayMoney(event.amount)}`,
    });
  });

  // Atraso e parcela sem caixa são pendências: o aviso nasce na lista de pendências

  useRealtime("credit_rating_changed", (event) => {
    if (!isToastOn("CREDIT_RATING")) return;
    const description =
      event.spread === null
        ? "Sem crédito novo nesta nota."
        : `Próximos empréstimos a ${displaySelicSpread(event.spread)}, limite de ${displayWholePercent(event.debt_limit)}.`;
    const upgraded = event.after !== "D" && !isDowngrade(event.before, event.after);
    const show = event.after === "D" ? toast.error : upgraded ? toast.success : toast.warning;
    // A subida de nota leva a seta de alta; rebaixamento e nota D ficam com o ícone do tipo
    show(
      <span className="inline-flex items-center gap-2">
        Nota de risco
        <CreditGradeChange before={event.before} after={event.after} />
      </span>,
      { description, icon: upgraded ? <TrendingUp className="size-4 text-toast-success" /> : undefined },
    );
  });

  useRealtime("credit_loan_paid_off", (event) => {
    if (!isToastOn("CREDIT_PAYMENTS")) return;
    const saved = Number(event.interest_saved);
    toast.success(`Empréstimo ${event.loan_number} quitado`, {
      description:
        saved > 0
          ? `Você pagou ${displayMoney(event.amount)} e deixou de pagar ${displayMoney(saved)} de juro.`
          : `Você pagou ${displayMoney(event.amount)}.`,
    });
  });

  return null;
}
