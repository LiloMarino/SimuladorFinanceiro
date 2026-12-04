import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { callToast, cutToast } from "@/shared/lib/margin-call-toast";
import { useNotificationPreferences } from "@/shared/hooks/useNotificationPreferences";
import { useRealtime } from "@/shared/hooks/useRealtime";

/**
 * Dono único dos avisos de chamada de margem: a operação chamada ao fechamento do pregão e o corte
 * forçado da abertura. A posição e a pendência chegam pelos próprios avisos.
 */
export function MarginCallNotifications() {
  const navigate = useNavigate();
  const { isToastOn } = useNotificationPreferences();

  useRealtime("margin_call", (event) => {
    if (!isToastOn("MARGIN_CALL")) return;

    for (const call of event.calls) {
      const text = callToast(call);
      toast.warning(text.title, {
        description: text.description,
        action: { label: "Ver ativo", onClick: () => void navigate(`/variable-income/${call.ticker}`) },
      });
    }
    for (const cut of event.cuts) {
      const text = cutToast(cut);
      toast.error(text.title, {
        description: text.description,
        action: { label: "Ver ativo", onClick: () => void navigate(`/variable-income/${cut.ticker}`) },
      });
    }
  });

  return null;
}
