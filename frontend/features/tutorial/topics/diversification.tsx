import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { diversifiedResult, DIVERSIFIED } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { share, parts, concentrated, spread } = diversifiedResult();
const MAX = 12_000;
const TICKS = [0, 4_000, 8_000, 12_000];

const thousands = (value: number) => (value === 0 ? "0" : `${value / 1000} mil`);
const signedPercent = (rate: number) => `${rate > 0 ? "+" : "−"}${Math.abs(Math.round(rate * 100))}%`;

/** Tudo numa ação que cai 40% contra os mesmos R$ 10.000 divididos em cinco ações. */
export default function DiversificationIllustration({ step }: IllustrationProps) {
  // As outras quatro ações entram no passo 3; antes, a pilha mostra só a que caiu e o que ainda não se sabe
  const known = step >= 2 ? parts : [parts[0] ?? 0];
  const pending = step >= 2 ? 0 : share * (parts.length - 1);

  return (
    <Figure.Frame>
      <Figure.Heading>R$ 10.000 depois de um ano</Figure.Heading>
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={thousands}
        columns={[
          {
            id: "one",
            label: "Tudo numa ação",
            note: <b className="font-mono">{displayMoneyWhole(concentrated)}</b>,
            lit: step === 0 || step === 3,
            segments: [
              { value: concentrated, tone: "strong", text: "−40%" },
              { value: DIVERSIFIED.total - concentrated, tone: "lost", text: "perdeu" },
            ],
          },
          {
            id: "five",
            label: "Em cinco ações",
            note: step >= 3 ? <b className="font-mono">{displayMoneyWhole(spread)}</b> : null,
            shown: step >= 1,
            lit: step >= 1,
            segments: [
              ...known.map((value, index) => ({
                value,
                tone: index === 0 ? ("strong" as const) : ("base" as const),
                text: signedPercent(DIVERSIFIED.returns[index] ?? 0),
              })),
              ...(pending > 0 ? [{ value: pending, tone: "lost" as const, text: "?" }] : []),
            ],
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "A ação que caiu 40%" },
          { swatch: "base", label: "As outras quatro" },
        ]}
      />
    </Figure.Frame>
  );
}
