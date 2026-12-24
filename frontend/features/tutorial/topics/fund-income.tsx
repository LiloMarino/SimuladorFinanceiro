import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf } from "../figure/plot";
import { PriceGrid, SceneDot, ScenePill } from "../figure/scene-chart";
import {
  during,
  glide,
  kick,
  lerp,
  linear,
  lineScale,
  overshoot,
  sceneMoney,
  settle,
  type PriceScale,
} from "../figure/scene-math";
import { Block, Bounce } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { FUND_INCOME_TIMELINE } from "../lib/concept-examples";
import { FUND_INCOME, fundIncomeExample } from "../lib/fund-examples";
import type { IllustrationProps } from "../lib/topics";

const { profit, quotas, payoutRate, after } = FUND_INCOME;
const {
  start,
  end,
  perQuota,
  payout,
  top,
  afterPayment,
  before,
  received,
  totalReceived,
  priceGain,
  totalGain,
  incomeReturn,
  priceReturn,
  totalReturn,
} = fundIncomeExample();

const PROFIT = displayMoneyWhole(profit);
const QUOTAS = displayNumber(quotas, 0);
const PER_QUOTA = sceneMoney(perQuota);
const PAYOUT = sceneMoney(payout);
const PAYOUT_RATE = displayPercent(payoutRate, 0);
const TOP = sceneMoney(top);
const AFTER_PAYMENT = sceneMoney(afterPayment);
const RECEIVED = sceneMoney(totalReceived);
const GAIN = sceneMoney(priceGain);
const TOTAL = sceneMoney(totalGain);
const ADDITION = `${displayNumber(totalReceived, 0)} + ${displayNumber(priceGain, 0)}`;
const POCKETS = `${displayNumber(afterPayment)} + ${displayNumber(payout)} = ${TOP}`;

/** Os instantes da cena, em segundos. */
const AT = {
  column: 0.3,
  profit: 2.8,
  split: 6,
  up: 9.6,
  pay: 13.4,
  amount: 17,
  move: 20.4,
  sum: 24,
  market: 28.6,
  follow: 31.8,
  stray: 35.4,
  year: 40.4,
  run: 42.4,
  got: 50.4,
  grew: 53,
  total: 57,
  share: 60.4,
  half: 63.8,
} as const;
/** Quanto tempo os onze meses restantes levam para correr. */
const RUN_DURATION = 7;

const LINES: NarrationLines = [
  [0, `A cota da gestora vale **${sceneMoney(start)}** no começo de janeiro.`],
  [AT.profit, `No mês, a gestora lucra **${PROFIT}**: dividendos, juros e vendas com ganho.`],
  [AT.split, `São ${QUOTAS} cotas: ${displayNumber(profit, 0)} ÷ ${QUOTAS} = **${PER_QUOTA}** de lucro para cada uma.`],
  [AT.up, `O lucro entra na cota, que vai a **${TOP}**.`],
  [AT.pay, `O gestor decide distribuir **${PAYOUT_RATE}** desse lucro.`],
  [AT.amount, `${PAYOUT_RATE} de ${PER_QUOTA} dá **${PAYOUT}** por cota. É o **rendimento**.`],
  [AT.move, `O dinheiro sai da cota e cai no seu caixa. A cota fica em **${AFTER_PAYMENT}**.`],
  [AT.sum, `${displayNumber(afterPayment)} + ${displayNumber(payout)} = **${TOP}**. Mudou de bolso, e não de tamanho.`],
  [AT.market, "E o preço no mercado? Quem compra depois já não recebe esse rendimento."],
  [AT.follow, `Por isso o preço tende a cair os mesmos ${PAYOUT}.`],
  [AT.stray, "Tende: ele pode cair mais ou menos, porque o ágio e o deságio continuam valendo."],
  [AT.year, "Isso se repete a cada mês com lucro. Veja o ano inteiro."],
  [AT.run, "A cota sobe com o lucro, desce quando paga, e o seu caixa vai enchendo."],
  [AT.got, `Em um ano, você recebeu **${RECEIVED}** em rendimentos…`],
  [AT.grew, `…e a cota subiu **${GAIN}**: foi de ${sceneMoney(start)} a ${sceneMoney(end)}.`],
  [AT.total, `O **retorno total** soma os dois: ${ADDITION} = **${TOTAL}** por cota.`],
  [AT.share, `${TOTAL} sobre os ${sceneMoney(start)} do começo: **${displayPercent(totalReturn, 0)}** no ano.`],
  [
    AT.half,
    `Quem olha só o rendimento vê ${displayPercent(incomeReturn, 0)}. Quem olha só a cota vê ${displayPercent(priceReturn, 0)}.`,
  ],
];

/** A parte do mês em que a cota sobe; o resto é o dia do pagamento. */
const RISE = 0.975;

/** A cota no instante `at` do ano, em meses: sobe até o fim do mês e desce no pagamento. */
function quotaAt(at: number) {
  if (at >= 12) return end;
  const month = Math.min(11, Math.floor(at));
  return lerp(after[month]!, before[month]!, glide(at - month, 0, RISE));
}

/** O caminho da cota até o instante `at`, com o degrau de cada pagamento. */
function quotaPoints(at: number) {
  const points: (readonly [number, number])[] = [[0, start]];
  for (let month = 0; month < 12 && month < at; month++) {
    for (let step = 1; step <= 20; step++) {
      const instant = month + (step / 20) * RISE;
      if (instant > at) break;
      points.push([instant, quotaAt(instant)]);
    }
    if (at >= month + 1) points.push([month + RISE, before[month]!], [month + 1, after[month + 1]!]);
    else points.push([at, quotaAt(at)]);
  }
  return points;
}

/** Um mês em que o lucro entra na cota e sai como rendimento e, depois, o ano inteiro de pagamentos. */
export default function FundIncomeIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_INCOME_TIMELINE[beat] ?? FUND_INCOME_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="O lucro do mês entrando na cota, o rendimento saindo dela para o caixa, o preço no mercado e o ano inteiro somado no retorno total"
    >
      {({ width, height }) => {
        const month = 1 - settle(t, AT.year, 0.4);
        const year = settle(t, AT.year + 0.4);
        return (
          <>
            {month > 0 ? (
              <g opacity={month}>
                <ProfitSum t={t} />
                <Pockets t={t} width={width} height={height} />
                <Market t={t} width={width} height={height} />
              </g>
            ) : null}
            {year > 0 ? (
              <g opacity={year}>
                <Year t={t} width={width} height={height} />
                <TotalReturn t={t} width={width} height={height} />
              </g>
            ) : null}
          </>
        );
      }}
    </Narrated>
  );
}

type SizeProps = { t: number; width: number; height: number };

/** A conta do mês no topo: o lucro por cota e, depois, quanto dele vira rendimento. */
function ProfitSum({ t }: { t: number }) {
  return (
    <>
      <g opacity={settle(t, AT.profit) * (1 - settle(t, AT.pay, 0.3))}>
        <SvgText kind="value" x={0} y={18} className="fill-primary text-lg font-bold">
          {PROFIT}
        </SvgText>
        <g opacity={settle(t, AT.split)}>
          <SvgText kind="value" x={108} y={18} className="text-base font-medium">
            {`÷ ${QUOTAS} cotas =`}
          </SvgText>
          <SvgText kind="value" x={278} y={18} className="fill-primary text-lg font-bold">
            {`${PER_QUOTA} por cota`}
          </SvgText>
        </g>
      </g>
      <g opacity={during(t, AT.pay, AT.market, 0.4)}>
        <SvgText kind="value" x={0} y={18} className="fill-primary text-lg font-bold">
          {PER_QUOTA}
        </SvgText>
        <SvgText kind="value" x={56} y={18} className="text-base font-medium">
          {`× ${PAYOUT_RATE} =`}
        </SvgText>
        <SvgText kind="value" x={136} y={18} opacity={settle(t, AT.amount)} className="fill-success text-lg font-bold">
          {`${PAYOUT} de rendimento`}
        </SvgText>
      </g>
    </>
  );
}

const COLUMN = 124;

/** A régua das colunas do mês: a base fica cortada, e cada real da cota tem a mesma altura nas três. */
function monthLayout(width: number, height: number) {
  const base = height - 44;
  const unit = (base - 70) / 3.9;
  return {
    base,
    unit,
    y: (value: number) => base - (value - 98.6) * unit,
    columns: [14, (width - COLUMN) / 2 + 6, width - COLUMN - 6] as const,
  };
}

/** O corte que avisa que a coluna não começa no zero. */
function Tear({ x, y }: { x: number; y: number }) {
  const teeth = Array.from({ length: 8 }, (_, i) => `${(COLUMN + 10) / 8},${i % 2 ? 9 : -9}`);
  return <path d={`M${x - 5},${y + 7}l${teeth.join("l")}`} strokeWidth={7} className="fill-none stroke-background" />;
}

function ColumnTitle({ x, height, children }: { x: number; height: number; children: string }) {
  return (
    <SvgText kind="strong" textAnchor="middle" x={x + COLUMN / 2} y={height - 20} className="text-[14.5px] font-bold">
      {children}
    </SvgText>
  );
}

/** A cota que cresce com o lucro e a fatia que sai dela e anda até o caixa. */
function Pockets({ t, width, height }: SizeProps) {
  const { base, unit, y, columns } = monthLayout(width, height);
  const [x, cash] = columns;
  const grown = glide(t, AT.up, 0.9);
  const moved = glide(t, AT.move, 1.4);
  const cut = glide(t, AT.amount + 0.3, 0.7);
  const kept = (afterPayment - start) * unit;
  const slice = payout * unit;
  const sliceX = lerp(x, cash, moved);
  const sliceY = lerp(y(top), base - slice, moved);

  return (
    <>
      <Block
        x={x}
        y={y(start)}
        width={COLUMN}
        height={base - y(start)}
        radius={3}
        className="fill-primary"
        opacity={settle(t, AT.column)}
      />
      <Tear x={x} y={base - 26} />
      <SvgText
        kind="value"
        textAnchor="middle"
        x={x + COLUMN / 2}
        y={(y(start) + base) / 2 - 4}
        className="fill-primary-foreground text-[17px] font-bold"
      >
        {sceneMoney(start)}
      </SvgText>
      <Block
        x={x}
        y={y(start) - kept * grown}
        width={COLUMN}
        height={kept * grown}
        radius={1}
        className="fill-primary"
      />
      {grown > 0 ? (
        <>
          <Block
            x={sliceX}
            y={lerp(y(start) - kept, sliceY, moved > 0 ? 1 : grown)}
            width={COLUMN}
            height={slice * grown}
            radius={3}
            className={cut > 0.5 ? "fill-success" : "fill-primary/60"}
          />
          <SvgText
            kind="value"
            textAnchor="middle"
            x={sliceX + COLUMN / 2}
            y={sliceY + slice / 2 + 6}
            opacity={grown}
            className="fill-primary-foreground text-[17px] font-bold"
          >
            {cut > 0.5 ? PAYOUT : `+${PER_QUOTA}`}
          </SvgText>
        </>
      ) : null}

      <ColumnTitle x={x} height={height}>
        A cota
      </ColumnTitle>
      <g opacity={settle(t, AT.pay)}>
        <ColumnTitle x={cash} height={height}>
          Seu caixa
        </ColumnTitle>
        <line x1={cash} x2={cash + COLUMN} y1={base} y2={base} strokeWidth={2} className="stroke-input" />
      </g>
      <ScenePill
        x={x + COLUMN / 2}
        y={(moved > 0 ? y(afterPayment) : lerp(y(start), y(top), grown)) - 20}
        tone="info"
        size={15}
        scale={moved > 0 ? overshoot(t, AT.move + 1.2) : 1}
      >
        {moved > 0 ? AFTER_PAYMENT : grown > 0.9 ? TOP : sceneMoney(start)}
      </ScenePill>
      <SvgText
        kind="value"
        textAnchor="middle"
        x={(x + cash + COLUMN) / 2}
        y={52}
        opacity={during(t, AT.sum, AT.market, 0.4)}
        className="text-[17px] font-bold"
      >
        {POCKETS}
      </SvgText>
    </>
  );
}

/** O preço no mercado cai perto do rendimento pago, e continua oscilando em torno dali. */
function Market({ t, width, height }: SizeProps) {
  const visible = settle(t, AT.market);
  if (visible <= 0) return null;
  const { base, y, columns } = monthLayout(width, height);
  const x = columns[2];
  const followed = glide(t, AT.follow, 1.1);
  const stray = t > AT.stray ? 0.55 * Math.sin((t - AT.stray) * 2.1) * (1 - 0.35 * linear(t, AT.stray, 4)) : 0;
  const price = lerp(top, afterPayment, followed) + stray;

  return (
    <g opacity={visible}>
      <ColumnTitle x={x} height={height}>
        Preço no mercado
      </ColumnTitle>
      <Block x={x} y={y(price)} width={COLUMN} height={base - y(price)} radius={3} className="fill-split-soft" />
      <Tear x={x} y={base - 26} />
      <line x1={x} x2={x + COLUMN} y1={y(price)} y2={y(price)} strokeWidth={4} className="stroke-split" />
      <line
        x1={x - 6}
        x2={x + COLUMN + 6}
        y1={y(top)}
        y2={y(top)}
        strokeWidth={1.5}
        strokeDasharray="5 4"
        opacity={0.5}
        className="stroke-foreground"
      />
      <SvgText kind="note" textAnchor="middle" x={x + COLUMN / 2} y={y(top) - 9} className="text-[12.5px] font-medium">
        {`antes: ${TOP}`}
      </SvgText>
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={x + COLUMN / 2}
        y={y(101.2) + 5}
        opacity={followed}
        className="fill-split text-[13.5px] font-bold"
      >
        {t > AT.stray ? `perto de −${PAYOUT}` : `−${PAYOUT}`}
      </SvgText>
    </g>
  );
}

const MONTH_LABELS = [
  { label: "jan", at: 0 },
  { label: "abr", at: 3 },
  { label: "jul", at: 6 },
  { label: "out", at: 9 },
  { label: "dez", at: 12 },
] as const;

/** A linha fechada entre o caminho de cima e o de baixo, em coordenadas do gráfico. */
function areaOf(
  scale: PriceScale,
  above: readonly (readonly [number, number])[],
  below: readonly (readonly [number, number])[],
) {
  const points = [...above, ...[...below].reverse()].map(([at, value]) => [scale.x(at), scale.y(value)] as const);
  return `${pathOf(points)} Z`;
}

/** A cota ao longo do ano e, acima dela, a cota somada ao que já caiu no caixa. */
function Year({ t, width, height }: SizeProps) {
  const scale = lineScale({ x: 58, y: 26, w: width - 140, h: height - 118, top: 115, bottom: 96, n: 12 });
  const base = scale.box.y + scale.box.h;
  const month = 1 + linear(t, AT.run, RUN_DURATION) * 11;
  const quota = quotaPoints(month);
  const total = quota.map(([at, value]) => [at, value + received[Math.min(12, Math.floor(at + 0.001))]!] as const);
  const line = (points: typeof quota) => pathOf(points.map(([at, value]) => [scale.x(at), scale.y(value)] as const));
  const bracket = scale.box.x + scale.box.w + 12;

  return (
    <>
      <PriceGrid scale={scale} ticks={[100, 105, 110]} />
      {MONTH_LABELS.map(({ label, at }) => (
        <SvgText
          key={label}
          kind="note"
          textAnchor={at === 0 ? "start" : at === 12 ? "end" : "middle"}
          x={scale.x(at)}
          y={base + 17}
          className="font-medium"
        >
          {label}
        </SvgText>
      ))}
      <path
        d={`${line(quota)} L${scale.x(month)},${base} L${scale.x(0)},${base} Z`}
        opacity={0.16}
        className="fill-primary"
      />
      <path d={areaOf(scale, total, quota)} opacity={0.32} className="fill-success" />
      <path d={line(total)} strokeWidth={3} strokeLinejoin="round" className="fill-none stroke-success" />
      <path d={line(quota)} strokeWidth={3} strokeLinejoin="round" className="fill-none stroke-primary" />
      <SceneDot x={scale.x(month)} y={scale.y(quota.at(-1)![1])} r={5} className="fill-primary" />
      <SceneDot x={scale.x(month)} y={scale.y(total.at(-1)![1])} r={5} className="fill-success" />
      <SvgText kind="strong" x={scale.x(1.2)} y={scale.y(97.4)} className="fill-primary text-sm font-bold">
        a cota
      </SvgText>
      <SvgText
        kind="strong"
        x={scale.x(0.2)}
        y={scale.y(111.6)}
        opacity={linear(t, AT.run + 2, 1)}
        className="fill-success text-sm font-bold"
      >
        a cota mais o que ela pagou
      </SvgText>

      <Bracket
        x={bracket}
        from={scale.y(end + 0.05)}
        to={scale.y(end + totalReceived)}
        label={scale.y(end + totalReceived / 2)}
        tone={{ line: "stroke-success", text: "fill-success" }}
        visible={settle(t, AT.got)}
        scale={kick(t, AT.got + 0.1)}
      >
        {RECEIVED}
      </Bracket>
      <Bracket
        x={bracket}
        from={scale.y(start)}
        to={scale.y(end - 0.05)}
        label={scale.y(start + priceGain / 2)}
        tone={{ line: "stroke-primary", text: "fill-primary" }}
        visible={settle(t, AT.grew)}
        scale={kick(t, AT.grew + 0.1)}
      >
        {GAIN}
      </Bracket>
    </>
  );
}

/** A chave à direita do gráfico que mede um pedaço do ganho. */
function Bracket({
  x,
  from,
  to,
  label,
  tone,
  visible,
  scale,
  children,
}: {
  x: number;
  from: number;
  to: number;
  label: number;
  tone: { line: string; text: string };
  visible: number;
  scale: number;
  children: string;
}) {
  return (
    <g opacity={visible}>
      <path d={`M${x},${from} h7 V${to} h-7`} strokeWidth={2.5} className={cn("fill-none", tone.line)} />
      <Bounce x={x + 14} y={label + 6} scale={scale} anchor="start" className={cn("text-lg font-bold", tone.text)}>
        {children}
      </Bounce>
    </g>
  );
}

/** A soma do fecho, embaixo do gráfico. */
function TotalReturn({ t, width, height }: SizeProps) {
  const y = height - 34;
  return (
    <>
      <g opacity={settle(t, AT.total)}>
        <SvgText kind="value" x={0} y={y} className="fill-success text-[21px] font-bold">
          {RECEIVED}
        </SvgText>
        <SvgText kind="strong" x={62} y={y} className="text-[19px]">
          +
        </SvgText>
        <SvgText kind="value" x={84} y={y} className="fill-primary text-[21px] font-bold">
          {GAIN}
        </SvgText>
        <SvgText kind="strong" x={146} y={y} className="text-[19px]">
          =
        </SvgText>
        <SvgText kind="value" x={168} y={y} className="text-[23px] font-bold">
          {TOTAL}
        </SvgText>
      </g>
      <SvgText
        kind="value"
        textAnchor="end"
        x={width}
        y={y}
        opacity={settle(t, AT.share)}
        className="text-[23px] font-bold"
      >
        {`${displayNumber(totalGain, 0)} ÷ ${displayNumber(start, 0)} = ${displayPercent(totalReturn, 0)}`}
      </SvgText>
      <g opacity={settle(t, AT.half)}>
        <SvgText kind="strong" x={0} y={y + 25} className="fill-success text-sm">
          {`só o rendimento: ${displayPercent(incomeReturn, 0)}`}
        </SvgText>
        <SvgText kind="strong" textAnchor="end" x={width} y={y + 25} className="fill-primary text-sm">
          {`só a cota: ${displayPercent(priceReturn, 0)}`}
        </SvgText>
      </g>
    </>
  );
}
