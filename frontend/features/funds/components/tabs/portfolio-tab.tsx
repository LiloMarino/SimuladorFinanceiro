import { Bot, TriangleAlert, UserPlus } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useCredit } from "@/shared/hooks/queries/useCredit";
import { ActionGroup } from "@/shared/components/action-card";
import { ActionRow } from "@/shared/components/action-row";
import { CardState } from "@/shared/components/card-state";
import { FundSection } from "@/shared/components/fund-section";
import { HoldingDonut } from "@/shared/components/holding-donut";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { RecentPicker } from "@/shared/components/recent-picker";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { displaySelicSpread } from "@/shared/lib/credit";
import { CREDIT_RATING } from "@/shared/lib/fund-metrics";
import { MAX_COMANAGERS } from "@/shared/lib/fund-comanager-shares";
import { fundStage, netWorthOf } from "@/shared/lib/fund-view";
import { compositionOf } from "@/shared/lib/holding-classes";
import { capitalize } from "@/shared/lib/utils";
import {
  displayMoney,
  displayMoneyCompact,
  displayMonthName,
  displayMonthNameYear,
  displayMonthShort,
  displayMonthSlashYear,
  displayPercent,
  displayQuantity,
  displayShortDate,
} from "@/shared/lib/utils/display";
import type { FundDetails, FundMonthlyReport } from "@/types";
import { useFundReport } from "../../hooks/queries/useFundReport";
import { movementText } from "../../lib/fund-movements";
import type { FundTabActions } from "../../lib/fund-tabs";
import { FundLeverageCard } from "../fund-leverage-card";
import { FundDerivativeObligation } from "../fund-derivative-obligation";
import { FundLoanDebt } from "../fund-loan-debt";
import { FundMarginLoan } from "../fund-margin-loan";
import { FundPayableFee } from "../fund-payable-fee";
import { FundPositionsTable } from "../fund-positions-table";
import { FundShortObligation } from "../fund-short-obligation";

/** A opção do seletor que mostra a carteira ao vivo. */
const TODAY = "today";
const LAYOUT = "grid items-start gap-5 pt-3 xl:grid-cols-[minmax(0,1fr)_340px]";

/** O mês no formato do endereço da API ("2026-10"). */
const monthKey = (isoDate: string) => isoDate.slice(0, 7);

/** O nome do mês, com o ano quando ele não é o corrente. */
const monthTitle = (month: string, today: string) =>
  month.slice(0, 4) === today.slice(0, 4) ? displayMonthName(month) : displayMonthNameYear(month);

/** O patrimônio escrito no miolo da rosca. */
function NetWorthCenter({ value }: { value: number }) {
  return (
    <span className="grid justify-items-center">
      <b className="font-mono text-base font-semibold">{displayMoneyCompact(value)}</b>
      <span className="text-xs text-muted-foreground">patrimônio</span>
    </span>
  );
}

const cashOf = (fund: FundDetails) => Number(fund.composition.find((item) => item.asset_class === "cash")?.value ?? 0);

/** O aviso de caixa zerado com taxa ou parcela por pagar. */
function CashNotice({ fund, installment }: { fund: FundDetails; installment: number }) {
  const payable = Number(fund.fees.payable);
  if (cashOf(fund) > 0 || (payable <= 0 && installment <= 0)) return null;

  const owed = [
    payable > 0 ? `${displayMoney(payable)} de taxa a pagar` : null,
    installment > 0 ? `${displayMoney(installment)} de parcela do empréstimo` : null,
  ].filter((item) => item !== null);

  return (
    <Alert variant="warning">
      <TriangleAlert />
      <AlertDescription>
        O caixa da gestora está zerado e ela deve {owed.join(" e ")}. O próximo dinheiro que entrar quita essas dívidas
        antes de qualquer outra coisa.
      </AlertDescription>
    </Alert>
  );
}

type OperateProps = { fund: FundDetails; label?: string };

/** O botão que põe a conta da gestora em uso; congelada ou no automático, a carteira não recebe ordens à mão e o botão não aparece. */
function OperateButton({ fund, label = "Operar a carteira" }: OperateProps) {
  const { fund: activeFund, switchAccount } = useActiveAccount();
  if (fund.frozen_until !== null || fund.automatic) return null;
  const operating = activeFund?.fund_id === fund.id;

  return operating ? (
    <Button size="xs" variant="outline" onClick={() => switchAccount(null)}>
      Voltar à minha carteira
    </Button>
  ) : (
    <Button size="xs" variant="fund" onClick={() => switchAccount(fund.id)}>
      {label}
    </Button>
  );
}

/** O card "Empréstimo da gestora": completo com a conta dela em uso; com outra conta, só o que ela deve. */
function LoanCard({ fund }: { fund: FundDetails }) {
  const navigate = useNavigate();
  const { fund: activeFund, switchAccount } = useActiveAccount();
  const operating = activeFund?.fund_id === fund.id;
  const { data: credit } = useCredit({ enabled: operating });
  const debt = fund.fees.loan_debt;

  if (!operating || !credit) {
    return (
      <FundSection title="Empréstimo da gestora" action={<OperateButton fund={fund} />}>
        <KeyValueRow label={<MetricLabel metric={CREDIT_RATING} />} value="Opere a carteira para ver" />
        <KeyValueRow label="Deve" value={displayMoney(debt)} />
      </FundSection>
    );
  }

  const remaining = credit.loans.reduce((sum, loan) => sum + loan.total_installments - loan.paid_installments, 0);
  const installments = credit.loans.reduce((sum, loan) => sum + loan.total_installments, 0);
  const goCredit = () => {
    switchAccount(fund.id);
    void navigate("/credit");
  };

  return (
    <FundSection
      title="Empréstimo da gestora"
      action={
        <Button size="xs" variant="outline" onClick={goCredit}>
          Pedir empréstimo
        </Button>
      }
    >
      <div>
        <KeyValueRow
          label={<MetricLabel metric={CREDIT_RATING} />}
          value={
            <Badge variant="fund" size="tag">
              Nota {credit.rating.grade}
            </Badge>
          }
        />
        <KeyValueRow
          label="Deve"
          value={displayMoney(debt)}
          note={credit.open_loans > 0 ? `${remaining} de ${installments} parcelas a pagar` : "Sem empréstimo aberto"}
        />
        <KeyValueRow
          label="Juros"
          value={credit.offer.annual_rate === null ? "—" : `${displayPercent(credit.offer.annual_rate, 2)} ao ano`}
          note={
            credit.offer.spread === null
              ? undefined
              : `Selic de ${displayPercent(credit.offer.selic, 2)} + ${displaySelicSpread(credit.offer.spread).replace("Selic + ", "")} pontos, pela nota ${credit.rating.grade}`
          }
        />
        <KeyValueRow label="Próxima parcela" value={displayMoney(credit.next_installments_total)} />
        <KeyValueRow label="Limite" value={displayMoney(credit.offer.max_amount)} />
      </div>
    </FundSection>
  );
}

/** As duas saídas da carteira congelada na presidência: ligar o automático ou chamar um co-gestor. */
function FrozenOptions({ fund, actions }: { fund: FundDetails; actions: FundTabActions }) {
  return (
    <ActionGroup
      title="Para a carteira seguir enquanto você governa"
      subtitle="A carteira só recebe ordens de novo no fim do mandato, se nada mudar"
    >
      <ActionRow
        tone="fund"
        icon={Bot}
        title="Ligar o automático"
        description="Uma estratégia opera a carteira da gestora até o fim do mandato; as decisões e as taxas seguem congeladas."
        alsoIn="Configurações"
        actionLabel="Escolher estratégia"
        onAction={() => actions.goTo("settings")}
        primary
      />
      <ActionRow
        tone="fund"
        icon={UserPlus}
        title="Convidar co-gestor"
        description="Quando ele aceita, assume a carteira na hora e ela volta a operar."
        alsoIn="Cotas"
        actionLabel="Convidar"
        onAction={() => actions.open("invite")}
        blockedReason={
          fund.comanagers.length >= MAX_COMANAGERS ? `A gestora já tem ${MAX_COMANAGERS} co-gestores` : undefined
        }
      />
    </ActionGroup>
  );
}

/** A carteira ao vivo, do gestor: a rosca, as dívidas, o patrimônio e as posições. */
function TodayPortfolio({ fund }: { fund: FundDetails }) {
  const total = Number(fund.quotas);
  const netWorth = netWorthOf(fund);

  return (
    <div className="grid gap-4">
      <div className="justify-self-start">
        <OperateButton fund={fund} />
      </div>
      <div className="max-w-160">
        <HoldingDonut composition={fund.composition} values>
          <NetWorthCenter value={netWorth} />
        </HoldingDonut>
      </div>
      <div>
        <FundLoanDebt debt={fund.fees.loan_debt} />
        <FundPayableFee payable={fund.fees.payable} />
        <FundShortObligation obligation={fund.fees.short_obligation} />
        <FundDerivativeObligation obligation={fund.fees.derivative_obligation} />
        <FundMarginLoan loan={fund.fees.margin_loan} />
        <KeyValueRow
          label="Patrimônio total"
          value={displayMoney(netWorth)}
          note={
            total > 0 && fund.nav !== null
              ? `÷ ${displayQuantity(fund.quotas)} cotas = ${displayMoney(fund.nav)} por cota`
              : undefined
          }
          total
        />
      </div>
      {fund.positions && <FundPositionsTable positions={fund.positions} withPrice />}
    </div>
  );
}

/** A carteira do último pregão de um mês fechado. */
function MonthPortfolio({ report }: { report: FundMonthlyReport }) {
  return (
    <div className="grid gap-4">
      <div className="max-w-160">
        <HoldingDonut composition={compositionOf(report.report.positions)} values>
          <NetWorthCenter value={Number(report.nav_end) * Number(report.quotas)} />
        </HoldingDonut>
      </div>
      <FundPositionsTable positions={report.report.positions} />
      <FundPayableFee payable={report.report.fee_payable} />
      <FundShortObligation obligation={report.report.short_obligation} />
      <FundDerivativeObligation obligation={report.report.derivative_obligation} />
      <FundMarginLoan loan={report.report.margin_loan} />
    </div>
  );
}

/** O que a gestora comprou e vendeu no mês. */
function OperationsCard({ report, month }: { report: FundMonthlyReport; month: string }) {
  return (
    <FundSection title={`Operações de ${month}`}>
      {report.operations.length === 0 ? (
        <p className="text-[13px] text-muted-foreground">A gestora não operou neste mês.</p>
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Dia</TableHead>
              <TableHead wrap>Operação</TableHead>
              <TableHead numeric>Valor</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {report.operations.map((operation, index) => (
              <TableRow key={`${operation.day}-${operation.type}-${index}`}>
                <TableCell variant="note">{displayShortDate(operation.day)}</TableCell>
                <TableCell wrap>{movementText(operation)}</TableCell>
                <TableCell numeric>{operation.amount === null ? "—" : displayMoney(operation.amount)}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </FundSection>
  );
}

/** O patrimônio por cota, as taxas e a dívida no fim do mês. */
function MonthNumbersCard({ report, month }: { report: FundMonthlyReport; month: string }) {
  const quotas = Number(report.quotas);
  const perQuota = (value: string) => `${displayMoney(quotas > 0 ? Number(value) / quotas : 0)} por cota`;

  return (
    <FundSection title={`${capitalize(month)} em números`}>
      <div>
        <KeyValueRow label="Patrimônio por cota" value={displayMoney(report.nav_end)} note="no último pregão do mês" />
        <KeyValueRow
          label="Taxa de administração"
          value={displayMoney(report.management_fee_paid)}
          note={perQuota(report.management_fee_paid)}
        />
        <KeyValueRow
          label="Taxa de performance"
          value={displayMoney(report.performance_fee_paid)}
          note={
            Number(report.performance_fee_paid) > 0
              ? perQuota(report.performance_fee_paid)
              : "cobrada uma vez por semestre"
          }
        />
        <KeyValueRow label="Empréstimo a pagar" value={displayMoney(report.loan_debt)} />
      </div>
    </FundSection>
  );
}

/** A carteira antes do primeiro mês fechado, para quem não a gere. */
function UnpublishedPortfolio({ fund }: { fund: FundDetails }) {
  const when =
    fundStage(fund) === "closed"
      ? "depois da oferta pública"
      : `no fim de ${displayMonthName(fund.distribution.cum_date_on)}`;

  return (
    <FundSection title="A carteira">
      <div className="grid justify-items-center gap-1 py-8 text-center">
        <b className="text-[13px] font-semibold">O primeiro relatório sai {when}</b>
        <span className="text-[13px] text-muted-foreground">Até lá, só o gestor vê a carteira.</span>
      </div>
    </FundSection>
  );
}

/** A carteira da gestora: a de cada mês fechado para todos, e a de hoje para quem a administra. */
export function PortfolioTab({ fund, actions }: { fund: FundDetails; actions: FundTabActions }) {
  const manager = fund.my_role === "manager";
  const latest = fund.last_report ? monthKey(fund.last_report.day) : null;
  const [picked, setPicked] = useState<string | null>(null);
  const view = picked ?? (manager ? TODAY : latest);
  const today = view === TODAY;
  const { data: report, error, refetch } = useFundReport(fund.id, today ? latest : view);
  const { fund: activeFund } = useActiveAccount();
  const { data: credit } = useCredit({ enabled: manager && activeFund?.fund_id === fund.id });
  const installment = credit && !credit.cash_covers_next ? Number(credit.next_installments_total) : 0;
  const month = !today && report ? monthTitle(report.month, fund.distribution.cum_date_on) : null;

  if (view === null) {
    return (
      <div className={LAYOUT}>
        <UnpublishedPortfolio fund={fund} />
        <FundLeverageCard fund={fund} />
      </div>
    );
  }

  const picker = report && (
    <RecentPicker
      aria-label="Mês da carteira"
      items={report.months.map((item) => ({
        value: monthKey(item),
        label: displayMonthShort(item),
        shortLabel: displayMonthSlashYear(item),
        cell: <span className="text-sm font-semibold">{displayMonthSlashYear(item)}</span>,
      }))}
      value={view}
      onChange={setPicked}
      title={`Carteiras publicadas · ${report.months.length}`}
      noun="meses"
      description="Cada mês abre a carteira do último pregão dele."
      {...(manager ? { trailing: { value: TODAY, label: "Hoje" } } : {})}
    />
  );

  return (
    <div className={LAYOUT}>
      <div className="grid min-w-0 gap-5">
        {manager && <CashNotice fund={fund} installment={installment} />}
        {manager && fund.frozen_until !== null && !fund.automatic && <FrozenOptions fund={fund} actions={actions} />}
        {!today && !report ? (
          <CardState
            label="Carregando a carteira"
            error={error}
            onRetry={() => void refetch()}
            errorTitle="Não deu para carregar a carteira"
            errorDescription="O servidor não respondeu. O resto da página continua valendo."
          >
            <Skeleton className="h-96" />
          </CardState>
        ) : (
          <FundSection
            title={month === null ? "A carteira hoje" : `A carteira em ${month}`}
            description={
              month === null
                ? "Só você vê a de hoje. Os cotistas veem a do último mês fechado."
                : "Publicada no fim do mês, igual para todos."
            }
            action={picker}
          >
            {today || !report ? <TodayPortfolio fund={fund} /> : <MonthPortfolio report={report} />}
          </FundSection>
        )}
        {report && month !== null && <OperationsCard report={report} month={month} />}
      </div>
      <div className="grid gap-5">
        {today && <LoanCard fund={fund} />}
        {report && month !== null && <MonthNumbersCard report={report} month={month} />}
        <FundLeverageCard fund={fund} />
      </div>
    </div>
  );
}
