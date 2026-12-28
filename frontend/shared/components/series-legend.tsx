import { cn } from "@/shared/lib/utils";

export type SeriesLegendItem = {
  label: string;
  /** A cor da amostra: fundo no quadrado, borda na linha */
  swatch: string;
  /** Sem o traço, a amostra é um quadrado */
  line?: "solid" | "dashed";
};

/** A amostra de uma série, igual na legenda e na dica do gráfico. */
export function SeriesSwatch({
  swatch,
  line,
}: {
  swatch: SeriesLegendItem["swatch"];
  line: SeriesLegendItem["line"] | undefined;
}) {
  return (
    <i
      aria-hidden="true"
      className={cn(
        "shrink-0",
        line ? "w-4 border-t-2" : "size-2.5 rounded-[3px]",
        line === "dashed" && "border-dashed",
        swatch,
      )}
    />
  );
}

/** A legenda de um gráfico: um quadrado ou um traço por série. */
export function SeriesLegend({ items }: { items: SeriesLegendItem[] }) {
  return (
    <div className="flex flex-wrap gap-4 text-xs text-muted-foreground">
      {items.map((item) => (
        <span key={item.label} className="inline-flex items-center gap-1.5">
          <SeriesSwatch swatch={item.swatch} line={item.line} />
          {item.label}
        </span>
      ))}
    </div>
  );
}
