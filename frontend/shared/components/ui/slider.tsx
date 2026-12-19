"use client";

import { Fragment, useRef, type PointerEvent, type ReactNode } from "react";
import { Slider as SliderPrimitive } from "@base-ui/react/slider";
import { cn } from "@/shared/lib/utils";

type SliderProps = Omit<SliderPrimitive.Root.Props<number>, "value" | "defaultValue" | "onValueChange"> & {
  value: number;
  onValueChange: (value: number) => void;
  /** Nome do controle para leitores de tela */
  "aria-label": string;
  /** Uma marca fixa na trilha (o valor de hoje, por exemplo), com o nome que os leitores de tela leem */
  marker?: { value: number; label: string };
};

/** Controle deslizante de um só valor: a trilha preenche do mínimo até a posição escolhida. */
function Slider({
  className,
  value,
  onValueChange,
  "aria-label": ariaLabel,
  marker,
  min = 0,
  max = 100,
  ...props
}: SliderProps) {
  const markerShare = marker && max > min ? Math.min(Math.max((marker.value - min) / (max - min), 0), 1) : null;

  return (
    <SliderPrimitive.Root
      data-slot="slider"
      value={value}
      min={min}
      max={max}
      onValueChange={(next) => onValueChange(Array.isArray(next) ? next[0] : next)}
      className={cn("w-full data-disabled:opacity-60", className)}
      {...props}
    >
      <SliderPrimitive.Control data-slot="slider-control" className="flex h-5 w-full items-center select-none">
        <SliderPrimitive.Track data-slot="slider-track" className="relative h-1.5 w-full rounded-full bg-muted">
          {marker && markerShare !== null && (
            <span
              role="img"
              aria-label={marker.label}
              title={marker.label}
              data-slot="slider-marker"
              className="absolute top-1/2 h-3.5 w-0.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-foreground/50"
              style={{ left: `${markerShare * 100}%` }}
            />
          )}
          <SliderPrimitive.Indicator
            data-slot="slider-range"
            className="rounded-full bg-primary data-disabled:bg-faint-foreground"
          />
          <SliderPrimitive.Thumb
            data-slot="slider-thumb"
            getAriaLabel={() => ariaLabel}
            className="size-4.5 rounded-full border-2 border-primary bg-background shadow-sm transition-shadow outline-none has-focus-visible:ring-4 has-focus-visible:ring-ring/30 data-disabled:border-faint-foreground data-dragging:ring-4 data-dragging:ring-ring/30"
          />
        </SliderPrimitive.Track>
      </SliderPrimitive.Control>
    </SliderPrimitive.Root>
  );
}

type RangeBarDrag = {
  /** Passos inteiros que a barra andou desde que foi pressionada */
  steps: number;
  phase: "start" | "move" | "end";
};

/** Um trecho do fundo da faixa: `className` pinta o trecho todo e `activeClassName`, a parte dele que fica dentro da seleção. */
type RangeSegment = {
  from: number;
  to: number;
  className: string;
  activeClassName: string;
};

type RangeSliderProps = Omit<
  SliderPrimitive.Root.Props<readonly number[]>,
  "value" | "defaultValue" | "onValueChange" | "onValueCommitted" | "children" | "aria-label"
> & {
  value: readonly [number, number];
  onValueChange: (value: [number, number]) => void;
  onValueCommitted?: () => void;
  /** Arrasto da barra entre as alças; quem usa soma os passos às duas pontas */
  onBarDrag?: (drag: RangeBarDrag) => void;
  /** Nome de cada alça para leitores de tela: início e fim */
  thumbLabels: readonly [string, string];
  getThumbValueText?: (value: number, index: number) => string;
  /** `outline`: a seleção é um contorno sobre a trilha, sem preenchimento, com as alças na cor do texto */
  variant?: "default" | "outline";
  /** Fundo da trilha em trechos de cor; a parte de cada trecho dentro da seleção usa a cor cheia */
  segments?: readonly RangeSegment[];
  /** Pintura da trilha atrás da barra: faixas de cor */
  track?: ReactNode;
  /** Camada sobre a trilha, na mesma caixa dela: marcadores e rótulos */
  children?: ReactNode;
};

/** Barra entre as alças: arrastá-la desloca a faixa inteira, sem mexer na alça mais próxima. */
function RangeBar({
  onDrag,
  disabled,
  span,
  outline,
}: {
  onDrag?: ((drag: RangeBarDrag) => void) | undefined;
  disabled?: boolean | undefined;
  /** Quantos passos a trilha inteira tem */
  span: number;
  outline: boolean;
}) {
  const gesture = useRef<{ originX: number; pxPerStep: number } | null>(null);
  const draggable = !disabled && onDrag !== undefined;

  const stepsOf = (event: PointerEvent<HTMLDivElement>) =>
    Math.round((event.clientX - (gesture.current?.originX ?? 0)) / (gesture.current?.pxPerStep ?? 1));

  return (
    <SliderPrimitive.Indicator
      data-slot="range-slider-bar"
      className={cn(
        "relative touch-none",
        outline
          ? "-top-1 h-[22px] rounded-[7px] border-2 border-foreground data-disabled:border-faint-foreground"
          : "top-px h-3 rounded-md bg-primary data-disabled:bg-faint-foreground",
        draggable && "cursor-grab active:cursor-grabbing active:ring-4 active:ring-ring/20",
        draggable && !outline && "active:bg-primary-hover",
        draggable && outline && "active:bg-foreground/10",
      )}
      onPointerDown={(event: PointerEvent<HTMLDivElement>) => {
        if (!draggable || event.button !== 0) return;
        // O gesto é da barra: o controle não chega a mover a alça mais próxima
        event.stopPropagation();
        const bar = event.currentTarget;
        bar.setPointerCapture(event.pointerId);
        const track = bar.parentElement as HTMLElement;
        gesture.current = { originX: event.clientX, pxPerStep: track.getBoundingClientRect().width / span };
        onDrag({ steps: 0, phase: "start" });
      }}
      onPointerMove={(event: PointerEvent<HTMLDivElement>) => {
        if (gesture.current) onDrag?.({ steps: stepsOf(event), phase: "move" });
      }}
      onPointerUp={(event: PointerEvent<HTMLDivElement>) => {
        if (!gesture.current) return;
        onDrag?.({ steps: stepsOf(event), phase: "end" });
        gesture.current = null;
      }}
      onPointerCancel={() => {
        if (!gesture.current) return;
        gesture.current = null;
        onDrag?.({ steps: 0, phase: "end" });
      }}
    >
      {!outline && (
        <span className="pointer-events-none flex h-full items-center justify-center gap-[3px]">
          {[0, 1, 2].map((dot) => (
            <i key={dot} className="h-2 w-0.5 rounded-[1px] bg-primary-foreground/75" />
          ))}
        </span>
      )}
    </SliderPrimitive.Indicator>
  );
}

/** Fundo da trilha em trechos: cada um claro e, por cima, a parte dele que a seleção cobre em cor cheia. */
function RangeSegments({
  segments,
  min,
  max,
  value,
}: {
  segments: readonly RangeSegment[];
  min: number;
  max: number;
  value: readonly [number, number];
}) {
  const percent = (point: number) => ((point - min) / (max - min)) * 100;
  const place = (from: number, to: number) => ({ left: `${percent(from)}%`, width: `${percent(to) - percent(from)}%` });

  return (
    <span className="pointer-events-none absolute inset-0 overflow-hidden rounded-full">
      {segments.map((segment) => {
        const activeFrom = Math.max(segment.from, value[0]);
        const activeTo = Math.min(segment.to, value[1]);
        return (
          <Fragment key={segment.from}>
            <i className={cn("absolute inset-y-0", segment.className)} style={place(segment.from, segment.to)} />
            {activeTo > activeFrom && (
              <i className={cn("absolute inset-y-0", segment.activeClassName)} style={place(activeFrom, activeTo)} />
            )}
          </Fragment>
        );
      })}
    </span>
  );
}

/** Controle deslizante de faixa: duas alças e a barra entre elas, que também se arrasta. */
function RangeSlider({
  className,
  value,
  onValueChange,
  onValueCommitted,
  onBarDrag,
  thumbLabels,
  getThumbValueText,
  variant = "default",
  segments,
  track,
  children,
  min = 0,
  max = 100,
  ...props
}: RangeSliderProps) {
  const outline = variant === "outline";
  const step = props.step ?? 1;

  return (
    <SliderPrimitive.Root
      data-slot="range-slider"
      value={value}
      min={min}
      max={max}
      minStepsBetweenValues={1}
      thumbCollisionBehavior="none"
      onValueChange={(next) => onValueChange([next[0], next[1]])}
      onValueCommitted={() => onValueCommitted?.()}
      className={cn("w-full data-disabled:opacity-60", className)}
      {...props}
    >
      <SliderPrimitive.Control data-slot="range-slider-control" className="relative h-3.5 w-full select-none">
        <SliderPrimitive.Track data-slot="range-slider-track" className="relative h-full w-full rounded-full">
          {segments && <RangeSegments segments={segments} min={min} max={max} value={value} />}
          {track}
          <RangeBar onDrag={onBarDrag} disabled={props.disabled} span={(max - min) / step} outline={outline} />
          {([0, 1] as const).map((index) => (
            <SliderPrimitive.Thumb
              key={index}
              index={index}
              data-slot="range-slider-thumb"
              getAriaLabel={() => thumbLabels[index]}
              getAriaValueText={getThumbValueText && ((_, thumbValue) => getThumbValueText(thumbValue, index))}
              className={cn(
                "z-10 size-5 rounded-full border-2 bg-card shadow-sm transition-shadow outline-none",
                outline ? "border-foreground" : "border-primary",
                "has-focus-visible:ring-4 has-focus-visible:ring-ring/30 data-disabled:border-input data-disabled:bg-muted data-disabled:shadow-none data-dragging:ring-4 data-dragging:ring-ring/30",
              )}
            />
          ))}
        </SliderPrimitive.Track>
        {children}
      </SliderPrimitive.Control>
    </SliderPrimitive.Root>
  );
}

export { Slider, RangeSlider };
export type { RangeBarDrag, RangeSegment };
