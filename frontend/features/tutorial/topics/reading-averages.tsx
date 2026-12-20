import { averageLabel } from "@/features/variable-income/lib/indicators";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import {
  averageSignals,
  LONG_PERIOD,
  READING_PRICES,
  SHORT_PERIOD,
  sidewaysSignals,
  signalLag,
  simpleAverage,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

// Passos do texto (índices de `steps` em topics.ts)
const UP = 0;
const DOWN = 1;
const LAG = 2;
const SIDEWAYS = 3;

// Trechos da linha do tempo (índices de `beats` em topics.ts)
const UP_CROSSING = 1;
const SIDEWAYS_BEAT = 4;

const short = simpleAverage(READING_PRICES, SHORT_PERIOD);
const long = simpleAverage(READING_PRICES, LONG_PERIOD);
const shortLabel = averageLabel({ kind: "sma", period: SHORT_PERIOD });
const longLabel = averageLabel({ kind: "sma", period: LONG_PERIOD });

const [up, down] = averageSignals();
const lag = signalLag();
const sideways = sidewaysSignals().signals;

const DAYS = READING_PRICES.map((_, index) => String(index + 1));
const lastIndex = READING_PRICES.length - 1;

/** O quanto do eixo cada trecho já desenhou: até o pregão 14, até a queda e o eixo inteiro. */
const REVEALED = [13 / lastIndex, 13 / lastIndex, 17 / lastIndex, 17 / lastIndex, 1];

const money = (value: number) => `R$ ${value}`;

/** Os cruzamentos das médias no preço de 25 pregões: a alta, a queda, o atraso do sinal e o mercado de lado. */
export default function ReadingAveragesIllustration({ beat, step }: IllustrationProps) {
  const reveal = REVEALED[beat] ?? 1;
  const crossingMark = (signal: typeof up, label: string, lit: boolean) => ({
    x: (signal?.day ?? 1) - 1,
    value: signal?.short ?? 0,
    label,
    lit,
  });

  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 25 pregões, com a média de 3 e a de 5 dias</Figure.Heading>
      <Figure.Lines
        points={READING_PRICES.length}
        xLabels={DAYS}
        yMin={22}
        yMax={34}
        yTicks={[24, 28, 32]}
        formatY={displayMoneyWhole}
        series={[
          { id: "price", values: READING_PRICES, tone: "muted", reveal, lit: step === LAG || step === SIDEWAYS },
          { id: "short", values: short, tone: "strong", reveal },
          { id: "long", values: long, tone: "ink", dashed: true, reveal },
        ]}
        marks={[
          {
            ...crossingMark(up, `dia ${up?.day}: cruzou para cima`, step === UP && beat >= UP_CROSSING),
            anchor: "end",
            lift: 16,
          },
          {
            ...crossingMark(down, `dia ${down?.day}: cruzou para baixo`, step === DOWN),
            anchor: "start",
            lift: 14,
          },
          {
            x: lag.up.low.day - 1,
            value: lag.up.low.price,
            label: money(lag.up.low.price),
            lit: step === LAG,
            below: true,
          },
          {
            x: lag.up.signal.day - 1,
            value: lag.up.signal.price,
            label: `sinal ${money(lag.up.signal.price)}`,
            lit: step === LAG,
            anchor: "end",
          },
          {
            x: lag.down.peak.day - 1,
            value: lag.down.peak.price,
            label: money(lag.down.peak.price),
            lit: step === LAG,
          },
          {
            x: lag.down.signal.day - 1,
            value: lag.down.signal.price,
            label: `sinal ${money(lag.down.signal.price)}`,
            lit: step === LAG,
            anchor: "start",
            below: true,
          },
          ...sideways.map((signal, index) => ({
            x: signal.day - 1,
            value: signal.short,
            label: String(index + 1),
            lit: step === SIDEWAYS && beat >= SIDEWAYS_BEAT,
            below: signal.direction === "down",
          })),
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "muted", label: "Fechamento" },
          { swatch: "strong", label: `${shortLabel} (média de ${SHORT_PERIOD} dias)` },
          { swatch: "ink", label: `${longLabel} (média de ${LONG_PERIOD} dias)` },
        ]}
      />
    </Figure.Frame>
  );
}
