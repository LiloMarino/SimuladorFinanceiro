import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const ROWS = [
  { label: "Entrou na carteira", value: "R$ 100.000", note: "Saldo inicial + aportes até o último pregão registrado" },
  { label: "Patrimônio", value: "R$ 102.270", note: "Retorno sobre o aportado: +2,27%" },
  { label: "No ranking", value: "Aporte novo fica de fora", note: "Os feitos depois do último pregão registrado" },
  { label: "No backtest", value: "+192,7%", note: "Entraram R$ 304.000 e a carteira vale R$ 889.720" },
] as const;

/** O patrimônio contra todo o dinheiro que entrou: no ranking e no backtest. */
export default function ReturnOnContributionsIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Patrimônio contra o que entrou</Figure.Heading>
      <div className="grid min-h-0 flex-1 content-center gap-2">
        {ROWS.map((row, index) => (
          <Figure.Readout key={row.label} items={[{ ...row, lit: step === index || (step === 1 && index === 0) }]} />
        ))}
      </div>
    </Figure.Frame>
  );
}
