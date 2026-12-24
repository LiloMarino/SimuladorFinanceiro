import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import type { SeatTone } from "../figure/hemicycle";
import { controlQuotas, FUND_CONTROL, FUND_CONTROL_TIMELINE, fundControlExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { quotas } = FUND_CONTROL;
const CONTROL = fundControlExample();
const PER_SEAT = 100;

/** O plenário das cotas: quem passa da metade comanda a gestora. */
export default function FundControlIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const { yours, total } = FUND_CONTROL_TIMELINE[beat] ?? FUND_CONTROL_TIMELINE[0];
  const control = controlQuotas(total);
  const owned = Math.round(yours / PER_SEAT);
  const seats = Array.from({ length: total / PER_SEAT }, (_, index): SeatTone =>
    index < owned ? "yours" : index < quotas / PER_SEAT ? "others" : "fresh",
  );
  const slack = yours - control;
  const safe = slack >= 0;
  const stamp =
    total > quotas
      ? "sem controle, e você não vendeu nada"
      : safe
        ? "ninguém tira você da gestão"
        : "mais uma cota vendida e o controle acaba";

  return (
    <>
      <Figure.Heading>A gestora tem {displayNumber(total, 0)} cotas: cada cadeira são 100</Figure.Heading>

      <div className="flex min-h-0 flex-1 flex-col items-center gap-2">
        <span className="text-xs text-secondary-foreground">metade das cotas: {displayNumber(total / 2, 0)}</span>
        <Figure.Hemicycle seats={seats} />
        <div className="flex shrink-0 flex-wrap justify-center gap-x-4 text-xs text-secondary-foreground">
          <span className="text-primary">suas</span>
          <span>outros</span>
          {total > quotas && <span className="text-warning">{displayNumber(total - quotas, 0)} novas</span>}
        </div>

        {/* A folga acima do controle */}
        <div className="grid w-full shrink-0 gap-1">
          <div className="flex justify-between text-xs">
            <span className="text-secondary-foreground">
              {safe ? "Folga" : slack === -1 ? "Falta" : "Faltam"} · controle: {displayNumber(control, 0)} cotas
            </span>
            <b className={cn("font-mono font-semibold", safe ? "text-success" : "text-destructive")}>
              {displayNumber(Math.abs(slack), 0)} {Math.abs(slack) === 1 ? "cota" : "cotas"}
            </b>
          </div>
          <div className="h-3 overflow-hidden rounded-full bg-muted">
            <i
              className={cn(
                "block h-full rounded-full transition-[width] duration-700 ease-out motion-reduce:transition-none",
                safe ? "bg-success" : "bg-destructive",
              )}
              style={{ width: `${Math.min(100, (Math.abs(slack) / CONTROL.slack) * 100)}%` }}
            />
          </div>
        </div>
        <Figure.Reveal show={yours > 0} enter="pop" className="shrink-0">
          <Badge variant={safe ? "success" : "destructive"} size="chip">
            {stamp}
          </Badge>
        </Figure.Reveal>
      </div>

      <Figure.Readout
        items={[
          { label: "Suas cotas", value: <Figure.Counting value={yours} format={(v) => displayNumber(v, 0)} /> },
          { label: "Cotas da gestora", value: <Figure.Counting value={total} format={(v) => displayNumber(v, 0)} /> },
          {
            label: "Sua parte",
            value: displayPercent(yours / total, 1, { trim: true }),
            tone: yours > 0 && !safe ? "danger" : "default",
          },
        ]}
      />
    </>
  );
}
