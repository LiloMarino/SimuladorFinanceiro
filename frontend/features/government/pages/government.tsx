import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { CardState } from "@/shared/components/card-state";
import { Badge } from "@/shared/components/ui/badge";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import { useGovernment } from "@/features/government/hooks/queries/useGovernment";
import usePageLabel from "@/shared/hooks/usePageLabel";
import type { GovernmentPanel, MeasureKind } from "@/types";
import { ActionsTab } from "../components/actions-tab";
import { AccountsTab } from "../components/accounts-tab";
import { ApprovalCard } from "../components/approval-card";
import { FrozenPortfolioCard } from "../components/frozen-portfolio-card";
import { MinisterPortfolios } from "../components/minister-portfolios";
import { GovernmentHeader } from "../components/government-header";
import { ImpeachmentAlert } from "../components/impeachment-alert";
import { CongressTab } from "../components/congress-tab";
import { BeforeFirstTerm } from "../components/government-states";
import { StateCompaniesTab } from "../components/state-companies/state-companies-tab";
import { NewMeasureDialog } from "../components/new-measure-dialog";
import { PresidencyPayCard } from "../components/presidency-pay-card";
import { TermPromisesCard } from "../components/term-promises-card";
import { governmentPending, governmentPendingCount } from "../lib/actions";

export default function GovernmentPage() {
  usePageLabel("Governo");
  const { data: panel, error, refetch } = useGovernment();

  if (!panel) {
    return (
      <CardState
        bare
        label="Carregando o governo"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar o governo"
      >
        <Skeleton className="h-24" />
        <div className="grid gap-5 xl:grid-cols-2">
          <Skeleton className="h-96" />
          <Skeleton className="h-96" />
        </div>
        <div className="grid gap-5 xl:grid-cols-[minmax(0,1.9fr)_minmax(0,1fr)]">
          <Skeleton className="h-64" />
          <Skeleton className="h-64" />
        </div>
      </CardState>
    );
  }

  return <GovernmentContent panel={panel} />;
}

type Proposal = { kind?: MeasureKind | undefined };

const TABS = ["actions", "mandate", "accounts", "state-companies", "congress"] as const;
type Tab = (typeof TABS)[number];

/** A aba vem do endereço (?tab=); sem ela ou com valor desconhecido, abre Suas ações. */
function tabFrom(value: string | null): Tab {
  return TABS.find((tab) => tab === value) ?? "actions";
}

function GovernmentContent({ panel }: { panel: GovernmentPanel }) {
  const [proposal, setProposal] = useState<Proposal | null>(null);
  const [params, setParams] = useSearchParams();
  const tab = tabFrom(params.get("tab"));
  const pending = governmentPending(panel);
  const pendingCount = governmentPendingCount(pending);
  const unguided = pending.unguided?.count ?? 0;

  if (panel.computer_until_inauguration) return <BeforeFirstTerm inauguration={panel.next_inauguration} />;

  return (
    <div className="grid gap-5">
      <GovernmentHeader panel={panel} />

      {/* Aviso de impeachment, só para o presidente */}
      {panel.is_president && <ImpeachmentAlert panel={panel} />}

      <Tabs value={tab} onValueChange={(value: string) => setParams({ tab: tabFrom(value) }, { replace: true })}>
        <TabsList variant="line">
          <TabsTrigger value="actions" data-guided-target="government-tab:actions">
            Suas ações
            {pendingCount > 0 && (
              <Badge variant="warning" size="sm" aria-label={`${pendingCount} decisões com prazo`}>
                {pendingCount}
              </Badge>
            )}
          </TabsTrigger>
          <TabsTrigger value="mandate" data-guided-target="government-tab:mandate">
            Mandato
          </TabsTrigger>
          <TabsTrigger value="accounts" data-guided-target="government-tab:accounts">
            Contas
          </TabsTrigger>
          <TabsTrigger value="state-companies">Estatais</TabsTrigger>
          <TabsTrigger value="congress" data-guided-target="government-tab:congress">
            Congresso
            {unguided > 0 && (
              <Badge variant="warning" size="sm" aria-label={`${unguided} votações sem orientação`}>
                {unguided}
              </Badge>
            )}
          </TabsTrigger>
        </TabsList>

        {/* O que o jogador faz no Governo e na bancada */}
        <TabsContent value="actions">
          <ActionsTab
            panel={panel}
            onPropose={(kind) => setProposal({ kind })}
            onGo={(next) => setParams({ tab: next }, { replace: true })}
          />
        </TabsContent>

        {/* Aprovação, promessas da chapa, pagamento do cargo e carteiras do presidente e dos ministros */}
        <TabsContent value="mandate">
          <div className="grid gap-5 pt-3">
            <ApprovalCard panel={panel} />
            {panel.promises && <TermPromisesCard promises={panel.promises} termEnd={panel.term_end} />}
            {panel.presidency && <PresidencyPayCard presidency={panel.presidency} />}
            <FrozenPortfolioCard panel={panel} />
            <MinisterPortfolios ministers={panel.ministers} />
          </div>
        </TabsContent>

        {/* Orçamento do país e impostos */}
        <TabsContent value="accounts">
          <div className="pt-3">
            <AccountsTab panel={panel} onPropose={(kind) => setProposal({ kind })} />
          </div>
        </TabsContent>

        {/* Estatais do governo */}
        <TabsContent value="state-companies">
          <StateCompaniesTab panel={panel} onSeeVote={() => setParams({ tab: "congress" }, { replace: true })} />
        </TabsContent>

        {/* Fila do Congresso */}
        <TabsContent value="congress">
          <CongressTab panel={panel} />
        </TabsContent>
      </Tabs>

      {panel.proposable.length > 0 && (
        <NewMeasureDialog
          open={proposal !== null}
          onOpenChange={(open) => !open && setProposal(null)}
          panel={panel}
          initialKind={proposal?.kind}
        />
      )}
    </div>
  );
}
