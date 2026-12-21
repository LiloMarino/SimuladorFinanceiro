import { PatternDrawing } from "@/shared/components/candle-patterns/pattern-drawing";
import { candleColor } from "@/shared/lib/pattern-geometry";
import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { HAMMER_CANDLES, HAMMER_DAY } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";

// Passos do texto (índices de `steps` em topics.ts)
const ANATOMY = 0;
const SHAPE = 1;
const HIT = 2;
const MISS = 3;

const HAMMER = HAMMER_CANDLES[HAMMER_DAY] ?? { open: 0, high: 0, low: 0, close: 0 };
const AFTER = HAMMER_DAY + 5;

// O desenho grande do martelo: preço para altura num quadro de 150 × 220
const TOP_PRICE = 25.3;
const BOTTOM_PRICE = 23.2;
const toY = (price: number) => 14 + ((TOP_PRICE - price) / (TOP_PRICE - BOTTOM_PRICE)) * 192;

/** As partes da vela, com os quatro preços do pregão do martelo. */
function CandleAnatomy({ lit }: { lit: boolean }) {
  const color = candleColor(HAMMER.close >= HAMMER.open);
  const labels = [
    { price: HAMMER.high, text: `máxima ${displayMoney(HAMMER.high)}` },
    { price: HAMMER.close, text: `fechamento ${displayMoney(HAMMER.close)}` },
    { price: HAMMER.open, text: `abertura ${displayMoney(HAMMER.open)}` },
    { price: HAMMER.low, text: `mínima ${displayMoney(HAMMER.low)}` },
  ];
  return (
    <Figure.Part lit={lit} className="flex h-full items-center">
      <svg viewBox="0 0 230 220" className="h-full max-h-56 w-auto" role="img" aria-label="As partes da vela">
        <line x1={40} x2={40} y1={toY(HAMMER.high)} y2={toY(HAMMER.low)} stroke={color} strokeWidth={3} />
        <rect
          x={26}
          y={toY(HAMMER.close)}
          width={28}
          height={toY(HAMMER.open) - toY(HAMMER.close)}
          rx={2}
          fill={color}
        />
        {labels.map((label) => (
          <g key={label.text}>
            <line x1={58} x2={70} y1={toY(label.price)} y2={toY(label.price)} className="stroke-border" />
            <text x={74} y={toY(label.price)} dominantBaseline="middle" className="fill-foreground font-mono text-xs">
              {label.text}
            </text>
          </g>
        ))}
        <text
          x={4}
          y={(toY(HAMMER.close) + toY(HAMMER.open)) / 2}
          dominantBaseline="middle"
          className="fill-muted-foreground text-xs"
        >
          corpo
        </text>
        <text
          x={4}
          y={(toY(HAMMER.open) + toY(HAMMER.low)) / 2}
          dominantBaseline="middle"
          className="fill-muted-foreground text-xs"
        >
          sombra
        </text>
      </svg>
    </Figure.Part>
  );
}

/** A vela por dentro, o martelo no fim de uma queda, os 5 pregões seguintes e a mesma forma depois de uma alta. */
export default function ReadingCandlesIllustration({ step }: IllustrationProps) {
  const shown = step <= SHAPE ? HAMMER_DAY + 1 : HAMMER_CANDLES.length;
  const lit =
    step === ANATOMY
      ? (index: number) => index === HAMMER_DAY
      : step === HIT
        ? (index: number) => index >= HAMMER_DAY && index <= AFTER
        : undefined;
  const after = HAMMER_CANDLES[AFTER]?.close ?? 0;

  return (
    <Figure.Frame>
      <Figure.Heading>Treze pregões de uma ação, com um martelo no fim da queda</Figure.Heading>
      <div className="grid min-h-0 flex-1 grid-cols-[minmax(0,13rem)_minmax(0,1fr)] gap-4">
        <CandleAnatomy lit={step === ANATOMY || step === SHAPE} />
        <div className="flex min-h-0 flex-col">
          <Figure.Candles
            candles={HAMMER_CANDLES}
            shown={shown}
            lit={lit}
            yMin={23}
            yMax={31}
            yTicks={[24, 27, 30]}
            formatY={displayMoneyWhole}
            notes={[
              { x: HAMMER_DAY, value: HAMMER.low, label: "martelo", lit: step === SHAPE || step === HIT, below: true },
              { x: 3, value: 29.4, label: "7 pregões de queda", lit: step === SHAPE },
              { x: AFTER, value: HAMMER_CANDLES[AFTER]?.high ?? 0, label: displayMoney(after), lit: step === HIT },
            ]}
          />
        </div>
      </div>
      <Figure.Part
        lit={step === MISS}
        className="flex items-center gap-3 rounded-lg border bg-card px-3 py-2 text-[13px]"
      >
        <PatternDrawing code="hanging_man" />
        <span>
          <b>A mesma forma depois de uma alta</b> é o enforcado, que sugere baixa. Quem decide é o que veio antes.
        </span>
      </Figure.Part>
    </Figure.Frame>
  );
}
