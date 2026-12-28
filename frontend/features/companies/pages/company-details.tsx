import { Link, Navigate, useParams, useSearchParams } from "react-router-dom";
import { CardState } from "@/shared/components/card-state";
import { Badge } from "@/shared/components/ui/badge";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import { displayIsoDate } from "@/shared/lib/utils/display";
import type { CompanyPanel, CompanySector } from "@/types";
import { CompanyAlerts } from "../components/company-alerts";
import { CompanyBrokenCard } from "../components/company-broken-card";
import { CompanyVisitor } from "../components/company-visitor";
import { ContractsTab } from "../components/tabs/contracts-tab";
import { DebtTab } from "../components/tabs/debt-tab";
import { OperationTab } from "../components/tabs/operation-tab";
import { OverviewTab } from "../components/tabs/overview-tab";
import { ResultTab } from "../components/tabs/result-tab";
import { SharesTab } from "../components/tabs/shares-tab";
import { useCompanies } from "../hooks/queries/useCompanies";
import { useCompany } from "../hooks/queries/useCompany";
import { contractRole } from "../lib/company-contracts";
import { useCompanyDebt } from "../hooks/queries/useCompanyDebt";
import { SECTORS } from "../lib/company-labels";

const TABS = {
  overview: "Visão geral",
  operation: "Operação",
  result: "Resultado",
  contracts: "Contratos",
  shares: "Ações",
  debt: "Dívida",
} as const;
type Tab = keyof typeof TABS;

/** As abas da empresa: a exportadora não fecha contrato, então fica sem a de Contratos. */
const tabsOf = (sector: CompanySector): Tab[] =>
  (Object.keys(TABS) as Tab[]).filter((tab) => tab !== "contracts" || contractRole(sector) !== null);
const tabFrom = (value: string | null, tabs: Tab[]): Tab =>
  value !== null && tabs.includes(value as Tab) ? (value as Tab) : "overview";

export default function CompanyDetailsPage() {
  const id = Number(useParams().companyId);
  return Number.isInteger(id) && id > 0 ? <CompanyGate key={id} id={id} /> : <Navigate to="/companies" replace />;
}

/** O painel inteiro abre para o dono; os outros veem o que é público da empresa. */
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
  if (!company) return <Navigate to="/companies" replace />;
  if (!company.is_mine) {
    const sector = room.sectors.find((candidate) => candidate.sector === company.sector) ?? null;
    return <CompanyVisitor company={company} sector={sector} playerId={playerId} />;
  }

  return <CompanyLoader id={id} playerId={playerId} blockedUntil={room.blocked_until ?? null} />;
}

type CompanyLoaderProps = { id: number; playerId: number; blockedUntil: string | null };

function CompanyLoader({ id, playerId, blockedUntil }: CompanyLoaderProps) {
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

  return <CompanyDetailsContent panel={panel} playerId={playerId} blockedUntil={blockedUntil} />;
}

type CompanyDetailsContentProps = {
  panel: CompanyPanel;
  playerId: number;
  /** O último dia em que o dono ainda não pode fundar outra empresa; nulo quando já pode */
  blockedUntil: string | null;
};

export function CompanyDetailsContent({ panel, playerId, blockedUntil }: CompanyDetailsContentProps) {
  usePageLabel(panel.name);
  const [params, setParams] = useSearchParams();
  const tabs = tabsOf(panel.sector);
  const tab = tabFrom(params.get("tab"), tabs);
  // O motivo que desliga as decisões; nulo quando o dono decide
  const lockReason = panel.broken_on === null ? null : "A empresa quebrou.";
  const goTo = (next: Tab) => setParams({ tab: next }, { replace: true });
  // A taxa da nota de hoje, para a escolha entre dívida e sócios na aba Ações
  const { data: debt } = useCompanyDebt(panel.company_id, { enabled: tab === "shares" });

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <header className="grid gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {panel.name}
          <Badge variant="company">{panel.ticker}</Badge>
        </h1>
        <p className="text-[13px] text-muted-foreground">
          Sua empresa, no setor {SECTORS[panel.sector].label.toLowerCase()}, desde {displayIsoDate(panel.founded_on)}.
          {panel.listed && (
            <>
              {" "}
              As ações dela aparecem na{" "}
              <Link className="font-semibold text-primary" to={`/variable-income/${panel.ticker}`}>
                renda variável
              </Link>
              .
            </>
          )}
        </p>
      </header>

      {/* Empresa quebrada */}
      {panel.broken_on !== null && <CompanyBrokenCard panel={panel} blockedUntil={blockedUntil} />}

      {/* Caixa curto e fábrica parada */}
      <CompanyAlerts panel={panel} />

      <Tabs value={tab} onValueChange={(value: string) => setParams({ tab: tabFrom(value, tabs) }, { replace: true })}>
        <TabsList variant="line" accent="company">
          {tabs.map((key) => (
            <TabsTrigger key={key} value={key}>
              {TABS[key]}
            </TabsTrigger>
          ))}
        </TabsList>

        {/* O mês, o balanço e o que segura a venda */}
        <TabsContent value="overview">
          <OverviewTab panel={panel} lockReason={lockReason} />
        </TabsContent>

        {/* Preço, produção, qualidade, retirada e fábricas */}
        <TabsContent value="operation">
          <OperationTab panel={panel} lockReason={lockReason} />
        </TabsContent>

        {/* A conta do mês e o histórico */}
        <TabsContent value="result">
          <ResultTab panel={panel} />
        </TabsContent>

        {/* Os contratos de fornecimento com outras empresas da sala */}
        {tabs.includes("contracts") && (
          <TabsContent value="contracts">
            <ContractsTab panel={panel} lockReason={lockReason} />
          </TabsContent>
        )}

        {/* Abrir o capital, emitir, recomprar, acionistas e assembleia */}
        <TabsContent value="shares">
          <SharesTab
            companyId={panel.company_id}
            playerId={playerId}
            capture={{ spread: debt?.spread ?? null, onDebt: () => goTo("debt"), lockReason }}
          />
        </TabsContent>

        {/* A nota, quanto deve, quanto ainda pode dever e as debêntures */}
        <TabsContent value="debt">
          <DebtTab panel={panel} lockReason={lockReason} onShares={() => goTo("shares")} />
        </TabsContent>
      </Tabs>
    </div>
  );
}
