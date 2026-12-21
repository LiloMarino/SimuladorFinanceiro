import { Figure } from "../figure/figure";
import { BANDS, PHASES } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { PricePanel } from "./indicator-price";
import { closeMark, upTo } from "./indicator-marks";

// Passos do texto (índices de `steps` em topics.ts)
const WHAT = 0;
const RULE = 1;
const HIT = 2;
const MISS = 3;

/** Até onde o eixo vai desenhado em cada trecho: o lado, a queda, a volta e os 70 pregões. */
const REVEALED = [upTo(20), upTo(PHASES.bottom + 1), upTo(40), 1];

/** A faixa em volta da média de 20 pregões: estreita de lado, abrindo na queda e na alta, com o preço furando as duas bandas. */
export default function BollingerBandsIllustration({ step }: IllustrationProps) {
  const reveal = REVEALED[step] ?? 1;
  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 70 pregões com as Bandas de Bollinger (20 pregões, 2 desvios)</Figure.Heading>
      <PricePanel
        reveal={reveal}
        series={[
          { id: "upper", values: BANDS.upper, tone: "ink", dashed: true, reveal },
          { id: "middle", values: BANDS.middle, tone: "muted", reveal, lit: step === WHAT },
          { id: "lower", values: BANDS.lower, tone: "ink", dashed: true, reveal },
        ]}
        marks={[
          closeMark(20, "R$ 29,68 a R$ 30,64", step === WHAT, { anchor: "end", lift: 22 }),
          closeMark(21, "dia 21: abaixo da banda", step === RULE || step === MISS, { below: true, anchor: "end" }),
          closeMark(29, "R$ 24,60", step === HIT, { below: true }),
          closeMark(40, "R$ 28,60", step === HIT, { anchor: "end" }),
          closeMark(42, "dia 42: acima da banda", step === MISS, { anchor: "end", lift: 16 }),
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Fechamento" },
          { swatch: "ink", label: "Bandas de cima e de baixo" },
          { swatch: "muted", label: "Média de 20 pregões" },
        ]}
      />
    </Figure.Frame>
  );
}
