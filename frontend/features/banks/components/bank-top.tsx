import { Check } from "lucide-react";
import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { FundMark } from "@/shared/components/fund-mark";
import { Kpi } from "@/shared/components/kpi";
import { InfoHint } from "@/shared/components/info-hint";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Card } from "@/shared/components/ui/card";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoney, displayPercent, displayResult } from "@/shared/lib/utils/display";
import type { BankPanel, BankRoom } from "@/types";
import { cashSplit } from "../lib/bank-cash";
import { netMonthProfit } from "../lib/bank-month";
import { BANK_STAGE, bankStage, TIGHT_BASEL } from "../lib/bank-room";

type BankHeaderProps = {
  bank: Pick<BankPanel, "name" | "ticker" | "owner" | "listed_on" | "offer_quotas">;
  owner: boolean;
};

/** O nome do banco, a ação, a etapa do capital e de quem ele é. */
export function BankHeader({ bank, owner }: BankHeaderProps) {
  const stage = BANK_STAGE[bankStage(bank)];

  return (
    <header className="flex flex-wrap items-start justify-between gap-3">
      <div className="flex min-w-0 items-center gap-3">
        <FundMark name={bank.name} palette="bank" size="lg" />
        <div className="grid min-w-0 gap-1">
          <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
            {bank.name}
            <Badge variant="bank">{bank.ticker}</Badge>
            <Badge variant={stage.variant} size="tag">
              {stage.label}
            </Badge>
          </h1>
          <p className="text-[13px] text-muted-foreground">
            {!owner ? (
              `Banco de ${bank.owner}.`
            ) : bank.listed_on === null ? (
              "Seu banco."
            ) : (
              <>
                Seu banco. A ação dele é negociada na{" "}
                <Link className="font-semibold text-primary" to={`/variable-income/${bank.ticker}`}>
                  renda variável
                </Link>
                .
              </>
            )}
          </p>
        </div>
      </div>
      {owner && (
        <Badge variant="outline">
          <Check aria-hidden />
          Você é o dono
        </Badge>
      )}
    </header>
  );
}

const CELL = "px-4 py-3.5 nth-[2n]:border-l xl:not-first:border-l";

/** A faixa de quatro números no topo do banco. */
function KpiStrip({ children }: { children: ReactNode }) {
  return (
    <Card size="flush">
      <div className="grid grid-cols-2 xl:grid-cols-4">{children}</div>
    </Card>
  );
}

const baselValue = (basel: string | null) => (basel === null ? "Sem crédito" : BASEL.format(Number(basel)));

const baselTone = (basel: string | null, critical: string) => {
  if (basel === null) return "default";
  if (Number(basel) < Number(critical)) return "destructive";
  return Number(basel) < TIGHT_BASEL ? "warning" : "default";
};

function baselNote(panel: BankPanel): string {
  if (panel.basel === null) return "aparece com o primeiro empréstimo";
  if (Number(panel.capital_to_minimum) > 0) {
    return `faltam ${displayMoney(panel.capital_to_minimum)} para o mínimo`;
  }
  return `${displayMoney(panel.equity_above_minimum)} de folga até travar`;
}

/** O que o dono acompanha: o lucro do mês, a Basileia, o emprestado e o caixa livre. */
export function OwnerKpis({ panel }: { panel: BankPanel }) {
  const profit = netMonthProfit(panel);
  const cash = cashSplit(panel);
  const late = Number(panel.credit) > 0 ? Number(panel.credit_overdue) / Number(panel.credit) : 0;

  return (
    <KpiStrip>
      <Kpi
        className={CELL}
        label="Lucro do mês até agora"
        value={displayResult(profit)}
        tone={profit < 0 ? "destructive" : "default"}
        note="já sem o imposto"
      />
      <Kpi
        className={CELL}
        label={<MetricLabel metric={BASEL} />}
        value={baselValue(panel.basel)}
        tone={baselTone(panel.basel, panel.critical_basel)}
        note={baselNote(panel)}
      />
      <Kpi
        className={CELL}
        label="Emprestado"
        value={displayMoney(panel.credit)}
        note={Number(panel.credit) > 0 ? `${displayPercent(late, 1)} em atraso` : "nada ainda"}
      />
      <Kpi
        className={CELL}
        label={
          <span className="inline-flex items-center gap-1">
            Caixa livre
            <InfoHint label="O que é o caixa livre">
              <p>
                O que sobra para emprestar. O resto do caixa fica guardado para os saques, as contas da virada do mês e
                os títulos de jogadores que vencem em {panel.maturity_window_days} dias
                {Number(panel.maturing_securities) > 0 && ` (${displayMoney(panel.maturing_securities)})`}.
              </p>
            </InfoHint>
          </span>
        }
        value={displayMoney(cash.spare)}
        note={`mais ${displayMoney(cash.kept)} guardados`}
      />
    </KpiStrip>
  );
}

/** O que a sala vê do banco de outro jogador. */
export function VisitorKpis({ bank }: { bank: BankRoom["banks"][number] }) {
  return (
    <KpiStrip>
      <Kpi className={CELL} label={<MetricLabel metric={BASEL} />} value={baselValue(bank.basel)} />
      <Kpi className={CELL} label="Emprestado" value={displayMoney(bank.credit)} />
      <Kpi className={CELL} label="Patrimônio" value={displayMoney(bank.equity)} />
      <Kpi className={CELL} label="Sua parte" value={displayPercent(bank.viewer_share, 1)} note="das ações do banco" />
    </KpiStrip>
  );
}
