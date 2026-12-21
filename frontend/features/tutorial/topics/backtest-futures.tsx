import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const ROWS = [
  { label: "Ganhou do 100% CDI", value: "77 de 100 futuros", note: "Em 23, o CDI terminou na frente" },
  { label: "Razão mediana", value: "1,24", note: "No futuro do meio, 24% a mais que o CDI" },
  { label: "Pior, do meio e melhor", value: "+20% · +60% · +160%", note: "R$ 180 mil, R$ 240 mil e R$ 390 mil" },
  { label: "Margem", value: "±10 pontos", note: "Com 100 futuros, o 77% fica entre 67% e 87%" },
] as const;

/** O resultado do backtest em vários futuros, uma leitura por passo. */
export default function BacktestFuturesIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A estratégia em 100 futuros gerados</Figure.Heading>
      <div className="grid min-h-0 flex-1 content-center gap-2">
        {ROWS.map((row, index) => (
          <Figure.Readout key={row.label} items={[{ ...row, lit: step === index }]} />
        ))}
      </div>
    </Figure.Frame>
  );
}
