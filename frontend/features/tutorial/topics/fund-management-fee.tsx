import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { valueAtIndex } from "../figure/plot";
import { ScenePill } from "../figure/scene-chart";
import { clamp, glide, lerp, linear, overshoot, sceneMoney, settle } from "../figure/scene-math";
import { Block, Hatch } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { FUND_MANAGEMENT_FEE_TIMELINE } from "../lib/concept-examples";
import { FUND_MANAGEMENT_FEE, fundManagementFeeExample } from "../lib/fund-examples";
import type { IllustrationProps } from "../lib/topics";

const { initial, rate, cash, income } = FUND_MANAGEMENT_FEE;
const { yearly, monthly, good, bad, paid, owed, left, pointsToMatch } = fundManagementFeeExample();

const INITIAL = displayMoneyWhole(initial);
const RATE = displayPercent(rate, 1, { trim: true });
const MONTHLY = sceneMoney(monthly);
const OWED = sceneMoney(owed);

/** Os instantes da cena, em segundos. */
const AT = {
  initial: 0.3,
  year: 3,
  month: 6.8,
  good: 11.4,
  goodSaid: 19.4,
  bad: 24.4,
  badSaid: 32.4,
  always: 36.4,
  short: 41,
  payCash: 44.4,
  owe: 47,
  income: 51,
  clear: 53.4,
  left: 56.6,
  close: 60.4,
} as const;
/** Quanto tempo os doze meses de um ano levam para correr. */
const YEAR_DURATION = 7.2;

const LINES: NarrationLines = [
  [0, `Você tem **${INITIAL}** numa gestora que cobra **${RATE} ao ano**.`],
  [AT.year, `${RATE} de ${INITIAL} dá **${sceneMoney(yearly)}** por ano.`],
  [AT.month, `Ela não espera o fim do ano: tira um doze avos por mês, **${MONTHLY}**.`],
  [AT.good, "Num **ano bom**, a carteira cresce, e a mordida cresce junto."],
  [
    AT.goodSaid,
    `Em doze meses, a taxa levou **${displayMoney(good.fee)}**. Você terminou com ${displayMoney(good.end)}.`,
  ],
  [AT.bad, "Num **ano ruim**, a carteira cai, e a taxa sai do mesmo jeito."],
  [AT.badSaid, `Levou **${displayMoney(bad.fee)}**, e você terminou com ${displayMoney(bad.end)}.`],
  [AT.always, "Ganhando ou perdendo, a taxa de administração sai todo mês."],
  [
    AT.short,
    `E se faltar caixa na gestora? A sua parte da taxa é ${MONTHLY}, e só há **${sceneMoney(cash)}** em caixa.`,
  ],
  [AT.payCash, `Os ${sceneMoney(paid)} pagam o que dá…`],
  [AT.owe, `…e **${OWED}** viram **taxa a pagar**, uma dívida com o gestor.`],
  [AT.income, `Entram **${sceneMoney(income)}** no caixa. Quem recebe primeiro?`],
  [AT.clear, `A dívida: ${OWED} vão para o gestor.`],
  [AT.left, `Só o resto, **${sceneMoney(left)}**, fica na gestora.`],
  [
    AT.close,
    `Então a gestora precisa render cerca de **${displayNumber(pointsToMatch, 1)} ponto acima do CDI** só para empatar com ele.`,
  ],
];

const YEARS = [
  { name: "Ano bom", tone: "fill-success", data: good, at: AT.good, said: AT.goodSaid },
  { name: "Ano ruim", tone: "fill-destructive", data: bad, at: AT.bad, said: AT.badSaid },
] as const;

/** O patrimônio que enche o tanque inteiro e a taxa que enche o pote de um mês. */
const TANK_FULL = 12_000;
const JAR_FULL = 15;
const DROP = "M0,-9C5,-2 6,1 6,4A6,6 0 0 1 -6,4C-6,1 -5,-2 0,-9Z";
const HATCH_ID = "management-fee-missing";

/** Um ano bom e um ano ruim com a taxa pingando mês a mês e, depois, o mês em que o caixa não cobre a taxa. */
export default function FundManagementFeeIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_MANAGEMENT_FEE_TIMELINE[beat] ?? FUND_MANAGEMENT_FEE_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="A taxa de administração saindo mês a mês num ano bom e num ano ruim, e a taxa a pagar quando falta caixa"
    >
      {({ width, height }) => {
        const years = 1 - settle(t, AT.short, 0.3) + settle(t, AT.close, 0.6);
        return (
          <>
            <Hatch id={HATCH_ID} tone="danger" />
            {years > 0 ? (
              <g opacity={Math.min(1, years)}>
                <Sum t={t} width={width} />
                {YEARS.map((year, index) => (
                  <Year key={year.name} t={t} index={index} year={year} width={width} height={height} />
                ))}
              </g>
            ) : null}
            <Shortfall t={t} width={width} height={height} />
          </>
        );
      }}
    </Narrated>
  );
}

/** A conta da taxa no topo: do ano para o mês. */
function Sum({ t, width }: { t: number; width: number }) {
  return (
    <>
      <SvgText kind="value" x={0} y={17} opacity={settle(t, AT.initial)} className="text-lg font-bold">
        {INITIAL}
      </SvgText>
      <g opacity={settle(t, AT.year)}>
        <SvgText kind="value" x={108} y={17} className="text-base font-medium">
          {`× ${RATE} =`}
        </SvgText>
        <SvgText kind="value" x={194} y={17} className="fill-warning text-lg font-bold">
          {`${sceneMoney(yearly)} no ano`}
        </SvgText>
      </g>
      <SvgText
        kind="value"
        textAnchor="end"
        x={width}
        y={17}
        opacity={settle(t, AT.month)}
        className="fill-warning text-lg font-bold"
      >
        {`÷ 12 = ${MONTHLY}`}
      </SvgText>
    </>
  );
}

type SizeProps = { t: number; width: number; height: number };

/** O tanque do patrimônio em cima e, embaixo, um pote por mês com a taxa que caiu nele. */
function Year({ t, width, height, index, year }: SizeProps & { index: number; year: (typeof YEARS)[number] }) {
  const gap = 32;
  const column = (width - gap) / 2;
  const x = index * (column + gap);
  const top = 92;
  const tank = height * 0.4;
  const base = top + tank;
  const jar = base + height * 0.13;
  const jarWidth = column / 12;
  const jarHeight = height * 0.1;

  const month = linear(t, year.at, YEAR_DURATION) * 12;
  const value = valueAtIndex(year.data.values, month);
  const level = base - (value / TANK_FULL) * tank;
  const done = Math.floor(month);
  const start = base - (initial / TANK_FULL) * tank;
  // Quem não está sendo narrado fica apagado
  const dimmed = index === 1 && t < AT.bad ? 0.35 : index === 0 && t > AT.bad && t < AT.always ? 0.5 : 1;

  return (
    <g opacity={dimmed}>
      <SvgText kind="strong" x={x} y={52} className={cn("text-[15px] font-bold", year.tone)}>
        {year.name}
      </SvgText>
      <SvgText kind="note" x={x} y={74} className="text-[13px] font-medium">
        {month > 0 ? `mês ${Math.min(12, done + 1)}` : "começo"}
      </SvgText>
      <SvgText kind="value" textAnchor="end" x={x + column} y={74} className="text-[17px] font-bold">
        {displayMoneyWhole(value)}
      </SvgText>

      <Block x={x} y={top} width={column} height={tank} radius={8} className="fill-card stroke-input" />
      <Block x={x + 3} y={level} width={column - 6} height={base - level - 3} radius={6} className="fill-primary/25" />
      <line x1={x + 3} x2={x + column - 3} y1={level} y2={level} strokeWidth={3} className="stroke-primary" />
      <line
        x1={x}
        x2={x + column}
        y1={start}
        y2={start}
        strokeWidth={1.5}
        strokeDasharray="5 4"
        opacity={0.5}
        className="stroke-foreground"
      />
      <SvgText kind="strong" x={x + 8} y={start + (index ? -7 : 17)}>
        {INITIAL}
      </SvgText>

      {year.data.fees.map((fee, m) => {
        const jarX = x + m * jarWidth;
        const fallen = clamp((month - m) / 0.85);
        const filled = (fee / JAR_FULL) * jarHeight;
        return (
          <g key={m}>
            <Block
              x={jarX + 1.5}
              y={jar}
              width={jarWidth - 3}
              height={jarHeight}
              radius={4}
              className="fill-card stroke-input"
              opacity={settle(t, AT.month + m * 0.08)}
            />
            {month <= m ? null : fallen < 1 ? (
              <path
                d={DROP}
                transform={`translate(${jarX + jarWidth / 2},${lerp(base + 6, jar + jarHeight - 8, fallen * fallen)})`}
                className="fill-warning"
              />
            ) : (
              <Block
                x={jarX + 2.5}
                y={jar + jarHeight - filled - 1}
                width={jarWidth - 5}
                height={filled}
                radius={3}
                className="fill-warning"
              />
            )}
          </g>
        );
      })}

      {month > 0 && month < 12 ? (
        <SvgText
          kind="value"
          textAnchor="middle"
          x={x + column / 2}
          y={jar + jarHeight + 24}
          className="fill-warning text-base font-bold"
        >
          {`−${displayMoney(year.data.fees[Math.min(11, done)]!)}`}
        </SvgText>
      ) : null}
      <g opacity={settle(t, year.said)}>
        <SvgText kind="note" x={x} y={jar + jarHeight + 24} className="text-[13px] font-medium">
          a taxa levou
        </SvgText>
        <SvgText
          kind="value"
          textAnchor="end"
          x={x + column}
          y={jar + jarHeight + 26}
          className="fill-warning text-xl font-bold"
        >
          {displayMoney(year.data.fee)}
        </SvgText>
        <SvgText kind="note" x={x} y={jar + jarHeight + 50} className="text-[13px] font-medium">
          você ficou com
        </SvgText>
        <SvgText
          kind="value"
          textAnchor="end"
          x={x + column}
          y={jar + jarHeight + 50}
          className="text-[15px] font-bold"
        >
          {displayMoney(year.data.end)}
        </SvgText>
      </g>
    </g>
  );
}

/** O caixa que não alcança a taxa, em barras na mesma escala. */
function Shortfall({ t, width, height }: SizeProps) {
  const visible = settle(t, AT.short + 0.2) * (1 - settle(t, AT.close, 0.3));
  if (visible <= 0) return null;

  // R$ 32 ocupam a largura do quadro
  const unit = (width - 20) / 32;
  const bar = Math.min(50, height * 0.105);
  const rows = [40, 40 + height * 0.31, 40 + height * 0.62] as const;
  const paying = glide(t, AT.payCash, 0.9);
  const owing = settle(t, AT.owe);
  const incoming = glide(t, AT.income, 0.8);
  const clearing = glide(t, AT.clear, 1);
  const cleared = clearing > 0.98;
  const debt = owed * (1 - clearing);
  const slide = lerp(width, 0, incoming);
  const cashY = lerp(rows[1], rows[0], paying);
  const missingX = cash * unit + 2;
  const missing = owed * unit - 2;

  return (
    <g opacity={visible}>
      <RowTitle y={rows[0]}>Taxa do mês</RowTitle>
      <Block
        x={0}
        y={rows[0]}
        width={monthly * unit}
        height={bar}
        radius={4}
        className="fill-none stroke-warning [stroke-dasharray:6_4]"
      />
      <SvgText
        kind="value"
        x={monthly * unit + 12}
        y={rows[0] + bar / 2 + 6}
        className="fill-warning text-[17px] font-bold"
      >
        {MONTHLY}
      </SvgText>

      <RowTitle y={rows[1]}>Caixa da gestora</RowTitle>
      <Block x={0} y={rows[1]} width={width - 20} height={bar} radius={4} className="fill-card stroke-input" />
      <Block
        x={0}
        y={cashY}
        width={cash * unit}
        height={bar}
        radius={4}
        className={paying > 0.98 ? "fill-warning" : "fill-success"}
      />
      <SvgText
        kind="value"
        textAnchor="middle"
        x={(cash / 2) * unit}
        y={cashY + bar / 2 + 5}
        className="fill-primary-foreground text-[14.5px] font-bold"
      >
        {sceneMoney(cash)}
      </SvgText>
      <Block
        x={missingX}
        y={rows[0]}
        width={missing}
        height={bar}
        radius={4}
        fill={`url(#${HATCH_ID})`}
        className="stroke-destructive"
        opacity={owing * (1 - clearing)}
      />
      <ScenePill
        x={(cash + owed / 2) * unit}
        y={rows[0] + bar / 2}
        tone="bad"
        size={13}
        scale={overshoot(t, AT.owe)}
        opacity={owing * (1 - settle(t, AT.clear))}
      >
        {`falta ${OWED}`}
      </ScenePill>

      {incoming > 0 ? (
        <>
          <g opacity={incoming}>
            <Block
              x={lerp(slide, missingX, clearing)}
              y={lerp(rows[1], rows[0], clearing)}
              width={missing}
              height={bar}
              radius={4}
              className={cleared ? "fill-warning" : "fill-success"}
            />
            <Block
              x={slide + owed * unit}
              y={rows[1]}
              width={left * unit}
              height={bar}
              radius={4}
              className="fill-success"
            />
          </g>
          <SvgText
            kind="value"
            textAnchor="middle"
            x={slide + (income / 2) * unit}
            y={rows[1] + bar / 2 + 6}
            opacity={incoming * (1 - clearing)}
            className="fill-primary-foreground text-[17px] font-bold"
          >
            {`+${sceneMoney(income)}`}
          </SvgText>
          <SvgText
            kind="value"
            textAnchor="middle"
            x={(cash + owed / 2) * unit}
            y={rows[0] + bar / 2 + 5}
            opacity={clearing}
            className="fill-primary-foreground text-[14.5px] font-bold"
          >
            {OWED}
          </SvgText>
          <SvgText
            kind="value"
            textAnchor="middle"
            x={(owed + left / 2) * unit}
            y={rows[1] + bar / 2 + 6}
            opacity={settle(t, AT.left)}
            className="fill-primary-foreground text-base font-bold"
          >
            {`sobram ${sceneMoney(left)}`}
          </SvgText>
        </>
      ) : null}

      <g opacity={owing}>
        <RowTitle y={rows[2]}>Taxa a pagar</RowTitle>
        <Block
          x={0}
          y={rows[2]}
          width={owed * unit}
          height={bar}
          radius={4}
          className="fill-none stroke-input [stroke-dasharray:5_4]"
        />
        <Block
          x={0}
          y={rows[2]}
          width={debt * unit}
          height={bar}
          radius={4}
          fill={`url(#${HATCH_ID})`}
          className="stroke-destructive"
        />
        <SvgText
          kind="value"
          x={owed * unit + 12}
          y={rows[2] + bar / 2 + 6}
          className={cn("text-[17px] font-bold", cleared ? "fill-success" : "fill-destructive")}
        >
          {cleared ? `${displayMoneyWhole(0)}, quitada` : displayMoney(debt)}
        </SvgText>
      </g>
    </g>
  );
}

function RowTitle({ y, children }: { y: number; children: string }) {
  return (
    <SvgText kind="strong" x={0} y={y - 12} className="text-[14.5px] font-bold">
      {children}
    </SvgText>
  );
}
