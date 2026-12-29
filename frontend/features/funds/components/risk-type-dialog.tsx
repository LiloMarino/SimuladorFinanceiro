import { CalendarClock, Vote } from "lucide-react";
import { useState } from "react";
import { RiskTypeControls } from "@/shared/components/risk-type-controls";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/shared/components/ui/dialog";
import { Spinner } from "@/shared/components/ui/spinner";
import { fundStage } from "@/shared/lib/fund-view";
import { plural } from "@/shared/lib/strategy-orders";
import type { FundDetails, FundRiskType } from "@/types";
import { useProposeFundRiskType } from "../hooks/mutations/useProposeFundRiskType";
import { useSetFundRiskType } from "../hooks/mutations/useSetFundRiskType";
import { againstToday, blockReason, optionOf, riskTypeTitle } from "../lib/fund-assembly";
import { InvestorsVoteNote } from "./investors-vote-note";

type RiskTypeFormProps = { fund: FundDetails; onOpenChange: (open: boolean) => void };

/** O formulário nasce a cada abertura, com o tipo em vigor. */
function RiskTypeForm({ fund, onOpenChange }: RiskTypeFormProps) {
  const current = fund.leverage.risk_type;
  const [riskType, setRiskType] = useState<FundRiskType>(current);
  const setType = useSetFundRiskType(fund.id);
  const propose = useProposeFundRiskType(fund.id);

  // Com cotistas a troca é votação; antes da listagem é decisão do gestor
  const voted = fundStage(fund) === "listed";
  const changed = riskType !== current;
  const reason = voted ? blockReason(optionOf(fund.assembly, "RISK_TYPE_CHANGE"), fund.assembly) : null;
  const mutation = voted ? propose : setType;

  const submit = () => mutation.mutate({ risk_type: riskType }, { onSuccess: () => onOpenChange(false) });

  return (
    <>
      <DialogBody>
        <RiskTypeControls value={riskType} onChange={setRiskType} idPrefix="change" />
        <Alert variant={voted && againstToday(fund.assembly) ? "warning" : "info"}>
          {voted ? <Vote /> : <CalendarClock />}
          <AlertTitle>{voted ? "A troca de tipo vai à assembleia" : "O tipo novo vale na hora"}</AlertTitle>
          <AlertDescription>
            {voted &&
              `${changed ? riskTypeTitle({ risk_type_from: current, risk_type_to: riskType }) : "A troca"} tem ${plural(fund.share_rules.assembly_sessions, "pregão", "pregões")} de votação dos cotistas e, aprovada, vale no fechamento do resultado. `}
            Uma operação já aberta acima do limite novo continua aberta: o que o limite impede é abrir outra.
            {voted && <InvestorsVoteNote vote={fund.assembly.automatic_vote} />}
          </AlertDescription>
        </Alert>
        {reason !== null && <p className="text-[13px] text-destructive">{reason}</p>}
      </DialogBody>
      <DialogFooter variant="divided">
        <Button variant="outline" onClick={() => onOpenChange(false)}>
          Cancelar
        </Button>
        <Button variant="fund" disabled={!changed || mutation.isPending || reason !== null} onClick={submit}>
          {mutation.isPending && <Spinner />}
          {voted ? "Levar à assembleia" : "Salvar o tipo"}
        </Button>
      </DialogFooter>
    </>
  );
}

type RiskTypeDialogProps = RiskTypeFormProps & { open: boolean };

/** Mudar o tipo de risco da gestora, que diz quanto ela pode alavancar e quanto de quem busca renda ela alcança. */
export function RiskTypeDialog({ open, onOpenChange, fund }: RiskTypeDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-145">
        <DialogHeader variant="divided">
          <DialogTitle>Tipo de risco de {fund.name}</DialogTitle>
          <DialogDescription>
            Quanto a gestora pode alavancar e quanto de quem busca renda ela alcança.
          </DialogDescription>
        </DialogHeader>
        <RiskTypeForm fund={fund} onOpenChange={onOpenChange} />
      </DialogContent>
    </Dialog>
  );
}
