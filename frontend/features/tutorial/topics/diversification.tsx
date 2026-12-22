import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useInstantMotion } from "../figure/motion-core";
import { useElementSize } from "../figure/use-element-size";
import {
  DIVERSIFICATION_TIMELINE,
  DIVERSIFIED,
  DIVERSIFIED_PILES,
  diversifiedResult,
  pilesTotal,
  SQUARE,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { concentrated, spread } = diversifiedResult();
const LEFT_SQUARES = DIVERSIFIED.total / SQUARE;
const LEFT_LOST = (DIVERSIFIED.total - concentrated) / SQUARE;
const PILE_COLUMNS = 3;
const GAP = 2;
const MAX_ROWS = Math.ceil(
  Math.max(...DIVERSIFIED_PILES.map((pile) => pile.squares + Math.max(pile.change, 0))) / PILE_COLUMNS,
);
const LOST = DIVERSIFIED.total - spread;
const GAINED = DIVERSIFIED_PILES.reduce((sum, pile) => sum + Math.max(pile.change, 0) * SQUARE, 0);
const LOSSES = DIVERSIFIED_PILES.reduce((sum, pile) => sum + Math.max(-pile.change, 0) * SQUARE, 0);

// Largura em quadrados: os 10 da ação única, o respiro, as cinco pilhas de 3 e o respiro entre elas
const UNITS = 10 + 1.6 + 5 * PILE_COLUMNS + 4 * 0.8;
const FIXED_GAPS = 9 * GAP + 5 * (PILE_COLUMNS - 1) * GAP;

type Look = "hidden" | "fill" | "lost" | "gain";

const LOOKS: Record<Look, string> = {
  hidden: "scale-50 border-transparent bg-primary/70 opacity-0",
  fill: "border-transparent bg-primary/70",
  lost: "border-dashed border-destructive/70 bg-destructive/10",
  gain: "border-transparent bg-success",
};

function Square({ look, delay, size }: { look: Look; delay: number; size: number }) {
  const instant = useInstantMotion();
  return (
    <i
      className={cn(
        "block rounded-[2px] border transition-[opacity,transform,background-color,border-color] duration-500 ease-[cubic-bezier(0,0,0.58,1)]",
        instant && "transition-none",
        LOOKS[look],
      )}
      style={{ width: size, height: size, transitionDelay: instant ? undefined : `${delay}ms` }}
    />
  );
}

function Pile({ index, size, shown, changed }: { index: number; size: number; shown: boolean; changed: boolean }) {
  const pile = DIVERSIFIED_PILES[index];
  if (!pile) return null;
  const count = pile.squares + Math.max(pile.change, 0);
  const value = (pile.squares + (changed ? pile.change : 0)) * SQUARE;
  return (
    <div className="grid justify-items-center gap-1">
      <div
        className="flex flex-wrap-reverse content-start gap-[2px]"
        style={{
          width: PILE_COLUMNS * size + (PILE_COLUMNS - 1) * GAP,
          height: MAX_ROWS * size + (MAX_ROWS - 1) * GAP,
        }}
      >
        {Array.from({ length: count }, (_, square) => {
          const extra = square >= pile.squares;
          const lost = !extra && changed && square >= pile.squares + pile.change;
          const look: Look = !shown || (extra && !changed) ? "hidden" : extra ? "gain" : lost ? "lost" : "fill";
          return (
            <Square key={square} look={look} size={size} delay={shown && !changed ? square * 12 : (square % 6) * 60} />
          );
        })}
      </div>
      <b className="text-xs leading-none font-semibold whitespace-nowrap">{pile.name}</b>
      <span
        className={cn(
          "font-mono text-xs leading-none whitespace-nowrap",
          changed && pile.change < 0 && "text-destructive",
          changed && pile.change > 0 && "text-success",
        )}
      >
        <Figure.Counting value={shown ? value : 0} format={displayMoneyWhole} seconds={0.5} bump={changed} />
      </span>
      <span
        className={cn(
          "font-mono text-xs leading-none whitespace-nowrap transition-opacity duration-300",
          !changed && "opacity-0",
          pile.change < 0 ? "text-destructive" : "text-success",
        )}
      >
        {`${pile.rate < 0 ? "−" : "+"}${displayPercent(Math.abs(pile.rate), 0)}`}
      </span>
    </div>
  );
}

function Bar({
  label,
  value,
  rate,
  shown,
  tone,
}: {
  label: string;
  value: number;
  rate: string;
  shown: boolean;
  tone: string;
}) {
  return (
    <div className="grid gap-1">
      <div className="flex items-baseline justify-between gap-2 text-[13px]">
        <span className="text-secondary-foreground">{label}</span>
        <b className="font-mono font-semibold">
          {displayMoneyWhole(value)} · {rate}
        </b>
      </div>
      <div className="h-3 rounded-full bg-muted">
        <i
          className={cn(
            "block h-full rounded-full transition-[width] duration-700 ease-[cubic-bezier(0,0,0.58,1)] motion-reduce:transition-none",
            tone,
          )}
          style={{ width: shown ? `${(value / DIVERSIFIED.total) * 100}%` : 0 }}
        />
      </div>
    </div>
  );
}

/** O mesmo dinheiro numa ação só e em cinco: cada quadrado vale R$ 100, e a queda de uma ação pesa um quinto. */
export default function DiversificationIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = DIVERSIFICATION_TIMELINE[beat] ?? DIVERSIFICATION_TIMELINE[0];
  const [setBlock, { width }] = useElementSize<HTMLDivElement>();
  const size = Math.max(6, Math.floor((width - FIXED_GAPS) / UNITS));
  const leftSide = size * 10 + GAP * 9;
  const lostDelay = (index: number) => index * 14;

  return (
    <>
      <Figure.Heading>Cada quadrado vale R$ 100</Figure.Heading>

      {/* Os quadrados: a ação única e as cinco pilhas */}
      <div ref={setBlock} className="shrink-0">
        <div className="flex items-end" style={{ gap: size * 1.6 }}>
          <div className="grid shrink-0 gap-1" style={{ width: leftSide }}>
            <div className="grid" style={{ gridTemplateColumns: `repeat(10, ${size}px)`, gap: GAP }}>
              {Array.from({ length: LEFT_SQUARES }, (_, index) => (
                <Square
                  key={index}
                  size={size}
                  delay={now.left === 2 ? lostDelay(index) : index * 8}
                  look={now.left === 0 ? "hidden" : now.left === 2 && index < LEFT_LOST ? "lost" : "fill"}
                />
              ))}
            </div>
            <b className="text-xs leading-none font-semibold whitespace-nowrap">Tudo numa ação</b>
            <span className={cn("font-mono text-xs leading-none", now.left === 2 && "text-destructive")}>
              <Figure.Counting
                value={now.left === 2 ? concentrated : now.left === 1 ? DIVERSIFIED.total : 0}
                format={displayMoneyWhole}
                seconds={1}
              />
            </span>
            <span className={cn("font-mono text-xs leading-none text-destructive", now.left < 2 && "opacity-0")}>
              −{displayPercent(Math.abs(DIVERSIFIED.returns[0]), 0)}
            </span>
          </div>
          <div className="flex items-end" style={{ gap: size * 0.8 }}>
            {DIVERSIFIED_PILES.map((pile, index) => (
              <Pile key={pile.name} index={index} size={size} shown={now.piles} changed={now.changed > index} />
            ))}
          </div>
        </div>
      </div>

      {/* Totais e legenda */}
      <div className="flex shrink-0 flex-wrap items-center justify-between gap-x-4 gap-y-1.5 text-xs text-secondary-foreground">
        <ul className="flex flex-wrap gap-x-4 gap-y-1.5">
          <li className="inline-flex items-center gap-1.5">
            <i className="size-3 rounded-[3px] bg-primary/70" />
            dinheiro aplicado
          </li>
          <li className="inline-flex items-center gap-1.5">
            <i className="size-3 rounded-[3px] border border-dashed border-destructive/70 bg-destructive/10" />o que se
            perdeu
          </li>
          <li className="inline-flex items-center gap-1.5">
            <i className="size-3 rounded-[3px] bg-success" />o que se ganhou
          </li>
        </ul>
        <Figure.Reveal show={now.piles} className="whitespace-nowrap">
          Em cinco ações, R$ 2.000 em cada:{" "}
          <b className="font-mono font-semibold text-foreground">
            <Figure.Counting value={pilesTotal(now.changed)} format={displayMoneyWhole} seconds={0.6} />
          </b>
        </Figure.Reveal>
      </div>

      {/* Comparação */}
      <Figure.Reveal
        show={now.compare >= 1}
        className="grid shrink-0 content-start gap-2.5 rounded-lg border bg-card px-3 py-2.5"
      >
        <Bar label="Tudo numa ação" value={concentrated} rate="−40%" shown={now.compare >= 1} tone="bg-destructive" />
        <Bar label="Em cinco ações" value={spread} rate="−4%" shown={now.compare >= 1} tone="bg-primary" />
        <Figure.Reveal
          show={now.compare >= 2}
          className="text-[13px] text-secondary-foreground [&_b]:font-semibold [&_b]:text-foreground"
        >
          As duas que caíram perderam <b>{displayMoneyWhole(LOSSES)}</b>; as três que subiram ganharam{" "}
          <b>{displayMoneyWhole(GAINED)}</b>. A carteira perde só <b>{displayMoneyWhole(LOST)}</b>.
        </Figure.Reveal>
      </Figure.Reveal>
    </>
  );
}
