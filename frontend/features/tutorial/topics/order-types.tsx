import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { ScenePill } from "../figure/scene-chart";
import { clamp, glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { SvgText } from "../figure/svg-text";
import { ORDER_BOOK_EXAMPLE, ORDER_TIMELINE, orderTypesExample, type BookQueue } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { lot, quantity, limitPrice, queues, stages } = ORDER_BOOK_EXAMPLE;
const { market, limitTotal, saving, spread, riseGain } = orderTypesExample();
const [first, second] = market.fills as [(typeof market.fills)[number], (typeof market.fills)[number]];
const TICKET_LOTS = quantity / lot;

/** A abertura no livro, antes de qualquer ordem. */
const OPEN = { duration: 9.5, best: 0.8, gap: 3.4, cost: 6 } as const;
/** Os instantes da cena a partir do fim da abertura, em segundos. */
const AT = {
  ask: 0.4,
  take1: 2.2,
  out1: 3.8,
  take2: 5.8,
  avg: 8.6,
  reset: 13,
  enter: 15,
  ahead: 18,
  same: 21.5,
  rise1: 27,
  rise2: 31,
  never: 34.6,
  back: 38.2,
  eat: [40.4, 42, 43.6],
  first: 44.8,
  fill: 46.4,
  saved: 48.4,
  sumUp: 51,
  sumDown: 55.6,
} as const;

/** O instante da cena no relógio do tópico. */
const after = (at: number) => OPEN.duration + at;

const LINES: NarrationLines = [
  [0, "O livro junta quem vende, em cima, e quem compra, embaixo."],
  [OPEN.gap, `Entre a melhor venda e a melhor compra há uma diferença: ${displayMoney(spread)}.`],
  [OPEN.cost, "Comprar e vender na hora custa essa diferença."],
  [after(-0.01), `**A mercado**: você quer ${quantity} ações agora.`],
  [after(AT.take1), `Leva ${first.size} a ${displayMoney(first.price)}: acabou esta oferta.`],
  [after(AT.out1 + 1.2), `Faltam ${quantity - first.size}: vêm da próxima venda, a ${displayMoney(second.price)}.`],
  [after(AT.avg), `Comprou na hora. As ${quantity} saíram, na média, a ${displayMoney(market.average)}.`],
  [after(AT.reset), `**Limitada**: as mesmas ${quantity} ações, pagando no máximo ${displayMoney(limitPrice)}.`],
  [after(AT.enter), "A ordem entra na fila das compras e espera."],
  [
    after(AT.ahead),
    `Quem oferece mais é atendido antes: ${displayMoney(queues.b1.price)}, depois ${displayMoney(queues.b2.price)}.`,
  ],
  [after(AT.same), "No mesmo preço, passa na frente quem chegou antes."],
  [after(AT.rise1 - 1), "E se o preço subir? Entram compras melhores na sua frente."],
  [
    after(AT.rise2),
    `A ação já está em ${displayMoney(queues.v1.price)}, e a sua ordem espera a ${displayMoney(limitPrice)}.`,
  ],
  [after(AT.never), "Se o preço não voltar, ela **nunca executa**."],
  [after(AT.back), "E se o preço cair? Quem vende atende primeiro a fila da frente."],
  [after(AT.first), "Agora a melhor compra é a sua."],
  [after(AT.fill), `Chega uma venda que aceita ${displayMoney(limitPrice)}: a ordem executa.`],
  [
    after(AT.saved),
    `${quantity} ações por ${displayMoneyWhole(limitTotal)}: ${displayMoneyWhole(saving)} a menos que a mercado.`,
  ],
  [after(AT.sumUp - 0.6), "Se o preço sobe: a mercado você já tinha as ações; a limitada ficou sem."],
  [after(AT.sumDown), "Se o preço cai: a limitada pagou menos."],
];

/** A ordem a mercado, a limitada entrando na fila do livro, o preço que foge dela e o que volta até ela. */
export default function OrderTypesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = ORDER_TIMELINE[beat] ?? ORDER_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Livro de ofertas com as vendas em cima e as compras embaixo, e ao lado o bilhete de uma compra a mercado e de uma limitada"
    >
      {({ width, height }) => (
        <>
          <Book t={t - OPEN.duration} width={width} height={height} />
          <Finale t={t - OPEN.duration} width={width} height={height} />
        </>
      )}
    </Narrated>
  );
}

type QueueId = keyof typeof queues;

/** As filas em cena a partir de cada instante. */
const PHASES: readonly { at: number; sells: readonly QueueId[]; buys: readonly QueueId[] }[] = [
  { at: -99, ...stages.open },
  { at: AT.enter, ...stages.queued },
  { at: AT.rise1, ...stages.rising },
  { at: AT.rise2, ...stages.risen },
  { at: AT.back, ...stages.queued },
];

/** Quantos lotes de cada fila já foram levados no instante `t`. */
function takenAt(t: number): Partial<Record<QueueId, number>> {
  const taken = (at: number, lots: number) => clamp((t - at) / 1.1) * lots;
  const refilled = t >= AT.reset;
  return {
    s1: refilled ? 0 : taken(AT.take1, queues.s1.lots),
    s2: refilled ? 0 : taken(AT.take2, second.size / lot),
    b1: taken(AT.eat[0], queues.b1.lots),
    b2: taken(AT.eat[1], queues.b2.lots),
    b3: taken(AT.eat[2], queues.b3.lots),
    mine: taken(AT.fill, queues.mine.lots),
  };
}

function Square({ x, y, size, className }: { x: number; y: number; size: number; className: string }) {
  return <rect x={x} y={y} width={size} height={size} rx={size * 0.18} strokeWidth={1.5} className={className} />;
}

const EMPTY = "fill-none stroke-input [stroke-dasharray:3_3]";

/** O livro, linha a linha, e o bilhete da ordem com um lugar para cada 100 ações. */
function Book({ t, width, height }: { t: number; width: number; height: number }) {
  const opacity = 1 - settle(t, AT.sumUp, 0.4);
  if (opacity <= 0) return null;

  const rowH = Math.min(58, (height - 40) / 8);
  const size = Math.min(26, rowH * 0.62);
  const gap = 4;
  const squaresX = 74;
  const panel = squaresX + 6 * (size + gap) + 14;
  const panelW = width - panel;
  const middle = 16 + 3 * rowH + 10;
  const rowY = (phase: (typeof PHASES)[number], id: QueueId) => {
    const sell = phase.sells.indexOf(id);
    if (sell >= 0) return middle - (phase.sells.length - sell) * rowH - 6;
    const buy = phase.buys.indexOf(id);
    return buy >= 0 ? middle + buy * rowH + 14 : null;
  };

  const index = PHASES.filter((phase) => t >= phase.at).length - 1;
  const current = PHASES[index]!;
  const previous = PHASES[Math.max(0, index - 1)]!;
  const progress = glide(t, current.at, 0.8);
  const taken = takenAt(t);
  const limit = t >= AT.reset;
  const rows = [...new Set([...previous.sells, ...previous.buys, ...current.sells, ...current.buys])].map((id) => {
    const from = rowY(previous, id);
    const to = rowY(current, id);
    const y = from === null ? to! : to === null ? from : lerp(from, to, progress);
    const queue: BookQueue = queues[id];
    return { id, y, opacity: from === null ? progress : to === null ? 1 - progress : 1, ...queue };
  });
  const centerOf = (id: QueueId) => (rowY(current, id) ?? 0) + rowH / 2;
  const squareX = (lots: number, k: number) => squaresX + (lots - 1 - k) * (size + gap);

  const slotY = 76;
  const slot = Math.min(38, (panelW - 34) / TICKET_LOTS);
  const slotX = (k: number) => panel + 10 + k * (slot + 4);
  const got = limit
    ? Math.min(TICKET_LOTS, Math.floor((taken.mine ?? 0) + 1e-6))
    : [AT.take1 + 0.8, AT.take1 + 1.3, AT.take2 + 0.8, AT.take2 + 1.3].filter((at) => t >= at).length;
  const done = t >= AT.fill + 1.2;
  const missed = t >= AT.never && t < AT.back;
  const buysBottom = middle + 14 + current.buys.length * rowH;

  return (
    <g opacity={opacity}>
      <SvgText kind="note" y={12}>
        Vendas
      </SvgText>
      <line x1={0} x2={panel - 12} y1={middle + 4} y2={middle + 4} className="stroke-input" strokeDasharray="4 4" />
      <SvgText
        kind="note"
        y={middle + 14 + 5 * rowH + 2 < height ? buysBottom + 12 : height - 2}
        opacity={buysBottom + 4 < height ? 1 : 0}
      >
        Compras
      </SvgText>

      {/* Filas */}
      {rows.map((row) => {
        if (row.opacity <= 0) return null;
        const gone = taken[row.id] ?? 0;
        const mine = row.id === "mine";
        const best = t < 0 && (row.id === "s1" || row.id === "b1");
        const empty = gone >= row.lots - 0.01;
        const center = row.y + rowH / 2;
        const color = empty
          ? "fill-faint-foreground"
          : mine
            ? "fill-primary"
            : row.side === "sell"
              ? "fill-destructive"
              : "fill-success";
        const filled = mine ? "fill-primary" : row.side === "sell" ? "fill-destructive/40" : "fill-success/35";
        return (
          <g key={row.id} opacity={row.opacity}>
            {mine && (
              <rect
                x={-6}
                y={row.y + 2}
                width={panel - 8}
                height={rowH - 4}
                rx={8}
                className="fill-info-soft stroke-info-border"
              />
            )}
            {best && (
              <rect
                x={-6}
                y={row.y + 2}
                width={panel - 8}
                height={rowH - 4}
                rx={8}
                opacity={settle(t, -OPEN.duration + OPEN.best)}
                className={cn("fill-card", row.side === "sell" ? "stroke-destructive" : "stroke-success")}
              />
            )}
            <SvgText kind="value" y={center + 5} className={cn("text-sm", color)}>
              {displayNumber(row.price)}
            </SvgText>
            {Array.from({ length: row.lots }, (_, k) => (
              <Square
                key={k}
                x={squareX(row.lots, k)}
                y={center - size / 2}
                size={size}
                className={k >= gone ? filled : EMPTY}
              />
            ))}
          </g>
        );
      })}

      {/* Bilhete da ordem */}
      <g opacity={settle(t, AT.ask - 0.4, 0.4)}>
        <rect x={panel} y={0} width={panelW} height={limit ? 188 : 214} rx={10} className="fill-card stroke-input" />
        <SvgText kind="title" x={panel + 12} y={24} className="text-[15px]">
          {limit ? "Limitada" : "A mercado"}
        </SvgText>
        <SvgText kind="label" x={panel + 12} y={44}>
          {limit ? `até ${displayMoney(limitPrice)} por ação` : "pelo preço que houver"}
        </SvgText>
        {Array.from({ length: TICKET_LOTS }, (_, k) => (
          <Square
            key={k}
            x={slotX(k)}
            y={slotY}
            size={slot}
            className="fill-none stroke-faint-foreground [stroke-dasharray:3_3]"
          />
        ))}
        {limit &&
          (taken.mine ?? 0) > 0 &&
          Array.from({ length: TICKET_LOTS }, (_, k) => (
            <g key={k} opacity={clamp((taken.mine ?? 0) - k)}>
              <Square x={slotX(k)} y={slotY} size={slot} className="fill-primary" />
            </g>
          ))}
        <SvgText kind="label" x={panel + 12} y={slotY + slot + 20} className="fill-foreground">
          {`${got * lot} de ${quantity} ações`}
        </SvgText>
      </g>

      {/* Lotes que voam das melhores vendas para o bilhete */}
      {!limit &&
        rows
          .filter((row) => row.id === "s1" || row.id === "s2")
          .flatMap((row) =>
            [0, 1].map((k) => {
              const at = (row.id === "s1" ? AT.take1 : AT.take2) + k * 0.5;
              if (t < at) return null;
              const flight = glide(t, at, 0.8);
              const target = (row.id === "s1" ? 0 : 2) + k;
              return (
                <Square
                  key={`${row.id}-${k}`}
                  x={lerp(squareX(row.lots, k), slotX(target), flight)}
                  y={lerp(row.y + rowH / 2 - size / 2, slotY, flight)}
                  size={lerp(size, slot, flight)}
                  className="fill-primary"
                />
              );
            }),
          )}

      {limit ? (
        <ScenePill
          x={panel + 12}
          y={slotY + slot + 46}
          anchor="start"
          tone={done ? "good" : missed ? "bad" : "info"}
          scale={t >= AT.enter ? kick(t, AT.never, AT.fill + 1.2) : 0}
        >
          {done ? `executou a ${displayMoney(limitPrice)}` : missed ? "nunca executou" : "esperando"}
        </ScenePill>
      ) : (
        <>
          {/* Preço de cada lote e o preço médio */}
          {Array.from({ length: got }, (_, k) => (
            <SvgText
              key={k}
              kind="axis"
              x={slotX(k) + slot / 2}
              y={slotY + slot / 2 + 4}
              textAnchor="middle"
              className="fill-primary-foreground"
            >
              {displayNumber(k < first.size / lot ? first.price : second.price)}
            </SvgText>
          ))}
          <g opacity={settle(t, AT.avg)}>
            <SvgText kind="axis" x={panel + 12} y={slotY + slot + 48} className="fill-secondary-foreground">
              {`(${displayNumber(first.price)} + ${displayNumber(second.price)}) ÷ 2`}
            </SvgText>
            <g transform={`translate(${panel + 12},${slotY + slot + 74}) scale(${kick(t, AT.avg)})`}>
              <SvgText kind="total" className="fill-primary">
                {displayMoney(market.average)}
              </SvgText>
            </g>
          </g>
          <ScenePill x={squaresX + size + gap / 2 - 2} y={centerOf("s1")} tone="bad" scale={overshoot(t, AT.out1)}>
            acabou
          </ScenePill>
        </>
      )}

      {/* Quem passa antes na fila */}
      {t < AT.rise1 &&
        (
          [
            ["b1", AT.ahead + 0.3],
            ["b2", AT.ahead + 1.2],
            ["b3", AT.same + 0.3],
            ["mine", AT.same + 1.4],
          ] as const
        ).map(([id, at], position) => (
          <ScenePill
            key={id}
            x={panel - 26}
            y={centerOf(id)}
            tone={id === "mine" ? "info" : "plain"}
            scale={overshoot(t, at)}
          >
            {`${position + 1}º`}
          </ScenePill>
        ))}
      {t >= AT.same && t < AT.rise1 && (
        <ScenePill
          x={squaresX + size + 12}
          y={centerOf("b3")}
          tone="plain"
          anchor="start"
          size={12}
          scale={overshoot(t, AT.same)}
        >
          chegou antes
        </ScenePill>
      )}

      {t < 0 && <Spread t={t} x={panel + 4} sell={centerOf("s1")} buy={centerOf("b1")} />}

      {/* Os vendedores que chegam na queda */}
      {t >= AT.back + 1 && t < AT.saved + 0.5 && <Sellers t={t} x={panel + 2} centerOf={centerOf} />}

      {t >= AT.rise1 && t < AT.back && (
        <ScenePill x={panel} y={212} tone="dark" anchor="start" scale={kick(t, AT.rise2) * settle(t, AT.rise1)}>
          {`a ação vale ${displayMoney(t >= AT.rise2 ? queues.v1.price : queues.q1.price)}`}
        </ScenePill>
      )}
    </g>
  );
}

/** A diferença entre a melhor venda e a melhor compra, na abertura. */
function Spread({ t, x, sell, buy }: { t: number; x: number; sell: number; buy: number }) {
  const at = -OPEN.duration + OPEN.gap;
  return (
    <>
      <path
        d={`M${x - 8},${sell}H${x + 6}V${buy}H${x - 8}`}
        fill="none"
        strokeWidth={1.5}
        opacity={settle(t, at)}
        className="stroke-foreground"
      />
      <ScenePill x={x + 18} y={(sell + buy) / 2} tone="dark" anchor="start" scale={overshoot(t, at)}>
        {`diferença ${displayMoney(spread)}`}
      </ScenePill>
      <SvgText kind="title" x={x + 18} y={sell + 4} opacity={settle(t, -OPEN.duration + OPEN.cost)}>
        {`compra: paga ${displayMoney(queues.s1.price)}`}
      </SvgText>
      <SvgText kind="title" x={x + 18} y={buy + 5} opacity={settle(t, -OPEN.duration + OPEN.cost + 0.8)}>
        {`vende: recebe ${displayMoney(queues.b1.price)}`}
      </SvgText>
    </>
  );
}

/** Quem chega para vender atende a fila da frente, uma de cada vez, até a ordem do jogador. */
function Sellers({ t, x, centerOf }: { t: number; x: number; centerOf: (id: QueueId) => number }) {
  const turn = t < AT.eat[1] - 0.2 ? 0 : t < AT.eat[2] - 0.2 ? 1 : t < AT.first ? 2 : 3;
  const id = (["b1", "b2", "b3", "mine"] as const)[turn];
  const at = [AT.eat[0], AT.eat[1], AT.eat[2], AT.fill][turn]!;

  return (
    <>
      {(turn < 3 || t >= AT.fill - 0.7) && (
        <ScenePill
          x={lerp(x + 88, x, settle(t, at - 0.7, 0.6))}
          y={centerOf(id)}
          tone="bad"
          anchor="start"
          opacity={settle(t, at - 0.8, 0.3)}
        >
          {`vendem ${queues[id].lots * lot}`}
        </ScenePill>
      )}
      {t >= AT.first && t < AT.fill - 0.7 && (
        <ScenePill x={x} y={centerOf("mine")} tone="info" anchor="start" scale={overshoot(t, AT.first)}>
          a próxima da fila
        </ScenePill>
      )}
    </>
  );
}

const FINALE = [
  {
    at: AT.sumUp,
    title: `o preço sobe a ${displayMoney(queues.v1.price)}`,
    cells: [
      {
        lots: TICKET_LOTS,
        text: `comprou a ${displayMoney(market.average)}`,
        verdict: `ganha ${displayMoneyWhole(riseGain)}`,
        tone: "good",
      },
      { lots: 0, text: "não executou", verdict: "ficou sem as ações", tone: "bad" },
    ],
  },
  {
    at: AT.sumDown,
    title: `o preço cai a ${displayMoney(limitPrice)}`,
    cells: [
      {
        lots: TICKET_LOTS,
        text: `comprou a ${displayMoney(market.average)}`,
        verdict: `pagou ${displayMoneyWhole(saving)} a mais`,
        tone: "bad",
      },
      {
        lots: TICKET_LOTS,
        text: `comprou a ${displayMoney(limitPrice)}`,
        verdict: "garantiu o preço",
        tone: "good",
      },
    ],
  },
] as const;

/** As duas ordens lado a lado, com o preço subindo e com o preço caindo. */
function Finale({ t, width, height }: { t: number; width: number; height: number }) {
  const opacity = settle(t, AT.sumUp);
  if (opacity <= 0) return null;
  const columnW = (width - 12) / 2;
  const top = 6;
  const rowH = (height - 46) / 2;
  const columnX = (i: number) => i * (columnW + 12);

  return (
    <g opacity={opacity}>
      {["A mercado", `Limitada a ${displayMoney(limitPrice)}`].map((title, i) => (
        <SvgText
          key={title}
          kind="title"
          x={columnX(i) + columnW / 2}
          y={top + 14}
          textAnchor="middle"
          className="text-[15px]"
        >
          {title}
        </SvgText>
      ))}
      {FINALE.map((row, j) => {
        const y = top + 30 + j * (rowH + 8);
        const size = Math.min(44, rowH * 0.24);
        const center = y + rowH / 2;
        return (
          <g key={row.title} opacity={settle(t, row.at)}>
            {row.cells.map((cell, i) => {
              const x = columnX(i);
              const squares = x + columnW / 2 - (size * TICKET_LOTS + 18) / 2;
              return (
                <g key={cell.verdict}>
                  <rect x={x} y={y} width={columnW} height={rowH} rx={10} className="fill-card stroke-border" />
                  <SvgText kind="label" x={x + columnW / 2} y={y + 24} textAnchor="middle" className="text-[13px]">
                    {row.title}
                  </SvgText>
                  {Array.from({ length: TICKET_LOTS }, (_, k) => (
                    <Square
                      key={k}
                      x={squares + k * (size + 6)}
                      y={center - size * 0.75}
                      size={size}
                      className={
                        cell.lots ? "fill-primary" : "fill-none stroke-faint-foreground [stroke-dasharray:3_3]"
                      }
                    />
                  ))}
                  <SvgText
                    kind="label"
                    x={x + columnW / 2}
                    y={center + size * 0.25 + 20}
                    textAnchor="middle"
                    className="fill-foreground text-[13px]"
                  >
                    {cell.text}
                  </SvgText>
                  <ScenePill
                    x={x + columnW / 2}
                    y={center + size * 0.25 + 44}
                    tone={cell.tone}
                    scale={overshoot(t, row.at + 0.8 + i * 0.9)}
                  >
                    {cell.verdict}
                  </ScenePill>
                </g>
              );
            })}
          </g>
        );
      })}
    </g>
  );
}
