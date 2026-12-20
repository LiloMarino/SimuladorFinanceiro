import { averageLabel } from "@/features/variable-income/lib/indicators";
import { crossovers, type SeriesPoint } from "@/features/variable-income/lib/crossovers";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { AVERAGE_PRICES, LONG_PERIOD, SHORT_PERIOD, simpleAverage } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

// Trechos da linha do tempo (índices de `beats` em topics.ts)
const PRICE = 1;
const SHORT = 2;
const LONG = 3;
const CROSSING = 4;

const short = simpleAverage(AVERAGE_PRICES, SHORT_PERIOD);
const long = simpleAverage(AVERAGE_PRICES, LONG_PERIOD);
const shortLabel = averageLabel({ kind: "sma", period: SHORT_PERIOD });
const longLabel = averageLabel({ kind: "sma", period: LONG_PERIOD });

// O cruzamento é achado pela mesma conta do gráfico do app: dias em que as duas médias existem
const toPoints = (values: (number | null)[]): SeriesPoint[] =>
  values.flatMap((value, index) => (value === null ? [] : [{ date: String(index), value }]));
const crossing = crossovers(toPoints(short), toPoints(long)).find((item) => item.direction === "up");
const crossingIndex = Number(crossing?.date ?? 0);

const DAYS = AVERAGE_PRICES.map((_, index) => String(index + 1));

/** O fechamento, a média curta e a longa chegando uma a uma, até a curta cruzar a longa para cima. */
export default function MovingAveragesIllustration({ beat, step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 14 pregões, com a média de 3 e a de 5 dias</Figure.Heading>
      <Figure.Lines
        points={AVERAGE_PRICES.length}
        xLabels={DAYS}
        yMin={22}
        yMax={34}
        yTicks={[24, 28, 32]}
        formatY={displayMoneyWhole}
        series={[
          { id: "price", values: AVERAGE_PRICES, tone: "muted", reveal: beat >= PRICE ? 1 : 0, lit: step === 0 },
          { id: "short", values: short, tone: "strong", reveal: beat >= SHORT ? 1 : 0, lit: step === 1 || step === 3 },
          {
            id: "long",
            values: long,
            tone: "ink",
            dashed: true,
            reveal: beat >= LONG ? 1 : 0,
            lit: step === 2 || step === 3,
          },
        ]}
        marks={[
          {
            x: crossingIndex,
            value: short[crossingIndex] ?? 0,
            label: `dia ${crossingIndex + 1}: cruzou para cima`,
            lit: beat >= CROSSING,
            anchor: "end",
            lift: 16,
          },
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
