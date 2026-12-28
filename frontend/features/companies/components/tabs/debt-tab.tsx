import { useState } from "react";
import { CardState } from "@/shared/components/card-state";
import { Kpi } from "@/shared/components/kpi";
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
import type { CompanyDebt, CompanyDebtMaturity, CompanyPanel } from "@/types";
import { useCompanyDebt } from "../../hooks/queries/useCompanyDebt";
import { COMPANY_GRADE, DEBT_LIMIT, DEBT_OUTSIDE_INVESTORS, maturityStory, spreadLabel } from "../../lib/company-debt";
import { CaptureChoiceCard } from "../debt/capture-choice-card";
import { IssueDebtDialog } from "../debt/issue-debt-dialog";

const CELL = "px-4 py-3.5 nth-[2n]:border-l xl:not-first:border-l";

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

type DebtContentProps = {
  panel: CompanyPanel;
  debt: CompanyDebt;
  lockReason: string | null;
  onShares: () => void;
};

function DebtContent({ panel, debt, lockReason, onShares }: DebtContentProps) {
  const [issuing, setIssuing] = useState(false);
  const block =
    lockReason ?? (Number(debt.available) <= 0 ? "A empresa já deve o máximo que o mercado aceita hoje" : null);

  return (
    <div className="grid gap-5 pt-3">
      {/* A nota e quanto a empresa deve */}
      <Card size="flush">
        <div className="grid grid-cols-2 xl:grid-cols-4">
          <Kpi
            className={CELL}
            label={<MetricLabel metric={COMPANY_GRADE} />}
            value={debt.grade}
            note={`paga ${spreadLabel(debt.spread)}`}
          />
          <Kpi className={CELL} label="Deve hoje" value={displayMoney(debt.debt)} note="em debêntures em aberto" />
          <Kpi
            className={CELL}
            label={<MetricLabel metric={DEBT_LIMIT} />}
            value={displayMoney(debt.limit)}
            note="o máximo que o mercado empresta hoje"
          />
          <Kpi
            className={CELL}
            label="Ainda pode emitir"
            value={displayMoney(debt.available)}
            tone={Number(debt.available) <= 0 ? "warning" : "default"}
          />
        </div>
      </Card>

      {debt.next_maturity && <MaturityCard maturity={debt.next_maturity} />}

      {/* O empréstimo ao lado dos sócios */}
      <CaptureChoiceCard
        spread={debt.spread}
        listed={panel.listed}
        onDebt={() => setIssuing(true)}
        debtLabel="Emitir debêntures"
        onShares={onShares}
        sharesLabel="Ver as ações"
        debtBlock={block}
        sharesBlock={null}
      />

      {/* As emissões */}
      <Card>
        <CardHeader>
          <CardTitle>Debêntures emitidas</CardTitle>
        </CardHeader>
        <CardContent>
          <Table density="compact">
            <TableHeader>
              <TableRow>
                <TableHead>Emitida em</TableHead>
                <TableHead>Vence em</TableHead>
                <TableHead>Taxa</TableHead>
                <TableHead numeric>Emitido</TableHead>
                <TableHead numeric>Vendido à sala</TableHead>
                <TableHead numeric>
                  <MetricLabel metric={DEBT_OUTSIDE_INVESTORS} />
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {debt.issuances.length === 0 && (
                <TableEmptyRow colSpan={6}>A empresa ainda não emitiu debêntures.</TableEmptyRow>
              )}
              {debt.issuances.map((issuance) => (
                <TableRow key={issuance.asset_uuid}>
                  <TableCell>{displayIsoDate(issuance.issued_on)}</TableCell>
                  <TableCell>{displayIsoDate(issuance.maturity_date)}</TableCell>
                  <TableCell>{spreadLabel(issuance.spread)}</TableCell>
                  <TableCell numeric>{displayMoney(issuance.volume)}</TableCell>
                  <TableCell numeric>{displayMoney(issuance.sold_to_room)}</TableCell>
                  <TableCell numeric>{displayMoney(issuance.sold_to_investors)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <IssueDebtDialog
        open={issuing}
        onOpenChange={setIssuing}
        companyId={panel.company_id}
        companyName={panel.name}
        debt={debt}
      />
    </div>
  );
}

type DebtTabProps = {
  panel: CompanyPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  lockReason: string | null;
  /** Leva à aba Ações */
  onShares: () => void;
};

/** A dívida da empresa: a nota, quanto deve, quanto ainda pode dever, as emissões e a escolha entre dívida e sócios. */
export function DebtTab({ panel, lockReason, onShares }: DebtTabProps) {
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

  return <DebtContent panel={panel} debt={debt} lockReason={lockReason} onShares={onShares} />;
}
