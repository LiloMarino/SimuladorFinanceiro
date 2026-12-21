import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const LIMIT = 20_000;

/** As vendas de ações do mês contra a régua dos R$ 20.000 isentos, e o IR quando ela passa. */
export default function SaleTaxIllustration({ step }: IllustrationProps) {
  const sales = step === 0 ? 5_000 : 23_000;
  const over = sales > LIMIT;

  return (
    <Figure.Frame>
      <Figure.Heading>Vendas de ações no mês</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: "Vendido no mês",
            value: sales === 5_000 ? "R$ 5.000" : "R$ 23.000",
            note: over ? "Passou dos R$ 20.000" : "Dentro dos R$ 20.000",
          },
          { label: "Lucro do mês", value: step === 0 ? "R$ 600" : "R$ 1.600", lit: step >= 1 },
          {
            label: "IR",
            value: step >= 2 ? "R$ 240" : "R$ 0",
            note: step >= 2 ? "15% do lucro do mês" : "Isento",
            tone: step >= 2 ? "danger" : "default",
          },
        ]}
      />
      <div className="grid min-h-0 flex-1 content-center gap-2">
        <div className="relative h-4 rounded-full bg-muted">
          <span
            className={cn(
              "absolute inset-y-0 left-0 rounded-full transition-[width] duration-700 motion-reduce:transition-none",
              over ? "bg-warning" : "bg-primary",
            )}
            style={{ width: `${(sales / 25_000) * 100}%` }}
          />
          <span className="absolute -top-1.5 h-7 w-0.5 bg-foreground" style={{ left: `${(LIMIT / 25_000) * 100}%` }} />
        </div>
        <p className="text-right text-xs text-secondary-foreground" style={{ paddingRight: "20%" }}>
          R$ 20.000 isentos
        </p>
        <Figure.Part lit={step === 3} className="rounded-lg border bg-card px-3 py-2 text-[13px]">
          <b>Sem isenção:</b> FII, ETF, BDR e day trade. FII e day trade pagam 20%.
        </Figure.Part>
      </div>
    </Figure.Frame>
  );
}
