import { Handshake } from "lucide-react";
import { Alert, AlertAction, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { useBase } from "../hooks/queries/useBase";
import { groupsLabel, monthlyLabel } from "../lib/base";

type BreakOrientationAlertProps = {
  abbr: string;
  pending: boolean;
  onCancel: () => void;
  onConfirm: () => void;
};

/** A confirmação do Não que rompe o acordo: o que o aliado perde, antes do clique. */
export function BreakOrientationAlert({ abbr, pending, onCancel, onConfirm }: BreakOrientationAlertProps) {
  const { data: base } = useBase();
  const deal = base?.my_deal;

  return (
    <Alert variant="warning">
      <Handshake />
      <AlertTitle>Orientar Não rompe o acordo com o governo</AlertTitle>
      <AlertDescription>
        {deal
          ? `O ${abbr} perde a emenda de ${monthlyLabel(deal.monthly)} por mês, e ${groupsLabel(deal.government_groups).toLowerCase()} somam rejeição ao partido.`
          : `O ${abbr} perde a emenda e soma rejeição.`}
      </AlertDescription>
      <AlertAction>
        <span className="flex gap-2">
          <Button size="xs" variant="outline" onClick={onCancel}>
            Voltar para Sim
          </Button>
          <Button size="xs" variant="destructive" disabled={pending} onClick={onConfirm}>
            Orientar Não e romper
          </Button>
        </span>
      </AlertAction>
    </Alert>
  );
}
