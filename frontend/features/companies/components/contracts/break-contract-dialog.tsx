import { KeyValueRow } from "@/shared/components/key-value-row";
import {
  AlertDialog,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/shared/components/ui/alert-dialog";
import { Button } from "@/shared/components/ui/button";
import { Spinner } from "@/shared/components/ui/spinner";
import { displayMoney, displayNumber, displayResult } from "@/shared/lib/utils/display";
import type { SupplyContract } from "@/types";
import { useSupplyContractAction } from "../../hooks/mutations/useSupplyContract";
import { counterpartOf } from "../../lib/company-contracts";

type BreakContractDialogProps = {
  companyId: number;
  contract: SupplyContract | null;
  onClose: () => void;
};

/** O que falta entregar e a multa de romper hoje, como o diálogo mostra antes de confirmar. */
export function BreakContractSummary({ contract }: { contract: SupplyContract }) {
  const remaining = contract.units_per_month * contract.months_left;

  return (
    <div className="px-1">
      <KeyValueRow
        label="Falta entregar"
        value={`${displayNumber(remaining, 0)} un.`}
        note={`${displayNumber(contract.units_per_month, 0)} por mês, por ${contract.months_left} ${contract.months_left === 1 ? "mês" : "meses"}, a ${displayMoney(contract.price)}`}
      />
      <KeyValueRow label="Multa, 20% do que falta" value={displayResult(-Number(contract.break_fine))} total />
    </div>
  );
}

/** Romper o contrato: a multa sai do caixa da empresa na hora, e não dá para desfazer. */
export function BreakContractDialog({ companyId, contract, onClose }: BreakContractDialogProps) {
  const breakContract = useSupplyContractAction(companyId, "break");

  return (
    <AlertDialog open={contract !== null} onOpenChange={(open) => !open && onClose()}>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>Romper o contrato?</AlertDialogTitle>
          <AlertDialogDescription>
            {contract && (
              <>
                O contrato com {counterpartOf(contract, companyId).name} acaba hoje, e a empresa paga a multa de{" "}
                {displayMoney(contract.break_fine)} do caixa. Não dá para desfazer.
              </>
            )}
          </AlertDialogDescription>
        </AlertDialogHeader>
        {contract && <BreakContractSummary contract={contract} />}
        <AlertDialogFooter>
          <AlertDialogCancel>Manter</AlertDialogCancel>
          <Button
            variant="destructive"
            disabled={breakContract.isPending}
            onClick={() => contract && breakContract.mutate(contract.contract_id, { onSuccess: onClose })}
          >
            {breakContract.isPending && <Spinner />}
            Romper e pagar a multa
          </Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}
