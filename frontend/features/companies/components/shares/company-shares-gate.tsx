import type { ReactNode } from "react";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import type { CompanyShares } from "@/types";
import { useCompanyShares } from "../../hooks/queries/useCompanyShares";

type CompanySharesGateProps = {
  companyId: number;
  children: (shares: CompanyShares) => ReactNode;
};

/** Espera as ações da empresa chegarem e as entrega prontas. */
export function CompanySharesGate({ companyId, children }: CompanySharesGateProps) {
  const { data: shares, error, refetch } = useCompanyShares(companyId);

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
