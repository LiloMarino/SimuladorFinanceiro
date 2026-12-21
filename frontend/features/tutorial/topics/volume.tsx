import { Figure } from "../figure/figure";
import { CANDLES, PHASES, SPIKE_DAY, VOLUMES } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { PricePanel } from "./indicator-price";
import { closeMark, upTo } from "./indicator-marks";

// Passos do texto (índices de `steps` em topics.ts)
const WHAT = 0;
const HIT = 2;
const MISS = 3;

const UP = CANDLES.map((candle) => candle.close >= candle.open);

/** Até onde o eixo vai desenhado em cada trecho: o lado, o lado, a alta e os 70 pregões. */
const REVEALED = [upTo(20), upTo(20), upTo(PHASES.top + 1), 1];

const inRally = (index: number) => index >= PHASES.rallyStart && index <= PHASES.top;

/** As barras de volume embaixo do preço: o normal de lado, a alta firme com o dobro e o pregão isolado de 40 mi. */
export default function VolumeIllustration({ step }: IllustrationProps) {
  const reveal = REVEALED[step] ?? 1;
  const lit = step === HIT ? inRally : step === MISS ? (index: number) => index === SPIKE_DAY : undefined;
  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 70 pregões e o volume de cada um, em milhões de ações</Figure.Heading>
      <PricePanel
        reveal={reveal}
        marks={[
          closeMark(PHASES.rallyStart, "R$ 28,60", step === HIT, { below: true }),
          closeMark(PHASES.top + 1, "R$ 38,50", step === HIT, { anchor: "end" }),
          closeMark(SPIKE_DAY + 1, "dia 63", step === MISS, { anchor: "end", lift: 16 }),
        ]}
      />
      <Figure.Bars
        values={VOLUMES}
        up={UP}
        max={45}
        ticks={[0, 20, 40]}
        formatY={(value) => `${value} mi`}
        reveal={reveal}
        lit={lit}
        marks={[
          { x: 5, label: "9 a 12 mi", lit: step === WHAT },
          { x: 47, label: "19,2 mi por pregão", lit: step === HIT },
          { x: SPIKE_DAY, label: "40 mi", lit: step === MISS },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Fechamento" },
          { swatch: "muted", label: "Volume: verde no dia de alta, vermelho no de baixa" },
        ]}
      />
    </Figure.Frame>
  );
}
