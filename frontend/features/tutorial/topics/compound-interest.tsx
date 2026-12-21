import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { COMPOUND, compoundYear } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const YEARS = Array.from({ length: COMPOUND.years + 1 }, (_, year) => year);
/** Até que ano cada passo mostra as colunas. */
const SHOWN_UNTIL = [0, 1, 2, COMPOUND.years, COMPOUND.years];
const MAX = 30_000;
const TICKS = [0, 10_000, 20_000, 30_000];

const thousands = (value: number) => (value === 0 ? "0" : `${value / 1000} mil`);

/** Uma coluna por ano: os R$ 10.000 do começo, os juros sobre eles e os juros sobre juros, que crescem cada vez mais. */
export default function CompoundInterestIllustration({ step }: IllustrationProps) {
  const until = SHOWN_UNTIL[step] ?? COMPOUND.years;
  const last = compoundYear(until);

  return (
    <Figure.Frame>
      <Figure.Heading>R$ 10.000 a 10% ao ano</Figure.Heading>
      <Figure.Readout
        items={[
          { label: `Ano ${until}, juros compostos`, value: displayMoneyWhole(last.total) },
          { label: "Só juros simples", value: displayMoneyWhole(last.simple), lit: step >= 3 },
          {
            label: "Juros sobre juros",
            value: displayMoneyWhole(last.interestOnInterest),
            tone: "default",
            lit: step === 2 || step === 4,
          },
        ]}
      />
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={thousands}
        columns={YEARS.map((year) => {
          const parts = compoundYear(year);
          return {
            id: String(year),
            label: String(year),
            shown: year <= until,
            lit: year === until || step === 4,
            segments: [
              { value: COMPOUND.start, tone: "base" as const },
              { value: parts.simpleInterest, tone: "strong" as const },
              { value: parts.interestOnInterest, tone: "lost" as const },
            ],
          };
        })}
      />
      <Figure.Legend
        items={[
          { swatch: "base", label: "Os R$ 10.000 do começo" },
          { swatch: "strong", label: "Juros sobre os R$ 10.000" },
          { swatch: "lost", label: "Juros sobre juros" },
        ]}
      />
    </Figure.Frame>
  );
}
