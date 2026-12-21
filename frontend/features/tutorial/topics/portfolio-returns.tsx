import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const MAX = 15_000;
const TICKS = [0, 5_000, 10_000, 15_000];
const thousands = (value: number) => (value === 0 ? "0" : `${value / 1000} mil`);

/** O patrimônio cresce com o aporte e com o rendimento; só o rendimento move a cota e o retorno. */
export default function PortfolioReturnsIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Três meses de carteira</Figure.Heading>
      <Figure.Readout
        items={[
          { label: "Cota", value: step === 0 ? "1,00" : "1,02", lit: step <= 1 },
          { label: "Retorno acumulado", value: step >= 2 ? "+2%" : "—", lit: step === 2 },
          {
            label: "Retorno anual",
            value: step >= 3 ? "~8,2%" : "—",
            note: "2% em 63 pregões, levado a 252",
            lit: step === 3,
          },
        ]}
      />
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={thousands}
        columns={[
          {
            id: "start",
            label: "Começo",
            note: <b className="font-mono">R$ 10.000</b>,
            lit: step === 0,
            segments: [{ value: 10_000, tone: "base" }],
          },
          {
            id: "end",
            label: "Três meses depois",
            note: <b className="font-mono">R$ 13.200</b>,
            shown: step >= 1,
            lit: step >= 1,
            segments: [
              { value: 10_000, tone: "base" },
              { value: 200, tone: "strong" },
              { value: 3_000, tone: "lost", text: "aporte" },
            ],
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "O que os investimentos renderam: move a cota" },
          { swatch: "lost", label: "O aporte: dinheiro novo, não ganho" },
        ]}
      />
    </Figure.Frame>
  );
}
