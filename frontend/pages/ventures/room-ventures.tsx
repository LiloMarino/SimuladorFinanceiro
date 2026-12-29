import { Plus } from "lucide-react";
import { Link, useLocation, useSearchParams } from "react-router-dom";
import { useCompanies } from "@/features/companies/hooks/queries/useCompanies";
import { useFunds } from "@/features/funds/hooks/queries/useFunds";
import { CardState } from "@/shared/components/card-state";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import { useBanks } from "@/shared/hooks/queries/useBanks";
import { useMyVentures } from "@/shared/hooks/queries/useMyVentures";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { useSimulation } from "@/shared/hooks/useSimulation";
import type ApiError from "@/shared/lib/models/ApiError";
import { enabledVentureKinds, VENTURE_KIND } from "@/shared/lib/venture-kinds";
import type { VentureKind } from "@/types";
import { BankTab } from "./components/bank-tab";
import { CompanyTab } from "./components/company-tab";
import { FundTab } from "./components/fund-tab";

const LOADING: Record<VentureKind, { label: string; errorTitle: string }> = {
  fund: { label: "Carregando as gestoras", errorTitle: "Não deu para carregar as gestoras" },
  bank: { label: "Carregando os bancos", errorTitle: "Não deu para carregar os bancos" },
  company: { label: "Carregando as empresas", errorTitle: "Não deu para carregar as empresas" },
};

/** "Gestoras, bancos e empresas de todos os jogadores." */
function description(kinds: VentureKind[]): string {
  const names = kinds.map((kind) => VENTURE_KIND[kind].plural.toLowerCase());
  const list = names.length > 1 ? `${names.slice(0, -1).join(", ")} e ${names[names.length - 1]}` : names.join("");
  return `${list.charAt(0).toUpperCase()}${list.slice(1)} de todos os jogadores.`;
}

type LoadingProps = { kind: VentureKind; error: ApiError | null; onRetry: () => void };

function Loading({ kind, error, onRetry }: LoadingProps) {
  return (
    <CardState bare {...LOADING[kind]} error={error} onRetry={onRetry}>
      <Skeleton className="h-72" />
    </CardState>
  );
}

/** Negócios da sala: as entidades de todos os jogadores, uma aba por tipo ligado na partida. */
export default function RoomVenturesPage() {
  usePageLabel("Negócios da sala");
  const { simulation } = useSimulation();
  const playerId = usePlayerId();
  const kinds = enabledVentureKinds(simulation?.simulation);
  const [params, setParams] = useSearchParams();
  const tab = kinds.find((kind) => kind === params.get("tab")) ?? kinds[0];
  // O painel do banco que saiu da sala manda para cá com o nome dele
  const gone = (useLocation().state as { gone?: string } | null)?.gone;
  const funds = useFunds({ enabled: kinds.includes("fund") });
  const banks = useBanks({ enabled: kinds.includes("bank") });
  const companies = useCompanies({ enabled: kinds.includes("company") });
  const { data: mine } = useMyVentures({ enabled: kinds.length > 0 });
  const canFound = !!mine?.founding.some((option) => option.status !== "owned");

  const counts: Record<VentureKind, number | undefined> = {
    fund: funds.data?.length,
    bank: banks.data?.banks.length,
    company: companies.data?.companies.filter((company) => company.broken_on === null).length,
  };

  const panels: Record<VentureKind, React.ReactNode> = {
    fund:
      funds.data && playerId !== null ? (
        <FundTab funds={funds.data} playerId={playerId} />
      ) : (
        <Loading kind="fund" error={funds.error} onRetry={() => void funds.refetch()} />
      ),
    bank:
      banks.data && playerId !== null ? (
        <BankTab room={banks.data} playerId={playerId} gone={gone} />
      ) : (
        <Loading kind="bank" error={banks.error} onRetry={() => void banks.refetch()} />
      ),
    company: companies.data ? (
      <CompanyTab companies={companies.data.companies} />
    ) : (
      <Loading kind="company" error={companies.error} onRetry={() => void companies.refetch()} />
    ),
  };

  return (
    <>
      {/* Cabeçalho */}
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div className="grid gap-1">
          <h1 className="text-2xl font-bold">Negócios da sala</h1>
          <p className="text-[13px] text-muted-foreground">{description(kinds)}</p>
        </div>
        {canFound && (
          <Button variant="outline" nativeButton={false} render={<Link to="/ventures/new" />}>
            <Plus />
            Fundar negócio
          </Button>
        )}
      </header>

      {kinds.length === 1 && tab !== undefined && panels[tab]}

      {kinds.length > 1 && (
        <Tabs value={tab} onValueChange={(value: string) => setParams({ tab: value }, { replace: true })}>
          {/* Abas por tipo */}
          <TabsList variant="line">
            {kinds.map((kind) => (
              <TabsTrigger key={kind} value={kind}>
                <ExpansionEmblem expansion={VENTURE_KIND[kind].expansion} size="xs" />
                {VENTURE_KIND[kind].plural}
                {counts[kind] !== undefined && <span className="font-mono text-muted-foreground">{counts[kind]}</span>}
              </TabsTrigger>
            ))}
          </TabsList>
          {kinds.map((kind) => (
            <TabsContent key={kind} value={kind}>
              {panels[kind]}
            </TabsContent>
          ))}
        </Tabs>
      )}
    </>
  );
}
