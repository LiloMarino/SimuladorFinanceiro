import { PiggyBank } from "lucide-react";
import { useState, type ReactNode } from "react";
import { InvestorActions } from "@/features/ventures/components/share-actions";
import { preferenceLeftOf } from "@/features/ventures/lib/preference";
import { ActionGroup } from "@/shared/components/action-card";
import { ActionRow } from "@/shared/components/action-row";
import { FundSection } from "@/shared/components/fund-section";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { StackedBar } from "@/shared/components/stacked-bar";
import { usePending } from "@/shared/hooks/queries/usePending";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { BankPanel, BankShares, Pending } from "@/types";
import { useBankShares } from "../../hooks/queries/useBankShares";
import { holdNote, type HoldNote } from "../../lib/bank-limit";
import type { BankTab } from "../../lib/bank-tabs";
import { BANK_WORDS } from "../../lib/bank-words";
import { BankShareDialogs, type ShareDialogName } from "../shares/bank-share-dialogs";
import { BankSharesGate } from "../shares/bank-shares-gate";
import { OwnerActions } from "../shares/share-actions";

const HOLD_BUTTON = { contribute: "Aportar", credit: "Ver o Crédito", capture: "Ver a Captação" } as const;

const ASSEMBLY_PENDING: Partial<Record<Pending["type"], string>> = {
  BANK_ASSEMBLY_INVITE: "Você foi indicado para comandar o banco",
  BANK_ASSEMBLY_VOTE: "Há uma votação para trocar o dono esperando o seu voto",
};

type DecisionsProps = {
  bankId: number;
  shares: BankShares | undefined;
  onTab: (tab: BankTab) => void;
  onPreference: () => void;
  /** As linhas que só o dono tem */
  children?: ReactNode;
};

/** O que espera uma decisão do jogador neste banco; sem nada, o cartão não aparece. */
function Decisions({ bankId, shares, onTab, onPreference, children }: DecisionsProps) {
  const { data: pending = [] } = usePending();
  const invites = pending.filter((item) => item.type in ASSEMBLY_PENDING && item.key === `${item.type}:${bankId}`);
  const rights = shares ? preferenceLeftOf(shares.issuance) : 0;

  if (!children && invites.length === 0 && rights === 0) return null;

  return (
    <ActionGroup title="Para decidir agora" subtitle="O que pede uma decisão sua neste banco">
      {children}
      {invites.map((item) => (
        <ActionRow
          key={item.key}
          title={ASSEMBLY_PENDING[item.type] ?? ""}
          description="Se o prazo passar, o jogo segue sem a sua decisão."
          actionLabel="Ver a votação"
          onAction={() => onTab("assembly")}
          tone="bank"
          primary
        />
      ))}
      {rights > 0 && (
        <ActionRow
          title={`Você tem preferência em ${displayQuantity(String(rights))} ações desta emissão`}
          description="Comprar mantém a sua parte do banco, ao preço fixo do anúncio."
          actionLabel="Comprar"
          onAction={onPreference}
          tone="bank"
          primary
        />
      )}
    </ActionGroup>
  );
}

type MoneyBarProps = {
  title: string;
  parts: { label: string; value: number; color: string }[];
};

/** Um lado do balanço: a barra e o valor de cada parte dela. */
function MoneyBar({ title, parts }: MoneyBarProps) {
  const total = parts.reduce((sum, part) => sum + part.value, 0);

  return (
    <div className="grid gap-2">
      <span className="text-xs font-semibold text-muted-foreground">{title}</span>
      <StackedBar
        size="xl"
        segments={parts.map((part) => ({
          key: part.label,
          fraction: total > 0 ? Math.max(part.value, 0) / total : 0,
          color: part.color,
        }))}
      />
      <div>
        {parts.map((part) => (
          <KeyValueRow
            key={part.label}
            label={
              <span className="inline-flex items-center gap-1.5">
                <i className={cn("size-2.5 rounded-[3px]", part.color)} />
                {part.label}
              </span>
            }
            value={displayMoney(part.value)}
          />
        ))}
      </div>
    </div>
  );
}

/** De onde veio o dinheiro que o banco tem e onde ele está. */
function MoneyCard({ panel }: { panel: BankPanel }) {
  const lent = Number(panel.credit_current) + Number(panel.credit_overdue) + Number(panel.player_loans);
  const cash = Number(panel.cash);
  const equity = Number(panel.equity);

  return (
    <FundSection title="Para onde foi o dinheiro">
      <div className="grid gap-4">
        <MoneyBar
          title="De onde veio"
          parts={[
            { label: "Público e jogadores", value: lent + cash - equity, color: "bg-chart-1" },
            {
              label: panel.listed_on === null ? "Seu patrimônio" : "Patrimônio",
              value: equity,
              color: "bg-expansion-bank",
            },
          ]}
        />
        <MoneyBar
          title="Onde está"
          parts={[
            { label: "Emprestado", value: lent, color: "bg-expansion-bank" },
            { label: "No caixa", value: cash, color: "bg-risk-base" },
          ]}
        />
      </div>
    </FundSection>
  );
}

type ActionsTabProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
  /** O aviso do que segura o crédito já está acima das abas */
  holdOnTop: boolean;
  onContribute: () => void;
  onTab: (tab: BankTab) => void;
};

/** O que o dono decide agora, o que ele pode fazer e onde está o dinheiro do banco. */
export function ActionsTab({ panel, frozenReason, holdOnTop, onContribute, onTab }: ActionsTabProps) {
  const [dialog, setDialog] = useState<ShareDialogName | null>(null);
  const { data: shares } = useBankShares(panel.id);
  const hold: HoldNote = holdNote(panel);
  const act = () => (hold.action === "contribute" ? onContribute() : onTab(hold.action));

  return (
    <div className="grid gap-5 pt-3">
      <Decisions bankId={panel.id} shares={shares} onTab={onTab} onPreference={() => setDialog("preference")}>
        {!holdOnTop && (
          <ActionRow
            title={hold.title}
            description={hold.detail}
            actionLabel={HOLD_BUTTON[hold.action]}
            onAction={act}
            tone="bank"
            primary={hold.urgent}
            blockedReason={hold.action === "contribute" ? (frozenReason ?? undefined) : undefined}
          />
        )}
      </Decisions>

      <div className="grid items-start gap-5 xl:grid-cols-2">
        <OwnerActions
          shares={shares}
          onOpen={setDialog}
          lead={
            <ActionRow
              tone="bank"
              icon={PiggyBank}
              title="Aportar dinheiro"
              description="Põe seu caixa no banco. A Basileia sobe na hora."
              actionLabel="Aportar"
              onAction={onContribute}
              blockedReason={frozenReason ?? undefined}
              primary
            />
          }
        />
        <MoneyCard panel={panel} />
      </div>

      {shares && <BankShareDialogs shares={shares} owner open={dialog} onClose={() => setDialog(null)} />}
    </div>
  );
}

type VisitorProps = { shares: BankShares; onTab: (tab: BankTab) => void };

function VisitorContent({ shares, onTab }: VisitorProps) {
  const [dialog, setDialog] = useState<ShareDialogName | null>(null);

  return (
    <div className="grid gap-5 pt-3">
      <Decisions bankId={shares.id} shares={shares} onTab={onTab} onPreference={() => setDialog("preference")} />
      <InvestorActions words={BANK_WORDS} shares={shares} />
      <BankShareDialogs shares={shares} owner={false} open={dialog} onClose={() => setDialog(null)} />
    </div>
  );
}

/** O que quem não é dono decide e faz com o banco. */
export function VisitorActionsTab({ bankId, onTab }: { bankId: number; onTab: (tab: BankTab) => void }) {
  return (
    <BankSharesGate bankId={bankId}>{(shares) => <VisitorContent shares={shares} onTab={onTab} />}</BankSharesGate>
  );
}
