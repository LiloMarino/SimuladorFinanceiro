import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const ROWS = [
  { label: "Caiu no caixa em 12 meses", value: "R$ 140", note: "100 ações × R$ 1,40" },
  { label: "DY 12m", value: "4,7%", note: "R$ 1,40 ÷ R$ 29,85, o preço de hoje" },
  { label: "YoC", value: "5,8%", note: "R$ 1,40 ÷ R$ 24,10, o seu preço médio" },
  { label: "IR sobre os proventos", value: "R$ 0", note: "Isentos; ficam no caixa até você reinvestir" },
] as const;

/** O provento de 12 meses de 100 PETR4, lido sobre o preço de hoje (DY) e sobre o preço médio (YoC). */
export default function DividendsIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>100 PETR4: preço médio de R$ 24,10, hoje a R$ 29,85</Figure.Heading>
      <div className="grid min-h-0 flex-1 content-center gap-2">
        {ROWS.map((row, index) => (
          <Figure.Readout key={row.label} items={[{ ...row, lit: step === index }]} />
        ))}
      </div>
    </Figure.Frame>
  );
}
