import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, pointsTo, type Point } from "../figure/plot";
import { SceneDot, ScenePill } from "../figure/scene-chart";
import { glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import {
  CALL_MOVE,
  TRIO_AGAINST,
  TRIO_EXAMPLE,
  TRIO_EXITS,
  TRIO_TIMELINE,
  trioCosts,
  trioMoney,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";
import { STAGE_MARGIN_RATE, STAGE_SHORT_RENTAL_RATE } from "../stage/stage-leverage";

const { own: OWN, moved: MOVED } = TRIO_EXAMPLE;
const COSTS = trioCosts({ marginRate: STAGE_MARGIN_RATE, rentalRate: STAGE_SHORT_RENTAL_RATE });
/** O que 1% de preço contra tira em reais e em fração do dinheiro do jogador. */
const PER_PERCENT = MOVED / 100;
const WORST = Math.max(...TRIO_AGAINST);
const LAST = TRIO_AGAINST.at(-1)!;

/** Os instantes da cena, em segundos. */
const AT = {
  born: 0.4,
  twice: 4.2,
  loan: 9,
  margin: 13,
  short: 17,
  fall: 22,
  fallFor: 4,
  shortCall: 26.2,
  shortOut: 29.4,
  more: 33.5,
  moreFor: 3.4,
  marginCall: 37,
  marginOut: 40,
  last: 44.4,
  lastFor: 2.4,
  low: 47,
  back: 50,
  backFor: 4.4,
  up: 54.6,
  caveat: 57.4,
  sum: 61.6,
} as const;

/** O que cada jeito cobra, de quem vem o dinheiro e quando a corretora fecha a operação. */
const WAYS = [
  {
    key: "loan",
    name: "Empréstimo",
    from: `${OWN / 1_000} mil do banco`,
    cost: [`parcela de ${displayMoneyWhole(COSTS.installment)}`, "por mês"],
    at: AT.loan,
    who: "Você decide",
    stroke: "stroke-foreground",
    ink: "fill-foreground",
    close: null,
  },
  {
    key: "margin",
    name: "Margem",
    from: `${(MOVED - OWN) / 1_000} mil da corretora`,
    cost: [`juro de ${displayMoneyWhole(COSTS.interest)}`, "por pregão"],
    at: AT.margin,
    who: "A chamada decide",
    stroke: "stroke-warning",
    ink: "fill-warning",
    close: { ...TRIO_EXITS.margin, call: AT.marginCall, out: AT.marginOut, move: CALL_MOVE.margin, done: "vendida" },
  },
  {
    key: "short",
    name: "Descoberto",
    from: `vende ${MOVED / 1_000} mil alugados`,
    cost: [`aluguel de ${displayMoneyWhole(COSTS.rent)}`, "por pregão", "e os proventos"],
    at: AT.short,
    who: "A chamada decide",
    stroke: "stroke-split",
    ink: "fill-split",
    close: { ...TRIO_EXITS.short, call: AT.shortCall, out: AT.shortOut, move: CALL_MOVE.short, done: "recomprada" },
  },
] as const;

const LINES: NarrationLines = [
  [0, `Nos três, ${displayMoneyWhole(OWN)} seus movem ${displayMoneyWhole(MOVED)} em ações.`],
  [AT.twice, `Cada 1% que o preço anda contra você tira ${displayPercent(PER_PERCENT / OWN, 0)} do seu dinheiro.`],
  [AT.loan, "O empréstimo cobra uma **parcela por mês**, até o fim."],
  [AT.margin, "A margem cobra **juro a cada pregão**, enquanto estiver aberta."],
  [AT.short, "O descoberto cobra **aluguel**, e os proventos que a ação pagar."],
  [AT.fall, "O preço anda contra você, igual nos três."],
  [AT.shortCall, `${TRIO_AGAINST[TRIO_EXITS.short.at]}% contra: o **descoberto** é o primeiro a receber a chamada.`],
  [
    AT.shortOut,
    `Sem agir, o sistema recompra na abertura. Sobram ${displayMoneyWhole(trioMoney(TRIO_EXITS.short.against))}.`,
  ],
  [AT.more, "O preço continua contra você."],
  [AT.marginCall, `${TRIO_AGAINST[TRIO_EXITS.margin.at]}% contra: agora a chamada é da **margem**.`],
  [
    AT.marginOut,
    `Sem agir, o sistema vende na abertura. Sobram ${displayMoneyWhole(trioMoney(TRIO_EXITS.margin.against))}.`,
  ],
  [AT.last, "O **empréstimo** continua. Ninguém vende por você."],
  [AT.low, `Na pior hora, os seus ${displayMoneyWhole(OWN)} viraram ${displayMoneyWhole(trioMoney(WORST))}.`],
  [AT.back, "O preço volta. Quem saiu antes não volta junto."],
  [AT.up, `Você ainda está dentro: ${displayMoneyWhole(trioMoney(LAST))}.`],
  [AT.caveat, "Mas o preço pode não voltar. O empréstimo só deixa a decisão com você."],
  [AT.sum, "A perda se multiplica igual. O que muda é quem decide a hora de sair."],
];

/** O mesmo movimento de preço em três pistas: empréstimo, compra com margem e venda a descoberto. */
export default function LoanMarginOrShortIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = TRIO_TIMELINE[beat] ?? TRIO_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Empréstimo, margem e venda a descoberto com o mesmo movimento de preço: o custo, a chamada e o dinheiro que sobra"
    >
      {(size) => <Lanes t={t} {...size} />}
    </Narrated>
  );
}

/** Largura do nome e do custo, à esquerda, e do dinheiro, à direita de cada pista. */
const NAMES = 158;
const MONEY = 126;
const GAP = 10;
/** O ponto de `TRIO_AGAINST` em que a cena acaba e o do pior preço. */
const END = TRIO_AGAINST.length - 1;
const BOTTOM = TRIO_AGAINST.findIndex((against) => against === WORST);

/** Até onde o preço já andou, em posições de `TRIO_AGAINST`. */
function reachedAt(t: number) {
  const legs = [
    [AT.fall, AT.fallFor, 0, TRIO_EXITS.short.at],
    [AT.more, AT.moreFor, TRIO_EXITS.short.at, TRIO_EXITS.margin.at],
    [AT.last, AT.lastFor, TRIO_EXITS.margin.at, BOTTOM],
    [AT.back, AT.backFor, BOTTOM, END],
  ] as const;
  let reached = 0;
  for (const [start, duration, from, to] of legs) if (t >= start) reached = lerp(from, to, glide(t, start, duration));
  return reached;
}

function Lanes({ t, width, height }: { t: number; width: number; height: number }) {
  const reached = reachedAt(t);
  const summed = settle(t, AT.sum);
  const lane = (height - 20 - GAP * 2) / 3;
  const left = NAMES + 8;
  const chart = width - NAMES - MONEY - 24;
  const money = width - MONEY - 4;
  const unit = (MONEY - 10) / 11_000;

  return (
    <>
      {WAYS.map((way, index) => {
        const top = index * (lane + GAP);
        const rises = way.key === "short";
        const close = way.close;
        const out = close !== null && t >= close.out;
        const called = close !== null && t >= close.call;
        // Quem é fechado para na chamada e anda até a abertura seguinte
        const closing = close ? glide(t, close.out, 0.6) : 0;
        const points: Point[] = pointsTo(TRIO_AGAINST, close && out ? Math.min(reached, close.at) : reached);
        if (close && closing > 0) {
          points.push([close.at + closing * 0.35, lerp(TRIO_AGAINST[close.at], close.against, closing)]);
        }
        const against = points.at(-1)![1];
        const remaining = trioMoney(against);
        // No descoberto o que joga contra é a alta, que sobe na pista; nos outros é a queda, que desce
        const y = (value: number) => {
          const up = rises ? value : -value;
          const [low, high] = rises ? [-8, 38] : [-38, 8];
          return top + 12 + ((high - up) / (high - low)) * (lane - 24);
        };
        const x = (position: number) => left + (position / END) * chart;
        const line = points.map(([position, value]) => [x(position), y(value)] as const);
        const [endX, endY] = line.at(-1)!;
        const callY = close ? y(close.move * 100) : 0;
        const pillY = top + lane - 18;

        return (
          <g key={way.key} opacity={settle(t, AT.born + index * 0.5)}>
            <Block x={0} y={top} width={width} height={lane} radius={10} className="fill-card stroke-border" />
            <SvgText kind="strong" x={12} y={top + 25} className={cn("text-[15px]", way.ink)}>
              {way.name}
            </SvgText>
            <SvgText kind="note" x={12} y={top + 45} className="text-[12.5px]">
              {way.from}
            </SvgText>
            <g opacity={settle(t, way.at)}>
              {way.cost.map((text, row) => (
                <SvgText key={text} kind="label" x={12} y={top + 66 + row * 17} className="fill-foreground text-[13px]">
                  {text}
                </SvgText>
              ))}
            </g>
            <Rule from={left} to={left + chart} y={y(0)} />
            <SvgText kind="note" x={left + 12} y={y(0) + (rises ? 16 : -6)}>
              preço da ação
            </SvgText>
            <ScenePill
              x={left + chart / 2}
              y={top + lane / 2 + (rises ? -8 : 8)}
              tone="bad"
              scale={overshoot(t, AT.twice + 0.4 + index * 0.5) * (1 - settle(t, AT.loan - 0.4, 0.3))}
            >
              {`${rises ? "+" : "−"}1% no preço = −${displayMoneyWhole(PER_PERCENT)} = −${displayPercent(PER_PERCENT / OWN, 0)}`}
            </ScenePill>
            {close && (
              <g opacity={settle(t, AT.fall)}>
                <Rule from={left} to={left + chart} y={callY} className="stroke-destructive [stroke-dasharray:5_4]" />
                <SvgText
                  textAnchor="end"
                  x={left + chart}
                  y={callY + (rises ? -6 : 15)}
                  className="fill-destructive font-sans"
                >
                  chamada
                </SvgText>
              </g>
            )}
            {line.length > 1 && (
              <path
                d={pathOf(line)}
                fill="none"
                strokeLinejoin="round"
                strokeLinecap="round"
                opacity={!out || summed > 0 ? 1 : 0.55}
                className={cn("stroke-[2.5]", way.stroke)}
              />
            )}
            <SceneDot
              x={endX}
              y={endY}
              r={5.5}
              scale={close ? kick(t, close.call) : 1}
              className={out ? "fill-destructive" : way.ink}
            />
            <SvgText kind="note" x={money} y={top + 24} className="text-[12.5px]">
              seu dinheiro
            </SvgText>
            <Bounce
              x={money}
              y={top + 46}
              anchor="start"
              scale={close && out ? kick(t, close.out) : kick(t, AT.low, AT.up)}
              className="text-lg font-bold"
            >
              {displayMoneyWhole(remaining)}
            </Bounce>
            <Block x={money} y={top + 56} width={OWN * unit} height={12} className="fill-primary/13" />
            <Block
              x={money}
              y={top + 56}
              width={remaining * unit}
              height={12}
              className="fill-primary"
              opacity={0.95}
            />
            {summed > 0 ? (
              <ScenePill
                x={money}
                y={pillY}
                anchor="start"
                tone={close ? "bad" : "info"}
                scale={overshoot(t, AT.sum + 0.4 + index * 0.7)}
              >
                {way.who}
              </ScenePill>
            ) : (
              close &&
              called && (
                <ScenePill
                  x={money}
                  y={pillY}
                  anchor="start"
                  tone={out ? "dark" : "bad"}
                  scale={overshoot(t, out ? close.out + 0.3 : close.call)}
                >
                  {out ? close.done : "chamada"}
                </ScenePill>
              )
            )}
          </g>
        );
      })}
      <SvgText kind="note" textAnchor="end" x={width} y={height - 2} opacity={settle(t, AT.fall)}>
        sem contar juro, aluguel nem parcela
      </SvgText>
    </>
  );
}
