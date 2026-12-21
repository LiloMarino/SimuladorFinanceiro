import { displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { MACD, macdCross, PHASES } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { PricePanel } from "./indicator-price";
import { closeMark, upTo } from "./indicator-marks";

// Passos do texto (índices de `steps` em topics.ts)
const RULE = 1;
const HIT = 2;
const MISS = 3;

const BUY_DAY = (macdCross("up") ?? 0) + 1;
const SELL_DAY = (macdCross("down", PHASES.rallyStart) ?? 0) + 1;

/** Até onde o eixo vai desenhado em cada trecho: até o sinal nascer, a alta e os 70 pregões. */
const REVEALED = [upTo(BUY_DAY), upTo(BUY_DAY), upTo(PHASES.top + 1), 1];

/** A linha do MACD contra o sinal: a compra no dia 34 que pega a alta, o atraso e a venda que só vê o preço de lado. */
export default function MacdIllustration({ step }: IllustrationProps) {
  const reveal = REVEALED[step] ?? 1;
  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 70 pregões e o MACD 12, 26, 9</Figure.Heading>
      <PricePanel
        reveal={reveal}
        marks={[
          closeMark(PHASES.bottom + 1, "mínima R$ 24,30", step === MISS, { below: true }),
          closeMark(BUY_DAY, "compra R$ 26,20", step === HIT || step === MISS, { anchor: "start", below: true }),
          closeMark(PHASES.top + 1, "R$ 38,50", step === HIT, { anchor: "end" }),
          closeMark(SELL_DAY, "venda R$ 38,10", step === MISS, { anchor: "end", lift: 16 }),
        ]}
      />
      <Figure.Lines
        points={MACD.line.length}
        yMin={-2}
        yMax={3}
        yTicks={[-2, 0, 2]}
        formatY={(value) => displayNumber(value, 0)}
        series={[
          { id: "line", values: MACD.line, tone: "ink", reveal },
          { id: "signal", values: MACD.signal, tone: "muted", dashed: true, reveal, lit: step >= RULE },
        ]}
        marks={[
          {
            x: BUY_DAY - 1,
            value: MACD.line[BUY_DAY - 1] ?? 0,
            label: `dia ${BUY_DAY}: acima do sinal`,
            lit: step === RULE || step === HIT,
            anchor: "start",
            below: true,
          },
          {
            x: SELL_DAY - 1,
            value: MACD.line[SELL_DAY - 1] ?? 0,
            label: `dia ${SELL_DAY}: abaixo do sinal`,
            lit: step === MISS,
            anchor: "end",
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Fechamento" },
          { swatch: "ink", label: "Linha do MACD (MME 12 − MME 26)" },
          { swatch: "muted", label: "Sinal (média de 9 da linha)" },
        ]}
      />
    </Figure.Frame>
  );
}
