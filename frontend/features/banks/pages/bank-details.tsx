import { Info, Lock, TriangleAlert } from "lucide-react";
import { useState } from "react";
import { Navigate, useParams, useSearchParams } from "react-router-dom";
import { frozenNotice } from "@/features/ventures/lib/share-rules";
import { CardState } from "@/shared/components/card-state";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import { useBanks } from "@/shared/hooks/queries/useBanks";
import { usePending } from "@/shared/hooks/queries/usePending";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { displayMoney } from "@/shared/lib/utils/display";
import { roomPath } from "@/shared/lib/venture-kinds";
import type { BankPanel, BankRoom } from "@/types";
import { BankHeader, OwnerKpis, VisitorKpis } from "../components/bank-top";
import { ContributeDialog } from "../components/contribute-dialog";
import { RunNotice } from "../components/run-notice";
import { ActionsTab, VisitorActionsTab } from "../components/tabs/actions-tab";
import { AssemblyTab } from "../components/tabs/assembly-tab";
import { CaptureTab } from "../components/tabs/capture-tab";
import { CreditTab } from "../components/tabs/credit-tab";
import { HoldersTab } from "../components/tabs/holders-tab";
import { ResultTab } from "../components/tabs/result-tab";
import { useBank } from "../hooks/queries/useBank";
import { holdNote } from "../lib/bank-limit";
import { bankPendingCount } from "../lib/bank-room";
import { BANK_TAB_LABEL, tabFrom, visibleTabs, type BankTab } from "../lib/bank-tabs";
import { BANK_WORDS } from "../lib/bank-words";

export default function BankDetailsPage() {
  const id = Number(useParams().bankId);
  return Number.isInteger(id) && id > 0 ? <BankGate key={id} id={id} /> : <Navigate to={roomPath("bank")} replace />;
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
  if (!bank) return <Navigate to={roomPath("bank")} replace state={seen === null ? null : { gone: seen }} />;
  if (bank.owner_player_id !== playerId) return <BankVisitor bank={bank} playerId={playerId} />;
  // Só o banco do próprio jogador vira aviso de quebra na lista
  if (seen !== bank.name) setSeen(bank.name);

  return <BankLoader id={id} />;
}

/** A aba vem do endereço, entre as que o jogador vê. */
function useBankTab(owner: boolean) {
  const [params, setParams] = useSearchParams();
  const tabs = visibleTabs(owner);
  return {
    tabs,
    tab: tabFrom(params.get("tab"), tabs),
    setTab: (value: string) => setParams({ tab: tabFrom(value, tabs) }, { replace: true }),
  };
}

/** As abas do banco, com a contagem do que espera decisão em Suas ações. */
function BankTabList({ tabs, decisions }: { tabs: BankTab[]; decisions: number }) {
  return (
    <TabsList variant="line" accent="bank">
      {tabs.map((tab) => (
        <TabsTrigger key={tab} value={tab}>
          {BANK_TAB_LABEL[tab]}
          {tab === "actions" && decisions > 0 && (
            <Badge variant="count" size="sm" aria-label={`${decisions} para decidir`}>
              {decisions}
            </Badge>
          )}
        </TabsTrigger>
      ))}
    </TabsList>
  );
}

/** O banco de outro jogador: os números à vista, a ação e a assembleia. */
function BankVisitor({ bank, playerId }: { bank: BankRoom["banks"][number]; playerId: number }) {
  usePageLabel(bank.name);
  const { tabs, tab, setTab } = useBankTab(false);
  const { data: pending = [] } = usePending();

  return (
    <div className="grid gap-5">
      <BankHeader bank={bank} owner={false} />
      <VisitorKpis bank={bank} />

      <Tabs value={tab} onValueChange={setTab}>
        <BankTabList tabs={tabs} decisions={bankPendingCount(pending, bank.id)} />
        <TabsContent value="actions">
          <VisitorActionsTab bankId={bank.id} onTab={setTab} />
        </TabsContent>
        <TabsContent value="holders">
          <HoldersTab bankId={bank.id} playerId={playerId} />
        </TabsContent>
        <TabsContent value="assembly">
          <AssemblyTab bankId={bank.id} playerId={playerId} />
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
  const { tabs, tab, setTab } = useBankTab(true);
  const { data: pending = [] } = usePending();
  // O aporte aberto e o valor com que ele abre; nulo com o diálogo fechado
  const [contribution, setContribution] = useState<string | null>(null);
  const notice = panel.frozen_until ? frozenNotice(panel.frozen_until, BANK_WORDS) : null;
  // O motivo que desliga as alavancas e o aporte; nulo quando o dono decide
  const frozenReason = notice?.detail ?? null;
  const hold = holdNote(panel);
  const running = Number(panel.run_rate) > 0;
  const holdOnTop = running || hold.tone !== "info";
  const contribute = () => setContribution(panel.capital_to_minimum);

  return (
    <div className="grid gap-5">
      <BankHeader bank={panel} owner />
      <OwnerKpis panel={panel} />

      {/* Corrida para sacar */}
      {running && (
        <RunNotice
          panel={panel}
          frozen={frozenReason !== null}
          action={
            frozenReason === null && (
              <Button variant="destructive" size="sm" onClick={contribute}>
                Aportar {displayMoney(panel.capital_to_minimum)}
              </Button>
            )
          }
        />
      )}

      {/* Basileia perto ou abaixo do mínimo */}
      {!running && hold.tone !== "info" && (
        <Alert variant={hold.tone}>
          {hold.tone === "destructive" ? <TriangleAlert /> : <Info />}
          <AlertTitle>{hold.title}</AlertTitle>
          <AlertDescription>
            <div className="grid justify-items-start gap-2">
              <p>{hold.detail}</p>
              {hold.action === "contribute" ? (
                frozenReason === null && (
                  <Button variant="outline" size="sm" onClick={contribute}>
                    Aportar dinheiro
                  </Button>
                )
              ) : (
                <Button variant="outline" size="sm" onClick={() => setTab(hold.action)}>
                  Ver a Captação
                </Button>
              )}
            </div>
          </AlertDescription>
        </Alert>
      )}

      {/* Banco no automático */}
      {notice && (
        <Alert variant="warning">
          <Lock />
          <AlertDescription>
            <b className="font-semibold">{notice.title}</b> {notice.detail}
          </AlertDescription>
        </Alert>
      )}

      <Tabs value={tab} onValueChange={setTab}>
        <BankTabList tabs={tabs} decisions={(hold.urgent ? 1 : 0) + bankPendingCount(pending, panel.id)} />

        {/* O que decidir e onde está o dinheiro */}
        <TabsContent value="actions">
          <ActionsTab
            panel={panel}
            frozenReason={frozenReason}
            holdOnTop={holdOnTop}
            onContribute={contribute}
            onTab={setTab}
          />
        </TabsContent>

        {/* Lucro, dividendos e histórico */}
        <TabsContent value="result">
          <ResultTab panel={panel} frozenReason={frozenReason} />
        </TabsContent>

        {/* Para quem emprestar */}
        <TabsContent value="credit">
          <CreditTab panel={panel} frozenReason={frozenReason} />
        </TabsContent>

        {/* Quanto pagar para captar */}
        <TabsContent value="capture">
          <CaptureTab panel={panel} frozenReason={frozenReason} />
        </TabsContent>

        {/* Preço da ação e quem a tem */}
        <TabsContent value="holders">
          <HoldersTab bankId={panel.id} playerId={panel.owner_player_id} />
        </TabsContent>

        {/* Troca de dono */}
        <TabsContent value="assembly">
          <AssemblyTab bankId={panel.id} playerId={panel.owner_player_id} />
        </TabsContent>
      </Tabs>

      <ContributeDialog
        open={contribution !== null}
        onOpenChange={(open) => !open && setContribution(null)}
        bankId={panel.id}
        bankName={panel.name}
        suggested={contribution ?? ""}
      />
    </div>
  );
}
