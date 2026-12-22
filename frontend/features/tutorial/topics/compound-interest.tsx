import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { COMPOUND, COMPOUND_TIMELINE, compoundYear } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const YEARS = Array.from({ length: COMPOUND.years + 1 }, (_, year) => year);
const MAX = 30_000;
const TICKS = [0, 10_000, 20_000, 30_000];

const thousands = (value: number) => (value === 0 ? "0" : `${value / 1000} mil`);

/** Uma coluna por ano, que cresce enquanto a cena toca: os R$ 10.000 do começo, os juros sobre eles e os juros sobre juros. */
export default function CompoundInterestIllustration({ beat, step }: IllustrationProps) {
  const year = COMPOUND_TIMELINE[beat]?.year ?? COMPOUND.years;
  const now = compoundYear(year);
  const gain = year > 0 ? now.total - compoundYear(year - 1).total : 0;
  const final = compoundYear(COMPOUND.years);

  return (
    <Figure.Frame>
      <Figure.Heading>R$ 10.000 a 10% ao ano</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: year > 0 ? `Ano ${year} de ${COMPOUND.years}, juros compostos` : "Começo, R$ 10.000 aplicados",
            value: displayMoneyWhole(now.total),
            ...(year > 0 && { note: `+${displayMoneyWhole(gain)} no ano` }),
          },
          {
            label: "Juros simples",
            value: displayMoneyWhole(now.simple),
            ...(year > 0 && { note: `+${displayMoneyWhole(COMPOUND.start * COMPOUND.rate)} no ano` }),
          },
          {
            label: "Juros sobre juros",
            value: displayMoneyWhole(now.interestOnInterest),
            tone: "default",
            lit: step === 3,
          },
        ]}
      />
      <Figure.Columns
        dense
        max={MAX}
        ticks={TICKS}
        format={thousands}
        guide={{ values: YEARS.map((column) => (column <= year ? compoundYear(column).simple : undefined)) }}
        brace={{
          from: final.simple,
          to: final.total,
          label: displayMoneyWhole(final.interestOnInterest),
          detail: "sobre juros",
          below: displayMoneyWhole(final.simple),
          shown: step === 3,
        }}
        columns={YEARS.map((column) => {
          const reached = column <= year;
          const parts = compoundYear(column);
          return {
            id: String(column),
            label: String(column),
            segments: [
              { value: reached ? COMPOUND.start : 0, tone: "base" as const },
              { value: reached ? parts.simpleInterest : 0, tone: "soft" as const },
              { value: reached ? parts.interestOnInterest : 0, tone: "strong" as const },
            ],
          };
        })}
      />
      <Figure.Legend
        items={[
          { swatch: "base", label: "Os R$ 10.000 do começo" },
          { swatch: "soft", label: "Juros sobre os R$ 10.000" },
          { swatch: "strong", label: "Juros sobre juros" },
          { swatch: "dash", label: "Total nos juros simples" },
        ]}
      />
    </Figure.Frame>
  );
}
