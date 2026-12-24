import { ConceptTerm } from "@/shared/components/concept-term";
import { InfoHint } from "@/shared/components/info-hint";
import { MetricHint } from "@/shared/components/metric-hint";
import { Card, CardContent } from "@/shared/components/ui/card";
import { GROWTH } from "@/shared/lib/budget-metrics";
import { CONCEPTS } from "@/shared/lib/concepts";
import { cn } from "@/shared/lib/utils";
import { displayPercent } from "@/shared/lib/utils/display";
import type { EconomyPanel } from "@/types";
import { economyRows, growthLines, type GrowthLine } from "../lib/economy";
import { SeriesChart } from "./series-chart";

type GrowthCardProps = { panel: EconomyPanel };

const TONE_CLASS: Record<GrowthLine["tone"], string> = {
  up: "text-success",
  down: "text-destructive",
  neutral: "text-foreground",
};

/** O crescimento do PIB em 12 meses ao longo da partida e, embaixo, a história mais o que o governo somou. */
export function GrowthCard({ panel }: GrowthCardProps) {
  const { growth_parts: parts } = panel;

  return (
    <Card>
      <CardContent>
        <div className="grid min-w-0 content-start gap-3">
          <div className="flex items-center gap-1.5">
            <h2 className="text-[15px] font-semibold">Crescimento do PIB, em 12 meses</h2>
            <InfoHint label="Como ler o crescimento" topic="economy-links">
              <div className="space-y-1 text-left">
                <p>{GROWTH.definition}</p>
                <p>
                  A história é a série do IBGE. Com a expansão Governo, a partida soma a ela o que o juro real e a bolsa
                  mudaram contra a história, as obras e o impulso fiscal, e tira o que a inflação acima de 12% e o
                  crédito encarecido pelo prêmio de risco custam; cada parcela caminha um quarto do trecho por mês.
                </p>
                <p>{GROWTH.example}</p>
              </div>
            </InfoHint>
          </div>

          <SeriesChart rows={economyRows(panel)} dataKey="growth" label="Crescimento" color="var(--chart-3)" />

          {/* Por que o crescimento está onde está */}
          <span className="text-xs font-medium text-muted-foreground">Por que {displayPercent(parts.growth, 1)}</span>
          <div className="grid gap-1.5 text-[13px]">
            <div className="flex items-start justify-between gap-4">
              <span className="grid">
                Crescimento da história
                <span className="text-xs text-muted-foreground">A série do IBGE no último mês fechado</span>
              </span>
              <span className="font-mono font-semibold">{displayPercent(parts.history_growth, 1)}</span>
            </div>
            {panel.links !== null &&
              growthLines(parts).map((line) => (
                <div key={line.label} className="flex items-start justify-between gap-4">
                  <span className="grid">
                    <span className="inline-flex items-center gap-1">
                      {line.label}
                      <LineExplanation line={line} panel={panel} />
                    </span>
                    <span className="text-xs text-muted-foreground">{line.detail}</span>
                  </span>
                  <span className={cn("font-mono font-semibold", TONE_CLASS[line.tone])}>{line.value}</span>
                </div>
              ))}
            <div className="flex items-center justify-between gap-4 border-t pt-1.5">
              <span className="font-medium">Crescimento hoje</span>
              <span className="font-mono font-semibold">{displayPercent(parts.growth, 1)}</span>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

type LineExplanationProps = { line: GrowthLine; panel: EconomyPanel };

/** O que explica a parcela, ao lado do nome dela: a dica da métrica, o cartão do conceito ou os dois. */
function LineExplanation({ line, panel }: LineExplanationProps) {
  if (line.key === "crowding_out" && panel.debt) {
    return (
      <span className="text-xs text-muted-foreground">
        ·{" "}
        <ConceptTerm concept={CONCEPTS.riskPremium} game={panel.debt} metric={line.metric ?? undefined}>
          prêmio de risco
        </ConceptTerm>
      </span>
    );
  }
  return (
    <>
      {line.metric && <MetricHint metric={line.metric} />}
      {line.key === "real_rate" && (
        <span className="text-xs text-muted-foreground">
          ·{" "}
          <ConceptTerm concept={CONCEPTS.isCurve} game={panel.growth_parts}>
            curva IS
          </ConceptTerm>
        </span>
      )}
    </>
  );
}
