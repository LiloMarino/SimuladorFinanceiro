import { Figure } from "../figure/figure";
import { realReturn } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const percent = (rate: number) =>
  `${rate < 0 ? "−" : ""}${Math.abs(rate * 100).toLocaleString("pt-BR", { maximumFractionDigits: 2 })}%`;

const LOSS = realReturn(0.05, 0.06);
const GAIN = realReturn(0.08, 0.06);
const MAX = 11_000;
const TICKS = [0, 5_000, 10_000];

const thousands = (value: number) => (value === 0 ? "0" : `${(value / 1000).toLocaleString("pt-BR")} mil`);

/** O dinheiro que rendeu 5% contra o preço das coisas, que subiu 6%. */
export default function RealReturnIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Um ano: o que rendeu contra o que encareceu</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: "Rendeu 5%, inflação 6%",
            value: percent(LOSS),
            note: "de poder de compra",
            tone: "danger",
            lit: step === 2,
          },
          { label: "Rendeu 8%, inflação 6%", value: percent(GAIN), note: "de poder de compra", lit: step === 3 },
        ]}
      />
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={thousands}
        columns={[
          {
            id: "money",
            label: "Seu dinheiro",
            note: <b className="font-mono">R$ 10.500</b>,
            lit: step !== 1,
            segments: [
              { value: 10_000, tone: "base" },
              { value: 500, tone: "strong", text: "+5%" },
            ],
          },
          {
            id: "prices",
            label: "A mesma compra",
            note: <b className="font-mono">R$ 10.600</b>,
            shown: step >= 1,
            lit: step >= 1,
            segments: [
              { value: 10_000, tone: "base" },
              { value: 600, tone: "lost", text: "+6%" },
            ],
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "O rendimento" },
          { swatch: "lost", label: "A inflação" },
        ]}
      />
    </Figure.Frame>
  );
}
