import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { MetricHint } from "@/shared/components/metric-hint";
import { useStockGrade } from "../hooks/queries/useStockGrade";
import { CREDIT_GRADE } from "@/shared/lib/debenture-metrics";
import { gradeReading } from "../lib/stock-grade";
import { displayShortMonthYear } from "@/shared/lib/utils/display";
import type { StockGrade } from "@/types";

// O histórico mostra o último ano: a nota se refaz a cada virada de mês
const HISTORY_MONTHS = 12;

type StockGradeCardProps = {
  grade: StockGrade;
};

/** A nota de risco da empresa na página da ação: a letra, como ela sai do preço e os últimos meses. */
export function StockGradeCard({ grade }: StockGradeCardProps) {
  const reading = gradeReading(grade);
  const history = grade.history.slice(-HISTORY_MONTHS);

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-1.5">
          <CardTitle>Nota de risco da empresa</CardTitle>
          <MetricHint metric={CREDIT_GRADE} />
        </div>
        <CardDescription>
          A nota diz quanto juro a empresa paga para emprestar e a chance de calote na debênture.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          <div className="flex items-center gap-4">
            {grade.grade === null ? (
              <span className="inline-flex size-14 shrink-0 items-center justify-center rounded-xl bg-muted font-mono text-2xl font-bold text-muted-foreground ring-1 ring-border ring-inset">
                —
              </span>
            ) : (
              <CreditGradeMark grade={grade.grade} size="md" />
            )}
            <p className="text-sm">
              {reading ??
                "Sem nota por enquanto: a ação tem menos de 6 meses de preço nesta partida, e a empresa só emite debênture com nota."}
            </p>
          </div>

          {history.length > 0 && (
            <div className="grid gap-2">
              <span className="text-xs font-medium text-muted-foreground">Nota na virada de cada mês</span>
              <ol className="flex flex-wrap gap-x-2 gap-y-3">
                {history.map((month) => (
                  <li key={month.month} className="grid justify-items-center gap-1">
                    <CreditGradeMark grade={month.grade} size="sm" />
                    <span className="text-xs text-muted-foreground">{displayShortMonthYear(month.month)}</span>
                  </li>
                ))}
              </ol>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

/** Busca a nota da ação e mostra o cartão; na empresa de fora do Brasil e sem a leitura, a página segue sem ele. */
export function StockGradeSection({ ticker }: { ticker: string }) {
  const { data } = useStockGrade(ticker);
  return data?.can_issue ? <StockGradeCard grade={data} /> : null;
}
