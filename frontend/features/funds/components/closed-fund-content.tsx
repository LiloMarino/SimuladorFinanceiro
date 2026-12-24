import { Info, TriangleAlert } from "lucide-react";
import { Link } from "react-router-dom";
import { FundMark } from "@/shared/components/fund-mark";
import { Kpi } from "@/shared/components/kpi";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Card, CardContent } from "@/shared/components/ui/card";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { displayIsoDate, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { ClosedFund } from "@/types";
import { FundHistoryChart } from "./fund-price-chart";

/** O que a quebra ou a fusão fez com as cotas de quem consulta. */
function MyResult({ fund }: { fund: ClosedFund }) {
  if (fund.status === "merged") {
    return Number(fund.received_quotas) > 0 ? (
      <Kpi
        label="Você recebeu"
        value={`${displayQuantity(fund.received_quotas)} cotas`}
        note={`Da ${fund.merged_into_name}, no lugar das cotas desta gestora`}
      />
    ) : (
      <p className="text-[13px] text-muted-foreground">Você não recebeu cotas da {fund.merged_into_name} na troca.</p>
    );
  }

  return Number(fund.lost_quotas) > 0 ? (
    <Kpi
      label="Você perdeu"
      value={displayMoney(fund.lost)}
      tone="destructive"
      note={`O que pagou pelas ${displayQuantity(fund.lost_quotas)} cotas; a perda entra na apuração de IR como uma venda a R$ 0,00`}
    />
  ) : (
    <p className="text-[13px] text-muted-foreground">Você não tinha cotas dela quando quebrou.</p>
  );
}

/** A página da gestora encerrada: o que aconteceu, quem geria, o resultado de quem consulta e o histórico da cota. */
export function ClosedFundContent({ fund }: { fund: ClosedFund }) {
  usePageLabel(fund.name);
  const broken = fund.status === "broken";

  return (
    <div className="grid gap-5">
      {/* Identidade */}
      <header className="flex min-w-0 items-start gap-3.5">
        <FundMark name={fund.name} size="lg" />
        <div className="grid min-w-0 gap-1.5">
          <h1 className="line-clamp-2 text-[22px] leading-tight font-bold break-words">{fund.name}</h1>
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="fund" size="tag">
              <span className="font-mono">{fund.ticker}</span>
            </Badge>
            <Badge variant={broken ? "destructive" : "secondary"} size="tag">
              {broken ? "Quebrou" : "Incorporada"}
            </Badge>
          </div>
          <p className="text-[13px] text-muted-foreground">Era gerida por {fund.manager_nickname}</p>
        </div>
      </header>

      {/* O que aconteceu */}
      {broken ? (
        <Alert variant="warning">
          <TriangleAlert />
          <AlertDescription>
            <b>Quebrou em {displayIsoDate(fund.closed_on)}:</b> o patrimônio chegou a zero e a cota saiu do mercado a R$
            0,00.
          </AlertDescription>
        </Alert>
      ) : (
        <Alert variant="info">
          <Info />
          <AlertDescription>
            <b>
              Incorporada pela{" "}
              <Link to={`/funds/${fund.merged_into_id}`} className="underline">
                {fund.merged_into_name}
              </Link>{" "}
              em {displayIsoDate(fund.closed_on)}:
            </b>{" "}
            os cotistas aprovaram a fusão, e a carteira e as cotas passaram para ela.
          </AlertDescription>
        </Alert>
      )}

      {/* Resultado de quem consulta */}
      <Card>
        <CardContent>
          <MyResult fund={fund} />
        </CardContent>
      </Card>

      {/* Histórico da cota */}
      {fund.series.length > 1 && <FundHistoryChart series={fund.series} />}
    </div>
  );
}
