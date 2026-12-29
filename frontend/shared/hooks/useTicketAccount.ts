import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import { accountTone } from "@/shared/lib/active-account";

/** A conta com que a boleta opera: a cor dela, a trava e a cor do botão de enviar. */
export function useTicketAccount() {
  const { fund } = useActiveAccount();
  const tradeLock = useTradeLock();
  const tone = accountTone(fund);

  return {
    fund,
    tone,
    tradeLock,
    locked: tradeLock !== null,
    /** Na conta pessoal a cor diz o lado da ordem; nas outras, a conta */
    submitVariant: (selling: boolean) => (tone === "personal" ? (selling ? "destructive" : "success") : tone),
  };
}
