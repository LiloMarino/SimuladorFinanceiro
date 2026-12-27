import { useState } from "react";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { displayMoney } from "@/shared/lib/utils/display";
import type { CompanyContracts, CompanyPanel, SupplyContract } from "@/types";
import { useCompanyContracts } from "../../hooks/queries/useCompanyContracts";
import { contractRole, groupContracts, type ContractRole } from "../../lib/company-contracts";
import { BreakContractDialog } from "../contracts/break-contract-dialog";
import { ActiveContractsCard, ClosedContractsCard, ProposalsCard } from "../contracts/contract-lists";
import { NoPartnersCard, ProposeCard } from "../contracts/propose-card";

type ContractsTabProps = {
  panel: CompanyPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  lockReason: string | null;
};

/** Os contratos de fornecimento da empresa: o que está em vigor, as propostas e a proposta nova. */
export function ContractsTab({ panel, lockReason }: ContractsTabProps) {
  const { data, error, refetch } = useCompanyContracts(panel.company_id);
  const role = contractRole(panel.sector);
  if (role === null) return null;

  if (!data) {
    return (
      <div className="pt-3">
        <CardState
          bare
          label="Carregando os contratos"
          error={error}
          onRetry={() => void refetch()}
          errorTitle="Não deu para carregar os contratos"
        >
          <Skeleton className="h-48" />
        </CardState>
      </div>
    );
  }

  return <ContractsContent panel={panel} data={data} side={role} lockReason={lockReason} />;
}

type ContractsContentProps = ContractsTabProps & { data: CompanyContracts; side: ContractRole };

/** A aba com os contratos já lidos, para a ponta que a empresa faz. */
function ContractsContent({ panel, data, side: role, lockReason }: ContractsContentProps) {
  const [breaking, setBreaking] = useState<SupplyContract | null>(null);
  const groups = groupContracts(data.contracts);
  const companyId = panel.company_id;
  const proposals = groups.received.length + groups.sent.length > 0;

  return (
    <div className="grid gap-5 pt-3">
      <p className="max-w-3xl text-[13px] text-muted-foreground">
        {role === "buyer"
          ? `Sem contrato, o material vem do fornecedor do computador, a ${displayMoney(data.computer_price)} por unidade, e o preço de mercado hoje é ${displayMoney(data.market_price)}. Um contrato com uma indústria da sala trava o preço e a quantidade por 6 meses, e o que ele não cobre continua vindo do computador.`
          : `O preço de mercado do que a indústria vende hoje é ${displayMoney(data.market_price)}, e o fornecedor do computador cobra ${displayMoney(data.computer_price)} de quem compra. Um contrato com um varejo ou uma construtora da sala trava o preço e a quantidade por 6 meses.`}
      </p>

      <div className="grid items-start gap-5 2xl:grid-cols-[minmax(0,1fr)_minmax(22rem,26rem)]">
        <div className="grid gap-5">
          {proposals && (
            <ProposalsCard
              companyId={companyId}
              received={groups.received}
              sent={groups.sent}
              lockReason={lockReason}
            />
          )}
          <ActiveContractsCard
            companyId={companyId}
            contracts={groups.active}
            lockReason={lockReason}
            onBreak={setBreaking}
          />
          {groups.closed.length > 0 && <ClosedContractsCard companyId={companyId} contracts={groups.closed} />}
        </div>

        {data.partners.length === 0 ? (
          <NoPartnersCard range={data} side={role} />
        ) : (
          <ProposeCard panel={panel} range={data} side={role} lockReason={lockReason} />
        )}
      </div>

      <BreakContractDialog companyId={companyId} contract={breaking} onClose={() => setBreaking(null)} />
    </div>
  );
}
