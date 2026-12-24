import { Link } from "react-router-dom";
import { Badge } from "@/shared/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { displayIsoDate } from "@/shared/lib/utils/display";
import { useClosedFunds } from "../hooks/queries/useClosedFunds";

/** As gestoras encerradas da partida, com o caminho até a página de consulta de cada uma; some enquanto não há nenhuma. */
export function ClosedFundList({ liveIds }: { liveIds: number[] }) {
  const { data: funds = [] } = useClosedFunds(liveIds);
  if (funds.length === 0) return null;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Gestoras encerradas</CardTitle>
        <CardDescription>Saíram do mercado. A página de cada uma fica para consulta.</CardDescription>
      </CardHeader>
      <CardContent>
        {funds.map((fund) => (
          <KeyValueRow
            key={fund.id}
            label={
              <span className="flex flex-wrap items-center gap-2">
                <Link to={`/funds/${fund.id}`} className="font-semibold text-foreground hover:underline">
                  {fund.name}
                </Link>
                <Badge variant="secondary" size="tag">
                  <span className="font-mono">{fund.ticker}</span>
                </Badge>
              </span>
            }
            value={`${fund.status === "broken" ? "Quebrou" : `Incorporada pela ${fund.merged_into_name}`} em ${displayIsoDate(fund.closed_on)}`}
          />
        ))}
      </CardContent>
    </Card>
  );
}
