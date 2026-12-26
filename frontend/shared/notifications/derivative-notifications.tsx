import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useNotificationPreferences } from "@/shared/hooks/useNotificationPreferences";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { closedToast, FUTURE_CONTRACT_TEXT, OPTION_KIND_LABELS } from "@/shared/lib/derivative-text";
import { displayDayMonth, displayMoney } from "@/shared/lib/utils/display";

/**
 * Dono único dos avisos de opções e contratos futuros: a chamada de garantia e a posição que o jogo
 * encerrou. O aviso da conta de uma gestora vai a quem a opera, diz o nome dela e leva à carteira dela.
 */
export function DerivativeNotifications() {
  const navigate = useNavigate();
  const { isToastOn } = useNotificationPreferences();
  const { accounts } = useActiveAccount();

  const fundName = (account: number | null) =>
    account === null ? null : (accounts?.find((item) => item.fund_id === account)?.name ?? "gestora");
  const portfolioAction = (account: number | null) => ({
    label: "Ver carteira",
    onClick: () => void navigate(account === null ? "/portfolio" : `/funds/${account}?tab=portfolio`),
  });

  useRealtime("derivative_closed", ({ closed, account }) => {
    if (!isToastOn("DERIVATIVES")) return;
    const { title, description } = closedToast(closed, fundName(account));
    const show = Number(closed.result) < 0 ? toast.warning : toast.success;
    show(title, { description, action: portfolioAction(account) });
  });

  useRealtime("derivative_call", ({ call, account }) => {
    if (!isToastOn("DERIVATIVES")) return;
    const fund = fundName(account);
    const subject =
      call.contract !== null
        ? FUTURE_CONTRACT_TEXT[call.contract].one
        : `${OPTION_KIND_LABELS[call.kind!].toLowerCase()} de ${call.ticker}`;
    toast.warning(`${fund === null ? "" : `Na ${fund}: `}Faltam ${displayMoney(call.amount)} no caixa`, {
      description: `Sem esse dinheiro até a abertura de ${displayDayMonth(call.deadline)}, o jogo fecha a posição: ${subject} (${call.code}).`,
      action: portfolioAction(account),
    });
  });

  return null;
}
