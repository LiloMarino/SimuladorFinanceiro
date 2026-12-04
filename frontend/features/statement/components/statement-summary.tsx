import { InfoHint } from "@/shared/components/info-hint";
import { Kpi } from "@/shared/components/kpi";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { displayMoney, displaySignedMoney } from "@/shared/lib/utils/display";
import type { StatementSummary as StatementSummaryData } from "@/types";

type StatementSummaryProps = {
  summary: StatementSummaryData | undefined;
  /** Há filtro escolhido: os rótulos falam do que o filtro alcança */
  filtering: boolean;
};

const count = (value: number) => value.toLocaleString("pt-BR");

/** O que os lançamentos mostrados puseram e tiraram do caixa, e quantos são de quantos. */
export function StatementSummary({ summary, filtering }: StatementSummaryProps) {
  const scope = filtering ? "nos lançamentos filtrados" : "na partida";
  return (
    <Card>
      <CardContent>
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {summary ? (
            <>
              <Kpi
                label="Entrou"
                value={`+ ${displayMoney(summary.inflow)}`}
                tone="success"
                note={`Dinheiro que chegou ao caixa ${scope}`}
              />
              <Kpi
                label="Saiu"
                value={`− ${displayMoney(summary.outflow)}`}
                tone="destructive"
                note={`Dinheiro que deixou o caixa ${scope}`}
              />
              <Kpi
                label={
                  <>
                    Variação do caixa
                    <InfoHint label="Como ler a variação">
                      É o que entrou menos o que saiu. Entrou R$ 8.000 e saiu R$ 3.000: o caixa subiu R$ 5.000. Os
                      lançamentos sem efeito no caixa não entram na conta.
                    </InfoHint>
                  </>
                }
                value={displaySignedMoney(summary.variation)}
                tone={Number(summary.variation) < 0 ? "destructive" : "success"}
                note="Entrou menos saiu"
              />
              <Kpi
                label="Lançamentos"
                value={
                  <>
                    {count(summary.count)}
                    <span className="ml-1.5 font-sans text-xs font-normal text-muted-foreground">
                      de {count(summary.total_count)}
                    </span>
                  </>
                }
                note={filtering ? "Os que passam pelos filtros, do total da carteira" : "Todos os da carteira"}
              />
            </>
          ) : (
            Array.from({ length: 4 }, (_, i) => <Skeleton key={i} className="h-16" />)
          )}
        </div>
      </CardContent>
    </Card>
  );
}
