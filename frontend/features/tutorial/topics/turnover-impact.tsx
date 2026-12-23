import { ArrowRight, ReceiptText, ShoppingCart } from "lucide-react";
import { displayMoney, displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, settle } from "../figure/scene-math";
import { Block, Bounce, Plate, Rule, SessionStrip, SvgColumn } from "../figure/shapes";
import {
  IMPACT_COST,
  impactCostExample,
  impactLeft,
  priceImpact,
  TURNOVER_IMPACT_TIMELINE,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const example = impactCostExample();
const TITLES = [
  "Quem vende, do mais barato ao mais caro",
  "A sua compra encarece o pregão seguinte",
  "A mesma compra, com e sem o empurrão",
  "Quando comprar o resto",
] as const;

// Os instantes da cena, em segundos: as duas compras, o livro que se refaz mais caro e os pregões até o 20º
const FIRST = { from: 1, to: 4.2 };
const SECOND = { from: 11, to: 12.6 };
const SHIFT = { from: 7, to: 8.4 };
const WALK = { from: 13.2, to: 15.2 };
const SECOND_PUSH = WALK.from + (WALK.to - WALK.from) * 0.1;

/** O pregão em que a cena está: o 0 é o da primeira compra. */
function sessionAt(t: number) {
  if (t < SHIFT.from) return 0;
  if (t < WALK.from) return glide(t, SHIFT.from, SHIFT.to - SHIFT.from);
  return 1 + (IMPACT_COST.sessions - 1) * glide(t, WALK.from, WALK.to - WALK.from);
}

/** Quanto o preço do pregão `session` fica acima do normal, em reais por ação. */
function extraOn(session: number, withSecond: boolean) {
  const { reference, first, second } = IMPACT_COST;
  const push = priceImpact(first) * impactLeft(session - 1);
  return reference * (push + (withSecond ? priceImpact(second) * impactLeft(session - 2) : 0));
}

/** Ações que a ordem já levou de cada oferta, varrendo a fila a uma velocidade constante. */
function taken(fills: readonly number[], shares: number) {
  return fills.map((fill, i) => clamp(shares - fills.slice(0, i).reduce((sum, n) => sum + n, 0), 0, fill));
}

/** O instante em que a ordem termina de levar a oferta `i`. */
function doneAt(order: { from: number; to: number }, fills: readonly number[], i: number) {
  const upTo = fills.slice(0, i + 1).reduce((sum, n) => sum + n, 0);
  const total = fills.reduce((sum, n) => sum + n, 0);
  return order.from + ((order.to - order.from) * upTo) / total;
}

const costOf = (amounts: readonly number[], prices: readonly number[]) =>
  amounts.reduce((sum, amount, i) => sum + amount * prices[i]!, 0);

const shares = (value: number) => displayNumber(Math.round(value), 0);
const percent = (fraction: number) => displayPercent(fraction, 0);

/** A fila de quem vende, a nota da compra, o empurrão no pregão seguinte e o custo de comprar o resto depois. */
export default function TurnoverImpactIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = TURNOVER_IMPACT_TIMELINE[beat] ?? TURNOVER_IMPACT_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const day = sessionAt(t);
  const session = day < 0.5 ? 0 : Math.max(1, Math.round(day));

  return (
    <Figure.Stage
      title={TITLES[now.step]!}
      chip={now.step < 3 ? <Figure.DateChip>{`Pregão ${session}`}</Figure.DateChip> : null}
    >
      {(size) =>
        now.step < 3 ? (
          <Market t={t} step={now.step} day={day} {...size} />
        ) : (
          <Waiting t={t} width={size.width} height={size.height} />
        )
      }
    </Figure.Stage>
  );
}

/** Passos 1 a 3: a fila de ofertas em cima, o que o passo conta no meio e o preço pregão a pregão embaixo. */
function Market({
  t,
  step,
  day,
  width: W,
  height: H,
}: {
  t: number;
  step: number;
  day: number;
  width: number;
  height: number;
}) {
  const middle = 110;
  const middleHeight = clamp((H - middle) * 0.44, 146, 200);
  const bars = middle + middleHeight + 14;

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      <Book t={t} width={W} />
      {step === 0 ? <Receipt t={t} width={W} height={H} top={middle} /> : null}
      {step >= 1 ? <NextSession t={t} width={W} top={middle} height={middleHeight} /> : null}
      {step === 2 ? <Notes t={t} width={W} top={middle + Math.max(0, (middleHeight - 150) / 2)} /> : null}
      {step >= 1 ? <Sessions t={t} day={day} width={W} height={H} top={bars} /> : null}
    </svg>
  );
}

/** Fila de quem vende: cada etiqueta é uma oferta, e a compra esvazia uma por uma. */
function Book({ t, width: W }: { t: number; width: number }) {
  const { asks, first, second } = IMPACT_COST;
  const gap = 8;
  const tag = (W - (asks.length - 1) * gap) / asks.length;
  const top = 10;
  const tagHeight = 58;
  const refill = glide(t, SHIFT.from - 0.2, 0.8);
  const bought1 = first * clamp((t - FIRST.from) / (FIRST.to - FIRST.from));
  const bought2 = second * clamp((t - SECOND.from) / (SECOND.to - SECOND.from));
  const used1 = taken(example.firstFills, bought1);
  const used2 = taken(example.secondFills, bought2);
  const flags = 1 - settle(t, 10.4, 0.3);
  const X = (i: number) => i * (tag + gap);

  /** O carrinho anda pela fila até a oferta que a ordem está levando. */
  const cart = (fills: readonly number[], amounts: readonly number[], left: number, opacity: number) => {
    if (opacity <= 0) return null;
    const x = Math.max(
      9,
      fills.reduce((at, fill, i) => (fill && amounts[i]! > 0 ? X(i) + (tag * amounts[i]!) / fill : at), 0),
    );
    const near = x > W - 120;
    return (
      <g opacity={opacity}>
        <ShoppingCart x={x - 9} y={top + tagHeight + 6} width={18} height={18} className="text-primary" />
        <Figure.SvgText
          kind="label"
          textAnchor={near ? "end" : "start"}
          x={x + (near ? -14 : 14)}
          y={top + tagHeight + 19}
          className="fill-primary"
        >
          {left > 0.5 ? `faltam ${shares(left)}` : "ordem completa"}
        </Figure.SvgText>
      </g>
    );
  };

  return (
    <g>
      {asks.map((ask, i) => {
        const x = X(i);
        const used = used1[i]! * (1 - refill) + used2[i]!;
        const left = ask.size - used;
        const flip = glide(t, SHIFT.from + i * 0.08, 0.6);
        const center = x + tag / 2;
        const done = bought2 > 0 ? doneAt(SECOND, example.secondFills, i) : doneAt(FIRST, example.firstFills, i);
        return (
          <g key={ask.price}>
            <Block
              x={x}
              y={top}
              width={tag}
              height={tagHeight}
              radius={8}
              className={
                used >= ask.size - 0.5
                  ? "fill-none stroke-muted-foreground [stroke-dasharray:3_3]"
                  : "fill-card stroke-border"
              }
            />
            <g transform={`translate(0 ${top + 20}) scale(1 ${Math.abs(1 - 2 * flip)}) translate(0 ${-(top + 20)})`}>
              <Figure.SvgText kind="value" textAnchor="middle" x={center} y={top + 25}>
                {displayMoney(flip < 0.5 ? ask.price : example.pushed[i]!)}
              </Figure.SvgText>
            </g>
            <Bounce kind="axis" x={center} y={top + 41} scale={used > 0 ? kick(t, done) : 1}>
              {`${shares(left)} ações`}
            </Bounce>
            <Block x={x + 8} y={top + 48} width={tag - 16} height={5} radius={2.5} className="fill-secondary" />
            <Block
              x={x + 8}
              y={top + 48}
              width={((tag - 16) * left) / ask.size}
              height={5}
              radius={2.5}
              className="fill-destructive-soft stroke-destructive/40"
            />
            {flip > 0.5 ? (
              <Plate
                x={center}
                y={top + 5}
                tone="primary"
                opacity={settle(t, SHIFT.from + 0.3 + i * 0.08, 0.4) * flags}
                scale={kick(t, SHIFT.from + 0.6 + i * 0.08)}
              >
                {`+${percent(example.push)}`}
              </Plate>
            ) : null}
          </g>
        );
      })}
      {cart(example.firstFills, used1, first - bought1, settle(t, 0.3, 0.4) * (1 - settle(t, 5.2, 0.4)))}
      {cart(
        example.secondFills,
        used2,
        second - bought2,
        settle(t, SECOND.from - 0.3, 0.4) * (1 - settle(t, SECOND.to + 0.6, 0.4)),
      )}
    </g>
  );
}

/** Passo 1: a nota se preenche, e ao lado a ordem inteira, ação por ação, com o preço de cada uma. */
function Receipt({ t, width: W, height: H, top }: { t: number; width: number; height: number; top: number }) {
  const { first, asks } = IMPACT_COST;
  const amount = first * clamp((t - FIRST.from) / (FIRST.to - FIRST.from));
  const got = taken(example.firstFills, amount);
  const cost = costOf(got, example.prices);
  const average = amount > 0 ? cost / amount : example.prices[0]!;
  const width = Math.round(W * 0.45);
  const height = H - 2 - top;
  const lines = example.firstFills.filter((fill) => fill > 0).length;
  const row = (height - 38 - 66) / lines;
  const total = top + height - 60;
  const axis = width + 62;
  const base = H - 38;
  const X = (value: number) => axis + (value / first) * (W - 6 - axis);
  const Y = (price: number) => base - ((price - 10) / 0.14) * (base - top - 38);
  const largest = Math.max(...asks.map((ask) => ask.size));
  const done = kick(t, FIRST.to);

  return (
    <g>
      <Block x={0} y={top} width={width} height={height} radius={8} className="fill-card stroke-border" />
      <ReceiptText x={12} y={top + 11} width={15} height={15} className="text-secondary-foreground" />
      <Figure.SvgText kind="title" x={34} y={top + 23}>
        Nota da compra
      </Figure.SvgText>
      {Array.from({ length: lines }, (_, i) => {
        const center = top + 38 + i * row + row / 2;
        const price = example.prices[i]!;
        return (
          <g key={i}>
            <Figure.SvgText kind={got[i]! > 0 ? "value" : "axis"} x={12} y={center - 1}>
              {got[i]! > 0 ? `${shares(got[i]!)} × ${displayMoney(price)}` : displayMoney(price)}
            </Figure.SvgText>
            <Figure.SvgText textAnchor="end" x={width - 12} y={center - 1}>
              {got[i]! > 0 ? displayMoneyWhole(Math.round(got[i]! * price)) : ""}
            </Figure.SvgText>
            <Block x={12} y={center + 7} width={width - 24} height={6} radius={3} className="fill-secondary" />
            <Block
              x={12}
              y={center + 7}
              width={((width - 24) * got[i]!) / largest}
              height={6}
              radius={3}
              className="fill-primary"
            />
          </g>
        );
      })}
      <Rule from={12} to={width - 12} y={total - 2} />
      <Figure.SvgText kind="title" x={12} y={total + 19}>
        {`${shares(amount)} ações`}
      </Figure.SvgText>
      <Bounce kind="value" anchor="end" x={width - 12} y={total + 19} scale={done}>
        {displayMoneyWhole(Math.round(cost))}
      </Bounce>
      <Figure.SvgText kind="title" x={12} y={total + 45}>
        preço médio
      </Figure.SvgText>
      <Bounce kind="big" anchor="end" x={width - 12} y={total + 46} scale={done} className="fill-primary">
        {displayMoney(average)}
      </Bounce>

      {/* A escada: cada degrau é uma oferta que a ordem levou */}
      <Figure.SvgText kind="label" x={width + 20} y={top + 14}>
        preço de cada ação da ordem
      </Figure.SvgText>
      {[10, 10.04, 10.08, 10.12].map((price) => (
        <g key={price}>
          <Rule from={axis} to={W} y={Y(price)} />
          <Figure.SvgText textAnchor="end" x={axis - 6} y={Y(price) + 4}>
            {displayNumber(price, 2)}
          </Figure.SvgText>
        </g>
      ))}
      {[0, first / 2, first].map((value) => (
        <Figure.SvgText
          key={value}
          textAnchor={value === first ? "end" : value ? "middle" : "start"}
          x={X(value)}
          y={base + 17}
        >
          {shares(value)}
        </Figure.SvgText>
      ))}
      <Figure.SvgText kind="label" textAnchor="middle" x={(axis + W) / 2} y={H - 4}>
        ações compradas
      </Figure.SvgText>
      {got.map((value, i) => {
        if (value <= 0) return null;
        const from = example.firstFills.slice(0, i).reduce((sum, n) => sum + n, 0);
        return (
          <Block
            key={i}
            x={X(from)}
            y={Y(example.prices[i]!) - 4}
            width={Math.max(2, X(from + value) - X(from) - 1.5)}
            height={8}
            radius={2}
            className="fill-destructive"
          />
        );
      })}
      {amount > 0 ? (
        <>
          <Rule from={axis} to={X(amount)} y={Y(average)} className="stroke-primary stroke-2 [stroke-dasharray:5_4]" />
          <Plate
            x={axis + 4}
            y={Y(average) - 9}
            anchor="start"
            tone="primary"
            opacity={settle(t, 2.2, 0.4)}
            scale={done}
          >
            {`médio ${displayNumber(average, 2)}`}
          </Plate>
        </>
      ) : null}
    </g>
  );
}

/** Passo 2: a compra pesa uma fatia do volume do dia, e o pregão seguinte nasce mais caro. */
function NextSession({ t, width: W, top, height }: { t: number; width: number; top: number; height: number }) {
  const { volume, first } = IMPACT_COST;
  const opacity = settle(t, 5.4, 0.4) * (1 - settle(t, SECOND.from - 0.5, 0.4));
  if (opacity <= 0) return null;
  const lots = 8;
  const lot = volume / lots;
  const mine = first / lot;
  const width = Math.round(W * 0.58);
  const cell = (width - 18) / 4;
  const cellHeight = (height - 60) / 2;
  const x = width + 26;
  const center = top + height / 2;
  const appear = settle(t, SHIFT.from - 0.2, 0.4);

  return (
    <g opacity={opacity}>
      <Figure.SvgText kind="label" x={0} y={top + 14}>
        {`${shares(volume)} ações negociadas num dia comum`}
      </Figure.SvgText>
      {Array.from({ length: lots }, (_, i) => {
        const cx = (i % 4) * (cell + 6);
        const cy = top + 24 + Math.floor(i / 4) * (cellHeight + 6);
        const on = i < mine ? settle(t, 6 + i * 0.3, 0.3) : 0;
        return (
          <g key={i}>
            <Block x={cx} y={cy} width={cell} height={cellHeight} radius={5} className="fill-secondary" />
            <Block x={cx} y={cy} width={cell} height={cellHeight} radius={5} className="fill-primary" opacity={on} />
            <Bounce
              kind="axis"
              x={cx + cell / 2}
              y={cy + cellHeight / 2 + 4}
              scale={i < mine ? kick(t, 6.3 + i * 0.3) : 1}
              className={on > 0.5 ? "fill-primary-foreground" : ""}
            >
              {shares(lot)}
            </Bounce>
          </g>
        );
      })}
      <Bounce
        anchor="start"
        x={0}
        y={top + height - 4}
        scale={kick(t, 6.7)}
        opacity={settle(t, 6.6, 0.4)}
        className="fill-primary"
      >
        {`a sua compra: ${shares(first)}, ou ${percent(example.share)}`}
      </Bounce>
      <g opacity={appear}>
        <ArrowRight x={width + 4} y={center - 22} width={16} height={16} className="text-primary" />
        <Bounce kind="huge" anchor="start" x={x} y={center - 6} scale={kick(t, SHIFT.from)}>
          {`+${percent(example.push)}`}
        </Bounce>
        <Figure.SvgText kind="label" x={x} y={center + 16}>
          em cada oferta do
        </Figure.SvgText>
        <Figure.SvgText kind="label" x={x} y={center + 32}>
          pregão seguinte
        </Figure.SvgText>
      </g>
    </g>
  );
}

/** Passo 3: a mesma segunda compra, com e sem o empurrão. */
function Notes({ t, width: W, top }: { t: number; width: number; top: number }) {
  const { second } = IMPACT_COST;
  const amounts = taken(example.secondFills, second * clamp((t - SECOND.from) / (SECOND.to - SECOND.from)));
  const width = (W - 12) / 2;
  const notes = [
    { x: 0, title: "Com o empurrão", prices: example.pushed },
    { x: width + 12, title: "Sem o empurrão", prices: example.prices },
  ];
  const extra = example.cost * glide(t, SECOND.to, 0.8);

  return (
    <g opacity={settle(t, SECOND.from - 0.3, 0.4)}>
      {notes.map(({ x, title, prices }) => (
        <g key={title}>
          <Block x={x} y={top} width={width} height={112} radius={8} className="fill-card stroke-border" />
          <Figure.SvgText kind="title" x={x + 12} y={top + 22}>
            {title}
          </Figure.SvgText>
          {amounts.map((amount, i) =>
            amount > 0 ? (
              <g key={i}>
                <Figure.SvgText x={x + 12} y={top + 45 + i * 20}>
                  {`${shares(amount)} × ${displayMoney(prices[i]!)}`}
                </Figure.SvgText>
                <Figure.SvgText textAnchor="end" x={x + width - 12} y={top + 45 + i * 20}>
                  {displayMoneyWhole(Math.round(amount * prices[i]!))}
                </Figure.SvgText>
              </g>
            ) : null,
          )}
          <Rule from={x + 12} to={x + width - 12} y={top + 77} />
          <Figure.SvgText kind="title" x={x + 12} y={top + 99}>
            total
          </Figure.SvgText>
          <Bounce kind="big" anchor="end" x={x + width - 12} y={top + 99} scale={kick(t, SECOND.to)}>
            {displayMoneyWhole(Math.round(costOf(amounts, prices)))}
          </Bounce>
        </g>
      ))}
      <Plate
        x={W / 2}
        y={top + 139}
        tone="danger"
        opacity={settle(t, SECOND.to + 0.1, 0.4)}
        scale={kick(t, SECOND.to + 0.8)}
      >
        {`${displayMoneyWhole(Math.round(extra))} a mais: o custo de impacto`}
      </Plate>
    </g>
  );
}

/** Rodapé: quanto o preço de cada pregão fica acima do normal. */
function Sessions({
  t,
  day,
  width: W,
  height: H,
  top,
}: {
  t: number;
  day: number;
  width: number;
  height: number;
  top: number;
}) {
  const { sessions } = IMPACT_COST;
  const left = 46;
  const right = W - 4;
  const cell = (right - left) / sessions;
  const base = H - 32;
  const tallest = base - top - 26;
  const Hb = (value: number) => (tallest * value) / 0.165;
  // O que falta passar aparece tracejado: o empurrão some mesmo sem nova compra
  const ahead = settle(t, SHIFT.to + 0.2, 0.4) * (1 - glide(t, WALK.from, 0.4));
  const peak = base - Hb(extraOn(2, true));

  return (
    <g opacity={settle(t, 5.4, 0.4)}>
      <Figure.SvgText kind="label" x={0} y={top + 10}>
        quanto cada ação fica acima do preço normal
      </Figure.SvgText>
      {[0, 0.1].map((value) => (
        <g key={value}>
          <Rule from={left} to={right} y={base - Hb(value)} />
          <Figure.SvgText kind="note" textAnchor="end" x={left - 6} y={base - Hb(value) + 4}>
            {value ? displayMoney(value) : "0"}
          </Figure.SvgText>
        </g>
      ))}
      {Array.from({ length: sessions }, (_, i) => {
        const session = i + 1;
        const x = left + i * cell + 2;
        const arrived = clamp(day - i);
        const height = Hb(extraOn(session, session > 1)) * settle(arrived, 0, 1);
        const alone = Hb(extraOn(session, false));
        return (
          <g key={session}>
            {session > 1 && alone > 1.5 ? (
              <Block
                x={x}
                y={base - alone}
                width={cell - 4}
                height={alone}
                radius={2}
                opacity={ahead * settle(t, SHIFT.to + session * 0.05, 0.4)}
                className="fill-none stroke-muted-foreground [stroke-dasharray:3_3]"
              />
            ) : null}
            {arrived > 0 ? (
              <SvgColumn
                x={x}
                width={cell - 4}
                from={base}
                to={base - height}
                className={session <= 2 ? "fill-primary" : "fill-primary/55"}
              />
            ) : null}
          </g>
        );
      })}
      {day >= 2 ? (
        <Plate
          x={left + cell * 2 + 10}
          y={peak + 4}
          anchor="start"
          tone="ink"
          opacity={settle(t, SECOND_PUSH, 0.4)}
          scale={kick(t, SECOND_PUSH)}
        >
          a 2ª compra empurra de novo
        </Plate>
      ) : null}
      <Plate
        x={left + cell * 10}
        y={base - Hb(0.1) + 4}
        stroke="stroke-input"
        opacity={settle(t, SHIFT.to + 0.8, 0.4) * (1 - settle(t, 10.4, 0.3))}
      >
        {`e some sozinho em ${sessions} pregões`}
      </Plate>
      {day > sessions - 0.5 ? (
        <Plate
          x={right}
          y={base - 28}
          anchor="end"
          tone="ink"
          opacity={settle(t, WALK.to - 0.1, 0.4)}
          scale={kick(t, WALK.to)}
        >
          {`${displayMoney(0)} no ${sessions}º`}
        </Plate>
      ) : null}
      <SessionStrip from={left} to={right} y={H - 12} count={sessions} current={day} every={5} />
      <Figure.SvgText kind="note" textAnchor="end" x={left - 6} y={H - 3}>
        pregão
      </Figure.SvgText>
    </g>
  );
}

/** Passo 4: o custo das últimas ações conforme o pregão em que são compradas. */
function Waiting({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const left = 48;
  const base = H - 108;
  const Y = (value: number) => base - (value / 120) * (base - 62);
  const slot = (W - left) / example.waits.length;
  const bar = Math.min(64, slot * 0.5);
  const box = settle(t, 19.6, 0.4);

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      <g opacity={settle(t, 16.2, 0.5)}>
        <Figure.SvgText kind="title" x={0} y={14}>
          {`Custo de impacto das últimas ${shares(IMPACT_COST.second)} ações`}
        </Figure.SvgText>
        <Figure.SvgText kind="note" x={0} y={32}>
          conforme o pregão em que você as compra
        </Figure.SvgText>
        {[0, 50, 100].map((value) => (
          <g key={value}>
            <Rule from={left - 4} to={W} y={Y(value)} />
            <Figure.SvgText textAnchor="end" x={left - 8} y={Y(value) + 4}>
              {value ? `R$ ${value}` : "0"}
            </Figure.SvgText>
          </g>
        ))}
        {example.waits.map(({ session, cost }, i) => {
          const at = 16.6 + i * 0.7;
          const grown = glide(t, at, 0.5);
          const x = left + slot * (i + 0.5);
          if (grown <= 0) return null;
          return (
            <g key={session}>
              <SvgColumn x={x - bar / 2} width={bar} from={base} to={Y(cost * grown)} className="fill-destructive" />
              <Bounce
                kind="big"
                x={x}
                y={Y(cost * grown) - 7}
                scale={kick(t, at + 0.5)}
                className={cost ? "fill-destructive" : ""}
              >
                {displayMoneyWhole(Math.round(lerp(0, cost, grown)))}
              </Bounce>
              <Figure.SvgText kind="value" textAnchor="middle" x={x} y={base + 17}>
                {`${session}º pregão`}
              </Figure.SvgText>
              <Figure.SvgText kind="note" textAnchor="middle" x={x} y={base + 33}>
                depois
              </Figure.SvgText>
            </g>
          );
        })}
        <g opacity={box}>
          <Block x={0} y={H - 60} width={W} height={44} radius={8} className="fill-card stroke-border" />
          <Figure.SvgText kind="title" x={14} y={H - 42}>
            {`Tudo no mesmo pregão: ${displayMoneyWhole(0)} de impacto,`}
          </Figure.SvgText>
          <Figure.SvgText kind="note" x={14} y={H - 25}>
            mas a ordem sobe mais na fila de quem vende.
          </Figure.SvgText>
        </g>
        <Figure.SvgText kind="note" x={0} y={H - 2} opacity={settle(t, 20, 0.4)}>
          com o preço de mercado parado; esperando, ele pode subir
        </Figure.SvgText>
      </g>
    </svg>
  );
}
