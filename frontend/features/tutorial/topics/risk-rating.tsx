import { CreditGradeMark } from "@/features/credit/components/credit-grade-mark";
import { displaySelicSpread, displayWholePercent, gradeTone } from "@/shared/lib/credit";
import { displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { GRADE_A_TERMS, gradeFor, RATING_BANDS, RATING_PARTS_MAX, ratingExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const example = ratingExample();
const grade = gradeFor(example.total);
const TOP = 100;

const bands = RATING_BANDS.map((band, index) => ({
  label: band.grade,
  from: band.from,
  to: RATING_BANDS[index + 1]?.from ?? TOP,
  tone: gradeTone(band.grade),
  hit: band.grade === grade,
}));

const ticks = [0, 30, 50, 70, 90, TOP].map((value) => ({ value, label: String(value) }));

/** As três partes da nota, a soma na escala de 0 a 100 e o que a faixa dá ao jogador. */
export default function RiskRatingIllustration({ step }: IllustrationProps) {
  const { points } = example;

  return (
    <Figure.Frame>
      <Figure.Heading>As três partes: quanto cada uma vale e quanto você fez</Figure.Heading>
      <Figure.Parts
        parts={[
          {
            name: "Alavancagem",
            max: RATING_PARTS_MAX.leverage,
            got: points.leverage,
            detail: `dívida de ${displayPercent(example.debtShare, 0)} do patrimônio`,
            lit: step >= 0,
          },
          {
            name: "Volatilidade",
            max: RATING_PARTS_MAX.volatility,
            got: points.volatility,
            detail: `oscila ${displayPercent(example.volatility, 0)} ao ano`,
            lit: step >= 1,
          },
          {
            name: "Pagamentos em dia",
            max: RATING_PARTS_MAX.payments,
            got: points.payments,
            detail: `${example.delays} atrasos em 12 meses`,
            lit: step >= 2,
          },
        ]}
      />
      <Figure.Heading>A soma, na escala de 0 a 100</Figure.Heading>
      <Figure.ScoreBar
        min={0}
        max={TOP}
        ticks={ticks}
        bands={bands}
        lit={step >= 3}
        chunks={[
          { value: points.leverage, text: String(points.leverage), lit: step >= 0 },
          { value: points.volatility, text: String(points.volatility), lit: step >= 1 },
          { value: points.payments, text: String(points.payments), lit: step >= 2 },
        ]}
        markers={[{ value: example.total, label: `${example.total} pontos`, lit: step >= 3 }]}
      />
      <Figure.Part lit={step >= 3} className="flex items-center gap-4 rounded-lg border bg-card px-4 py-3">
        <CreditGradeMark grade={grade} size="md" />
        <p className="text-sm text-secondary-foreground">
          <b className="block text-base font-semibold text-foreground">
            {example.total} pontos, nota {grade}
          </b>
          Juro do empréstimo: {displaySelicSpread(GRADE_A_TERMS.spread)}% ao ano. Você pode dever até{" "}
          {displayWholePercent(GRADE_A_TERMS.debtLimit)} do patrimônio.
        </p>
      </Figure.Part>
    </Figure.Frame>
  );
}
