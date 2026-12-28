import { useState } from "react";
import { KeyValueRow } from "@/shared/components/key-value-row";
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
import { displayMoney } from "@/shared/lib/utils/display";
import { amountOf, moneyToBody } from "@/shared/lib/utils/money-field";
import { useContributeToBank } from "../hooks/mutations/useContributeToBank";
import { useBankShares } from "../hooks/queries/useBankShares";
import { contributionPrice } from "../lib/bank-shares";
import { CashField } from "@/features/ventures/components/cash-field";

type ContributeDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  bankId: number;
  bankName: string;
};

type ContributeFormProps = { onClose: () => void; bankId: number; cash: string };

/** O formulário nasce a cada abertura do diálogo, com o valor vazio. */
function ContributeForm({ onClose, bankId, cash }: ContributeFormProps) {
  const [text, setText] = useState("");
  const contribute = useContributeToBank(bankId);
  const { data: shares } = useBankShares(bankId);
  const amount = amountOf(text);

  return (
    <>
      <DialogBody>
        <CashField id="bank-contribution" label="Quanto aportar" value={text} onChange={setText} cash={cash} />
        {shares && shares.contribution_price !== null && (
          <div>
            <KeyValueRow
              label="Cada ação nova sai a"
              value={displayMoney(contributionPrice(shares.contribution_price, shares.contribution_step, amount))}
            />
            {shares.listed_on !== null && (
              <p className="text-xs text-muted-foreground">
                Com a ação na bolsa, você paga o prêmio do dia, e o preço sobe com o tamanho do aporte: é o que a ação
                passa a valer depois dele.
              </p>
            )}
          </div>
        )}
      </DialogBody>
      <DialogFooter variant="divided">
        <Button variant="outline" onClick={onClose}>
          Cancelar
        </Button>
        <Button
          variant="bank"
          disabled={amount <= 0 || amount > Number(cash) || contribute.isPending}
          onClick={() => contribute.mutate({ cash: moneyToBody(text) }, { onSuccess: onClose })}
        >
          {contribute.isPending && <Spinner />}
          Aportar
        </Button>
      </DialogFooter>
    </>
  );
}

/** Dinheiro do dono para o patrimônio do banco. */
export function ContributeDialog({ open, onOpenChange, bankId, bankName }: ContributeDialogProps) {
  const { data: portfolio } = usePortfolio({ enabled: open });

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-120">
        <DialogHeader variant="divided">
          <DialogTitle>Aportar no {bankName}</DialogTitle>
          <DialogDescription>
            O dinheiro vira patrimônio do banco, que passa a poder emprestar mais, e você recebe ações novas dele.
          </DialogDescription>
        </DialogHeader>
        {portfolio ? (
          <ContributeForm onClose={() => onOpenChange(false)} bankId={bankId} cash={portfolio.cash} />
        ) : (
          <DialogBody>
            <Skeleton className="h-24" />
          </DialogBody>
        )}
      </DialogContent>
    </Dialog>
  );
}
