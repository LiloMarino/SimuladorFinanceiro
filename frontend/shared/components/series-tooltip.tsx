import type { ReactNode } from "react";
import { SeriesSwatch, type SeriesLegendItem } from "@/shared/components/series-legend";
import { cn } from "@/shared/lib/utils";

export type SeriesTooltipRow = Pick<SeriesLegendItem, "label" | "line"> & {
  value: string;
  /** A amostra da série; a linha que não é uma série do gráfico fica sem */
  swatch?: SeriesLegendItem["swatch"] | undefined;
  tone?: "destructive" | undefined;
};

/** A dica de um gráfico: o título e uma linha por série, com a amostra, o nome e o valor à direita. */
export function SeriesTooltip({
  title,
  rows,
  children,
}: {
  title: ReactNode;
  rows: SeriesTooltipRow[];
  /** O que vem depois das linhas */
  children?: ReactNode;
}) {
  return (
    <div className="grid gap-0.5 rounded-lg border bg-popover px-2.5 py-1.5 text-xs shadow-md">
      <span className="text-muted-foreground">{title}</span>
      {rows.map((row) => (
        <span key={row.label} className="flex items-center justify-between gap-4 whitespace-nowrap">
          <span className="flex items-center gap-1.5">
            {row.swatch && <SeriesSwatch swatch={row.swatch} line={row.line} />}
            {row.label}
          </span>
          <span className={cn("font-mono font-semibold", row.tone === "destructive" && "text-destructive")}>
            {row.value}
          </span>
        </span>
      ))}
      {children}
    </div>
  );
}
