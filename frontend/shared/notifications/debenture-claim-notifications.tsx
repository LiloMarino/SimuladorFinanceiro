import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";

const TOAST_MS = 15_000;

/** Os avisos do calote de uma debênture e do pagamento do acordo, só para quem tinha o título; a carteira se renova. */
export function DebentureClaimNotifications() {
  const queryClient = useQueryClient();

  useRealtime("debenture_default", (event) => {
    void queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() });

    const lost = event.account === null ? "que você tinha" : "que a gestora tinha";
    toast.warning(`Calote da ${event.issuer}: ${displayMoney(event.owed)} ${lost}`, {
      description: `Na renda fixa: receba ${displayMoney(event.cash_offer)} agora, até ${displayIsoDate(event.cash_offer_until)}, ou espere o acordo em ${displayIsoDate(event.settles_on)}.`,
      duration: TOAST_MS,
    });
  });

  useRealtime("debenture_claim_paid", ({ issuer, received, tax, account }) => {
    void queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() });

    const where = account === null ? "no caixa" : "no caixa da gestora";
    toast.info(`Acordo da ${issuer}: ${displayMoney(received)} ${where}`, {
      description: Number(tax) > 0 ? `Já sem ${displayMoney(tax)} de imposto` : "O calote está encerrado",
      duration: TOAST_MS,
    });
  });

  return null;
}
