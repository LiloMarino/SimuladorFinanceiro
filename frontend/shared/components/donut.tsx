import { useId, type ReactNode } from "react";
import { ringArc, sliceAngles } from "@/shared/lib/ring";

// Os raios saem do tamanho na proporção do anel de 176 px
const OUTER = 86 / 176;
const INNER = 63.64 / 176;
// A fatia sob o ponteiro cresce para fora do anel
const GROWTH = 4 / 176;
// O texto fica no quadrado que cabe no miolo, com quebra de linha antes do anel
const CORE_INSET = 0.5 - INNER * 0.86;

export type DonutSlice<Key extends string> = {
  key: Key;
  fraction: number;
  color: string;
  /** A fatia que está fora do que a tela conta, em listras da própria cor */
  hatched?: boolean;
};

type DonutProps<Key extends string> = {
  slices: DonutSlice<Key>[];
  size?: number;
  hovered?: Key | null;
  onHover?: (key: Key | null) => void;
  /** O texto no miolo do anel */
  children?: ReactNode;
};

/** O anel de composição: uma fatia por classe e, no miolo, o que a tela quiser dizer. */
export function Donut<Key extends string>({ slices, size = 176, hovered, onHover, children }: DonutProps<Key>) {
  const angles = sliceAngles(slices.map((slice) => slice.fraction));
  const center = size / 2;
  const patternId = useId();

  return (
    <div className="relative shrink-0" style={{ width: size, height: size }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="overflow-visible" aria-hidden="true">
        <defs>
          {slices.map(
            (slice, i) =>
              slice.hatched && (
                <pattern
                  key={slice.key}
                  id={`${patternId}-${i}`}
                  width="6"
                  height="6"
                  patternUnits="userSpaceOnUse"
                  patternTransform="rotate(45)"
                >
                  <rect width="6" height="6" style={{ fill: "var(--card)" }} />
                  <rect width="3" height="6" style={{ fill: slice.color }} />
                </pattern>
              ),
          )}
        </defs>
        {slices.map((slice, i) => {
          const angle = angles[i];
          if (!angle) return null;
          const outer = size * (hovered === slice.key ? OUTER + GROWTH : OUTER);
          return (
            <path
              key={slice.key}
              d={ringArc(center, center, outer, size * INNER, angle.start, angle.end)}
              fillRule="evenodd"
              style={{ fill: slice.hatched ? `url(#${patternId}-${i})` : slice.color }}
              onPointerEnter={() => onHover?.(slice.key)}
              onPointerLeave={() => onHover?.(null)}
            />
          );
        })}
      </svg>
      {children && (
        <div
          className="pointer-events-none absolute grid place-content-center text-center"
          style={{ inset: size * CORE_INSET }}
        >
          {children}
        </div>
      )}
    </div>
  );
}
