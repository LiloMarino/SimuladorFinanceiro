import { cn } from "@/shared/lib/utils";
import { displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, type Point } from "../figure/plot";
import { glide, kick, lerp, settle } from "../figure/scene-math";
import { Block, Bounce, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { REAL_RATE, REAL_RATE_TIMELINE, realRateExample, realRateGdp, realRateIpca } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { selic: SELIC, low: LOW, high: HIGH, ipca: IPCA } = REAL_RATE;
const { today: TODAY, high: UP, low: DOWN } = realRateExample();
/** Os meses de passado que o gráfico mostra antes de hoje. */
const PAST = 3;

/** Os instantes da cena, em segundos. */
const AT = {
  selic: 0.3,
  ipca: 2.4,
  gap: 5,
  rise: 9.6,
  riseSaid: 11,
  fall: 13.6,
  opened: 19,
  gdp: 24,
  gdpRun: 26,
  gdpSaid: 30.4,
  mirror: 36,
  cut: 38,
  cutRun: 40.6,
  closed: 46,
  gdpUp: 49,
  all: 54,
} as const;

const PRICES_FOR = 5;
const GDP_FOR = 4;

/** Uma taxa em pontos percentuais, com a casa decimal só quando há (13 → "13%", 3.1 → "3,1%"). */
const percent = (points: number) => displayPercent(points / 100, 1, { trim: true });
const points = (value: number) => displayNumber(Math.abs(value), 1);

const LINES: NarrationLines = [
  [0, `A Selic está em **${percent(SELIC)}** ao ano: é o que o dinheiro rende.`],
  [AT.ipca, `O IPCA está em **${percent(IPCA)}**: é o quanto os preços sobem.`],
  [AT.gap, `O vão entre as duas é o **juro real**: ${SELIC} − ${IPCA} = **${percent(TODAY.real)}**.`],
  [AT.rise, `A Selic sobe para **${percent(HIGH)}**. O vão abre na hora.`],
  [AT.fall, "Crédito mais caro, menos compras. Meses depois, os preços sobem menos."],
  [
    AT.opened,
    `Em um ano, o IPCA está em **${percent(UP.ipca)}**. Juro real: ${HIGH} − ${points(UP.ipca)} = **${percent(UP.real)}**.`,
  ],
  [AT.gdp, "O custo aparece no **PIB**, o tamanho da economia."],
  [AT.gdpRun, `Pontilhado, o caminho com a Selic parada. Cheio, com ela em ${percent(HIGH)}.`],
  [AT.gdpSaid, `O país cresce **${points(UP.growth)} ponto a menos** no ano.`],
  [AT.mirror, "Agora o contrário, a partir do mesmo ponto."],
  [AT.cut, `A Selic cai para **${percent(LOW)}**. O vão fecha na hora.`],
  [AT.cutRun, "Crédito barato, mais compras. Os preços aceleram."],
  [
    AT.closed,
    `Em um ano, o IPCA está em **${percent(DOWN.ipca)}**. Juro real: ${LOW} − ${points(DOWN.ipca)} = **${percent(DOWN.real)}**.`,
  ],
  [AT.gdpUp, `E o PIB cresce **${points(DOWN.growth)} ponto a mais**.`],
  [AT.all, "Selic alta segura os preços e freia o país. Selic baixa faz o inverso."],
];

/** A Selic e o IPCA com o juro real no vão entre eles, o que o PIB paga e os dois rumos lado a lado. */
export default function RealRateIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = REAL_RATE_TIMELINE[beat] ?? REAL_RATE_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Juro real: a Selic e o IPCA, o vão entre os dois e o que o PIB ganha ou perde com a Selic em alta e em queda"
    >
      {(size) => (
        <>
          <Gap t={t} {...size} />
          <Board t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** A caixa de um andar do gráfico: os meses de passado, hoje e o ano seguinte, numa faixa de valores. */
type Floor = { left: number; right: number; top: number; bottom: number; min: number; max: number };

function floorScale({ left, right, top, bottom, min, max }: Floor) {
  const x = (month: number) => left + ((month + PAST) / (12 + PAST)) * (right - left);
  const y = (value: number) => bottom - ((value - min) / (max - min)) * (bottom - top);
  /** Os pontos até o mês `to`; o que muda na hora sobe ou desce em degrau sobre a linha de hoje. */
  const trace = (valueAt: (month: number) => number, to: number) => {
    const path: Point[] = [];
    for (let month = -PAST; month <= to + 0.001; month += 0.25) {
      if (month === 0) path.push([x(0), y(valueAt(-0.001))]);
      path.push([x(month), y(valueAt(month))]);
    }
    return path;
  };
  return { x, y, trace };
}

const line = (path: readonly Point[]) => (path.length < 2 ? "" : pathOf(path));

/** Hoje e os meses seguintes, embaixo de um andar. */
function Months({ scale, y }: { scale: ReturnType<typeof floorScale>; y: number }) {
  return [0, 3, 6, 9, 12].map((month) => (
    <SvgText key={month} textAnchor={month === 12 ? "end" : "middle"} x={scale.x(month)} y={y}>
      {month === 0 ? "hoje" : month === 12 ? "12 meses" : month}
    </SvgText>
  ));
}

/** Um caso de cada vez: as duas taxas, o vão medido ao lado e, quando a fala chega no custo, o PIB. */
function Gap({ t, width, height }: ChartProps) {
  const live = 1 - settle(t, AT.all, 0.3);
  if (live <= 0) return null;

  const falling = t >= AT.mirror + 0.6;
  const direction = falling ? -1 : 1;
  const month = glide(t, falling ? AT.cutRun : AT.fall, PRICES_FOR) * 12;
  const selic = SELIC + direction * (HIGH - SELIC) * glide(t, (falling ? AT.cut : AT.rise) + 0.2, 0.8);
  const ipca = realRateIpca(month, direction);
  const gdpMonth = falling ? month : glide(t, AT.gdpRun, GDP_FOR) * 12;
  const fade = 1 - settle(t, AT.mirror, 0.35) * (1 - settle(t, AT.mirror + 0.7, 0.35));

  const opened = glide(t, AT.gdp, 1);
  const left = 40;
  const right = width - 92;
  const bottom = lerp(height - 26, height * 0.62, opened);
  const rates = floorScale({ left, right, top: 14, bottom, min: 0, max: 14 });
  const selicAt = (at: number) => (at < 0 ? SELIC : selic);
  const ipcaAt = (at: number) => (at < 0 ? IPCA : realRateIpca(Math.min(at, month), direction));
  const gap = settle(t, AT.gap);
  const ySelic = rates.y(selic);
  const yIpca = rates.y(ipca);
  const side = right + 10;
  return (
    <g opacity={live * fade}>
      {[0, 5, 10].map((value) => (
        <g key={value}>
          <Rule from={left} to={right} y={rates.y(value)} />
          <SvgText textAnchor="end" x={left - 8} y={rates.y(value) + 4}>
            {percent(value)}
          </SvgText>
        </g>
      ))}
      {gap > 0 ? (
        <path
          d={`${pathOf([...rates.trace(selicAt, 12), ...rates.trace(ipcaAt, 12).reverse()])} Z`}
          className="fill-success"
          opacity={0.16 * gap}
        />
      ) : null}
      <path
        d={line(rates.trace(selicAt, glide(t, AT.selic, 1.6) * (12 + PAST) - PAST))}
        className="fill-none stroke-primary stroke-[3]"
        strokeLinejoin="round"
        strokeLinecap="round"
      />
      <path
        d={line(rates.trace(ipcaAt, glide(t, AT.ipca, 1.6) * (12 + PAST) - PAST))}
        className="fill-none stroke-destructive stroke-[3]"
        strokeLinejoin="round"
        strokeLinecap="round"
      />
      {t >= AT.rise ? <line x1={rates.x(0)} x2={rates.x(0)} y1={14} y2={bottom} className="stroke-input" /> : null}

      {/* Nomes e valores das taxas */}
      <SvgText
        kind="title"
        x={rates.x(-2.8)}
        y={rates.y(SELIC) - 12}
        opacity={settle(t, AT.selic + 0.5)}
        className="text-[14.5px] font-bold fill-primary"
      >
        Selic
      </SvgText>
      <SvgText
        kind="title"
        x={rates.x(-2.8)}
        y={rates.y(IPCA) + 24}
        opacity={settle(t, AT.ipca + 0.5)}
        className="text-[14.5px] font-bold fill-destructive"
      >
        IPCA
      </SvgText>
      <SvgText
        kind="big"
        halo
        textAnchor="end"
        x={right - 4}
        y={ySelic - 10}
        opacity={settle(t, AT.selic + 1.4)}
        className="font-bold fill-primary"
      >
        {percent(selic)}
      </SvgText>
      <SvgText
        kind="big"
        halo
        textAnchor="end"
        x={right - 4}
        y={yIpca + 22}
        opacity={settle(t, AT.ipca + 1.4)}
        className="font-bold fill-destructive"
      >
        {percent(ipca)}
      </SvgText>

      {/* Juro real */}
      <g opacity={gap}>
        <path d={`M${side},${ySelic} h8 V${yIpca} h-8`} className="fill-none stroke-success stroke-2" />
        <SvgText kind="title" x={side + 16} y={(ySelic + yIpca) / 2 - 8} className="fill-success">
          juro real
        </SvgText>
        <Bounce
          x={side + 16}
          y={(ySelic + yIpca) / 2 + 16}
          anchor="start"
          scale={kick(t, AT.gap + 0.3, AT.opened + 0.2, AT.closed + 0.2)}
          className="text-[21px] font-bold fill-success"
        >
          {percent(selic - ipca)}
        </Bounce>
      </g>

      {opened < 0.05 ? <Months scale={rates} y={height - 6} /> : null}
      {opened > 0 ? (
        <Gdp
          t={t}
          opacity={opened}
          left={left}
          right={right}
          top={bottom}
          height={height}
          direction={direction}
          month={t >= AT.gdpRun ? gdpMonth : 0}
          said={falling ? AT.gdpUp : AT.gdpSaid}
        />
      ) : null}
    </g>
  );
}

/** O PIB do ano: o caminho com a Selic parada, pontilhado, e o do caso em cena. */
function Gdp({
  t,
  opacity,
  left,
  right,
  top,
  height,
  direction,
  month,
  said,
}: {
  t: number;
  opacity: number;
  left: number;
  right: number;
  top: number;
  height: number;
  direction: number;
  month: number;
  said: number;
}) {
  const scale = floorScale({ left, right, top: top + 44, bottom: height - 28, min: 99, max: 103.6 });
  const stayed = scale.y(realRateGdp(12, 0));
  const moved = scale.y(realRateGdp(12, direction));
  const side = right + 10;
  const middle = (stayed + moved) / 2;
  return (
    <g opacity={opacity}>
      <SvgText kind="title" x={left} y={top + 28} className="text-sm font-bold fill-split">
        PIB, o tamanho da economia
      </SvgText>
      <path
        d={pathOf(scale.trace((at) => realRateGdp(at, 0), 12))}
        className="fill-none stroke-secondary-foreground stroke-2"
        strokeDasharray="5 5"
      />
      <path
        d={line(scale.trace((at) => realRateGdp(at, direction), month))}
        className="fill-none stroke-split stroke-[3]"
        strokeLinejoin="round"
        strokeLinecap="round"
      />
      <line x1={scale.x(0)} x2={scale.x(0)} y1={top + 40} y2={height - 24} className="stroke-input" />
      <g opacity={settle(t, said)}>
        <path d={`M${side},${stayed} h8 V${moved} h-8`} className="fill-none stroke-split stroke-2" />
        <Bounce
          x={side + 16}
          y={middle - 1}
          anchor="start"
          scale={kick(t, said + 0.1)}
          className="text-[19px] font-bold fill-split"
        >
          {`${direction < 0 ? "+" : "−"}${points(realRateGdp(12, direction) - realRateGdp(12, 0))}`}
        </Bounce>
        <SvgText kind="title" x={side + 16} y={middle + 17} className="fill-split">
          ponto
        </SvgText>
      </g>
      <Months scale={scale} y={height - 6} />
    </g>
  );
}

const CASES = [
  { title: `Selic sobe a ${percent(HIGH)}`, direction: 1, end: UP },
  { title: `Selic cai a ${percent(LOW)}`, direction: -1, end: DOWN },
] as const;

const FLOORS = [
  { name: "Selic", min: 5, max: 15, stroke: "stroke-primary", fill: "fill-primary" },
  { name: "IPCA", min: 2.2, max: 5.8, stroke: "stroke-destructive", fill: "fill-destructive" },
  { name: "PIB", min: 99, max: 104, stroke: "stroke-split", fill: "fill-split" },
] as const;

/** O fecho: os dois rumos da Selic lado a lado, com Selic, IPCA e PIB alinhados. */
function Board({ t, width, height }: ChartProps) {
  const shown = settle(t, AT.all + 0.2);
  if (shown <= 0) return null;

  const labels = 52;
  const gutter = 16;
  const column = (width - labels - gutter) / 2;
  const head = 30;
  const row = (height - head - 26) / FLOORS.length;
  return (
    <g opacity={shown}>
      {CASES.map(({ title, direction, end }, index) => {
        const left = labels + index * (column + gutter);
        const courses = [
          {
            at: (month: number) => (month < 0 ? SELIC : end.selic),
            stayed: () => SELIC,
            label: percent(end.selic),
          },
          {
            at: (month: number) => (month < 0 ? IPCA : realRateIpca(month, direction)),
            stayed: () => IPCA,
            label: percent(end.ipca),
          },
          {
            at: (month: number) => realRateGdp(month, direction),
            stayed: (month: number) => realRateGdp(month, 0),
            label: `${direction < 0 ? "+" : "−"}${points(end.growth)} ponto`,
          },
        ];
        return (
          <g key={title}>
            <SvgText kind="title" textAnchor="middle" x={left + column / 2} y={16} className="text-[15px] font-bold">
              {title}
            </SvgText>
            {FLOORS.map((floor, level) => {
              const top = head + level * row;
              const scale = floorScale({
                left: left + 8,
                right: left + column - 8,
                top: top + 24,
                bottom: top + row - 18,
                min: floor.min,
                max: floor.max,
              });
              const course = courses[level]!;
              const drawn = glide(t, AT.all + 0.5 + level * 0.5, 1.4) * (12 + PAST) - PAST;
              const y = scale.y(course.at(12));
              const above = direction > 0 ? level === 0 : level !== 0;
              return (
                <g key={floor.name}>
                  <Block
                    x={left}
                    y={top}
                    width={column}
                    height={row - 8}
                    radius={8}
                    className="fill-card stroke-border"
                  />
                  <path
                    d={pathOf(scale.trace(course.stayed, 12))}
                    className="fill-none stroke-muted-foreground stroke-[1.5]"
                    strokeDasharray="4 4"
                  />
                  <path
                    d={line(scale.trace(course.at, drawn))}
                    className={cn("fill-none stroke-[3]", floor.stroke)}
                    strokeLinejoin="round"
                    strokeLinecap="round"
                  />
                  <line x1={scale.x(0)} x2={scale.x(0)} y1={top + 6} y2={top + row - 14} className="stroke-input" />
                  <SvgText
                    kind="big"
                    halo
                    textAnchor="end"
                    x={left + column - 10}
                    y={above ? Math.max(top + 19, y - 9) : Math.min(top + row - 15, y + (level === 2 ? 27 : 20))}
                    opacity={settle(t, AT.all + 1.6 + level * 0.5)}
                    className={cn("text-[15px] font-bold", floor.fill)}
                  >
                    {course.label}
                  </SvgText>
                </g>
              );
            })}
            <SvgText textAnchor="middle" x={left + 8 + ((column - 16) * PAST) / (12 + PAST)} y={height - 8}>
              hoje
            </SvgText>
            <SvgText textAnchor="end" x={left + column - 6} y={height - 8}>
              12 meses
            </SvgText>
          </g>
        );
      })}
      {FLOORS.map((floor, level) => (
        <SvgText
          key={floor.name}
          kind="title"
          x={0}
          y={head + level * row + row / 2}
          className={cn("text-[14.5px] font-bold", floor.fill)}
        >
          {floor.name}
        </SvgText>
      ))}
    </g>
  );
}
