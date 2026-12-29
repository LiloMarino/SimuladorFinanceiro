import { useState } from "react";
import { newSharesBlock } from "@/features/ventures/lib/share-rules";
import { CardState } from "@/shared/components/card-state";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { Kpi } from "@/shared/components/kpi";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableEmptyRow,
  TableHead,
  TableHeader,
  TableRow,
} from "@/shared/components/ui/table";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";
import type { CompanyDebt, CompanyDebtMaturity, CompanyPanel, CompanyShares } from "@/types";
import { useCompanyDebt } from "../../hooks/queries/useCompanyDebt";
import { COMPANY_GRADE, DEBT_LIMIT, DEBT_OUTSIDE_INVESTORS, maturityStory, spreadLabel } from "../../lib/company-debt";
import { COMPANY_WORDS } from "../../lib/company-words";
import { CaptureChoiceCard } from "../debt/capture-choice-card";
import { IssueDebtDialog } from "../debt/issue-debt-dialog";
import { CompanyShareDialogs, type ShareDialogName } from "../shares/company-share-dialogs";
import { CompanySharesGate } from "../shares/company-shares-gate";

/** O próximo vencimento: o dia, o que a empresa paga nele e quanto falta no caixa de hoje. */
function MaturityCard({ maturity }: { maturity: CompanyDebtMaturity }) {
  const short = Number(maturity.shortfall) > 0;
  return (
    <Card>
      <CardHeader>
        <CardTitle>Próximo vencimento</CardTitle>
        <CardDescription>{maturityStory(maturity)}</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4 sm:grid-cols-3">
          <Kpi label="Vence em" value={displayIsoDate(maturity.on)} />
          <Kpi
            label="A pagar"
            value={displayMoney(maturity.amount)}
            note="o que captou e o juro até lá, com o CDI de hoje"
          />
          <Kpi
            label="Falta no caixa"
            value={displayMoney(maturity.shortfall)}
            note={`caixa de hoje: ${displayMoney(maturity.cash)}`}
            tone={short ? "warning" : "default"}
          />
        </div>
      </CardContent>
    </Card>
  );
}

/** As debêntures que a empresa emitiu. */
function IssuancesCard({ issuances }: { issuances: CompanyDebt["issuances"] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Debêntures emitidas</CardTitle>
      </CardHeader>
      <CardContent>
        <Table density="compact">
          <TableHeader>
            <TableRow>
              <TableHead wrap>Emitida em</TableHead>
              <TableHead wrap>Vence em</TableHead>
              <TableHead>Taxa</TableHead>
              <TableHead numeric>Emitido</TableHead>
              <TableHead numeric wrap>
                Vendido à sala
              </TableHead>
              <TableHead numeric wrap>
                <MetricLabel metric={DEBT_OUTSIDE_INVESTORS} />
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {issuances.length === 0 && (
              <TableEmptyRow colSpan={6}>A empresa ainda não emitiu debêntures.</TableEmptyRow>
            )}
            {issuances.map((issuance) => (
              <TableRow key={issuance.asset_uuid}>
                <TableCell>{displayIsoDate(issuance.issued_on)}</TableCell>
                <TableCell>{displayIsoDate(issuance.maturity_date)}</TableCell>
                <TableCell wrap>{spreadLabel(issuance.spread)}</TableCell>
                <TableCell numeric>{displayMoney(issuance.volume)}</TableCell>
                <TableCell numeric>{displayMoney(issuance.sold_to_room)}</TableCell>
                <TableCell numeric>{displayMoney(issuance.sold_to_investors)}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}

/** A dívida de hoje: quanto, o limite, o que ainda cabe e a nota que dá a taxa. */
function DebtSummaryCard({ debt }: { debt: CompanyDebt }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Dívida</CardTitle>
      </CardHeader>
      <CardContent>
        <KeyValueRow label="Deve hoje" value={displayMoney(debt.debt)} />
        <KeyValueRow label={<MetricLabel metric={DEBT_LIMIT} />} value={displayMoney(debt.limit)} />
        <KeyValueRow label="Ainda pode emitir" value={displayMoney(debt.available)} />
        <KeyValueRow
          label={<MetricLabel metric={COMPANY_GRADE} />}
          value={<CreditGradeMark grade={debt.grade} size="sm" />}
          valueClassName=""
        />
        <KeyValueRow label="Taxa de uma emissão nova" value={spreadLabel(debt.spread)} />
        {debt.issue_block && <p className="pt-2 text-xs text-warning">{debt.issue_block}</p>}
      </CardContent>
    </Card>
  );
}

type CaptureContentProps = {
  panel: CompanyPanel;
  debt: CompanyDebt;
  shares: CompanyShares;
};

function CaptureContent({ panel, debt, shares }: CaptureContentProps) {
  const [issuing, setIssuing] = useState(false);
  const [dialog, setDialog] = useState<ShareDialogName | null>(null);
  const listed = shares.listed_on !== null;

  return (
    <div className="grid gap-5 pt-3">
      {/* O empréstimo ao lado dos sócios */}
      <CaptureChoiceCard
        spread={debt.spread}
        listed={listed}
        onDebt={() => setIssuing(true)}
        onShares={() => setDialog(listed ? "issuance" : "offer")}
        sharesLabel={listed ? "Emitir ações" : "Abrir o capital"}
        debtBlock={debt.issue_block}
        sharesBlock={newSharesBlock(shares, COMPANY_WORDS) ?? null}
      />

      {/* As emissões e a dívida de hoje */}
      <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_340px]">
        <div className="grid min-w-0 grid-cols-1 gap-5">
          <IssuancesCard issuances={debt.issuances} />
          {debt.next_maturity && <MaturityCard maturity={debt.next_maturity} />}
        </div>
        <DebtSummaryCard debt={debt} />
      </div>

      <IssueDebtDialog
        open={issuing}
        onOpenChange={setIssuing}
        companyId={panel.company_id}
        companyName={panel.name}
        debt={debt}
      />
      <CompanyShareDialogs shares={shares} owner open={dialog} onClose={() => setDialog(null)} />
    </div>
  );
}

/** Como a empresa levanta dinheiro: a dívida ou os sócios, as debêntures, quanto deve e quanto ainda pode dever. */
export function CaptureTab({ panel }: { panel: CompanyPanel }) {
  const { data: debt, error, refetch } = useCompanyDebt(panel.company_id);

  if (!debt) {
    return (
      <CardState
        bare
        label="Carregando a dívida"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar a dívida"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  return (
    <CompanySharesGate companyId={panel.company_id}>
      {(shares) => <CaptureContent panel={panel} debt={debt} shares={shares} />}
    </CompanySharesGate>
  );
}
