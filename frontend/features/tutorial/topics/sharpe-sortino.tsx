import { cn } from "@/shared/lib/utils";
import { displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { ScenePath } from "../figure/scene-chart";
import { glide, kick, lerp, lineScale, linear, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { SHARPE_SORTINO, sharpeSortinoExample, YEAR_SESSIONS } from "../lib/analysis-examples";
import { SHARPE_SORTINO_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { total: TOTAL, cdi: CDI } = SHARPE_SORTINO;
const { gain, wild, calm, cdiLine } = sharpeSortinoExample();

/** Os instantes da cena, em segundos. */
const AT = {
  run: 0.6,
  ends: 7,
  swing: 11,
  wild: 14.4,
  calm: 17.6,
  sharpe: 21.4,
  sharpeSaid: 23.6,
  half: 27,
  sortino: 31.6,
  sortinoSaid: 35.4,
  read: 40.6,
  readOne: 43,
  readTwo: 45.4,
} as const;

const RUN_FOR = 5.4;

const percent = (rate: number) => displayPercent(rate, 0);
/** A taxa em pontos percentuais, como entra na conta. */
const points = (rate: number) => Math.round(rate * 100);
const division = (swing: number) => `${points(gain)} ÷ ${points(swing)}`;

const SHARPE = displayNumber(wild.sharpe);
const SHARPE_CALM = displayNumber(calm.sharpe);
const SORTINO = displayNumber(wild.sortino);

const LINES: NarrationLines = [
  [0, `Duas carteiras no mesmo ano, e o CDI em ${percent(CDI)}.`],
  [AT.ends, `As duas renderam **${percent(TOTAL)}**: **${points(gain)} pontos** acima do CDI.`],
  [AT.swing, "O caminho foi outro. A **volatilidade** mede o balanço."],
  [AT.wild, `A agitada anda perto de 1% por dia, o que dá **${percent(wild.volatility)}** ao ano.`],
  [AT.calm, `A calma anda metade disso: **${percent(calm.volatility)}** ao ano.`],
  [AT.sharpe, "O **Sharpe** divide o ganho acima do CDI pelo balanço."],
  [AT.sharpeSaid, `Na agitada, ${division(wild.volatility)} = **${SHARPE}**.`],
  [AT.half, `Na calma, ${division(calm.volatility)} = **${SHARPE_CALM}**: o mesmo ganho, com metade do susto.`],
  [AT.sortino, "O **Sortino** apaga os dias de alta: subir muito não é risco."],
  [
    AT.sortinoSaid,
    `O balanço das quedas é ${percent(wild.downside)}: ${division(wild.downside)} = **${SORTINO}** na agitada.`,
  ],
  [AT.read, "Como ler os dois: abaixo de **0**, perdeu para o CDI."],
  [AT.readOne, "Perto de **1** é bom."],
  [AT.readTwo, "Acima de **2** é raro."],
];

const CARDS = [
  {
    name: "Agitada",
    portfolio: wild,
    at: AT.wild,
    said: AT.sharpeSaid,
    line: "stroke-chart-5",
    fill: "fill-chart-5",
  },
  { name: "Calma", portfolio: calm, at: AT.calm, said: AT.half, line: "stroke-primary", fill: "fill-primary" },
] as const;

/** Duas carteiras de mesmo retorno lado a lado, o balanço de cada uma e a régua que lê os dois índices. */
export default function SharpeSortinoIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = SHARPE_SORTINO_TIMELINE[beat] ?? SHARPE_SORTINO_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Sharpe e Sortino: duas carteiras de mesmo retorno, o quanto cada uma andou por dia, a conta dos índices e a régua de leitura"
    >
      {(size) => (
        <>
          {CARDS.map((card, index) => (
            <Portfolio key={card.name} t={t} index={index} {...size} />
          ))}
          <Ruler t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** A coluna de uma carteira: a linha do ano, o quanto andou em cada dia e a conta. */
function Portfolio({ t, index, width, height }: ChartProps & { index: number }) {
  const live = 1 - settle(t, AT.read, 0.3);
  if (live <= 0) return null;

  const card = CARDS[index]!;
  const { portfolio } = card;
  const agitated = index === 0;
  const gap = 34;
  const column = (width - gap) / 2;
  const left = index * (column + gap);
  const top = 40;
  const base = height * 0.4;
  const scale = lineScale({
    x: left,
    y: top,
    w: column - 50,
    h: base - top,
    top: 1.28,
    bottom: 0.94,
    n: YEAR_SESSIONS,
  });
  const right = scale.box.x + scale.box.w;
  const session = linear(t, AT.run, RUN_FOR) * YEAR_SESSIONS;

  // Os dias de cada carteira: alta acima da linha do meio e queda abaixo
  const days = glide(t, AT.swing + 0.3, 1.4);
  const middle = height * 0.58;
  const reach = height * 0.085;
  const bars = (up: boolean) =>
    portfolio.logs
      .map((log, day) =>
        log > 0 === up
          ? `M${scale.x(day + 0.5)},${middle}V${middle - Math.max(-1, Math.min(1, log / 0.03)) * reach * days}`
          : "",
      )
      .join("");

  // No Sortino os dias de alta somem e o balanço encolhe para o das quedas
  const erased = agitated ? glide(t, AT.sortino + 0.6, 1.4) : 0;
  const downOnly = agitated && t >= AT.sortino;
  const barTop = height * 0.72;
  const bar = Math.min(38, height * 0.07);
  const full = (column * glide(t, card.at, 1) + 0.6) / 16;
  const swing = portfolio.volatility * 100;
  const counted = lerp(swing, portfolio.downside * 100, erased);
  const paid = glide(t, AT.sharpe + 0.4 + index * 0.3, 1);
  const sum = `${division(downOnly ? portfolio.downside : portfolio.volatility)} =`;
  const sumTop = barTop + bar + 78;

  return (
    <g opacity={live * (t >= AT.sortino && !agitated ? 0.35 : 1)}>
      <SvgText kind="strong" x={left} y={18} className={cn("text-base font-bold", card.fill)}>
        {card.name}
      </SvgText>
      <Rule from={left} to={right} y={scale.y(1)} />
      <ScenePath scale={scale} values={cdiLine} progress={session} dash="5 4" width={1.5} />
      <ScenePath scale={scale} values={portfolio.line} progress={session} className={card.line} />

      <g opacity={settle(t, AT.ends)}>
        <SvgText kind="value" x={right + 10} y={scale.y(1 + TOTAL) + 2} className="text-[15px] font-bold">
          {`+${percent(TOTAL)}`}
        </SvgText>
        <line
          x1={right + 3}
          x2={right + 3}
          y1={scale.y(1 + TOTAL)}
          y2={scale.y(1 + CDI)}
          strokeWidth={5}
          className="stroke-success"
        />
        <SvgText kind="strong" x={right + 10} y={scale.y(1 + CDI) + 10} className="text-[12.5px]">
          CDI
        </SvgText>
      </g>

      {days > 0 ? (
        <>
          <SvgText kind="note" x={left} y={base + 26} opacity={days} className="text-[13px] font-medium">
            o quanto andou em cada dia
          </SvgText>
          <Rule from={left} to={right} y={middle} className="stroke-input" />
          <path d={bars(true)} strokeWidth={1.4} opacity={1 - erased * 0.88} className="stroke-success" />
          <path d={bars(false)} strokeWidth={1.4} className="stroke-destructive" />
        </>
      ) : null}

      <g opacity={settle(t, card.at)}>
        <SvgText kind="strong" x={left} y={barTop} className="text-sm">
          {downOnly
            ? `balanço das quedas: ${percent(portfolio.downside)}`
            : `balanço no ano: ${percent(portfolio.volatility)}`}
        </SvgText>
        <rect
          x={left}
          y={barTop + 10}
          width={swing * full}
          height={bar}
          rx={5}
          strokeWidth={1.5}
          strokeDasharray="4 3"
          opacity={erased * 0.6}
          className={cn("fill-none", card.line)}
        />
        <Block
          x={left}
          y={barTop + 10}
          width={counted * full}
          height={bar}
          radius={5}
          className={card.fill}
          opacity={0.22}
        />
        <Block
          x={left}
          y={barTop + 10}
          width={points(gain) * full * paid}
          height={bar}
          radius={5}
          className="fill-success"
        />
        {paid > 0.6 ? (
          <SvgText
            kind="strong"
            x={left + 9}
            y={barTop + 10 + bar / 2 + 5}
            className="fill-success-foreground text-[13.5px] font-bold"
          >
            {`ganho de ${points(gain)}`}
          </SvgText>
        ) : null}
      </g>

      <g opacity={settle(t, downOnly ? AT.sortinoSaid : card.said)}>
        <SvgText kind="note" x={left} y={barTop + bar + 48} className="text-sm font-semibold">
          {downOnly ? "Sortino" : "Sharpe"}
        </SvgText>
        <SvgText kind="value" x={left} y={sumTop} className="text-lg font-medium">
          {sum}
        </SvgText>
        <Bounce
          x={left + sum.length * 10.8 + 12}
          y={sumTop}
          anchor="start"
          scale={kick(t, card.said + 0.1, agitated ? AT.sortinoSaid + 0.1 : 0)}
          className="text-[27px] font-bold"
        >
          {downOnly ? SORTINO : displayNumber(portfolio.sharpe)}
        </Bounce>
      </g>
    </g>
  );
}

const BANDS = [
  { from: -0.75, to: 0, label: "perdeu do CDI", at: AT.read, box: "fill-destructive-soft", text: "fill-destructive" },
  { from: 0, to: 0.75, label: "pagou pouco", at: AT.read, box: "fill-muted", text: "fill-muted-foreground" },
  { from: 0.75, to: 2, label: "bom", at: AT.readOne, box: "fill-success-soft", text: "fill-success" },
  { from: 2, to: 2.5, label: "raro", at: AT.readTwo, box: "fill-split-soft", text: "fill-split" },
] as const;

const PINS = [
  { value: wild.sharpe, name: "agitada", above: true, delay: 0.5, fill: "fill-chart-5", line: "stroke-chart-5" },
  { value: calm.sharpe, name: "calma", above: true, delay: 0.9, fill: "fill-primary", line: "stroke-primary" },
  { value: wild.sortino, name: "agitada", above: false, delay: 1.3, fill: "fill-chart-5", line: "stroke-chart-5" },
] as const;

/** A régua comum aos dois índices, com o Sharpe em cima e o Sortino embaixo. */
function Ruler({ t, width, height }: ChartProps) {
  const opacity = settle(t, AT.read + 0.25);
  if (opacity <= 0) return null;

  const x = (value: number) => 10 + ((value + 0.75) / 3.25) * (width - 20);
  const band = 46;
  const top = height * 0.47 - band / 2;

  return (
    <g opacity={opacity}>
      <SvgText kind="strong" textAnchor="middle" x={width / 2} y={24} className="text-base font-bold">
        Sharpe e Sortino: a mesma régua
      </SvgText>
      {BANDS.map((range) => (
        <g key={range.label} opacity={0.35 + 0.65 * settle(t, range.at + 0.2)}>
          <Block
            x={x(range.from) + 1}
            y={top}
            width={x(range.to) - x(range.from) - 2}
            height={band}
            radius={5}
            className={range.box}
          />
          <SvgText
            kind="strong"
            textAnchor="middle"
            x={(x(range.from) + x(range.to)) / 2}
            y={top + band / 2 + 5}
            className={cn("text-[14.5px]", range.text)}
          >
            {range.label}
          </SvgText>
        </g>
      ))}
      {[0, 1, 2].map((tick) => (
        <g key={tick}>
          <SvgText kind="value" textAnchor="middle" x={x(tick)} y={top + band + 24} className="text-[17px] font-bold">
            {tick}
          </SvgText>
          <line
            x1={x(tick)}
            x2={x(tick)}
            y1={top + band}
            y2={top + band + 7}
            strokeWidth={1.5}
            className="stroke-foreground"
          />
        </g>
      ))}
      <SvgText kind="strong" x={10} y={top - 60} className="text-[15px] font-bold">
        Sharpe
      </SvgText>
      <SvgText kind="strong" x={10} y={top + band + 84} className="text-[15px] font-bold">
        Sortino
      </SvgText>
      {PINS.map((pin) => {
        const shown = overshoot(t, AT.read + pin.delay);
        if (shown <= 0) return null;
        const at = x(pin.value);
        return (
          <g key={pin.delay}>
            <line
              x1={at}
              x2={at}
              y1={pin.above ? top - 36 : top + band}
              y2={pin.above ? top : top + band + 52}
              strokeWidth={2}
              className={pin.line}
            />
            <Bounce
              x={at}
              y={pin.above ? top - 66 : top + band + 72}
              scale={shown}
              kind="strong"
              className={cn("text-sm", pin.fill)}
            >
              {pin.name}
            </Bounce>
            <Bounce
              x={at}
              y={pin.above ? top - 44 : top + band + 95}
              scale={shown}
              className={cn("text-[19px] font-bold", pin.fill)}
            >
              {displayNumber(pin.value)}
            </Bounce>
          </g>
        );
      })}
    </g>
  );
}
