import { displayMoney } from "@/shared/lib/utils/display";
import { cn } from "@/shared/lib/utils";
import { VENTURE_KIND } from "@/shared/lib/venture-kinds";
import type { VentureKind } from "@/types";

const COLORS = { fund: "bg-fund", bank: "bg-expansion-bank", company: "bg-expansion-company" } as const;

export type CashSlice = { kind: VentureKind; value: number };

type VentureCashBarProps = {
  /** O caixa com que o jogador começa nesta sala, pela profissão dele */
  cash: number;
  /** Quanto sai dele para cada negócio que o jogador funda */
  slices: CashSlice[];
};

/** "Seu caixa no 1º dia": quanto vai para cada negócio e quanto fica com o jogador. */
export function VentureCashBar({ cash, slices }: VentureCashBarProps) {
  const spent = slices.reduce((total, slice) => total + slice.value, 0);

  return (
    <div className="grid gap-2">
      <div className="flex items-baseline justify-between gap-3">
        <b className="text-sm font-semibold">Seu caixa no 1º dia</b>
        <span className="font-mono text-[13px] font-semibold">
          {displayMoney(Math.max(0, cash - spent))}{" "}
          <span className="font-normal text-muted-foreground">de {displayMoney(cash)}</span>
        </span>
      </div>
      <div className="flex h-3.5 overflow-hidden rounded-full bg-muted" aria-hidden>
        {cash > 0 &&
          slices.map(({ kind, value }) => (
            <span key={kind} className={COLORS[kind]} style={{ width: `${Math.min(100, (value / cash) * 100)}%` }} />
          ))}
      </div>
      <ul className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">
        {slices.map(({ kind, value }) => (
          <li key={kind} className="inline-flex items-center gap-1.5">
            <span aria-hidden className={cn("size-2.5 rounded-[3px]", COLORS[kind])} />
            {VENTURE_KIND[kind].noun} {displayMoney(value)}
          </li>
        ))}
        <li className="inline-flex items-center gap-1.5">
          <span aria-hidden className="size-2.5 rounded-[3px] bg-muted" />
          Fica com você
        </li>
      </ul>
      {spent > cash && (
        <span className="text-xs font-medium text-destructive" role="status">
          Os capitais somam {displayMoney(spent)} e passam do seu caixa: o que não couber fica de fora no 1º dia. A
          gestora é fundada primeiro, depois o banco e por último a empresa.
        </span>
      )}
    </div>
  );
}
