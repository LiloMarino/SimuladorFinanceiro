import { TriangleAlert } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { FUTURE_CONTRACT_TEXT, OPTION_KIND_LABELS } from "@/shared/lib/derivative-text";
import { displayDayMonth, displayMoney } from "@/shared/lib/utils/display";
import type { DerivativeCall } from "@/types";

/** As chamadas de garantia em aberto: quanto falta, até quando e o que o jogo fecha sem o dinheiro. */
export function DerivativeCallBanner({ calls }: { calls: DerivativeCall[] }) {
  return calls.map((call) => (
    <Alert key={call.code} variant="destructive">
      <TriangleAlert />
      <AlertTitle>
        Faltam {displayMoney(call.amount)} {call.contract !== null ? "para o acerto de hoje" : "de garantia"}.
      </AlertTitle>
      <AlertDescription>
        Tenha esse dinheiro no caixa até a abertura de {displayDayMonth(call.deadline)}, ou o jogo fecha{" "}
        {call.contract !== null
          ? `o seu ${FUTURE_CONTRACT_TEXT[call.contract].one}`
          : `a sua ${OPTION_KIND_LABELS[call.kind!].toLowerCase()} de ${call.ticker}`}{" "}
        ({call.code}).
      </AlertDescription>
    </Alert>
  ));
}
