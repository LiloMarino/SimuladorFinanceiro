import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { Part } from "./frame";
import { SWATCH } from "./tones";

interface ColumnSegment {
  value: number;
  tone: "base" | "strong" | "lost";
  text?: string;
}

interface ColumnData {
  id: string;
  label: string;
  /** Leitura acima da coluna. */
  note?: ReactNode;
  /** De baixo para cima. */
  segments: readonly ColumnSegment[];
  lit?: boolean;
  shown?: boolean;
}

const SEGMENT_TEXT = {
  base: "text-foreground",
  strong: "text-primary-foreground",
  lost: "text-secondary-foreground",
} as const;

/** Colunas empilhadas numa escala de 0 a `max`: cada peça cresce ou encolhe até o valor do trecho. */
export function Columns({
  max,
  ticks,
  columns,
  format,
}: {
  max: number;
  ticks: readonly number[];
  columns: readonly ColumnData[];
  format: (value: number) => string;
}) {
  const track = { gridTemplateColumns: `repeat(${columns.length}, minmax(0, 1fr))` };
  const visible = (column: ColumnData) => (column.shown === false ? "opacity-0" : undefined);

  return (
    <div className="grid min-h-0 flex-1 grid-cols-[auto_minmax(0,1fr)] grid-rows-[auto_minmax(0,1fr)_auto] gap-x-3 gap-y-2">
      {/* Leituras */}
      <span />
      <div className="grid gap-8" style={track}>
        {columns.map((column) => (
          <Part key={column.id} lit={column.lit} className={cn("min-h-10 text-center text-[13px]", visible(column))}>
            {column.note}
          </Part>
        ))}
      </div>

      {/* Escala */}
      <div className="relative w-18">
        {ticks.map((tick) => (
          <span
            key={tick}
            className="absolute right-0 translate-y-1/2 font-mono text-xs text-muted-foreground"
            style={{ bottom: `${(tick / max) * 100}%` }}
          >
            {format(tick)}
          </span>
        ))}
      </div>

      {/* Colunas */}
      <div className="relative grid gap-8" style={track}>
        <div className="pointer-events-none absolute inset-0">
          {ticks.map((tick) => (
            <span key={tick} className="absolute inset-x-0 border-t" style={{ bottom: `${(tick / max) * 100}%` }} />
          ))}
        </div>
        {columns.map((column) => (
          <div key={column.id} className="relative">
            <Part lit={column.lit} className={cn("absolute inset-x-[14%] inset-y-0", visible(column))}>
              <div className="absolute inset-0 flex flex-col-reverse">
                {column.segments.map((segment, index) => (
                  <div
                    key={index}
                    className={cn(
                      "flex shrink-0 items-center justify-center overflow-hidden rounded-[3px] text-center font-mono text-xs font-semibold shadow-[0_-2px_0_var(--background)] transition-[height] duration-700 ease-out motion-reduce:transition-none",
                      SWATCH[segment.tone],
                      SEGMENT_TEXT[segment.tone],
                    )}
                    style={{ height: `${(segment.value / max) * 100}%` }}
                  >
                    {segment.text}
                  </div>
                ))}
              </div>
            </Part>
          </div>
        ))}
      </div>

      {/* Rótulos */}
      <span />
      <div className="grid gap-8" style={track}>
        {columns.map((column) => (
          <Part
            key={column.id}
            lit={column.lit}
            className={cn("text-center text-[13px] font-semibold", visible(column))}
          >
            {column.label}
          </Part>
        ))}
      </div>
    </div>
  );
}
