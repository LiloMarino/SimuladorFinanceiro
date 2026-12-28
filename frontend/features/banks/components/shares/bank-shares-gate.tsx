import type { ReactNode } from "react";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import type { BankShares } from "@/types";
import { useBankShares } from "../../hooks/queries/useBankShares";

type BankSharesGateProps = {
  bankId: number;
  children: (shares: BankShares) => ReactNode;
};

/** Espera as ações do banco chegarem e as entrega prontas. */
export function BankSharesGate({ bankId, children }: BankSharesGateProps) {
  const { data: shares, error, refetch } = useBankShares(bankId);

  if (!shares) {
    return (
      <CardState
        bare
        label="Carregando as ações"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar as ações"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  return children(shares);
}
