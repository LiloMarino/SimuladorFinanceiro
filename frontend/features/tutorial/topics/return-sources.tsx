import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { ScenePill } from "../figure/scene-chart";
import { glide, kick, lerp, settle } from "../figure/scene-math";
import { Block, Bounce, Hatch } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { RETURN_SOURCES, returnSourcesExample } from "../lib/analysis-examples";
import { RETURN_SOURCES_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { contributed, income, fixedIncome, appreciation, costs } = RETURN_SOURCES;
const { final, result, rate, incomeShare, incomeRate } = returnSourcesExample();

const money = displayMoneyWhole;
const count = (value: number) => displayNumber(value, 0);
const RATE = displayPercent(rate, 1, { trim: true });
const INCOME_SHARE = displayPercent(incomeShare, 0);
const POINTS = `${displayNumber(incomeRate * 100, 1)} dos ${displayNumber(rate * 100, 1)} pontos`;
const HATCH_ID = "sources-cost";

/** Os instantes da cena, em segundos. */
const AT = {
  put: 0.4,
  income: 4,
  fixed: 8.4,
  price: 12.4,
  cost: 16.6,
  end: 21,
  share: 26,
  points: 30,
} as const;

const LINES: NarrationLines = [
  [0, `Você pôs **${money(contributed)}** na carteira.`],
  [AT.income, `Em um ano, as empresas e os FIIs pagaram **${money(income)}** de proventos.`],
  [AT.fixed, `O juro da renda fixa somou **${money(fixedIncome)}**.`],
  [AT.price, `As ações, os FIIs e a cripto subiram de preço: **${money(appreciation)}**.`],
  [AT.cost, `O IR e o juro de dívida levaram **${money(-costs)}**.`],
  [AT.end, `A carteira vale **${money(final)}**: **${money(result)}** de resultado, ou ${RATE}.`],
  [AT.share, `Os proventos são **${INCOME_SHARE}** do resultado: ${count(income)} ÷ ${count(result)}.`],
  [AT.points, `Dos ${RATE} de retorno, eles são ${displayNumber(incomeRate * 100, 1)} pontos.`],
];

/** As origens do resultado na ordem do relatório; cada uma parte de onde a anterior parou. */
const ORIGINS = [
  { name: "Proventos", value: income, at: AT.income, fill: "fill-split" },
  { name: "Renda fixa", value: fixedIncome, at: AT.fixed, fill: "fill-primary" },
  { name: "Valorização", value: appreciation, at: AT.price, fill: "fill-success" },
  { name: "Imposto e juro", value: costs, at: AT.cost, fill: "fill-destructive" },
] as const;

/** Do aportado ao valor de hoje, um degrau por origem, e a fatia dos proventos no resultado. */
export default function ReturnSourcesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = RETURN_SOURCES_TIMELINE[beat] ?? RETURN_SOURCES_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="De onde veio o retorno: do dinheiro aportado ao valor de hoje, com um degrau por origem, e a fatia dos proventos"
    >
      {(size) => (
        <>
          <Hatch id={HATCH_ID} tone="danger" />
          <Steps t={t} {...size} />
          <Share t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** A linha pontilhada que liga o fim de um degrau ao começo do seguinte. */
function Link({ from, to, y }: { from: number; to: number; y: number }) {
  return (
    <line
      x1={from}
      x2={to}
      y1={y}
      y2={y}
      strokeWidth={1.5}
      strokeDasharray="3 3"
      opacity={0.6}
      className="stroke-foreground"
    />
  );
}

/** A conta que anda: aportado, uma coluna por origem e o valor de hoje. */
function Steps({ t, width, height }: ChartProps) {
  const slot = width / 6;
  const column = slot - 14;
  const up = glide(t, AT.share - 0.3, 1);
  const base = lerp(height - 30, height * 0.68, up);
  const y = (value: number) => base - ((value - 97_000) / 18_500) * (base - 34);
  const x = (index: number) => index * slot + 7;
  const arrived = glide(t, AT.end, 0.9);
  const shared = t >= AT.share;

  return (
    <>
      <FullColumn
        x={x(0)}
        width={column}
        base={base}
        top={y(contributed)}
        grown={glide(t, AT.put, 0.9)}
        fill="fill-input"
        value={count(contributed)}
        valueOpacity={settle(t, AT.put + 0.6)}
      />
      <SvgText kind="note" textAnchor="middle" x={x(0) + column / 2} y={base + 20} className="text-[13px] font-medium">
        aportado
      </SvgText>

      {ORIGINS.map((origin, index) => {
        const from = contributed + ORIGINS.slice(0, index).reduce((sum, before) => sum + before.value, 0);
        const grown = glide(t, origin.at + 0.4, 1);
        const to = from + origin.value * grown;
        const high = y(Math.max(from, to));
        const low = y(Math.min(from, to));
        const left = x(index + 1);
        const lost = origin.value < 0;
        const dim = shared && index ? 0.35 : 1;
        const started = grown > 0;
        return (
          <g key={origin.name}>
            {started ? (
              <>
                <Link from={x(index) + column} to={left} y={y(from)} />
                <g opacity={dim}>
                  <Block
                    x={left}
                    y={high}
                    width={column}
                    height={Math.max(2, low - high)}
                    radius={4}
                    className={lost ? "stroke-destructive" : origin.fill}
                    {...(lost ? { fill: `url(#${HATCH_ID})` } : {})}
                  />
                  <SvgText
                    kind="value"
                    textAnchor="middle"
                    x={left + column / 2}
                    y={high - 10}
                    className={cn("text-[15px] font-bold", origin.fill)}
                  >
                    {`${lost ? "−" : "+"}${count(Math.abs(origin.value * grown))}`}
                  </SvgText>
                </g>
              </>
            ) : null}
            <SvgText
              kind={started ? "strong" : "note"}
              textAnchor="middle"
              x={left + column / 2}
              y={base + 20}
              opacity={started ? dim : 0.5}
              className={cn("text-[13px]", started ? origin.fill : "font-medium")}
            >
              {origin.name}
            </SvgText>
          </g>
        );
      })}

      {arrived > 0 ? <Link from={x(4) + column} to={x(5)} y={y(final)} /> : null}
      <FullColumn
        x={x(5)}
        width={column}
        base={base}
        top={y(final)}
        grown={arrived}
        fill="fill-foreground"
        value={count(final)}
        valueOpacity={settle(t, AT.end + 0.6)}
      />
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={x(5) + column / 2}
        y={base + 20}
        opacity={0.5 + arrived / 2}
        className="text-[13px]"
      >
        hoje
      </SvgText>

      <g opacity={settle(t, AT.end + 1) * (1 - settle(t, AT.share))}>
        <line
          x1={x(0)}
          x2={x(5) + column}
          y1={y(contributed)}
          y2={y(contributed)}
          strokeDasharray="5 4"
          className="stroke-muted-foreground"
        />
        <ScenePill x={x(5) - 10} y={y(103_200)} tone="good" anchor="end" size={15}>
          {`+${money(result)} · ${RATE}`}
        </ScenePill>
      </g>
    </>
  );
}

/** Uma coluna que nasce no zero, com o corte do eixo à vista. */
function FullColumn({
  x,
  width,
  base,
  top,
  grown,
  fill,
  value,
  valueOpacity,
}: {
  x: number;
  width: number;
  base: number;
  top: number;
  grown: number;
  fill: string;
  value: string;
  valueOpacity: number;
}) {
  if (grown <= 0) return null;
  const head = lerp(base, top, grown);
  const tooth = width / 4 + 1.5;
  return (
    <>
      <Block x={x} y={head} width={width} height={base - head} radius={5} className={fill} opacity={0.9} />
      <path
        d={`M${x - 3},${base - 14}l${tooth},-6l${tooth},6l${tooth},-6l${tooth},6`}
        strokeWidth={5}
        className="fill-none stroke-background"
      />
      <SvgText
        kind="value"
        textAnchor="middle"
        x={x + width / 2}
        y={top - 10}
        opacity={valueOpacity}
        className="text-[14.5px] font-bold"
      >
        {value}
      </SvgText>
    </>
  );
}

/** O resultado partido pelas origens, com a fatia dos proventos acesa e o que saiu riscado na ponta. */
function Share({ t, width, height }: ChartProps) {
  const opacity = settle(t, AT.share);
  if (opacity <= 0) return null;
  const unit = width / (result - costs);
  const top = height * 0.68 + 66;
  const thick = Math.min(48, height * 0.1);
  const gains = ORIGINS.filter((origin) => origin.value > 0);

  return (
    <g opacity={opacity}>
      <SvgText kind="strong" x={0} y={top - 12} className="text-sm">
        {`${money(result)} de resultado`}
      </SvgText>
      {gains.map((origin, index) => (
        <Block
          key={origin.name}
          x={gains.slice(0, index).reduce((sum, before) => sum + before.value, 0) * unit + 1}
          y={top}
          width={origin.value * unit - 2}
          height={thick}
          radius={5}
          className={origin.fill}
          opacity={index ? 0.25 : 0.95}
        />
      ))}
      <Block
        x={result * unit}
        y={top}
        width={-costs * unit}
        height={thick}
        radius={3}
        fill={`url(#${HATCH_ID})`}
        className="stroke-destructive [stroke-dasharray:4_3]"
      />
      <Bounce
        x={(income * unit) / 2}
        y={top + thick / 2 + 7}
        scale={kick(t, AT.share + 0.2)}
        className="fill-primary-foreground text-xl font-bold"
      >
        {INCOME_SHARE}
      </Bounce>
      <SvgText
        kind="strong"
        x={1}
        y={top + thick + 24}
        opacity={settle(t, AT.points)}
        className="fill-split text-[15px] font-bold"
      >
        {POINTS}
      </SvgText>
    </g>
  );
}
