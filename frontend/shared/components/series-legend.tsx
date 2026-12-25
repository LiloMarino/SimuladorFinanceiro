import { cn } from "@/shared/lib/utils";

export type SeriesLegendItem = {
  label: string;
  /** A cor da amostra: fundo no quadrado, borda na linha */
  swatch: string;
  /** Sem o traço, a amostra é um quadrado */
  line?: "solid" | "dashed";
};

/** A legenda de um gráfico: um quadrado ou um traço por série. */
export function SeriesLegend({ items }: { items: SeriesLegendItem[] }) {
  return (
    <div className="flex flex-wrap gap-4 text-xs text-muted-foreground">
      {items.map((item) => (
        <span key={item.label} className="inline-flex items-center gap-1.5">
          <i
            className={cn(
              item.line ? "w-4 border-t-2" : "size-2.5 rounded-[3px]",
              item.line === "dashed" && "border-dashed",
              item.swatch,
            )}
          />
          {item.label}
        </span>
      ))}
    </div>
  );
}
