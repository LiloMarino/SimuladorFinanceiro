import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { Part } from "./frame";
import { SWATCH } from "./tones";

interface ColumnSegment {
  value: number;
  tone: "base" | "soft" | "strong" | "lost" | "danger" | "fee" | "late" | "market" | "gain" | "taxed";
  text?: ReactNode;
}

interface ColumnStack {
  /** De baixo para cima. */
  segments: readonly ColumnSegment[];
  /** Leitura apoiada no topo da pilha, que sobe e desce com ela. */
  cap?: ReactNode;
}

/** Linha tracejada que passa pelo valor de cada coluna: a coluna sem valor fica fora do traço. */
interface ColumnsGuide {
  values: readonly (number | undefined)[];
}

/** Chave ao lado da última coluna: abraça o trecho de `from` a `to` e o nomeia. */
interface ColumnsBrace {
  from: number;
  to: number;
  label: string;
  detail?: string;
  /** Leitura sob a chave, na altura de `from`. */
  below?: string;
  shown?: boolean;
}

interface ColumnData extends ColumnStack {
  id: string;
  label: ReactNode;
  /** Valor abaixo de zero, em módulo: a coluna pende da linha do zero, e a escala desce até `min`. */
  dip?: ColumnStack & { shown?: boolean };
  /** Leitura acima da coluna. */
  note?: ReactNode;
  /** Segunda pilha ao lado da primeira, para comparar na mesma escala; abre espaço quando `shown`. */
  side?: ColumnStack & { shown: boolean };
  lit?: boolean;
  shown?: boolean;
}

const SEGMENT_TEXT = {
  base: "text-foreground",
  soft: "text-foreground",
  strong: "text-primary-foreground",
  lost: "text-secondary-foreground",
  danger: "text-white",
  fee: "text-foreground",
  late: "text-foreground",
  market: "text-white",
  gain: "text-white",
  taxed: "text-foreground",
} as const;

/** Colunas empilhadas numa escala de 0 a `max`: cada peça cresce ou encolhe até o valor do trecho. */
export function Columns({
  max,
  min = 0,
  ticks,
  columns,
  format,
  guide,
  brace,
  dense = false,
  live = false,
  overlay,
  below,
}: {
  max: number;
  /** Fundo da escala: zero, ou um valor negativo quando alguma coluna desce abaixo dele. */
  min?: number;
  ticks: readonly number[];
  columns: readonly ColumnData[];
  format: (value: number) => string;
  guide?: ColumnsGuide;
  brace?: ColumnsBrace;
  /** Muitas colunas lado a lado: o vão entre elas encolhe para as colunas ganharem corpo. */
  dense?: boolean;
  /** Os valores já chegam animados: a altura segue o valor no mesmo quadro que a leitura. */
  live?: boolean;
  /** Selos e legenda por cima da área das colunas. */
  overlay?: ReactNode;
  /** Faixa sob os rótulos, na largura das colunas. */
  below?: ReactNode;
}) {
  const paired = columns.some((column) => column.side);
  // Com a leitura no topo de cada pilha, a fileira de leituras sai
  const capped = columns.some((column) => column.cap !== undefined);
  const crowded = columns.length > 20;
  const gap = crowded ? "gap-px" : dense ? "gap-1.5" : paired ? "gap-4" : "gap-8";
  const at = (value: number) => `${((value - min) / (max - min)) * 100}%`;
  const track = { gridTemplateColumns: `repeat(${columns.length}, minmax(0, 1fr))` };
  const visible = (column: ColumnData) => (column.shown === false ? "opacity-0" : undefined);

  return (
    <div
      className={cn(
        "grid min-h-0 flex-1 grid-cols-[auto_minmax(0,1fr)] grid-rows-[auto_minmax(0,1fr)_auto] gap-x-3 gap-y-2",
        brace && "pr-28",
      )}
    >
      {/* Leituras */}
      <span />
      <div className={cn("grid", gap)} style={track}>
        {columns.map((column) => (
          <Part
            key={column.id}
            lit={column.lit}
            className={cn("text-center text-[13px]", !capped && "min-h-10", visible(column))}
          >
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
            style={{ bottom: at(tick) }}
          >
            {format(tick)}
          </span>
        ))}
      </div>

      {/* Colunas */}
      <div className={cn("relative grid", gap)} style={track}>
        <div className="pointer-events-none absolute inset-0">
          {ticks.map((tick) => (
            <span
              key={tick}
              className={cn("absolute inset-x-0 border-t", min < 0 && tick === 0 && "border-foreground/40")}
              style={{ bottom: at(tick) }}
            />
          ))}
        </div>
        {guide && <GuideLine guide={guide} min={min} max={max} count={columns.length} />}
        {brace && <Brace brace={brace} max={max} />}
        {columns.map((column) => (
          <div key={column.id} className="relative">
            <Part
              lit={column.lit}
              className={cn(
                "absolute top-0 flex",
                crowded ? "inset-x-0" : dense || paired ? "inset-x-[6%]" : "inset-x-[14%]",
                visible(column),
              )}
              style={{ bottom: at(0) }}
            >
              <Stack max={max} stack={column} live={live} className="flex-1" />
              {column.side && (
                <Stack
                  max={max}
                  stack={column.side}
                  live={live}
                  className={cn(
                    "transition-[flex-grow,margin,opacity] duration-700 ease-out motion-reduce:transition-none",
                    column.side.shown ? "ml-1 grow" : "grow-0 opacity-0",
                  )}
                />
              )}
              {column.dip && <Dip max={max} stack={column.dip} live={live} />}
            </Part>
          </div>
        ))}
        {overlay}
      </div>

      {/* Rótulos */}
      <span />
      <div className={cn("grid", gap)} style={track}>
        {columns.map((column) => (
          <Part
            key={column.id}
            lit={column.lit}
            className={cn("flex justify-center text-[13px] font-semibold whitespace-nowrap", visible(column))}
          >
            {column.label}
          </Part>
        ))}
      </div>

      {below && (
        <>
          <span />
          {below}
        </>
      )}
    </div>
  );
}

/** Os trechos empilhados de baixo para cima, com a leitura no topo. */
function Stack({
  max,
  stack,
  live,
  className,
}: {
  max: number;
  stack: ColumnStack;
  live: boolean;
  className?: string;
}) {
  return (
    <div className={cn("flex min-w-0 basis-0 flex-col-reverse", className)}>
      {stack.segments.map((segment, index) => (
        <div
          key={index}
          className={cn(
            "flex shrink-0 items-center justify-center overflow-hidden rounded-[3px] text-center font-mono text-xs font-semibold whitespace-nowrap shadow-[0_-2px_0_var(--background)]",
            !live && "transition-[height] duration-700 ease-out motion-reduce:transition-none",
            SWATCH[segment.tone],
            SEGMENT_TEXT[segment.tone],
          )}
          style={{ height: `${(segment.value / max) * 100}%` }}
        >
          {segment.text}
        </div>
      ))}
      {stack.cap !== undefined && (
        <span className="relative z-20 flex shrink-0 justify-center pb-0.5 font-mono text-xs font-semibold whitespace-nowrap [text-shadow:0_0_2px_var(--background),0_0_3px_var(--background),0_0_4px_var(--background)]">
          {stack.cap}
        </span>
      )}
    </div>
  );
}

/** A pilha abaixo do zero: a altura usa a mesma régua das colunas de cima. */
function Dip({ max, stack, live }: { max: number; stack: ColumnStack & { shown?: boolean }; live: boolean }) {
  const total = stack.segments.reduce((sum, segment) => sum + segment.value, 0);

  return (
    <div
      className={cn(
        "absolute inset-x-0 top-full",
        !live && "transition-[height,opacity] duration-700 ease-out motion-reduce:transition-none",
        stack.shown === false && "opacity-0",
      )}
      style={{ height: `${(total / max) * 100}%` }}
    >
      {stack.segments.map((segment, index) => (
        <div
          key={index}
          className={cn("rounded-[3px]", SWATCH[segment.tone])}
          style={{ height: `${(segment.value / total) * 100 || 0}%` }}
        />
      ))}
      {stack.cap !== undefined && (
        <span className="absolute inset-x-0 top-full flex justify-center font-mono text-xs font-semibold whitespace-nowrap">
          {stack.cap}
        </span>
      )}
    </div>
  );
}

/** Traço do primeiro valor ao último: o recorte avança até a última coluna com valor, sem depender de medida. */
function GuideLine({ guide, min, max, count }: { guide: ColumnsGuide; min: number; max: number; count: number }) {
  const points = guide.values.flatMap((value, index) => (value === undefined ? [] : [{ index, value }]));
  const last = points.at(-1);
  if (!last) return null;

  return (
    <svg
      aria-hidden
      viewBox={`0 0 ${count} 100`}
      preserveAspectRatio="none"
      className="pointer-events-none absolute inset-0 z-10 size-full overflow-visible transition-[clip-path] duration-700 ease-out motion-reduce:transition-none"
      style={{ clipPath: `inset(-4px ${100 - ((last.index + 0.5) / count) * 100}% -4px 0)` }}
    >
      <polyline
        points={points
          .map(({ index, value }) => `${index + 0.5},${100 - ((value - min) / (max - min)) * 100}`)
          .join(" ")}
        fill="none"
        vectorEffect="non-scaling-stroke"
        strokeDasharray="5 4"
        className="stroke-foreground stroke-[1.6]"
      />
    </svg>
  );
}

/** Chave vertical à direita das colunas, com o nome do trecho e, se houver, a leitura sob ela. */
function Brace({ brace, max }: { brace: ColumnsBrace; max: number }) {
  return (
    <div
      className={cn(
        "pointer-events-none absolute left-full z-10 ml-2 flex items-center gap-2 transition-opacity duration-300 motion-reduce:transition-none",
        brace.shown === false && "opacity-0",
      )}
      style={{ bottom: `${(brace.from / max) * 100}%`, height: `${((brace.to - brace.from) / max) * 100}%` }}
    >
      <span className="h-full w-1.5 shrink-0 rounded-r-[2px] border-y-2 border-r-2 border-primary" />
      <span className="grid text-xs leading-tight">
        <b className="font-mono font-semibold text-primary">{brace.label}</b>
        {brace.detail && <span className="text-muted-foreground">{brace.detail}</span>}
      </span>
      {brace.below && (
        <span className="absolute top-full left-0 mt-1 font-mono text-xs text-muted-foreground">{brace.below}</span>
      )}
    </div>
  );
}
