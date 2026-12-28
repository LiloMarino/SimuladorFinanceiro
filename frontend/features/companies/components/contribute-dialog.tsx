import { useState } from "react";
import { CashField } from "@/features/ventures/components/cash-field";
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
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Spinner } from "@/shared/components/ui/spinner";
import { usePortfolio } from "@/shared/hooks/queries/usePortfolio";
import { amountOf, moneyToBody } from "@/shared/lib/utils/money-field";
import { useContributeToCompany } from "../hooks/mutations/useContributeToCompany";

type ContributeDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  companyId: number;
  companyName: string;
};

type ContributeFormProps = { onClose: () => void; companyId: number; cash: string };

/** O formulário nasce a cada abertura do diálogo, com o valor vazio. */
function ContributeForm({ onClose, companyId, cash }: ContributeFormProps) {
  const [text, setText] = useState("");
  const contribute = useContributeToCompany(companyId);
  const amount = amountOf(text);

  return (
    <>
      <DialogBody>
        <CashField
          id="company-contribution"
          kind="company-contribution"
          label="Quanto aportar"
          value={text}
          onChange={setText}
          cash={cash}
        />
      </DialogBody>
      <DialogFooter variant="divided">
        <Button variant="outline" onClick={onClose}>
          Cancelar
        </Button>
        <Button
          variant="company"
          disabled={amount <= 0 || amount > Number(cash) || contribute.isPending}
          onClick={() => contribute.mutate({ amount: moneyToBody(text) }, { onSuccess: onClose })}
        >
          {contribute.isPending && <Spinner />}
          Aportar
        </Button>
      </DialogFooter>
    </>
  );
}

/** Dinheiro do dono para o caixa da empresa. */
export function ContributeDialog({ open, onOpenChange, companyId, companyName }: ContributeDialogProps) {
  const { data: portfolio } = usePortfolio({ enabled: open });

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-120">
        <DialogHeader variant="divided">
          <DialogTitle>Aportar na {companyName}</DialogTitle>
          <DialogDescription>
            O dinheiro vai para o caixa da empresa, que passa a poder comprar mais material, e você recebe ações novas
            dela pelo patrimônio por ação do dia.
          </DialogDescription>
        </DialogHeader>
        {portfolio ? (
          <ContributeForm onClose={() => onOpenChange(false)} companyId={companyId} cash={portfolio.cash} />
        ) : (
          <DialogBody>
            <Skeleton className="h-24" />
          </DialogBody>
        )}
      </DialogContent>
    </Dialog>
  );
}
