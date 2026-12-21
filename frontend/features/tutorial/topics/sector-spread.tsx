import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Número efetivo de setores: 1 ÷ soma dos quadrados das frações. */
const effectiveSectors = (shares: readonly number[]) => 1 / shares.reduce((sum, share) => sum + share * share, 0);

const SPLITS = [
  { id: "one", label: "Tudo em bancos", shares: [1] },
  { id: "even", label: "4 setores iguais", shares: [0.25, 0.25, 0.25, 0.25] },
  { id: "heavy", label: "70% num setor", shares: [0.7, 0.1, 0.1, 0.1] },
] as const;

const display = (value: number) => value.toLocaleString("pt-BR", { maximumFractionDigits: 1 });

/** Três carteiras de renda variável divididas em setores, com o número efetivo de cada uma. */
export default function SectorSpreadIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A renda variável por setor</Figure.Heading>
      <Figure.Columns
        max={1}
        ticks={[0, 0.5, 1]}
        format={(value) => `${Math.round(value * 100)}%`}
        columns={SPLITS.map((split, index) => ({
          id: split.id,
          label: split.label,
          note: <b className="font-mono">{display(effectiveSectors(split.shares))} efetivo</b>,
          shown: step >= index,
          lit: step === index || step === 3,
          segments: split.shares.map((share, part) => ({
            value: share,
            tone: part === 0 ? ("strong" as const) : ("base" as const),
            text: `${Math.round(share * 100)}%`,
          })),
        }))}
      />
      <Figure.Part lit={step === 3} className="rounded-lg border bg-card px-3 py-2 text-[13px]">
        <b>Lucro por setor:</b> vendas − compras + o que ainda está na carteira, antes do IR.
      </Figure.Part>
    </Figure.Frame>
  );
}
