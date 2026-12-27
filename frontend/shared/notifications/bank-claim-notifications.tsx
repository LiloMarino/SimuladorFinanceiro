import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { displayMoney } from "@/shared/lib/utils/display";

const TOAST_MS = 15_000;

/** O aviso do dia em que o FGC e o rateio pagam, só para quem recebeu; a carteira e a renda fixa se renovam. */
export function BankClaimNotifications() {
  const queryClient = useQueryClient();

  useRealtime("bank_claim_paid", ({ bank_name: bank, fgc, share, tax, account }) => {
    void queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() });
    void queryClient.invalidateQueries({ queryKey: queryKeys.fixedIncome() });

    const parts = [`FGC ${displayMoney(fgc)}`, `rateio ${displayMoney(share)}`];
    if (Number(tax) > 0) parts.push(`já sem ${displayMoney(tax)} de imposto`);
    const where = account === null ? "no caixa" : "no caixa da gestora";
    toast.info(`${bank}: ${displayMoney(Number(fgc) + Number(share))} ${where}`, {
      description: parts.join(" · "),
      duration: TOAST_MS,
    });
  });

  return null;
}
