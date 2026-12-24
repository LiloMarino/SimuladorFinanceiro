import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, pointsTo, valueAtIndex, type Point } from "../figure/plot";
import { SceneDot, ScenePill } from "../figure/scene-chart";
import { glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce, Hatch, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import {
  CALL_FLOOR,
  CALL_MOVE,
  CUT_CLOSES,
  CUT_EXAMPLE,
  CUT_LOCKED,
  CUT_SHORT_CLOSES,
  CUT_TIMELINE,
  marginCallPrice,
  marginPosition,
  shortCallPrice,
  shortPosition,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, price: PRICE, own: OWN, debt: DEBT, sale: SALE, rebuy: REBUY } = CUT_EXAMPLE;
const VALUE = PRICE * SIZE;
const HATCH_ID = "forced-loss-cut-zone";
const MARGIN_PATH = [...CUT_CLOSES, SALE];
const SHORT_PATH = [...CUT_SHORT_CLOSES, REBUY];
const MARGIN_CALL = marginCallPrice();
const SHORT_CALL = shortCallPrice();
const MARGIN_LEFT = marginPosition(SALE).own;
const SHORT_LEFT = shortPosition(REBUY).own;

/** Os instantes da cena, em segundos. */
const AT = {
  own: 0.4,
  debt: 2.4,
  drop: 6,
  fall: 6.8,
  fallFor: 5,
  said: 12.2,
  line: 16,
  more: 18.2,
  moreFor: 2,
  call: 20.8,
  choose: 24.4,
  unanswered: 28.8,
  open: 29.4,
  sold: 30.4,
  pay: 33,
  left: 36.4,
  mirror: 41,
  locked: 44.4,
  rise: 48.4,
  riseFor: 5,
  shortCall: 53.8,
  rebuy: 57.4,
  sum: 62.4,
} as const;

const share = (value: number) => displayPercent(value, value === 0.5 ? 0 : 1);

const LINES: NarrationLines = [
  [0, `Você compra ${displayQuantity(String(SIZE))} ações a ${displayMoney(PRICE)}: ${displayMoneyWhole(VALUE)}.`],
  [AT.debt, `Metade é sua, metade é emprestada: a sua parte é **${share(marginPosition(PRICE).share)}**.`],
  [AT.drop, `A ação cai. A dívida continua em ${displayMoneyWhole(DEBT)}.`],
  [
    AT.said,
    `A ${displayMoney(CUT_CLOSES[6])}, sobram ${displayMoneyWhole(marginPosition(CUT_CLOSES[6]).own)} seus: a sua parte é **${share(marginPosition(CUT_CLOSES[6]).share)}**.`,
  ],
  [AT.line, `O limite é ${displayPercent(CALL_FLOOR, 0)}. Aqui, ele fica em ${displayMoney(MARGIN_CALL)}.`],
  [AT.call, `O pregão fecha a ${displayMoney(CUT_CLOSES[8])}, abaixo do limite: é a **chamada de margem**.`],
  [AT.choose, "Você tem até a abertura do próximo pregão para agir."],
  [AT.unanswered, `Ninguém agiu. O sistema vende tudo na abertura, a ${displayMoney(SALE)}.`],
  [AT.pay, `A venda rende ${displayMoneyWhole(SALE * SIZE)}. A dívida é paga primeiro.`],
  [AT.left, `O que resta é seu: **${displayMoneyWhole(MARGIN_LEFT)}** dos ${displayMoneyWhole(OWN)}.`],
  [
    AT.mirror,
    `No descoberto é o espelho: você vende ${displayQuantity(String(SIZE))} ações emprestadas a ${displayMoney(PRICE)}.`,
  ],
  [
    AT.locked,
    `Os ${displayMoneyWhole(VALUE)} da venda e ${displayMoneyWhole(OWN)} de garantia ficam presos: ${displayMoneyWhole(CUT_LOCKED)}.`,
  ],
  [AT.rise, "A ação sobe, a recompra fica mais cara, e a sua parte encolhe."],
  [
    AT.shortCall,
    `A ${displayMoney(CUT_SHORT_CLOSES[6])}, ela já está abaixo de ${displayPercent(CALL_FLOOR, 0)}: chamada de margem.`,
  ],
  [AT.rebuy, `Ninguém agiu: o sistema recompra a ${displayMoney(REBUY)}. Sobram **${displayMoneyWhole(SHORT_LEFT)}**.`],
  [AT.sum, "No descoberto, o preço anda menos até a chamada."],
];

/** A parte do jogador é o espaço entre o preço e o que ele deve: na margem, na venda a descoberto e lado a lado. */
export default function ForcedLossCutIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = CUT_TIMELINE[beat] ?? CUT_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Corte de perdas forçado: o preço, a dívida e a sua parte até a chamada de margem, na compra com margem e na venda a descoberto"
    >
      {(size) => (
        <>
          <Hatch id={HATCH_ID} tone="danger" />
          <Margin t={t} {...size} />
          <Short t={t} {...size} />
          <Summary t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** A largura do bloco da operação, à direita do gráfico. */
const BLOCK = 112;

/** O preço, a linha dele e o ponto de hoje, ligado ao bloco da operação. */
function PriceLine({ points, right, called }: { points: readonly Point[]; right: number; called: boolean }) {
  const [endX, endY] = points.at(-1)!;
  return (
    <>
      {points.length > 1 && (
        <path
          d={pathOf(points)}
          fill="none"
          strokeLinejoin="round"
          strokeLinecap="round"
          className="stroke-foreground stroke-[2.5]"
        />
      )}
      <Rule from={endX} to={right} y={endY} className="stroke-foreground/60 [stroke-dasharray:2_4]" />
      <SceneDot x={endX} y={endY} r={5.5} className={called ? "fill-destructive" : "fill-foreground"} />
    </>
  );
}

/** A compra com margem: a dívida é o chão, e a parte do jogador é o que o preço ainda está acima dele. */
function Margin({ t, width, height }: ChartProps) {
  const opacity = 1 - settle(t, AT.mirror, 0.3);
  if (opacity <= 0) return null;

  const at =
    (t < AT.more ? glide(t, AT.fall, AT.fallFor) * 6 : 6 + glide(t, AT.more, AT.moreFor) * 2) + glide(t, AT.open, 0.6);
  const price = valueAtIndex(MARGIN_PATH, at);
  const { value, own, share: part } = marginPosition(price);

  const right = width - BLOCK;
  const base = height - 12;
  const y = (amount: number) => base - (amount / 4_300) * (base - 14);
  const x = (index: number) => 8 + (index / 9.4) * (right - 26);
  const debtY = y(DEBT);
  const callY = y(MARGIN_CALL * SIZE);
  const points = pointsTo(MARGIN_PATH, at).map(([index, close]) => [x(index), y(close * SIZE)] as const);
  const [endX, endY] = points.at(-1)!;
  const paid = glide(t, AT.pay + 0.3, 1.1);
  const floorShown = settle(t, AT.debt);
  const lineShown = settle(t, AT.line);
  const called = t >= AT.call;
  const choosing = 1 - settle(t, AT.unanswered, 0.4);

  // O bloco da operação, na mesma escala do gráfico
  const borrowedYet = t >= AT.debt;
  const floor = borrowedYet ? debtY : base;
  const top = y(value);
  const grown = glide(t, AT.own, 0.7);
  const middle = (top + floor) / 2;
  const tall = floor - top > 60;
  const center = right + BLOCK / 2;

  return (
    <g opacity={opacity}>
      <Block
        x={0}
        y={callY}
        width={right - 18}
        height={debtY - callY}
        fill={`url(#${HATCH_ID})`}
        opacity={0.55 * lineShown * (1 - paid)}
      />
      {points.length > 1 && (
        <path d={`${pathOf(points)} L${endX},${debtY} L${points[0]![0]},${debtY} Z`} className="fill-primary/17" />
      )}
      <Block
        x={0}
        y={debtY}
        width={right - 18}
        height={base - debtY}
        radius={4}
        className="fill-muted-foreground/15"
        opacity={floorShown}
      />
      <g opacity={floorShown}>
        <Rule from={0} to={right - 18} y={debtY} className="stroke-secondary-foreground stroke-[1.5]" />
        <SvgText kind="strong" x={8} y={debtY + 21} className="fill-secondary-foreground text-[13px]">
          {`dívida: ${displayMoneyWhole(DEBT)}, não muda`}
        </SvgText>
      </g>
      <g opacity={lineShown}>
        <Rule from={0} to={right - 18} y={callY} className="stroke-destructive stroke-2 [stroke-dasharray:6_4]" />
        <SvgText kind="strong" halo x={4} y={callY + 18} className="fill-destructive text-[13px]">
          {`limite de ${displayPercent(CALL_FLOOR, 0)}: ${displayMoney(MARGIN_CALL)}`}
        </SvgText>
      </g>
      <g opacity={settle(t, AT.own)}>
        <PriceLine points={points} right={right} called={called} />
        <SvgText
          kind="value"
          halo
          textAnchor={endX < 40 ? "start" : "middle"}
          x={Math.min(endX, right - 48)}
          y={endY + (called ? 25 : -13)}
          className="text-sm font-bold"
        >
          {displayMoney(price)}
        </SvgText>
      </g>
      <ScenePill
        x={endX - 4}
        y={endY - 28}
        tone="bad"
        scale={overshoot(t, AT.call) * (1 - settle(t, AT.choose, 0.3)) * kick(t, AT.call)}
      >
        chamada de margem
      </ScenePill>
      {t >= AT.choose && (
        <>
          <ScenePill
            x={endX - 4}
            y={endY - 78}
            tone="plain"
            size={13}
            scale={overshoot(t, AT.choose + 0.6)}
            opacity={choosing}
          >
            vender uma parte
          </ScenePill>
          <ScenePill
            x={endX - 4}
            y={endY - 46}
            tone="plain"
            size={13}
            scale={overshoot(t, AT.choose + 1.2)}
            opacity={choosing}
          >
            ou vender tudo
          </ScenePill>
        </>
      )}
      <ScenePill
        x={right - 24}
        y={endY - 34}
        tone="dark"
        anchor="end"
        scale={overshoot(t, AT.sold) * (1 - settle(t, AT.pay, 0.3))}
      >
        vendida pelo sistema
      </ScenePill>

      <Block
        x={right}
        y={y(VALUE)}
        width={BLOCK}
        height={debtY - y(VALUE)}
        className="fill-none stroke-primary [stroke-dasharray:4_4]"
        opacity={0.8 * settle(t, AT.left)}
      />
      <g opacity={1 - paid} transform={`translate(0,${paid * 60})`}>
        <Block
          x={right}
          y={debtY}
          width={BLOCK}
          height={base - debtY}
          radius={6}
          className="fill-muted-foreground/35"
          opacity={floorShown}
        />
        <g opacity={floorShown}>
          <SvgText kind="strong" textAnchor="middle" x={center} y={(debtY + base) / 2 - 3} className="text-[13px]">
            dívida
          </SvgText>
          <SvgText
            kind="value"
            textAnchor="middle"
            x={center}
            y={(debtY + base) / 2 + 15}
            className="text-[14.5px] font-bold"
          >
            {displayMoneyWhole(DEBT)}
          </SvgText>
        </g>
      </g>
      <ScenePill x={center} y={(debtY + base) / 2} tone="plain" size={13} scale={overshoot(t, AT.pay + 1.2)}>
        dívida paga
      </ScenePill>
      <Block
        x={right}
        y={lerp(floor, top, grown)}
        width={BLOCK}
        height={(floor - top) * grown}
        radius={6}
        className="fill-primary"
        opacity={0.95}
      />
      {borrowedYet ? (
        <>
          <SvgText
            kind="strong"
            textAnchor="middle"
            x={center}
            y={middle + (tall ? -14 : -2)}
            className="fill-primary-foreground text-[13px]"
          >
            sua parte
          </SvgText>
          <SvgText
            kind="value"
            textAnchor="middle"
            x={center}
            y={middle + (tall ? 5 : 15)}
            className="fill-primary-foreground text-[14.5px] font-bold"
          >
            {displayMoneyWhole(own)}
          </SvgText>
          <Bounce
            x={center}
            y={top - 10}
            scale={kick(t, AT.debt + 0.3, AT.said, AT.call)}
            opacity={settle(t, AT.debt + 0.2) * (1 - paid)}
            className={cn("text-[22px] font-bold", part < CALL_FLOOR && "fill-destructive")}
          >
            {share(part)}
          </Bounce>
          <SvgText
            kind="note"
            textAnchor="middle"
            x={center}
            y={y(VALUE) + 18}
            opacity={settle(t, AT.left)}
            className="fill-primary text-[12.5px]"
          >
            {`eram ${displayMoneyWhole(OWN)}`}
          </SvgText>
        </>
      ) : (
        <SvgText
          kind="value"
          textAnchor="middle"
          x={center}
          y={middle + 5}
          opacity={settle(t, AT.own)}
          className="fill-primary-foreground text-[15px] font-bold"
        >
          {displayMoneyWhole(VALUE)}
        </SvgText>
      )}
    </g>
  );
}

/** A venda a descoberto: o preso é o teto, e a parte do jogador é o que o preço ainda está abaixo dele. */
function Short({ t, width, height }: ChartProps) {
  const opacity = settle(t, AT.mirror + 0.25) * (1 - settle(t, AT.sum, 0.3));
  if (opacity <= 0) return null;

  const at = glide(t, AT.rise, AT.riseFor) * 6 + glide(t, AT.rebuy + 0.4, 0.6);
  const price = valueAtIndex(SHORT_PATH, at);
  const { cost, own, share: part } = shortPosition(price);

  const right = width - BLOCK;
  const base = height - 12;
  const y = (amount: number) => base - (amount / 6_400) * (base - 28);
  const x = (index: number) => 8 + (index / 7.6) * (right - 26);
  const lockedY = y(CUT_LOCKED);
  const callY = y(SHORT_CALL * SIZE);
  const points = pointsTo(SHORT_PATH, at).map(([index, close]) => [x(index), y(close * SIZE)] as const);
  const [startX, startY] = points[0]!;
  const [endX, endY] = points.at(-1)!;
  const locked = settle(t, AT.locked);
  const lineShown = settle(t, AT.rise + 3);
  const center = right + BLOCK / 2;
  const middle = (lockedY + endY) / 2;
  const area =
    points.length > 1
      ? pathOf(points)
      : pathOf([
          [startX, startY],
          [startX + 1, startY],
        ]);

  return (
    <g opacity={opacity}>
      <Block
        x={0}
        y={lockedY}
        width={right - 18}
        height={callY - lockedY}
        fill={`url(#${HATCH_ID})`}
        opacity={0.55 * lineShown}
      />
      <g opacity={locked}>
        <Rule from={0} to={right} y={lockedY} className="stroke-secondary-foreground stroke-2" />
        <SvgText kind="strong" x={4} y={lockedY - 8} className="fill-secondary-foreground text-[13px]">
          {`${displayMoneyWhole(CUT_LOCKED)} presos, não mudam`}
        </SvgText>
      </g>
      <path d={`${area} L${endX},${lockedY} L${startX},${lockedY} Z`} className="fill-primary/17" opacity={locked} />
      <g opacity={lineShown}>
        <Rule from={0} to={right - 18} y={callY} className="stroke-destructive stroke-2 [stroke-dasharray:6_4]" />
        <SvgText kind="strong" halo x={4} y={callY - 8} className="fill-destructive text-[13px]">
          {`limite de ${displayPercent(CALL_FLOOR, 0)}: ${displayMoney(SHORT_CALL)}`}
        </SvgText>
      </g>
      <PriceLine points={points} right={right} called={t >= AT.shortCall} />
      <SvgText
        kind="value"
        halo
        textAnchor={endX < 40 ? "start" : "middle"}
        x={endX}
        y={endY + 24}
        className="text-sm font-bold"
      >
        {displayMoney(price)}
      </SvgText>
      <ScenePill
        x={right - 24}
        y={endY + 50}
        tone="bad"
        anchor="end"
        scale={overshoot(t, AT.shortCall) * (1 - settle(t, AT.rebuy, 0.3))}
      >
        chamada de margem
      </ScenePill>
      <ScenePill x={right - 24} y={endY + 50} tone="dark" anchor="end" scale={overshoot(t, AT.rebuy + 1)}>
        recomprada pelo sistema
      </ScenePill>

      <Block x={right} y={endY} width={BLOCK} height={base - endY} radius={6} className="fill-muted-foreground/35" />
      <SvgText kind="strong" textAnchor="middle" x={center} y={(endY + base) / 2 - 3} className="text-[13px]">
        para recomprar
      </SvgText>
      <SvgText
        kind="value"
        textAnchor="middle"
        x={center}
        y={(endY + base) / 2 + 15}
        className="text-[14.5px] font-bold"
      >
        {displayMoneyWhole(cost)}
      </SvgText>
      <Block
        x={right}
        y={lerp(endY, lockedY, locked)}
        width={BLOCK}
        height={(endY - lockedY) * locked}
        radius={6}
        className="fill-primary"
        opacity={0.95}
      />
      <g opacity={locked}>
        <SvgText
          kind="strong"
          textAnchor="middle"
          x={center}
          y={middle - 3}
          className="fill-primary-foreground text-[13px]"
        >
          sua parte
        </SvgText>
        <SvgText
          kind="value"
          textAnchor="middle"
          x={center}
          y={middle + 15}
          className="fill-primary-foreground text-[14.5px] font-bold"
        >
          {displayMoneyWhole(own)}
        </SvgText>
        <Bounce
          x={center}
          y={lockedY - 8}
          scale={kick(t, AT.shortCall)}
          className={cn("text-xl font-bold", part < CALL_FLOOR && "fill-destructive")}
        >
          {share(part)}
        </Bounce>
      </g>
    </g>
  );
}

const CARDS = [
  {
    name: "Comprado com margem",
    call: MARGIN_CALL,
    word: "queda de",
    move: CALL_MOVE.margin,
    left: MARGIN_LEFT,
    up: false,
  },
  {
    name: "Vendido a descoberto",
    call: SHORT_CALL,
    word: "alta de",
    move: CALL_MOVE.short,
    left: SHORT_LEFT,
    up: true,
  },
] as const;

/** Os dois lados lado a lado: quanto o preço anda até a chamada e o que sobra sem agir. */
function Summary({ t, width, height }: ChartProps) {
  const opacity = settle(t, AT.sum + 0.25);
  if (opacity <= 0) return null;

  const gap = 18;
  const card = (width - gap) / 2;
  const tall = Math.min(height - 8, 330);
  const top = (height - tall) / 2;
  const middle = top + 44 + (tall - 130) / 2;
  const y = (price: number) => middle - ((price - PRICE) / 13) * ((tall - 150) / 2);

  return (
    <g opacity={opacity}>
      {CARDS.map(({ name, call, word, move, left, up }, index) => {
        const x = index * (card + gap);
        const at = AT.sum + 0.5 + index * 1.6;
        const column = x + card * 0.3;
        const tip = lerp(y(PRICE), y(call), glide(t, at, 1));
        const between = (y(PRICE) + y(call)) / 2;
        return (
          <g key={name}>
            <Block x={x} y={top} width={card} height={tall} radius={10} className="fill-card stroke-border" />
            <SvgText kind="strong" textAnchor="middle" x={x + card / 2} y={top + 28} className="text-[14.5px]">
              {name}
            </SvgText>
            <Rule
              from={x + 16}
              to={x + card - 16}
              y={y(PRICE)}
              className="stroke-muted-foreground stroke-[1.5] [stroke-dasharray:3_4]"
            />
            <SvgText textAnchor="end" x={x + card - 16} y={y(PRICE) + (up ? 17 : -7)} className="text-[12.5px]">
              {displayMoney(PRICE)}
            </SvgText>
            <Block
              x={column - 13}
              y={Math.min(y(PRICE), tip)}
              width={26}
              height={Math.abs(tip - y(PRICE))}
              radius={3}
              className="fill-destructive"
              opacity={0.85}
            />
            <g opacity={settle(t, at + 0.8)}>
              <SvgText kind="note" x={column + 26} y={up ? y(PRICE) - 33 : between - 2} className="text-[13px]">
                {word}
              </SvgText>
              <SvgText
                kind="value"
                x={column + 26}
                y={up ? y(PRICE) - 10 : between + 22}
                className="fill-destructive text-[22px] font-bold"
              >
                {displayPercent(move, 1)}
              </SvgText>
              <SvgText kind="strong" x={column - 13} y={y(call) + (up ? -14 : 20)} className="text-[12.5px]">
                {`chamada a ${displayMoney(call)}`}
              </SvgText>
            </g>
            <Rule from={x + 16} to={x + card - 16} y={top + tall - 58} />
            <g opacity={settle(t, AT.sum + 3.8)}>
              <SvgText kind="note" textAnchor="middle" x={x + card / 2} y={top + tall - 34} className="text-[13px]">
                sem agir, sobram
              </SvgText>
              <SvgText
                kind="value"
                textAnchor="middle"
                x={x + card / 2}
                y={top + tall - 12}
                className="text-[15px] font-bold"
              >
                {`${displayMoneyWhole(left)} de ${displayMoneyWhole(OWN)}`}
              </SvgText>
            </g>
          </g>
        );
      })}
    </g>
  );
}
