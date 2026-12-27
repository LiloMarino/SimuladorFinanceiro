import { Lock } from "lucide-react";
import { useState } from "react";
import { Link, Navigate, useParams, useSearchParams } from "react-router-dom";
import { CardState } from "@/shared/components/card-state";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import { useBanks } from "@/shared/hooks/queries/useBanks";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import usePageLabel from "@/shared/hooks/usePageLabel";
import type { BankPanel, BankRoom } from "@/types";
import { CaptureTab } from "../components/tabs/capture-tab";
import { CreditTab } from "../components/tabs/credit-tab";
import { RunNotice } from "../components/run-notice";
import { OverviewTab } from "../components/tabs/overview-tab";
import { ResultTab } from "../components/tabs/result-tab";
import { SharesTab } from "../components/tabs/shares-tab";
import { useBank } from "../hooks/queries/useBank";
import { frozenNotice } from "../lib/bank-freeze";

const TABS = {
  overview: "Visão geral",
  credit: "Crédito",
  capture: "Captação",
  result: "Resultado",
  shares: "Ações",
} as const;
type Tab = keyof typeof TABS;
const tabFrom = (value: string | null): Tab => (value !== null && value in TABS ? (value as Tab) : "overview");

export default function BankDetailsPage() {
  const id = Number(useParams().bankId);
  return Number.isInteger(id) && id > 0 ? <BankGate key={id} id={id} /> : <Navigate to="/banks" replace />;
}

/** O painel inteiro abre para o dono e os outros veem as ações; o banco que sai da sala leva o jogador de volta à lista, com o nome dele. */
function BankGate({ id }: { id: number }) {
  const playerId = usePlayerId();
  const { data: room, error, refetch } = useBanks();
  // O nome do banco que esta tela já mostrou
  const [seen, setSeen] = useState<string | null>(null);

  if (!room || playerId === null) {
    return (
      <CardState
        bare
        label="Carregando o banco"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar o banco"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  const bank = room.banks.find((candidate) => candidate.id === id);
  if (!bank) return <Navigate to="/banks" replace state={seen === null ? null : { gone: seen }} />;
  if (bank.owner_player_id !== playerId) return <BankVisitor bank={bank} playerId={playerId} />;
  // Só o banco do próprio jogador vira aviso de quebra na lista
  if (seen !== bank.name) setSeen(bank.name);

  return <BankLoader id={id} />;
}

/** O banco de outro jogador: o que se vê dele é o que a ação mostra. */
function BankVisitor({ bank, playerId }: { bank: BankRoom["banks"][number]; playerId: number }) {
  usePageLabel(bank.name);

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <header className="grid gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {bank.name}
          <Badge variant="bank">{bank.ticker}</Badge>
        </h1>
        <p className="text-[13px] text-muted-foreground">Banco de {bank.owner}.</p>
      </header>

      <Tabs value="shares">
        <TabsList variant="line" accent="bank">
          <TabsTrigger value="shares">{TABS.shares}</TabsTrigger>
        </TabsList>
        <TabsContent value="shares">
          <SharesTab bankId={bank.id} playerId={playerId} />
        </TabsContent>
      </Tabs>
    </div>
  );
}

function BankLoader({ id }: { id: number }) {
  const { data: panel, error, refetch } = useBank(id);

  if (!panel) {
    return (
      <CardState
        bare
        label="Carregando o banco"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar o banco"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  return <BankDetailsContent panel={panel} />;
}

export function BankDetailsContent({ panel }: { panel: BankPanel }) {
  usePageLabel(panel.name);
  const [params, setParams] = useSearchParams();
  const tab = tabFrom(params.get("tab"));
  const notice = panel.frozen_until ? frozenNotice(panel.frozen_until) : null;
  // O motivo que desliga as alavancas e o aporte; nulo quando o dono decide
  const frozenReason = notice?.detail ?? null;

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <header className="grid gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {panel.name}
          <Badge variant="bank">{panel.ticker}</Badge>
        </h1>
        <p className="text-[13px] text-muted-foreground">
          Seu banco. As ações dele aparecem na{" "}
          <Link className="font-semibold text-primary" to={`/variable-income/${panel.ticker}`}>
            renda variável
          </Link>
          .
        </p>
      </header>

      {/* Corrida para sacar */}
      {Number(panel.run_rate) > 0 && <RunNotice panel={panel} frozen={frozenReason !== null} />}

      {/* Banco no automático */}
      {notice && (
        <Alert variant="warning">
          <Lock />
          <AlertDescription>
            <b className="font-semibold">{notice.title}</b> {notice.detail}
          </AlertDescription>
        </Alert>
      )}

      <Tabs value={tab} onValueChange={(value: string) => setParams({ tab: tabFrom(value) }, { replace: true })}>
        <TabsList variant="line" accent="bank">
          {Object.entries(TABS).map(([key, label]) => (
            <TabsTrigger key={key} value={key}>
              {label}
            </TabsTrigger>
          ))}
        </TabsList>

        {/* Balanço, Basileia e o que segura o crédito */}
        <TabsContent value="overview">
          <OverviewTab panel={panel} frozenReason={frozenReason} />
        </TabsContent>

        {/* Para quem emprestar */}
        <TabsContent value="credit">
          <CreditTab panel={panel} frozenReason={frozenReason} />
        </TabsContent>

        {/* Quanto pagar para captar */}
        <TabsContent value="capture">
          <CaptureTab panel={panel} frozenReason={frozenReason} />
        </TabsContent>

        {/* Lucro, retirada e meses fechados */}
        <TabsContent value="result">
          <ResultTab panel={panel} frozenReason={frozenReason} />
        </TabsContent>

        {/* Ações na bolsa e assembleia */}
        <TabsContent value="shares">
          <SharesTab bankId={panel.id} playerId={panel.owner_player_id} />
        </TabsContent>
      </Tabs>
    </div>
  );
}
