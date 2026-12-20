import { CORRELATION_LIMITS } from "@/features/correlation/lib/correlation";
import { displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { pearson, RETURNS } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const PAIRS = [
  { id: "together", name: "A e B", other: RETURNS.together },
  { id: "unrelated", name: "A e C", other: RETURNS.unrelated },
  { id: "opposite", name: "A e D", other: RETURNS.opposite },
] as const;

const COEFFICIENTS = PAIRS.map((pair) => pearson(RETURNS.a, pair.other));

const signed = (value: number) => `${value > 0 ? "+" : value < 0 ? "−" : ""}${displayNumber(Math.abs(value), 2)}`;

const { independent, partial, strong } = CORRELATION_LIMITS;

const DAYS = RETURNS.a.map((_, index) => String(index + 1));

const bands = [
  { label: "Oposta", from: -1, to: independent, tone: "info" },
  { label: "Independente", from: independent, to: partial, tone: "success" },
  { label: "Em parte", from: partial, to: strong, tone: "warning" },
  { label: "Juntas", from: strong, to: 1, tone: "destructive" },
] as const;

const ticks = [-1, 0, 1].map((value) => ({ value, label: value > 0 ? "+1" : value < 0 ? "−1" : "0" }));

/** O retorno diário de A contra três ativos e o coeficiente de cada par na régua de −1 a +1. */
export default function CorrelationIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Retorno diário de 8 pregões, em %</Figure.Heading>
      <div className="grid min-h-0 flex-1 grid-rows-3 gap-3">
        {PAIRS.map((pair, index) => (
          <Figure.Part
            key={pair.id}
            lit={step === index || step === 3}
            className="grid min-h-0 grid-cols-[6.5rem_minmax(0,1fr)] gap-3 rounded-lg border bg-card px-3 py-2"
          >
            <p className="grid content-center gap-1 text-xs text-secondary-foreground">
              <b className="font-semibold text-foreground">{pair.name}</b>
              <span className="font-mono">r = {signed(COEFFICIENTS[index] ?? 0)}</span>
            </p>
            <Figure.Lines
              points={DAYS.length}
              xLabels={DAYS}
              yMin={-2.5}
              yMax={2.5}
              yTicks={[-2, 2]}
              formatY={(value) => `${value}%`}
              left={34}
              series={[
                { id: "a", values: RETURNS.a, tone: "strong", reveal: 1 },
                { id: "other", values: pair.other, tone: "ink", reveal: 1 },
              ]}
            />
          </Figure.Part>
        ))}
      </div>
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Ativo A" },
          { swatch: "ink", label: "O outro ativo do par" },
        ]}
      />
      <Figure.ScoreBar
        min={-1}
        max={1}
        ticks={ticks}
        bands={bands}
        lit={step >= 3}
        markers={PAIRS.map((_, index) => ({
          value: COEFFICIENTS[index] ?? 0,
          label: signed(COEFFICIENTS[index] ?? 0),
          lit: step >= 3 || step === index,
        }))}
      />
    </Figure.Frame>
  );
}
