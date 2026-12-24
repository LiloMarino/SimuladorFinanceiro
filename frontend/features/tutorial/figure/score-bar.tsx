import { cn } from "@/shared/lib/utils";
import { Part } from "./frame";

interface ScoreBand {
  label: string;
  from: number;
  to: number;
  tone: "success" | "warning" | "destructive" | "info";
  /** A faixa em que o resultado caiu. */
  hit?: boolean;
}

interface ScoreMarker {
  value: number;
  label: string;
  lit?: boolean;
}

interface ScoreChunk {
  value: number;
  text: string;
  lit?: boolean;
}

const BAND_TONE = {
  success: "bg-success-soft text-success",
  warning: "bg-warning-soft text-warning",
  destructive: "bg-destructive-soft text-destructive",
  info: "bg-info-soft text-info",
} as const;

const HIT_RING = {
  success: "ring-success",
  warning: "ring-warning",
  destructive: "ring-destructive",
  info: "ring-info",
} as const;

/** Barra de `min` a `max` com as faixas de leitura por baixo e marcadores de valor por cima; `chunks` mostra de onde veio a soma. */
export function ScoreBar({
  min,
  max,
  ticks,
  bands,
  markers,
  chunks,
  lit = true,
}: {
  min: number;
  max: number;
  ticks: readonly { value: number; label: string }[];
  bands: readonly ScoreBand[];
  markers: readonly ScoreMarker[];
  chunks?: readonly ScoreChunk[];
  /** Acende as faixas e a escala. */
  lit?: boolean;
}) {
  const position = (value: number) => `${((value - min) / (max - min)) * 100}%`;
  const filled = chunks?.reduce((sum, chunk) => sum + chunk.value, 0) ?? 0;

  return (
    <div className="grid gap-2">
      {/* Marcadores */}
      <div className="relative h-7">
        {markers.map((marker) => (
          <div key={marker.label} className="absolute -translate-x-1/2" style={{ left: position(marker.value) }}>
            <Part
              lit={marker.lit}
              className="relative rounded-[5px] bg-foreground px-2 py-px whitespace-nowrap font-mono text-[13px] font-semibold text-background after:absolute after:top-full after:left-1/2 after:-translate-x-1/2 after:border-x-[5px] after:border-t-[5px] after:border-x-transparent after:border-t-foreground after:content-['']"
            >
              {marker.label}
            </Part>
          </div>
        ))}
      </div>

      {/* Soma, por parte */}
      {chunks && (
        <div className="flex h-11 gap-0.75 rounded-md border border-input bg-background p-0.75">
          {chunks.map((chunk) => (
            <div key={chunk.text} className="grid" style={{ flex: chunk.value }}>
              <Part
                lit={chunk.lit}
                className="grid place-items-center rounded-[4px] bg-primary font-mono text-[13px] font-semibold text-primary-foreground"
              >
                {chunk.text}
              </Part>
            </div>
          ))}
          <span style={{ flex: max - min - filled }} />
        </div>
      )}

      {/* Faixas e escala */}
      <Part lit={lit} className="grid gap-1.5">
        <div className="flex">
          {bands.map((band) => (
            <div
              key={band.label}
              className={cn(
                "grid h-7.5 place-items-center border-r-2 border-background font-mono text-xs font-semibold first:rounded-l-[5px] last:rounded-r-[5px] last:border-r-0",
                BAND_TONE[band.tone],
                band.hit && cn("ring-2 ring-inset", HIT_RING[band.tone]),
              )}
              style={{ flex: band.to - band.from }}
            >
              {band.label}
            </div>
          ))}
        </div>
        <div className="relative h-4 font-mono text-xs text-muted-foreground">
          {ticks.map((tick) => (
            <span key={tick.value} className="absolute -translate-x-1/2" style={{ left: position(tick.value) }}>
              {tick.label}
            </span>
          ))}
        </div>
      </Part>
    </div>
  );
}
