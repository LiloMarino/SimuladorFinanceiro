import { useState } from "react";
import { TriangleAlert } from "lucide-react";
import { toast } from "sonner";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/shared/components/ui/alert-dialog";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";
import type { DebentureClaim } from "@/types";
import { useSellDebentureClaim } from "../hooks/mutations/useSellDebentureClaim";
import { recoveryLabel } from "../lib/debentures";

type DebentureClaimCardProps = {
  claim: DebentureClaim;
};

/**
 * O calote de uma debênture da carteira: quanto a empresa devia e a escolha entre receber a oferta à
 * vista hoje ou esperar o acordo. Não escolher é esperar. A quebra da empresa de um jogador mostra o
 * que a liquidação dela pagou no mesmo dia.
 */
export function DebentureClaimCard({ claim }: DebentureClaimCardProps) {
  const [confirming, setConfirming] = useState(false);
  const sell = useSellDebentureClaim(claim.claim_id);
  const settled = claim.paid !== null;
  const liquidated = claim.issuer.company_id !== null;
  const tax = Number(claim.tax ?? 0);
  // O que a empresa pagou ao credor, antes do imposto
  const paid = <b className="font-mono font-semibold">{displayMoney(Number(claim.paid ?? 0) + tax)}</b>;
  const offer = claim.cash_offer;
  const recovery = recoveryLabel(claim.min_recovery, claim.max_recovery);

  return (
    <Card variant={settled ? "default" : "destructive"}>
      <CardHeader>
        <CardTitle>
          <span className="flex items-center gap-2">
            <TriangleAlert className="size-4 shrink-0" aria-hidden />
            {liquidated ? `A ${claim.issuer.name} quebrou` : `Calote da ${claim.issuer.name}`}
          </span>
        </CardTitle>
        <CardDescription>
          {liquidated ? "A empresa quebrou em" : "A empresa deixou de pagar em"} {displayIsoDate(claim.defaulted_on)}.
          Ela devia {displayMoney(claim.owed)} a você nessa debênture.
        </CardDescription>
      </CardHeader>

      <CardContent>
        <div className="grid gap-3">
          {settled ? (
            <p className="text-sm">
              {liquidated ? (
                <>A liquidação da empresa pagou {paid} no mesmo dia.</>
              ) : (
                <>
                  O acordo pagou {paid} em {displayIsoDate(claim.settles_on)}.
                </>
              )}
              {tax > 0 && (
                <>
                  {" "}
                  Com {displayMoney(tax)} de IR sobre o rendimento, entraram {displayMoney(claim.paid ?? "0")} no seu
                  caixa.
                </>
              )}
            </p>
          ) : (
            <>
              <div className={offer === null ? "grid gap-3" : "grid gap-3 sm:grid-cols-2"}>
                {offer !== null && (
                  <div className="grid content-start gap-2 rounded-lg border border-info-border bg-info-soft/50 px-3.5 py-3">
                    <b className="text-[13px] font-semibold">Receber {displayMoney(offer)} agora</b>
                    <span className="text-xs text-muted-foreground">
                      Um comprador paga hoje pelo seu crédito, e o que o acordo pagar depois passa a ser dele.
                    </span>
                    <Button className="justify-self-start" size="sm" onClick={() => setConfirming(true)}>
                      Receber {displayMoney(offer)}
                    </Button>
                  </div>
                )}
                <div className="grid content-start gap-2 rounded-lg border border-border bg-card px-3.5 py-3">
                  <b className="text-[13px] font-semibold">
                    Esperar até {displayIsoDate(claim.settles_on)}: {recovery}
                  </b>
                  <span className="text-xs text-muted-foreground">
                    É o que o acordo da recuperação judicial costuma pagar aos credores. O valor certo só se sabe no
                    dia.
                  </span>
                </div>
              </div>
              {offer !== null && claim.cash_offer_until !== null && (
                <p className="text-xs text-muted-foreground">
                  Se você não escolher, espera o acordo. A oferta à vista vale até{" "}
                  {displayIsoDate(claim.cash_offer_until)}.
                </p>
              )}
            </>
          )}
        </div>
      </CardContent>

      {offer !== null && (
        <AlertDialog open={confirming} onOpenChange={(open) => !sell.isPending && setConfirming(open)}>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Receber {displayMoney(offer)} agora?</AlertDialogTitle>
              <AlertDialogDescription>
                O dinheiro entra no caixa hoje, e você abre mão do que o acordo pagar em{" "}
                {displayIsoDate(claim.settles_on)} ({recovery}).
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel variant="outline">Esperar o acordo</AlertDialogCancel>
              <AlertDialogAction
                disabled={sell.isPending}
                onClick={() =>
                  sell.mutate(undefined, {
                    onSuccess: () => {
                      toast.success(`${displayMoney(offer)} recebidos pelo crédito da ${claim.issuer.name}`);
                      setConfirming(false);
                    },
                  })
                }
              >
                {sell.isPending && <Spinner />}
                Receber {displayMoney(offer)}
              </AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      )}
    </Card>
  );
}
