import { Lock, LockOpen } from "lucide-react";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { CHAR_WIDTH, glide, lerp, linear, settle, track } from "../figure/scene-math";
import { Block, Coin, Hatch, Plate, Pulse, SessionStrip } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import {
  cdbValue,
  LIQUIDITY,
  LIQUIDITY_TIMELINE,
  lockedAdvantage,
  overdraftCost,
  overdraftMonthlyRate,
  shortLoanCost,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { start, cdi, daily, locked, months, needMonth, need, loanTerm } = LIQUIDITY;
const ADVANTAGE = lockedAdvantage();
const DEBT_MONTHS = 2;
const DEBT_COST = overdraftCost(DEBT_MONTHS);
const LOAN_COST = shortLoanCost();
const MONTHLY_RATE = displayNumber(overdraftMonthlyRate() * 100, 1);

/** Os instantes da cena, em segundos. */
const AT = {
  daily: 0.6,
  locked: 1.8,
  walk: 5.4,
  extra: 8.6,
  rewind: 11,
  bill: 11.6,
  redeem: 13,
  other: 17,
  attempt: 18,
  negative: 19.4,
  first: 21,
  second: 22.8,
  result: 25,
  gain: 25.4,
  debt: 26.6,
  eaten: 28,
  loan: 32.6,
} as const;

const LINES: NarrationLines = [
  [0, "Dois CDBs para o seu dinheiro, e o caixa em R$ 0."],
  [1.4, `São ${displayMoneyWhole(start)} em cada CDB: um você saca quando quiser, o outro só em 2 anos.`],
  [AT.walk - 0.4, "Os dois rendem lado a lado, mês a mês."],
  [AT.extra, `Em 2 anos, o de prazo rende ${displayMoneyWhole(ADVANTAGE)} a mais, antes do IR.`],
  [AT.rewind, `No ${needMonth}º mês chega uma conta de ${displayMoneyWhole(need)}.`],
  [AT.redeem - 0.2, "Com a liquidez diária, você resgata e paga no mesmo pregão."],
  [AT.other, `Agora com o de prazo: o resgate está trancado até o mês ${months}.`],
  [AT.negative, `A conta sai assim mesmo: o caixa vai a −${displayMoneyWhole(need)}, no cheque especial.`],
  [AT.first - 0.4, `A dívida dura ${DEBT_MONTHS} meses, a ${MONTHLY_RATE}% ao mês.`],
  [AT.second + 0.2, `Nos ${DEBT_MONTHS} meses, o juro soma ${displayMoneyWhole(DEBT_COST)}.`],
  [AT.result, "Compare o juro com o que o prazo rendeu a mais."],
  [AT.eaten + 0.6, "O cheque especial come todo o ganho do prazo."],
  [
    AT.loan,
    `Se a conta apertar, um empréstimo curto sai mais barato: ${displayMoneyWhole(LOAN_COST)} em ${loanTerm} meses.`,
  ],
];

/** O mês do calendário: os 2 anos correm, voltam à conta do 8º mês e andam os meses da dívida. */
function monthAt(t: number) {
  if (t < AT.rewind) return linear(t, AT.walk, 2.8) * months;
  if (t < AT.other) return lerp(months, needMonth, glide(t, AT.rewind, 0.6));
  return track(t, [
    [AT.negative, needMonth],
    [AT.first, needMonth + 1],
    [AT.second, needMonth + DEBT_MONTHS],
  ]);
}

/** Dois CDBs lado a lado: o de prazo rende mais, e a conta no 8º mês mostra quanto custa não poder sacar. */
export default function LiquidityIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = LIQUIDITY_TIMELINE[beat] ?? LIQUIDITY_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated
      t={t}
      lines={LINES}
      label={`Dois CDBs de ${displayMoneyWhole(start)}, um de liquidez diária e outro que vence em 2 anos, e o que acontece com cada um quando chega uma conta de ${displayMoneyWhole(need)} no ${needMonth}º mês`}
    >
      {(size) => <Cdbs t={t} {...size} />}
    </Narrated>
  );
}

const BOX_TOP = 92;
const BOX_HEIGHT = 82;
/** Onde começa o palco de baixo: o rendimento, a conta ou o resultado. */
const STAGE = BOX_TOP + BOX_HEIGHT + 14;

/** O caixa e o calendário no alto, os dois CDBs no meio e, embaixo, o que o passo explica. */
function Cdbs({ t, width, height }: { t: number; width: number; height: number }) {
  const gap = 10;
  const column = (width - gap) / 2;
  const centers = [column / 2, column + gap + column / 2] as const;
  const month = monthAt(t);
  const owing = t >= AT.negative;
  const owed = owing ? need + overdraftCost(month - needMonth) : 0;
  // Cada metade da conta do 8º mês considera um CDB de cada vez: o outro fica apagado
  const onlyDaily = t >= AT.bill && t < AT.other;
  const onlyLocked = t >= AT.other && t < AT.result;
  const redeemed = t < AT.other ? need * linear(t, AT.redeem, 0.3) : 0;

  return (
    <g>
      {/* Caixa e calendário */}
      <rect x={0} y={0} width={width} height={50} rx={8} className={owing ? "fill-destructive-soft" : "fill-muted"} />
      <SvgText kind="label" x={12} y={18}>
        seu caixa
      </SvgText>
      <SvgText kind="total" x={12} y={41} className={cn(owing && "fill-destructive")}>
        {owing ? `−${displayMoneyWhole(owed)}` : displayMoneyWhole(0)}
      </SvgText>
      <SvgText kind="strong" x={width / 2} y={30} textAnchor="middle" className={cn(owing && "fill-destructive")}>
        {owing ? "no cheque especial" : "Todo o dinheiro está aplicado"}
      </SvgText>
      <SvgText kind="total" x={width - 12} y={27} textAnchor="end">
        mês {Math.round(month)}
      </SvgText>
      <SvgText kind="note" x={width - 12} y={43} textAnchor="end">
        CDI a {cdi * 100}% ao ano
      </SvgText>
      <SessionStrip from={8} to={width - 8} y={70} count={months} current={month} every={6} />

      {/* Os dois CDBs */}
      <g opacity={settle(t, AT.daily) * (onlyLocked ? 0.35 : 1)}>
        <Cdb
          x={0}
          width={column}
          title="Liquidez diária"
          share={daily}
          value={cdbValue(daily, month) - redeemed}
          status="saca quando quiser"
          open
        />
      </g>
      <g opacity={settle(t, AT.locked) * (onlyDaily ? 0.35 : 1)}>
        <Cdb
          x={column + gap}
          width={column}
          title="Vence em 2 anos"
          share={locked}
          value={cdbValue(locked, month)}
          status={`trancado até o mês ${months}`}
          refused={t >= AT.attempt && t < AT.result}
        />
      </g>
      <Pulse t={t} at={AT.attempt} x={centers[1]} y={BOX_TOP + 68} className="stroke-destructive" />

      {t < AT.bill ? <Gains t={t} month={month} centers={centers} height={height} /> : null}
      {t >= AT.bill && t < AT.result ? <Bill t={t} month={month} width={width} /> : null}
      {t >= AT.result ? <Result t={t} width={width} height={height} /> : null}

      <Coin t={t} at={AT.redeem} duration={1} from={[centers[0], BOX_TOP + 48]} to={[width / 2, STAGE + 32]}>
        {displayMoneyWhole(need)}
      </Coin>
    </g>
  );
}

/** O cartão de um CDB: o quanto do CDI ele paga, o saldo e se dá para sacar. */
function Cdb({
  x,
  width,
  title,
  share,
  value,
  status,
  open = false,
  refused = false,
}: {
  x: number;
  width: number;
  title: string;
  share: number;
  value: number;
  status: string;
  open?: boolean;
  refused?: boolean;
}) {
  const center = x + width / 2;
  const Icon = open ? LockOpen : Lock;
  const tone = open ? "text-success" : refused ? "text-destructive" : "text-warning";
  return (
    <g>
      <rect
        x={x + 0.5}
        y={BOX_TOP}
        width={width - 1}
        height={BOX_HEIGHT}
        rx={8}
        className={cn("fill-card", refused ? "stroke-destructive stroke-2" : "stroke-border")}
      />
      <SvgText kind="title" x={center} y={BOX_TOP + 18} textAnchor="middle">
        {title}
      </SvgText>
      <SvgText kind="note" x={center} y={BOX_TOP + 33} textAnchor="middle">
        {Math.round(share * 100)}% do CDI
      </SvgText>
      <SvgText kind="big" x={center} y={BOX_TOP + 54} textAnchor="middle">
        {displayMoneyWhole(value)}
      </SvgText>
      <Icon
        x={center - (status.length * CHAR_WIDTH.sans) / 2 - 12}
        y={BOX_TOP + 62}
        width={12}
        height={12}
        className={tone}
      />
      <SvgText
        kind="label"
        x={center + 8}
        y={BOX_TOP + 72}
        textAnchor="middle"
        className={cn(refused && "fill-destructive font-semibold")}
      >
        {status}
      </SvgText>
    </g>
  );
}

/** O que cada CDB rendeu, em colunas do zero: a fatia que o de prazo tem a mais aparece destacada. */
function Gains({
  t,
  month,
  centers,
  height,
}: {
  t: number;
  month: number;
  centers: readonly [number, number];
  height: number;
}) {
  const bottom = height - 4;
  const full = bottom - STAGE - 34;
  const scale = full / (cdbValue(locked, months) - start);
  const bar = 76;
  const gains = [cdbValue(daily, month) - start, cdbValue(locked, month) - start] as const;
  const level = bottom - gains[0] * scale;
  const extra = settle(t, AT.extra);

  return (
    <g opacity={settle(t, AT.walk - 0.4) * (1 - linear(t, AT.rewind, 0.4))}>
      <path d={`M0,${bottom} H${centers[1] + centers[0]}`} className="stroke-border" />
      {gains.map((gain, index) => {
        const center = centers[index]!;
        const top = bottom - gain * scale;
        return (
          <g key={index}>
            <Block x={center - bar / 2} y={top} width={bar} height={bottom - top} className="fill-primary/60" />
            <SvgText kind="note" x={center} y={top - 20} textAnchor="middle">
              rendeu
            </SvgText>
            <SvgText kind="value" x={center} y={top - 6} textAnchor="middle">
              {displayMoneyWhole(gain)}
            </SvgText>
          </g>
        );
      })}

      {/* A fatia a mais do prazo */}
      <g opacity={extra}>
        <Block
          x={centers[1] - bar / 2}
          y={bottom - gains[1] * scale}
          width={bar}
          height={(gains[1] - gains[0]) * scale}
          className="fill-success"
        />
        <path
          d={`M${centers[0] + bar / 2},${level} H${centers[1] - bar / 2}`}
          className="stroke-foreground/60 [stroke-dasharray:4_4]"
        />
        <Plate x={(centers[0] + centers[1]) / 2} y={level + 2} tone="success">
          {`+${displayMoneyWhole(ADVANTAGE)}`}
        </Plate>
        <SvgText kind="note" x={(centers[0] + centers[1]) / 2} y={level + 20} textAnchor="middle">
          a mais, antes do IR
        </SvgText>
      </g>
    </g>
  );
}

/** A conta do 8º mês e, sem o resgate, o cheque especial mês a mês. */
function Bill({ t, month, width }: { t: number; month: number; width: number }) {
  const center = width / 2;
  const paid = t < AT.other ? t >= AT.redeem + 1 : t >= AT.negative;
  const overdraft = t >= AT.negative;
  const spent = month - needMonth;
  const full = width - 220;
  const rows = [
    { label: "depois de 1 mês", cost: overdraftCost(Math.min(1, spent)), at: AT.first - 0.6 },
    { label: `depois de ${DEBT_MONTHS} meses`, cost: overdraftCost(spent), at: AT.first + 0.4 },
  ];

  return (
    <g opacity={settle(t, AT.bill)}>
      <rect x={center - 100} y={STAGE} width={200} height={48} rx={8} className="fill-card stroke-border" />
      <SvgText kind="label" x={center} y={STAGE + 18} textAnchor="middle">
        conta do {needMonth}º mês
      </SvgText>
      <SvgText
        kind="big"
        x={center}
        y={STAGE + 39}
        textAnchor="middle"
        className={paid ? "fill-success" : "fill-destructive"}
      >
        {displayMoneyWhole(need)} {paid ? "paga" : ""}
      </SvgText>

      {overdraft ? (
        <g opacity={settle(t, AT.negative)}>
          <SvgText kind="strong" x={center} y={STAGE + 70} textAnchor="middle" className="fill-destructive">
            cheque especial: {MONTHLY_RATE}% ao mês
          </SvgText>
          {rows.map((row, index) => {
            const y = STAGE + 82 + index * 24;
            const bar = (full * row.cost) / DEBT_COST;
            return (
              <g key={row.label} opacity={settle(t, row.at)}>
                <SvgText kind="label" x={104} y={y + 12} textAnchor="end">
                  {row.label}
                </SvgText>
                <Block x={112} y={y} width={bar} height={16} radius={3} className="fill-destructive" />
                <SvgText kind="value" x={118 + bar} y={y + 12}>
                  juro {displayMoneyWhole(row.cost)}
                </SvgText>
              </g>
            );
          })}
        </g>
      ) : null}
    </g>
  );
}

/** O ganho a mais do prazo ao lado do juro das duas dívidas: o do cheque especial o come inteiro, o do empréstimo não. */
function Result({ t, width, height }: { t: number; width: number; height: number }) {
  const bottom = height - 36;
  const top = STAGE + 26;
  const bar = 76;
  const scale = (bottom - top) / DEBT_COST;
  const bars = [
    {
      center: width / 6,
      value: ADVANTAGE,
      at: AT.gain,
      fill: "fill-success",
      lines: ["o prazo rendeu", "a mais em 2 anos"],
    },
    {
      center: width / 2,
      value: DEBT_COST,
      at: AT.debt,
      fill: "fill-destructive",
      lines: ["cheque especial,", `${DEBT_MONTHS} meses`],
    },
    {
      center: (width * 5) / 6,
      value: LOAN_COST,
      at: AT.loan,
      fill: "fill-primary",
      lines: ["empréstimo,", `${loanTerm} meses`],
    },
  ];
  const level = bottom - ADVANTAGE * scale;
  const eaten = glide(t, AT.eaten, 0.8);

  return (
    <g>
      <Hatch id="liquidity-eaten" tone="danger" />
      <path d={`M0,${bottom} H${width}`} className="stroke-border" />
      {bars.map((column) => {
        const size = column.value * scale * settle(t, column.at, 0.8);
        return (
          <g key={column.fill} opacity={linear(t, column.at, 0.2)}>
            <Block x={column.center - bar / 2} y={bottom - size} width={bar} height={size} className={column.fill} />
            <SvgText kind="big" x={column.center} y={bottom - size - 7} textAnchor="middle">
              {displayMoneyWhole(column.value)}
            </SvgText>
            {column.lines.map((line, index) => (
              <SvgText key={line} kind="label" x={column.center} y={bottom + 16 + index * 15} textAnchor="middle">
                {line}
              </SvgText>
            ))}
          </g>
        );
      })}

      {/* O juro do cheque especial come o ganho */}
      <Block
        x={width / 6 - bar / 2}
        y={level}
        width={bar}
        height={(bottom - level) * eaten}
        fill="url(#liquidity-eaten)"
      />
      <g opacity={settle(t, AT.debt + 0.8)}>
        <path
          d={`M${width / 6 + bar / 2},${level} H${width / 2 + bar / 2}`}
          className="stroke-foreground/60 [stroke-dasharray:4_4]"
        />
      </g>
      <Plate x={0} y={level - 26} anchor="start" tone="danger" opacity={settle(t, AT.eaten + 0.6)}>
        a dívida come o ganho
      </Plate>
    </g>
  );
}
