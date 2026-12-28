import { TriangleAlert } from "lucide-react";
import type { ReactNode } from "react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayIsoDate, displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";

type RunNoticeProps = {
  panel: BankPanel;
  /** O banco no automático, com o aporte travado */
  frozen: boolean;
  /** O botão que resolve */
  action?: ReactNode;
};

/** A corrida para sacar, no topo do painel: o que está acontecendo, o que o dono faz e até quando. */
export function RunNotice({ panel, frozen, action }: RunNoticeProps) {
  const rate = displayPercent(panel.run_rate, 0);
  const minimum = displayPercent(panel.minimum_basel, 1);
  const critical = displayPercent(panel.critical_basel, 0);

  return (
    <Alert variant="destructive" tone="strong">
      <TriangleAlert />
      <AlertTitle>
        Corrida para sacar: o público tira {rate} por dia do CDB de liquidez diária ({displayMoney(panel.run_amount)}{" "}
        hoje)
      </AlertTitle>
      <AlertDescription>
        <p>
          A Basileia está em {panel.basel === null ? "—" : BASEL.format(Number(panel.basel))}, abaixo de {minimum}: o
          banco tem pouco dinheiro próprio para o que emprestou. Enquanto isso ele não empresta nem paga lucro, e quebra
          no dia em que faltar caixa para um pagamento.{" "}
          {frozen
            ? "O aporte está travado enquanto o banco segue no automático."
            : `Aporte ${displayMoney(panel.capital_to_minimum)} para voltar a ${minimum}.`}
        </p>
        {panel.deadline && (
          <p>
            <b className="font-semibold">
              Volte a {critical} até {displayIsoDate(panel.deadline)}
            </b>
            , ou o Banco Central liquida o banco.
          </p>
        )}
        {action && <div>{action}</div>}
      </AlertDescription>
    </Alert>
  );
}
