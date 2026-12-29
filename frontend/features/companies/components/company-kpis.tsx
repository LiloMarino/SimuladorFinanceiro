import { Link } from "react-router-dom";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { InfoHint } from "@/shared/components/info-hint";
import { Kpi } from "@/shared/components/kpi";
import { KpiStrip } from "@/shared/components/kpi-strip";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { displayIsoDate, displayMoney, displayResult } from "@/shared/lib/utils/display";
import type { CompanyPanel, CompanySummary } from "@/types";
import { COMPANY_GRADE } from "../lib/company-debt";
import { SECTORS } from "@/shared/lib/company-sectors";
import { MARKET_SHARE, MONTHS_OF_CASH, QUALITY } from "../lib/company-metrics";

/** Por que o lucro e o caixa do mês não são o mesmo número. */
function ProfitCashHint() {
  return (
    <InfoHint label="Por que o lucro e o caixa são diferentes">
      <div className="space-y-1 text-left">
        <p>
          O lucro conta só o custo do que foi vendido. O que a fábrica produziu e ficou parado no estoque já saiu do
          caixa, mas ainda não entrou no custo.
        </p>
        <p>
          O desgaste da fábrica é o contrário: entra no custo todo mês sem tirar dinheiro do caixa, porque a fábrica já
          foi paga quando abriu.
        </p>
        <p>
          Ex.: lucro de R$ 9.900 com 100 unidades a R$ 65 indo para o estoque e R$ 5.000 de desgaste: o caixa sobe R$
          8.400.
        </p>
      </div>
    </InfoHint>
  );
}

/** A nota de risco em selo; sem histórico, um traço. */
function GradeKpi({ grade, note }: { grade: CompanySummary["grade"]; note?: string }) {
  return (
    <Kpi
      label={<MetricLabel metric={COMPANY_GRADE} />}
      value={grade === null ? "—" : <CreditGradeMark grade={grade} size="sm" />}
      note={grade === null ? "ainda sem histórico para dar nota" : note}
    />
  );
}

/** O que o dono acompanha: o lucro do mês, o caixa, a fatia do mercado e a nota de risco. */
export function OwnerKpis({ panel }: { panel: CompanyPanel }) {
  const month = panel.last_month;
  const profit = month === null ? null : Number(month.profit);

  return (
    <KpiStrip>
      <Kpi
        label={
          <span className="inline-flex items-center gap-1">
            Lucro do último mês
            <ProfitCashHint />
          </span>
        }
        value={profit === null ? "—" : displayResult(profit)}
        tone={profit === null ? "default" : profit > 0 ? "success" : profit < 0 ? "destructive" : "default"}
        note={month === null ? "nenhum mês fechado ainda" : "já sem o imposto"}
      />
      <Kpi
        label="Caixa"
        value={displayMoney(panel.balance.cash)}
        note={
          <>
            {month === null ? "o que paga o material e a folha" : `${displayResult(month.cash_change)} no último mês`}
            {panel.months_of_cash !== null && (
              <span className="block">
                fôlego de {MONTHS_OF_CASH.format(panel.months_of_cash)} <MetricHint metric={MONTHS_OF_CASH} />
              </span>
            )}
          </>
        }
      />
      <Kpi
        label={<MetricLabel metric={MARKET_SHARE} />}
        value={MARKET_SHARE.format(panel.market_share)}
        note={
          <>
            qualidade {QUALITY.format(panel.quality)}, média do setor 1 <MetricHint metric={QUALITY} />
          </>
        }
      />
      <GradeKpi grade={panel.grade} note={`deve ${displayMoney(panel.balance.debt)}`} />
    </KpiStrip>
  );
}

/** O que a sala vê da empresa de outro jogador. */
export function VisitorKpis({ company }: { company: CompanySummary }) {
  return (
    <KpiStrip>
      <Kpi
        label={<MetricLabel metric={MARKET_SHARE} />}
        value={MARKET_SHARE.format(company.market_share)}
        note={`do que o setor ${SECTORS[company.sector].label.toLowerCase()} vendeu no último mês`}
      />
      <GradeKpi grade={company.grade} note="quanto mais perto de AAA, mais segura" />
      <Kpi label="Fundada em" value={displayIsoDate(company.founded_on)} />
      <Kpi
        label="Ações"
        value={company.listed ? "Na bolsa" : "Fechada"}
        note={
          company.listed ? (
            <Link className="font-semibold text-primary" to={`/variable-income/${company.ticker}`}>
              ver na renda variável
            </Link>
          ) : (
            "o dono ainda não abriu o capital"
          )
        }
      />
    </KpiStrip>
  );
}
