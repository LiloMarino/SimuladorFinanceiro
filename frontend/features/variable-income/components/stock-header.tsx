import { Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { useBanks } from "@/shared/hooks/queries/useBanks";
import { managerShareOf } from "@/shared/lib/fund-view";
import { displayCompactNumber, displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails, HousePick, StateCompanyDetail, StockDetails } from "@/types";
import { originLine } from "../lib/state-company";
import { DayChange } from "./day-change";
import { HousePickBadge } from "./house-pick-badge";

const CLASS_LABELS: Record<StockDetails["asset_class"], string> = {
  STOCK: "Ação",
  FII: "FII",
  ETF: "ETF",
  BDR: "BDR",
  CRYPTO: "Cripto",
  FUND: "Cota",
  BANK: "Ação de banco",
  COMPANY: "Ação de empresa",
};

type StockHeaderProps = {
  stock: StockDetails;
  /** A estatal dona da ação; ausente ou `null` para os demais ativos */
  stateCompany?: StateCompanyDetail | null;
  /** A gestora dona da cota; ausente ou `null` para os demais ativos */
  fund?: FundDetails | null;
  /** O lado da recomendação do relatório da casa, quando a ação está nele */
  housePick?: HousePick["side"] | undefined;
};

/** A linha que leva da ação de um banco ao banco dela. */
function BankLine({ ticker }: { ticker: string }) {
  const { data: room } = useBanks();
  const bank = room?.banks.find((candidate) => candidate.ticker === ticker);
  if (!bank) return null;

  return (
    <p className="text-[13px] text-muted-foreground">
      Banco de {bank.owner} ·{" "}
      <Button variant="link" size="sm" nativeButton={false} render={<Link to={`/banks/${bank.id}?tab=holders`} />}>
        Ver o banco
      </Button>
    </p>
  );
}

/** Cabeçalho do ativo: código, nome, o pregão do dia e o preço. */
export function StockHeader({ stock, stateCompany, fund, housePick }: StockHeaderProps) {
  const ohlc = [
    { label: "Abertura", value: displayMoney(stock.open) },
    { label: "Mínima", value: displayMoney(stock.low) },
    { label: "Máxima", value: displayMoney(stock.high) },
    { label: "Volume", value: displayCompactNumber(stock.volume) },
  ];

  return (
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div className="grid gap-1.5">
        <Button
          variant="link"
          size="sm"
          nativeButton={false}
          render={<Link to="/variable-income" />}
          className="justify-self-start"
        >
          <ArrowLeft />
          Renda variável
        </Button>
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="font-mono text-[28px] font-semibold">{stock.ticker}</h1>
          <span className="text-muted-foreground">{stock.name}</span>
          <Badge variant={stock.asset_class === "BANK" ? "bank" : stock.fund_id === null ? "secondary" : "fund"}>
            {CLASS_LABELS[stock.asset_class]}
          </Badge>
          {stateCompany && <Badge variant="state-soft">Estatal</Badge>}
          {housePick && <HousePickBadge side={housePick} size="default" />}
        </div>
        {stateCompany && <p className="text-[13px] text-muted-foreground">{originLine(stateCompany)}</p>}
        {stock.asset_class === "BANK" && <BankLine ticker={stock.ticker} />}
        {fund && (
          <p className="text-[13px] text-muted-foreground">
            Gerida por {fund.manager_nickname ?? "—"}, que controla {displayPercent(managerShareOf(fund), 1)} das cotas
            ·{" "}
            <Button variant="link" size="sm" nativeButton={false} render={<Link to={`/funds/${fund.id}`} />}>
              Ver a gestora
            </Button>
          </p>
        )}
      </div>

      <div className="flex flex-wrap items-end gap-6">
        {ohlc.map((item) => (
          <div key={item.label} className="grid">
            <span className="text-xs font-medium text-muted-foreground">{item.label}</span>
            <span className="font-mono">{item.value}</span>
          </div>
        ))}
        <div className="grid justify-items-end">
          <span className="font-mono text-[28px] leading-none font-semibold">{displayMoney(stock.close)}</span>
          <DayChange change={stock.change} change_pct={stock.change_pct} />
        </div>
      </div>
    </header>
  );
}
