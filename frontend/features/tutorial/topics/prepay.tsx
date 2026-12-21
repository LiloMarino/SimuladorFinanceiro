import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const MAX = 30_000;
const TICKS = [0, 10_000, 20_000, 30_000];
const thousands = (value: number) => (value === 0 ? "0" : `${value / 1000} mil`);

/** Na metade do empréstimo: seguir pagando as 12 parcelas contra quitar o saldo hoje. */
export default function PrepayIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Depois de 12 das 24 parcelas</Figure.Heading>
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={thousands}
        columns={[
          {
            id: "keep",
            label: "Seguir pagando",
            note: <b className="font-mono">R$ 27.377,76</b>,
            lit: step <= 1,
            segments: [
              { value: 26_105.08, tone: "base" },
              { value: 1_272.68, tone: "lost", text: "juro" },
            ],
          },
          {
            id: "now",
            label: "Quitar hoje",
            note: <b className="font-mono">R$ 26.105,08</b>,
            shown: step >= 1,
            lit: step >= 1,
            segments: [{ value: 26_105.08, tone: "strong" }],
          },
        ]}
      />
      <Figure.Readout
        items={[
          { label: "Economia", value: "R$ 1.272,68", note: "O juro que ainda não correu", lit: step === 1 },
          {
            label: "Custo da dívida",
            value: "~10% ao ano",
            note: "R$ 80 mil a 9,5% e R$ 20 mil a 12%",
            lit: step >= 2,
          },
        ]}
      />
    </Figure.Frame>
  );
}
