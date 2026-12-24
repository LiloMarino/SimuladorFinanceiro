import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { callToast, cutToast } from "@/shared/lib/margin-call-toast";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useNotificationPreferences } from "@/shared/hooks/useNotificationPreferences";
import { useRealtime } from "@/shared/hooks/useRealtime";

/**
 * Dono único dos avisos de chamada de margem: a operação chamada ao fechamento do pregão e o corte
 * forçado da abertura. A posição e a pendência chegam pelos próprios avisos. O aviso da conta de uma
 * gestora vai a quem a opera, diz o nome dela e leva à carteira dela.
 */
export function MarginCallNotifications() {
  const navigate = useNavigate();
  const { isToastOn } = useNotificationPreferences();
  const { accounts } = useActiveAccount();

  useRealtime("margin_call", (event) => {
    if (!isToastOn("MARGIN_CALL")) return;

    const { account } = event;
    const fund = account === null ? null : (accounts?.find((item) => item.fund_id === account)?.name ?? "gestora");
    const action = (ticker: string) =>
      account === null
        ? { label: "Ver ativo", onClick: () => void navigate(`/variable-income/${ticker}`) }
        : { label: "Ver carteira da gestora", onClick: () => void navigate(`/funds/${account}?tab=portfolio`) };

    for (const call of event.calls) {
      const text = callToast(call, fund);
      toast.warning(text.title, { description: text.description, action: action(call.ticker) });
    }
    for (const cut of event.cuts) {
      const text = cutToast(cut, fund);
      toast.error(text.title, { description: text.description, action: action(cut.ticker) });
    }
  });

  return null;
}
