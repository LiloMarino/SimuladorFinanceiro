import { InfoHint } from "@/shared/components/info-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displaySignedNumber } from "@/shared/lib/utils/display";
import type { StrategyThermometer } from "@/types";

type ThermometerBlockProps = {
  thermometer: StrategyThermometer;
};

type ThermometerRow = StrategyThermometer["rows"][number];

const VERDICT_LABEL = { buy: "Comprar", hold: "Esperar", sell: "Vender" } as const;
const VERDICT_VARIANT = { buy: "success", hold: "secondary", sell: "destructive" } as const;

const VOTE_COLUMNS = [
  {
    key: "rsi",
    label: "IFR",
    hint: "Mede se a ação subiu ou caiu depressa demais. Ex.: IFR de 30 ou menos dá voto +1 (caiu muito, tende a respirar); 70 ou mais dá -1; 50 dá 0.",
  },
  {
    key: "trend",
    label: "Média de 200 dias",
    hint: "Compara o preço com a média dos últimos 200 pregões. Ex.: preço 10% acima da média dá +1; 10% abaixo dá -1; igual à média dá 0.",
  },
  {
    key: "bollinger",
    label: "Bollinger",
    hint: "Compara o preço com a faixa de oscilação normal dos últimos 20 pregões. Ex.: no piso da faixa dá +1; no teto dá -1; na média dá 0.",
  },
  {
    key: "macd",
    label: "MACD",
    hint: "Mede se a tendência de curto prazo está ganhando ou perdendo força. Ex.: força 1% do preço acima do sinal dá +1; 1% abaixo dá -1.",
  },
] as const;

/** As ações da maior nota à menor, com o voto de cada indicador e o que o termômetro faria. */
export function ThermometerBlock({ thermometer }: ThermometerBlockProps) {
  const withoutScore = thermometer.rows.filter((row) => row.score === null).length;

  return (
    <div className="grid gap-2.5">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Ação</TableHead>
            <TableHead numeric>
              <span className="inline-flex items-center gap-1.5">
                Nota
                <InfoHint label="Como ler a nota">
                  É a média dos quatro votos, de -1 (vender) a +1 (comprar). Ex.: votos +1, +0,5, 0 e -0,5 dão nota
                  +0,25. Compra quando a nota passa de {displaySignedNumber(thermometer.buy_limit)} e vende quando cai
                  abaixo de {displaySignedNumber(thermometer.sell_limit)}.
                </InfoHint>
              </span>
            </TableHead>
            {VOTE_COLUMNS.map((column) => (
              <TableHead key={column.key} numeric>
                <span className="inline-flex items-center gap-1.5">
                  {column.label}
                  <InfoHint label={`Como ler o voto de ${column.label}`}>{column.hint}</InfoHint>
                </span>
              </TableHead>
            ))}
            <TableHead />
          </TableRow>
        </TableHeader>
        <TableBody>
          {thermometer.rows.map((row) => (
            <TableRow key={row.ticker} variant={row.held ? "current" : "default"}>
              <TableCell>
                <span className="font-mono font-semibold">{row.ticker}</span>{" "}
                <span className="text-xs text-muted-foreground">{row.name}</span>
              </TableCell>
              <TableCell numeric>
                {row.score === null ? (
                  "—"
                ) : (
                  <span className={scoreTone(row.score)}>{displaySignedNumber(row.score)}</span>
                )}
              </TableCell>
              {VOTE_COLUMNS.map((column) => (
                <TableCell key={column.key} numeric>
                  {row.votes ? displaySignedNumber(row.votes[column.key]) : "—"}
                </TableCell>
              ))}
              <TableCell className="text-right">
                <Verdict row={row} />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>

      {withoutScore > 0 && (
        <p className="text-xs text-warning">
          {withoutScore === 1 ? "1 ação não tem" : `${withoutScore} ações não têm`} {thermometer.needed_days} pregões de
          histórico nesta partida e ficam sem nota.
        </p>
      )}
    </div>
  );
}

function Verdict({ row }: { row: ThermometerRow }) {
  if (row.verdict === null) return null;
  return (
    <Badge variant={VERDICT_VARIANT[row.verdict]} size="tag">
      {VERDICT_LABEL[row.verdict]}
    </Badge>
  );
}

function scoreTone(score: number) {
  if (score > 0) return "text-success";
  if (score < 0) return "text-destructive";
  return "text-muted-foreground";
}
