import { CalendarClock, PiggyBank } from "lucide-react";
import { useState, type ReactNode } from "react";
import { InvestorActions } from "@/features/ventures/components/share-actions";
import { preferenceLeftOf } from "@/features/ventures/lib/preference";
import { ActionGroup } from "@/shared/components/action-card";
import { ActionRow } from "@/shared/components/action-row";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { usePending } from "@/shared/hooks/queries/usePending";
import { displayMoney, displayNumber, displayQuantity } from "@/shared/lib/utils/display";
import type { CompanyContracts, CompanyPanel, CompanySectorInfo, CompanyShares, Pending } from "@/types";
import { useOpenCompanyFactory } from "../../hooks/mutations/useCompanyFactory";
import { useCompanyShares } from "../../hooks/queries/useCompanyShares";
import { companyAlerts } from "../../lib/company-alerts";
import { counterpartOf, groupContracts } from "../../lib/company-contracts";
import { openFactoryBlock } from "../../lib/company-plan";
import type { CompanyTab } from "../../lib/company-tabs";
import { COMPANY_WORDS } from "../../lib/company-words";
import { ContributeDialog } from "../contribute-dialog";
import { FactoriesCard } from "../factories-card";
import { PlanCard } from "../plan-card";
import { SectorCard } from "../sector-card";
import { CompanyShareDialogs, type ShareDialogName } from "../shares/company-share-dialogs";
import { CompanySharesGate } from "../shares/company-shares-gate";
import { OwnerActions } from "../shares/share-actions";

/** A coluna larga com o que se decide e, ao lado, o que se pode fazer e o setor. */
const COLUMNS = "grid items-start gap-5 pt-3 xl:grid-cols-[minmax(0,1fr)_360px]";

const ASSEMBLY_PENDING: Partial<Record<Pending["type"], string>> = {
  COMPANY_ASSEMBLY_INVITE: "Você foi indicado para comandar a empresa",
  COMPANY_ASSEMBLY_VOTE: "Há uma votação para trocar o dono esperando o seu voto",
};

type DecisionsProps = {
  companyId: number;
  shares: CompanyShares | undefined;
  onTab: (tab: CompanyTab) => void;
  onPreference: () => void;
  /** As linhas que só o dono tem */
  children?: ReactNode[];
};

/** O que espera uma decisão do jogador nesta empresa; sem nada, o cartão não aparece. */
function Decisions({ companyId, shares, onTab, onPreference, children = [] }: DecisionsProps) {
  const { data: pending = [] } = usePending();
  const invites = pending.filter((item) => item.type in ASSEMBLY_PENDING && item.key === `${item.type}:${companyId}`);
  const rights = shares ? preferenceLeftOf(shares.issuance) : 0;

  if (children.length === 0 && invites.length === 0 && rights === 0) return null;

  return (
    <ActionGroup title="Para decidir agora" subtitle="O que pede uma decisão sua nesta empresa">
      {children}
      {invites.map((item) => (
        <ActionRow
          key={item.key}
          title={ASSEMBLY_PENDING[item.type] ?? ""}
          description="Se o prazo passar, o jogo segue sem a sua decisão."
          actionLabel="Ver a votação"
          onAction={() => onTab("assembly")}
          tone="company"
          primary
        />
      ))}
      {rights > 0 && (
        <ActionRow
          title={`Você tem preferência em ${displayQuantity(String(rights))} ações desta emissão`}
          description="Comprar mantém a sua parte da empresa, ao preço fixo do anúncio."
          actionLabel="Comprar"
          onAction={onPreference}
          tone="company"
          primary
        />
      )}
    </ActionGroup>
  );
}

const ALERT_ACTION = { contribute: "Aportar", plan: "Ajustar a produção", factory: "Abrir uma fábrica" } as const;

type ActionsTabProps = {
  panel: CompanyPanel;
  /** Os contratos de quem os tem; indefinido na exportadora e enquanto carregam */
  contracts: CompanyContracts | undefined;
  onTab: (tab: CompanyTab) => void;
};

/** O que o dono decide agora, o plano do mês seguinte e as fábricas; ao lado, o capital e o setor. */
export function ActionsTab({ panel, contracts, onTab }: ActionsTabProps) {
  const [dialog, setDialog] = useState<ShareDialogName | null>(null);
  const [contributing, setContributing] = useState(false);
  const { data: shares } = useCompanyShares(panel.company_id);
  const openFactory = useOpenCompanyFactory(panel.company_id);
  const next = panel.next_plan;
  const proposals = contracts ? groupContracts(contracts.contracts).received : [];
  const resolve = {
    contribute: () => setContributing(true),
    plan: () => document.getElementById("plan-production")?.focus(),
    factory: () => !openFactory.isPending && openFactory.mutate(),
  };

  const rows = [
    ...companyAlerts(panel).map((alert) => (
      <ActionRow
        key={alert.key}
        title={alert.title}
        description={alert.detail}
        actionLabel={ALERT_ACTION[alert.action]}
        onAction={resolve[alert.action]}
        tone="company"
        primary
        blockedReason={alert.action === "factory" ? (openFactoryBlock(panel) ?? undefined) : undefined}
      />
    )),
    ...proposals.map((contract) => {
      const party = counterpartOf(contract, panel.company_id);
      const offers = contract.supplier.company_id === party.company_id;
      return (
        <ActionRow
          key={contract.contract_id}
          title={`Proposta de contrato: ${party.name}`}
          description={`${offers ? "Oferece vender" : "Quer comprar"} ${displayNumber(contract.units_per_month, 0)} unidades por mês a ${displayMoney(contract.price)}, com o mercado a ${displayMoney(contract.market_price)}. Sem resposta, a proposta cai na virada do mês.`}
          actionLabel="Ver a proposta"
          onAction={() => onTab("contracts")}
          tone="company"
        />
      );
    }),
  ];

  return (
    <div className={COLUMNS}>
      <div className="grid min-w-0 grid-cols-1 gap-5">
        <Decisions
          companyId={panel.company_id}
          shares={shares}
          onTab={onTab}
          onPreference={() => setDialog("preference")}
        >
          {rows}
        </Decisions>

        {/* O plano que já está marcado para o mês seguinte */}
        {next && (
          <Alert variant="company">
            <CalendarClock />
            <AlertDescription>
              <b className="font-semibold">Mudança marcada para o mês seguinte.</b> Este mês segue com preço de{" "}
              {displayMoney(panel.plan.price)} e {displayNumber(panel.plan.production, 0)} unidades; no próximo, passa a{" "}
              {displayMoney(next.price)} e {displayNumber(next.production, 0)} unidades.
            </AlertDescription>
          </Alert>
        )}

        <PlanCard panel={panel} />
        <FactoriesCard panel={panel} />
      </div>

      <div className="grid min-w-0 grid-cols-1 gap-5">
        <OwnerActions
          shares={shares}
          onOpen={setDialog}
          lead={
            <ActionRow
              tone="company"
              icon={PiggyBank}
              title="Aportar dinheiro"
              description="Do seu caixa para o da empresa, em troca de ações novas pelo patrimônio por ação do dia."
              actionLabel="Aportar"
              onAction={() => setContributing(true)}
            />
          }
        />
        <SectorCard sector={panel.sector_info} />
      </div>

      <ContributeDialog
        open={contributing}
        onOpenChange={setContributing}
        companyId={panel.company_id}
        companyName={panel.name}
      />
      {shares && <CompanyShareDialogs shares={shares} owner open={dialog} onClose={() => setDialog(null)} />}
    </div>
  );
}

type VisitorProps = { shares: CompanyShares; onTab: (tab: CompanyTab) => void };

function VisitorContent({ shares, onTab }: VisitorProps) {
  const [dialog, setDialog] = useState<ShareDialogName | null>(null);

  return (
    <div className="grid min-w-0 grid-cols-1 gap-5">
      <Decisions companyId={shares.id} shares={shares} onTab={onTab} onPreference={() => setDialog("preference")} />
      <InvestorActions words={COMPANY_WORDS} shares={shares} />
      <CompanyShareDialogs shares={shares} owner={false} open={dialog} onClose={() => setDialog(null)} />
    </div>
  );
}

type VisitorActionsTabProps = {
  companyId: number;
  /** O mercado do setor da empresa hoje */
  sector: CompanySectorInfo | null;
  onTab: (tab: CompanyTab) => void;
};

/** O que quem não é dono decide e faz com a empresa, ao lado do setor dela. */
export function VisitorActionsTab({ companyId, sector, onTab }: VisitorActionsTabProps) {
  return (
    <div className={COLUMNS}>
      <div className="min-w-0">
        <CompanySharesGate companyId={companyId}>
          {(shares) => <VisitorContent shares={shares} onTab={onTab} />}
        </CompanySharesGate>
      </div>
      {sector && <SectorCard sector={sector} />}
    </div>
  );
}
