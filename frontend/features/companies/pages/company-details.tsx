import { Navigate, useParams, useSearchParams } from "react-router-dom";
import { CardState } from "@/shared/components/card-state";
import { Badge } from "@/shared/components/ui/badge";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import { roomPath } from "@/shared/lib/venture-kinds";
import type { CompanyPanel, CompanyRoom, CompanySector, CompanySectorInfo } from "@/types";
import { CompanyBroken } from "../components/company-broken";
import { CompanyHeader } from "../components/company-header";
import { OwnerKpis, VisitorKpis } from "../components/company-kpis";
import { ActionsTab, VisitorActionsTab } from "../components/tabs/actions-tab";
import { AssemblyTab } from "../components/tabs/assembly-tab";
import { CaptureTab } from "../components/tabs/capture-tab";
import { ContractsTab } from "../components/tabs/contracts-tab";
import { HoldersTab } from "../components/tabs/holders-tab";
import { ResultTab } from "../components/tabs/result-tab";
import { useCompanies } from "../hooks/queries/useCompanies";
import { useCompany } from "../hooks/queries/useCompany";
import { useCompanyContracts } from "../hooks/queries/useCompanyContracts";
import { useCompanyShares } from "../hooks/queries/useCompanyShares";
import { contractRole, groupContracts } from "../lib/company-contracts";
import { COMPANY_TAB_LABEL, tabFrom, visibleTabs, type CompanyTab } from "../lib/company-tabs";

export default function CompanyDetailsPage() {
  const id = Number(useParams().companyId);
  return Number.isInteger(id) && id > 0 ? (
    <CompanyGate key={id} id={id} />
  ) : (
    <Navigate to={roomPath("company")} replace />
  );
}

/** O painel inteiro abre para o dono; os outros veem o que é público da empresa. A que quebrou tem a página dela. */
function CompanyGate({ id }: { id: number }) {
  const { data: room, error, refetch } = useCompanies();
  const playerId = usePlayerId();

  if (!room || playerId === null) {
    return (
      <CardState
        bare
        label="Carregando a empresa"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar a empresa"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  const company = room.companies.find((candidate) => candidate.company_id === id);
  if (!company) return <Navigate to={roomPath("company")} replace />;
  if (company.broken_on !== null) return <CompanyBroken company={company} blockedUntil={room.blocked_until ?? null} />;
  if (!company.is_mine) {
    const sector = room.sectors.find((candidate) => candidate.sector === company.sector) ?? null;
    return <CompanyVisitor company={company} sector={sector} playerId={playerId} />;
  }

  return <CompanyLoader id={id} playerId={playerId} />;
}

/** A aba vem do endereço, entre as que o jogador vê. */
function useCompanyTab(owner: boolean, sector: CompanySector) {
  const [params, setParams] = useSearchParams();
  const tabs = visibleTabs(owner, sector);
  return {
    tabs,
    tab: tabFrom(params.get("tab"), tabs),
    setTab: (value: string) => setParams({ tab: tabFrom(value, tabs) }, { replace: true }),
  };
}

/** As abas da empresa, com a contagem das propostas que esperam resposta em Contratos. */
function CompanyTabList({ tabs, proposals = 0 }: { tabs: CompanyTab[]; proposals?: number }) {
  return (
    <TabsList variant="line" accent="company">
      {tabs.map((tab) => (
        <TabsTrigger key={tab} value={tab}>
          {COMPANY_TAB_LABEL[tab]}
          {tab === "contracts" && proposals > 0 && (
            <Badge variant="warning" size="sm" aria-label={`${proposals} para responder`}>
              {proposals}
            </Badge>
          )}
        </TabsTrigger>
      ))}
    </TabsList>
  );
}

type CompanyVisitorProps = {
  company: CompanyRoom["companies"][number];
  /** O mercado do setor da empresa hoje */
  sector: CompanySectorInfo | null;
  playerId: number;
};

/** A empresa de outro jogador: os números à vista, a ação e a assembleia. */
export function CompanyVisitor({ company, sector, playerId }: CompanyVisitorProps) {
  usePageLabel(company.name);
  const { tabs, tab, setTab } = useCompanyTab(false, company.sector);

  return (
    <div className="grid gap-5">
      <CompanyHeader company={company} owner={false} />
      <VisitorKpis company={company} />

      <Tabs value={tab} onValueChange={setTab}>
        <CompanyTabList tabs={tabs} />
        <TabsContent value="actions">
          <VisitorActionsTab companyId={company.company_id} sector={sector} onTab={setTab} />
        </TabsContent>
        <TabsContent value="holders">
          <HoldersTab companyId={company.company_id} playerId={playerId} />
        </TabsContent>
        <TabsContent value="assembly">
          <AssemblyTab companyId={company.company_id} playerId={playerId} />
        </TabsContent>
      </Tabs>
    </div>
  );
}

type CompanyLoaderProps = { id: number; playerId: number };

function CompanyLoader({ id, playerId }: CompanyLoaderProps) {
  const { data: panel, error, refetch } = useCompany(id);

  if (!panel) {
    return (
      <CardState
        bare
        label="Carregando a empresa"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar a empresa"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  return <CompanyDetailsContent panel={panel} playerId={playerId} />;
}

type CompanyDetailsContentProps = {
  panel: CompanyPanel;
  playerId: number;
};

export function CompanyDetailsContent({ panel, playerId }: CompanyDetailsContentProps) {
  usePageLabel(panel.name);
  const { tabs, tab, setTab } = useCompanyTab(true, panel.sector);
  const { data: shares } = useCompanyShares(panel.company_id);
  // A exportadora não tem contratos a ler
  const { data: contracts } = useCompanyContracts(panel.company_id, { enabled: contractRole(panel.sector) !== null });
  const proposals = contracts ? groupContracts(contracts.contracts).received.length : 0;

  return (
    <div className="grid gap-5">
      <CompanyHeader company={panel} owner shares={shares} />
      <OwnerKpis panel={panel} />

      <Tabs value={tab} onValueChange={setTab}>
        <CompanyTabList tabs={tabs} proposals={proposals} />

        {/* O que decidir, o plano, as fábricas e o capital */}
        <TabsContent value="actions">
          <ActionsTab panel={panel} contracts={contracts} onTab={setTab} />
        </TabsContent>

        {/* A conta do mês, o histórico e o balanço */}
        <TabsContent value="result">
          <ResultTab panel={panel} />
        </TabsContent>

        {/* Os contratos de fornecimento com outras empresas da sala */}
        {tabs.includes("contracts") && (
          <TabsContent value="contracts">
            <ContractsTab panel={panel} />
          </TabsContent>
        )}

        {/* Dívida ou sócios, as debêntures e o limite */}
        <TabsContent value="capture">
          <CaptureTab panel={panel} />
        </TabsContent>

        {/* Quem tem ações, o preço e os dividendos */}
        <TabsContent value="holders">
          <HoldersTab companyId={panel.company_id} playerId={playerId} panel={panel} />
        </TabsContent>

        {/* Troca de dono */}
        <TabsContent value="assembly">
          <AssemblyTab companyId={panel.company_id} playerId={playerId} />
        </TabsContent>
      </Tabs>
    </div>
  );
}
