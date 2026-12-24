import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

type VoteRow = {
  key: string | number;
  who: ReactNode;
  /** Fração da barra (0.4 = 40%) */
  share: number;
  /** A cor da barra como valor CSS (a do partido) ou como classe de fundo */
  fill?: string;
  barClassName?: string;
  value: string;
};

type VoteSheetProps = {
  rows: VoteRow[];
  /** `candidate`: partido e pessoa. `answer`: a resposta de uma votação. */
  who: "candidate" | "answer";
  /** A linha que decide, em % da barra */
  mark: { at: number; label: string };
};

/** O placar em barras, com a linha que decide atravessando todas. */
export function VoteSheet({ rows, who, mark }: VoteSheetProps) {
  return (
    <div
      className={cn(
        // Com mais de cinco linhas o placar aperta, para a edição caber sem rolar
        "relative grid pb-[22px]",
        rows.length > 5 ? "gap-2" : "gap-3",
        who === "candidate" ? "[--who:232px]" : "[--who:140px]",
      )}
    >
      {rows.map((row) => (
        <div
          key={row.key}
          className="grid grid-cols-[var(--who)_minmax(0,1fr)_58px] items-center gap-x-3.5 text-[13px]"
        >
          {row.who}
          <span className="relative h-3 rounded-xs bg-paper-border/50">
            <span
              className={cn("absolute inset-y-0 left-0 rounded-xs", row.barClassName)}
              style={{ width: `${row.share * 100}%`, backgroundColor: row.fill }}
            />
          </span>
          <span className="text-right font-mono text-[15px] font-semibold">{row.value}</span>
        </div>
      ))}
      <div aria-hidden className="pointer-events-none absolute inset-y-0 right-[72px] left-[calc(var(--who)+14px)]">
        <span className="absolute top-0 bottom-[18px] w-[1.5px] bg-foreground" style={{ left: `${mark.at}%` }} />
      </div>
      <div className="absolute right-[72px] bottom-0 left-[calc(var(--who)+14px)] h-4">
        <span
          className="absolute bottom-0 -translate-x-1/2 text-xs whitespace-nowrap text-muted-foreground"
          style={{ left: `${mark.at}%` }}
        >
          {mark.label}
        </span>
      </div>
    </div>
  );
}
