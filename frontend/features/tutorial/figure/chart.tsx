import { motion, useTransform, type MotionValue } from "motion/react";
import { candleColor } from "@/shared/lib/pattern-geometry";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { Reveal } from "./reveal";
import { indexAt, pathOf, type Point } from "./plot";

// Peças de gráfico em HTML e SVG posicionadas em % da área de desenho, para as cenas que se movem por dentro

type ChartTone = "primary" | "success" | "destructive" | "muted" | "foreground";

const BORDER: Record<ChartTone, string> = {
  primary: "border-primary",
  success: "border-success",
  destructive: "border-destructive",
  muted: "border-muted-foreground",
  foreground: "border-foreground",
};

const TEXT: Record<ChartTone, string> = {
  primary: "text-primary",
  success: "text-success",
  destructive: "text-destructive",
  muted: "text-secondary-foreground",
  foreground: "text-foreground",
};

const DOT: Record<ChartTone, string> = {
  primary: "bg-primary",
  success: "bg-success",
  destructive: "bg-destructive",
  muted: "bg-muted-foreground",
  foreground: "bg-foreground",
};

/** Linhas de grade com o rótulo do valor à esquerda da área de desenho. */
export function Grid({
  ticks,
  y,
  format,
}: {
  ticks: readonly number[];
  y: (value: number) => number;
  format: (value: number) => string;
}) {
  return (
    <>
      {ticks.map((tick) => (
        <div key={tick} className="absolute inset-x-0 border-t border-border/70" style={{ top: `${y(tick)}%` }}>
          <span className="absolute right-full -translate-y-1/2 pr-2 font-mono text-xs whitespace-nowrap text-secondary-foreground">
            {format(tick)}
          </span>
        </div>
      ))}
    </>
  );
}

/** Peça presa a um ponto do gráfico; `anchor` diz para que lado ela se abre a partir dele. */
export function Pin({
  show,
  left,
  top,
  anchor = "-translate-x-1/2 -translate-y-1/2",
  enter = "pop",
  children,
}: {
  show: boolean;
  left: number;
  top: number;
  anchor?: string;
  enter?: "pop" | "rise" | "drop";
  children: ReactNode;
}) {
  return (
    <div className="absolute size-0" style={{ left: `${left}%`, top: `${top}%` }}>
      <Reveal show={show} enter={enter}>
        <span className={cn("absolute block w-max", anchor)}>{children}</span>
      </Reveal>
    </div>
  );
}

/** Linha horizontal de um preço, que se traça a partir de um dos lados quando aparece. */
export function Level({
  show,
  top,
  tone,
  from = 0,
  to = 100,
  dashed = true,
  thick = false,
  origin = "left",
}: {
  show: boolean;
  top: number;
  tone: ChartTone;
  from?: number;
  to?: number;
  dashed?: boolean;
  thick?: boolean;
  /** O lado de onde a linha sai. */
  origin?: "left" | "right";
}) {
  return (
    <i
      className={cn(
        "absolute border-t-[1.5px] transition-[transform,opacity] duration-700 ease-out motion-reduce:transition-none",
        origin === "left" ? "origin-left" : "origin-right",
        BORDER[tone],
        dashed && "border-dashed",
        thick && "border-t-[3px]",
        show ? "scale-x-100 opacity-100" : "scale-x-0 opacity-0",
      )}
      style={{ top: `${top}%`, left: `${from}%`, width: `${to - from}%` }}
    />
  );
}

/** Rótulo de texto de uma linha ou de um ponto, com o fundo do palco para se separar do desenho. */
export function Tag({ tone, strong = false, children }: { tone: ChartTone; strong?: boolean; children: ReactNode }) {
  return (
    <span
      className={cn(
        "block rounded-sm bg-background/85 px-1 font-mono text-xs whitespace-nowrap",
        strong && "font-semibold",
        TEXT[tone],
      )}
    >
      {children}
    </span>
  );
}

/** Régua vertical entre dois preços, com a ponta no destino. */
export function Ruler({
  show,
  left,
  from,
  to,
  tone,
}: {
  show: boolean;
  left: number;
  from: number;
  to: number;
  tone: ChartTone;
}) {
  const down = to > from;
  return (
    <span
      className={cn(
        "absolute w-0 border-l-[1.5px] transition-[transform,opacity] duration-500 ease-out motion-reduce:transition-none",
        BORDER[tone],
        down ? "origin-top" : "origin-bottom",
        show ? "scale-y-100 opacity-100" : "scale-y-0 opacity-0",
      )}
      style={{ left: `${left}%`, top: `${Math.min(from, to)}%`, height: `${Math.abs(to - from)}%` }}
    >
      <i
        className={cn(
          "absolute left-0 size-1.5 -translate-x-[calc(50%+0.75px)] rotate-45",
          down ? "bottom-0 border-r-[1.5px] border-b-[1.5px]" : "top-0 border-t-[1.5px] border-l-[1.5px]",
          BORDER[tone],
        )}
      />
    </span>
  );
}

/** Ponto de um acontecimento no gráfico. */
export function Dot({
  show,
  left,
  top,
  tone,
  hollow = false,
}: {
  show: boolean;
  left: number;
  top: number;
  tone: ChartTone;
  hollow?: boolean;
}) {
  return (
    <Pin show={show} left={left} top={top}>
      <span
        className={cn(
          "block size-2.5 rounded-full ring-2 ring-background",
          hollow ? cn("border-[1.5px] bg-background", BORDER[tone]) : DOT[tone],
        )}
      />
    </Pin>
  );
}

/** Área SVG de 0 a 100 nas duas direções, por cima da grade. */
export function Canvas({ children }: { children: ReactNode }) {
  return (
    <svg
      aria-hidden
      viewBox="0 0 100 100"
      preserveAspectRatio="none"
      className="absolute inset-0 size-full overflow-visible"
    >
      {children}
    </svg>
  );
}

/** Linha de preço desenhada até o pregão em que `progress` está, com o trecho parcial do pregão em curso. */
export function Trace({
  points,
  progress,
  className,
  dashed = false,
  width = 2,
}: {
  points: readonly Point[];
  progress: MotionValue<number>;
  className: string;
  dashed?: boolean;
  width?: number;
}) {
  const d = useTransform(progress, (value) => {
    const { whole, head } = indexAt(points, value);
    return value <= 0 ? "" : pathOf([...points.slice(0, whole + 1), head]);
  });
  return (
    <motion.path
      d={d}
      fill="none"
      strokeWidth={width}
      strokeDasharray={dashed ? "5 4" : undefined}
      vectorEffect="non-scaling-stroke"
      className={className}
    />
  );
}

interface CandleShape {
  open: number;
  high: number;
  low: number;
  close: number;
  /** Altura de um preço, em % da área de desenho. */
  y: (price: number) => number;
  /** Centro da vela, em %. */
  left: number;
  /** Largura do corpo, em px. */
  width: number;
  opacity?: number;
}

/** Vela que se forma, muda de lugar ou de escala: `shape` lê os valores em movimento e diz como ela está agora. */
export function MovingCandle({
  of,
  shape,
  outline = false,
}: {
  of: readonly MotionValue<number>[];
  shape: (...values: number[]) => CandleShape;
  /** Só o contorno cinza: o pregão que aconteceria sem a ordem. */
  outline?: boolean;
}) {
  const now = useTransform([...of], (values: number[]) => shape(...values));
  const color = useTransform(now, ({ open, close }) => candleColor(close >= open));
  const left = useTransform(now, (candle) => `${candle.left}%`);
  const opacity = useTransform(now, (candle) => candle.opacity ?? 1);
  const wickTop = useTransform(now, ({ y, high }) => `${y(high)}%`);
  const wickHeight = useTransform(now, ({ y, high, low }) => `${y(low) - y(high)}%`);
  const bodyTop = useTransform(now, ({ y, open, close }) => `${y(Math.max(open, close))}%`);
  const bodyHeight = useTransform(now, ({ y, open, close }) => `${Math.abs(y(open) - y(close))}%`);
  const width = useTransform(now, (candle) => candle.width);
  return (
    <motion.div className="absolute inset-y-0 w-0" style={{ left, opacity }}>
      <motion.i
        className={cn("absolute w-0.5 -translate-x-1/2", outline && "border-l border-dashed border-muted-foreground")}
        style={{ top: wickTop, height: wickHeight, backgroundColor: outline ? undefined : color }}
      />
      <motion.i
        className={cn(
          "absolute min-h-0.5 -translate-x-1/2 rounded-[2px]",
          outline && "border border-dashed border-muted-foreground bg-background",
        )}
        style={{ top: bodyTop, height: bodyHeight, width, backgroundColor: outline ? undefined : color }}
      />
    </motion.div>
  );
}
