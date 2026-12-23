import { motion } from "motion/react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { useInstantMotion } from "./motion-core";
import { SWATCH, type Swatch } from "./tones";

interface TankSlice {
  value: number;
  tone: Swatch;
}

/** Uma crista a cada 40 px, o mesmo passo do deslocamento: a onda anda sem emenda. */
const WAVE = {
  maskImage: `url("data:image/svg+xml,${encodeURIComponent(
    "<svg xmlns='http://www.w3.org/2000/svg' width='40' height='6'><path d='M0 3Q10 0 20 3T40 3V6H0Z'/></svg>",
  )}")`,
  maskRepeat: "repeat-x",
};

/**
 * Reservatório em pé numa escala de 0 a `max`: o nível e, sobre ele, fatias empilhadas. Os valores chegam já
 * animados. O pai dá a altura (flex ou fixa).
 */
export function Tank({
  max,
  level,
  tone,
  slices = [],
  marker,
  lid = false,
  inflow,
  children,
}: {
  max: number;
  level: number;
  tone: Swatch;
  slices?: readonly TankSlice[];
  /** Traço de referência com o nome ao lado. */
  marker?: { value: number; label: ReactNode; shown: boolean };
  /** Tampa: o conteúdo está trancado. */
  lid?: boolean;
  /** Cano que chega por cima, com a altura de `h-11` reservada pelo pai; correndo, goteja e agita a superfície. */
  inflow?: { running: boolean };
  /** Leitura do nível, apoiada no topo do que está cheio. */
  children?: ReactNode;
}) {
  const height = (value: number) => `${(Math.max(0, value) / max) * 100}%`;
  const filled = Math.max(0, level) + slices.reduce((sum, slice) => sum + slice.value, 0);
  const instant = useInstantMotion();
  const running = Boolean(inflow?.running) && !instant;

  return (
    <div className="relative h-full min-h-0 w-full">
      <div className="absolute inset-0 flex flex-col-reverse rounded-b-md border-2 border-t-0 border-secondary-foreground bg-card">
        <span className={cn("shrink-0", SWATCH[tone])} style={{ height: height(level) }} />
        {slices.map((slice, index) => (
          <span key={index} className={cn("shrink-0", SWATCH[slice.tone])} style={{ height: height(slice.value) }} />
        ))}
      </div>
      {lid && <span aria-hidden className="absolute inset-x-0 top-0 h-2 bg-secondary-foreground" />}

      {inflow && (
        <>
          {/* Cano */}
          <span aria-hidden className="absolute bottom-full left-1/2 h-11 w-3 -translate-x-1/2 bg-input" />
          <span
            aria-hidden
            className="absolute bottom-full left-1/2 h-2 w-5 -translate-x-1/2 bg-input [clip-path:polygon(0_0,100%_0,82%_100%,18%_100%)]"
          />
        </>
      )}
      {running && (
        <span aria-hidden className="absolute bottom-full left-1/2 h-11 w-2 -translate-x-1/2">
          {/* Gota */}
          <motion.span
            className={cn("absolute left-0 size-2 -translate-y-1/2 rounded-full", SWATCH[tone])}
            animate={{ top: ["0%", "100%"] }}
            transition={{ duration: 0.77, ease: "easeIn", repeat: Infinity }}
          />
        </span>
      )}
      {/* Camada na régua do conteúdo, que termina na borda de baixo */}
      <div className="absolute inset-x-0 top-0 bottom-0.5">
        {running && level > 0 && slices.every((slice) => slice.value === 0) && (
          <motion.span
            aria-hidden
            className={cn("absolute inset-x-0.5 h-1.5 translate-y-1/2", SWATCH[tone])}
            style={{ ...WAVE, bottom: height(level) }}
            animate={{ maskPosition: ["0px 0px", "40px 0px"] }}
            transition={{ duration: 1.6, ease: "linear", repeat: Infinity }}
          />
        )}

        {/* Leitura do nível */}
        <div
          className="absolute inset-x-0 grid justify-items-center pb-0.5 font-mono text-sm font-semibold whitespace-nowrap"
          style={{ bottom: `min(${height(filled)}, calc(100% - 1.5rem))` }}
        >
          {children}
        </div>

        {marker && (
          <div
            className={cn(
              "absolute left-0 w-full border-t-2 border-dashed border-foreground transition-opacity duration-300 motion-reduce:transition-none",
              !marker.shown && "opacity-0",
            )}
            style={{ bottom: height(marker.value) }}
          >
            <span className="absolute bottom-0 left-full ml-1.5 translate-y-1/2 text-xs whitespace-nowrap">
              {marker.label}
            </span>
          </div>
        )}
      </div>
    </div>
  );
}
