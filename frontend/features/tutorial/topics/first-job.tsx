import {
  BookOpen,
  Briefcase,
  Coins,
  FileText,
  FlaskConical,
  GraduationCap,
  House,
  type LucideIcon,
} from "lucide-react";
import { transform } from "motion/react";
import { useId } from "react";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce, Hatch, Plate, Rule, SvgColumn } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { useElementSize } from "../figure/use-element-size";
import { FIRST_JOB_TIMELINE, firstJobExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const CAREER = firstJobExample();
const [GRADUATE, SPECIALIST, MASTER, DOCTOR] = CAREER.ladder;
/** Os anos em que o mestrado e o doutorado passam o degrau anterior na soma de tudo o que entrou. */
const MASTERS_TIE = CAREER.mastersOvertakes / 12;
const DOCTORATE_TIE = CAREER.doctorateOvertakes / 12;
/** O fundo de escala dos tanques: o maior valor de cada um, com folga em cima. */
const RESERVE_FULL = Math.max(...CAREER.saved.slice(0, DOCTOR.done * 12 + 1)) * 1.12;
const RACE_FULL = Math.max(...CAREER.totals.map((total) => total.at(-1)!)) * 1.15;

const [, B2, B3, B4, B5, B6] = FIRST_JOB_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
  number,
];

/** Os instantes da cena, em segundos. */
const AT = {
  /** Quando cada degrau nasce e quando o salário dele começa a subir. */
  born: [0, B3 + 0.6, B4 + 0.6, B5 + 0.6],
  up: [B2 - 6, B3 + 7.4, B4 + 9.4, B5 + 9.4],
  drop: B2 + 1.4,
  saving: B2 + 3.6,
  saved: B2 + 7.6,
  specialization: B3 + 1.6,
  leave: B3 + 4.8,
  masters: B4 + 1.8,
  doctorate: B5 + 1.8,
  // A corrida anda e para em cada um dos quatro anos que ela compara
  fall: B6 + 3.6,
  go: B6 + 4.4,
  mastersTie: B6 + 8,
  afterMastersTie: B6 + 10.6,
  shortHorizon: B6 + 11.6,
  afterShortHorizon: B6 + 15,
  doctorateTie: B6 + 17,
  afterDoctorateTie: B6 + 19.6,
  longHorizon: B6 + 21.6,
  last: B6 + 23.6,
} as const;

const money = displayMoneyWhole;
const roundTen = (value: number) => Math.round(value / 10) * 10;
const duration = (years: number) => `${years} ${years === 1 ? "ano" : "anos"}`;
const ordinalYear = (year: number) => `${Math.max(1, Math.ceil(year - 1e-6))}º ano`;
/** Totais de carreira em milhares ou em milhões, curtos o bastante para caber sob o tanque. */
const shortTotal = (value: number) => {
  if (value < 1000) return money(0);
  return value >= 1e6 ? `R$ ${displayNumber(value / 1e6)} mi` : `R$ ${Math.round(value / 1000)} mil`;
};
/** O valor de um acumulado mensal no ano pedido, entre um mês e o seguinte. */
const atYear = (totals: readonly number[], year: number) => {
  const month = clamp(year * 12, 0, totals.length - 1);
  const whole = Math.floor(month);
  return lerp(totals[whole]!, totals[Math.ceil(month)]!, month - whole);
};

const RUNGS: readonly { name: string; icon: LucideIcon; note: string; data: (typeof CAREER.ladder)[number] }[] = [
  { name: "Formatura", icon: GraduationCap, note: "o começo", data: GRADUATE },
  { name: "Especialização", icon: BookOpen, note: duration(SPECIALIST.years), data: SPECIALIST },
  { name: "Mestrado", icon: FileText, note: duration(MASTER.years), data: MASTER },
  { name: "Doutorado", icon: FlaskConical, note: duration(DOCTOR.years), data: DOCTOR },
];

const LINES: readonly (readonly [number, string])[] = [
  [0, `Você se forma com ${money(0)} na reserva. O primeiro salário é de ${money(GRADUATE.entry)}.`],
  [AT.up[0] - 0.3, `Ele sobe sozinho: em ${CAREER.careerYears} anos, este degrau chega a ${money(GRADUATE.final)}.`],
  [
    B2,
    `No começo você mora com os pais: a despesa do mês cai de ${money(CAREER.fullBill)} para ${money(CAREER.homeBill)}.`,
  ],
  [AT.saving, "Todo mês sobra, e a sobra vira reserva."],
  [
    B3,
    `Especialização: dura ${duration(SPECIALIST.years)}, custa ${money(CAREER.tuition)} por mês, e você continua trabalhando.`,
  ],
  [
    AT.leave,
    `No fim do ${CAREER.homeYears}º ano, você sai da casa dos pais: a despesa volta a ${money(CAREER.fullBill)}.`,
  ],
  [AT.up[1] - 0.2, `Quem para neste degrau vê o salário caminhar até ${money(SPECIALIST.final)}.`],
  [B4, `Mestrado: por ${duration(MASTER.years)}, uma bolsa de ${money(MASTER.stipend)} entra no lugar do salário.`],
  [B4 + 4.4, `A bolsa não paga a despesa: faltam ${money(MASTER.shortfall)} por mês, que saem da reserva.`],
  [AT.up[2] - 0.2, `Quem para neste degrau vê o salário caminhar até ${money(MASTER.final)}.`],
  [B5, `Doutorado: são mais ${duration(DOCTOR.years)}, com bolsa de ${money(DOCTOR.stipend)}.`],
  [B5 + 4.4, `Faltam ${money(DOCTOR.shortfall)} por mês. É menos por mês, por muito mais tempo.`],
  [AT.up[3] - 0.2, `No último degrau, o salário caminha até ${money(DOCTOR.final)}, o máximo da profissão.`],
  [B6, "Cada degrau leva a um salário maior. Mas a bolsa custa anos de salário."],
  [AT.fall, "Quatro carreiras largam juntas. Cada tanque junta tudo o que entrou."],
  [AT.mastersTie, `No ${ordinalYear(MASTERS_TIE)}, o mestrado passa a especialização.`],
  [AT.shortHorizon, `Em ${CAREER.shortHorizon} anos, quem parou no mestrado está na frente do doutorado.`],
  [AT.afterShortHorizon + 0.2, "O doutorado vem atrás, mas agora enche mais rápido."],
  [AT.doctorateTie, `Só no ${ordinalYear(DOCTORATE_TIE)} o doutorado passa o mestrado.`],
  [AT.longHorizon, `Em ${CAREER.years} anos, o doutorado juntou mais.`],
  [AT.last, "Quanto mais longa a partida, mais alto vale subir."],
];

/** A carreira do Recém-formado: a escada dos degraus, a reserva mês a mês e a soma de cada carreira. */
export default function FirstJobIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FIRST_JOB_TIMELINE[beat] ?? FIRST_JOB_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const [setBox, size] = useElementSize<HTMLDivElement>();
  const [since, line] = LINES.filter(([at]) => t >= at).at(-1) ?? LINES[0]!;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5 short:gap-2">
      <p
        className="min-h-[42px] shrink-0 text-[15px] leading-[21px] font-semibold text-balance short:min-h-[38px] short:text-sm short:leading-[19px]"
        style={{ opacity: since === 0 ? 1 : settle(t, since, 0.3) }}
      >
        {line}
      </p>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {size.width > 0 ? (
          <svg
            className="absolute inset-0 size-full overflow-visible"
            role="img"
            aria-label="Os degraus da carreira, da Formatura ao Doutorado, com a reserva mês a mês e a soma de tudo o que entrou em cada carreira"
          >
            <Career t={t} {...size} />
          </svg>
        ) : null}
      </div>
    </div>
  );
}

/** O que a escada e o que está embaixo dela medem no instante `t`. */
function stage(t: number, width: number) {
  const gap = 8;
  const column = (width - gap * 3) / 4;
  return {
    column,
    left: (index: number) => index * (column + gap),
    /** O degrau em que se está. */
    rung: t < B3 ? 0 : t < B4 ? 1 : t < B5 ? 2 : 3,
    salary: (index: number) => {
      const { entry, final } = RUNGS[index]!.data;
      return lerp(entry, final, glide(t, AT.up[index]!, 2.6));
    },
  };
}

interface FloorProps {
  t: number;
  width: number;
  height: number;
  /** A altura do chão da escada. */
  base: number;
}

function Career({ t, width, height }: { t: number; width: number; height: number }) {
  // A escada encolhe para a corrida ter altura
  const base = lerp(height * 0.52, height * 0.36, glide(t, AT.fall - 0.4, 1));
  const floor = { t, width, height, base };

  return (
    <g>
      <Ladder {...floor} />
      {t < AT.fall ? <Month {...floor} /> : <Race {...floor} />}
    </g>
  );
}

/** Os quatro degraus, cada um da altura do salário a que leva, e quem sobe por eles. */
function Ladder({ t, width, base }: FloorProps) {
  const id = useId();
  const { column, left, rung, salary } = stage(t, width);
  const tall = base - 42;
  const top = (value: number) => base - (value / DOCTOR.final) * tall;
  const names = 1 - glide(t, AT.fall - 0.4, 1);
  const jump = rung ? glide(t, AT.born[rung]!, 0.8) : 1;
  const personX = rung ? lerp(left(rung - 1), left(rung), jump) + column / 2 : column / 2;
  const personY = rung
    ? lerp(top(salary(rung - 1)), top(salary(rung)), jump) - Math.sin(Math.PI * jump) * 22
    : top(salary(0));

  return (
    <g>
      <Hatch id={`${id}-study`} tone="study" />
      {RUNGS.map(({ name, icon: Icon, note, data }, index) => {
        const on = index <= rung;
        const grown = on ? Math.min(1, overshoot(t, AT.born[index]!, 0.6)) : 0;
        const studying = data.stipend > 0 && t < AT.up[index]!;
        const value = salary(index);
        const x = left(index);
        const middle = x + column / 2;
        const y = lerp(base, top(value), grown);
        return (
          <g key={name}>
            {on ? (
              <>
                <SvgColumn
                  x={x}
                  width={column}
                  from={base}
                  to={y}
                  fill={studying ? `url(#${id}-study)` : undefined}
                  className={studying ? "stroke-chart-4 stroke-[1.5px]" : "fill-primary"}
                />
                {studying ? (
                  <Plate x={middle} y={y + 20} opacity={grown} className="fill-chart-4">
                    {`bolsa ${money(data.stipend)}`}
                  </Plate>
                ) : (
                  <Bounce
                    x={middle}
                    y={y + 21}
                    opacity={grown}
                    scale={kick(t, AT.up[index]! + 2.6, B6 + 0.6 + index * 0.5)}
                    className="fill-primary-foreground"
                  >
                    {`${t >= AT.up[index]! + 2.6 ? "até " : ""}${money(roundTen(value))}`}
                  </Bounce>
                )}
                {base - y > 58 ? (
                  <Icon
                    x={middle - 11}
                    y={base - 31}
                    size={22}
                    strokeWidth={2.2}
                    opacity={grown}
                    className={studying ? "text-chart-4" : "text-primary-foreground"}
                  />
                ) : null}
              </>
            ) : (
              <>
                <Block
                  x={x}
                  y={top(data.final)}
                  width={column}
                  height={base - top(data.final)}
                  radius={5}
                  className="fill-none stroke-input [stroke-dasharray:4_4]"
                />
                <Icon
                  x={middle - 10}
                  y={base - 30}
                  size={20}
                  strokeWidth={2.2}
                  opacity={0.55}
                  className="text-muted-foreground"
                />
              </>
            )}
            <SvgText
              kind="label"
              x={middle}
              y={base + 16}
              textAnchor="middle"
              className={on ? "fill-foreground" : undefined}
            >
              {name}
            </SvgText>
            {names > 0 ? (
              <SvgText kind="label" x={middle} y={base + 31} textAnchor="middle" opacity={names}>
                {note}
              </SvgText>
            ) : null}
          </g>
        );
      })}
      <Rule from={0} to={width} y={base} className="stroke-secondary-foreground stroke-[1.5px]" />
      <Climber x={personX} y={personY - 1} scale={0.95 * overshoot(t, 0.2)} />
    </g>
  );
}

/** O mês de quem sobe: o que entra, a reserva e a despesa. */
function Month({ t, width, height, base }: FloorProps) {
  const { rung, salary } = stage(t, width);
  const year =
    t < B3
      ? transform(t, [AT.saving, AT.saved], [0, 2])
      : t < B4
        ? transform(t, [AT.specialization, AT.leave - 0.3], [2, 3])
        : t < B5
          ? transform(t, [AT.masters, B4 + 8], [3, 5])
          : transform(t, [AT.doctorate, B5 + 8], [5, 9]);

  const zoneTop = base + 48;
  const bottom = height - 22;
  const mid = (zoneTop + bottom) / 2 + 4;
  const tankWidth = Math.min(150, width * 0.27);
  const tankLeft = (width - tankWidth) / 2;
  const tankTop = zoneTop + 6;
  const boxWidth = tankLeft - 34;

  const climbing = t >= AT.up[rung]!;
  const { stipend } = RUNGS[rung]!.data;
  const study = stipend > 0 && !climbing;
  const idle = (t >= AT.up[rung]! - 0.2 && t < AT.up[rung]! + 4) || t >= B6;
  // Concluído o degrau, a caixa acompanha a subida do salário dele até o passo seguinte
  const nextRungAt = [B2, B4, B5, Infinity][rung]!;
  const pay =
    climbing && t < nextRungAt
      ? salary(rung)
      : t < B2
        ? GRADUATE.entry
        : study
          ? stipend
          : CAREER.salaryAt(Math.min(year, CAREER.homeYears - 0.001));
  const saved = t < B2 ? 0 : atYear(CAREER.saved, year);
  const level = bottom - (saved / RESERVE_FULL) * (bottom - tankTop);
  const deep = bottom - level > 30;
  const { homeBill, fullBill } = CAREER;
  const bill =
    t < AT.drop || rung > 1
      ? fullBill
      : rung < 1
        ? lerp(fullBill, homeBill, glide(t, AT.drop, 0.8))
        : lerp(homeBill, fullBill, glide(t, AT.leave, 0.8));
  const atHome = bill < (homeBill + fullBill) / 2;
  const showBill = t >= B2;
  const billIn = settle(t, B2 + 0.2);
  const flowing = (year > 0 && t >= AT.saving && !idle) || (t > 1.4 && t < AT.up[0]);
  const drop = (t * 1.4) % 1;
  const shortfall =
    rung === 2 ? { at: B4 + 4.6, data: MASTER } : rung === 3 ? { at: B5 + 4.6, data: DOCTOR } : undefined;

  return (
    <g opacity={1 - settle(t, AT.fall - 0.4, 0.4)}>
      {/* Canos e o dinheiro que corre neles */}
      <Block x={boxWidth} y={mid - 6} width={37} height={12} className="fill-input" />
      {showBill ? (
        <Block
          x={tankLeft + tankWidth - 3}
          y={mid - 6}
          width={37}
          height={12}
          opacity={billIn}
          className="fill-input"
        />
      ) : null}
      {flowing && drop <= 0.92 ? (
        <>
          <circle
            cx={lerp(boxWidth + 4, tankLeft + 4, drop)}
            cy={mid}
            r={5}
            className={study ? "fill-chart-4" : "fill-primary"}
          />
          {showBill ? (
            <circle
              cx={lerp(tankLeft + tankWidth, tankLeft + tankWidth + 32, drop)}
              cy={mid}
              r={5}
              className="fill-foreground"
            />
          ) : null}
        </>
      ) : null}

      <FlowBox
        x={0}
        y={mid}
        width={boxWidth}
        icon={study ? GraduationCap : Briefcase}
        label={study ? "Bolsa" : "Empresa"}
        value={money(roundTen(pay))}
        study={study}
      />
      {showBill ? (
        <FlowBox
          x={tankLeft + tankWidth + 34}
          y={mid}
          width={boxWidth}
          icon={atHome ? House : Coins}
          label={atHome ? "Casa dos pais" : "Despesa"}
          value={money(bill)}
          opacity={billIn}
        />
      ) : null}
      {rung === 1 && t < AT.leave ? (
        <Plate
          x={width}
          y={mid + 52}
          anchor="end"
          opacity={settle(t, B3 + 0.8)}
          scale={kick(t, B3 + 1)}
          className="fill-primary"
        >
          {`+${money(CAREER.tuition)} do curso`}
        </Plate>
      ) : null}

      <Tank
        x={tankLeft}
        width={tankWidth}
        top={tankTop - 6}
        bottom={bottom}
        level={level}
        amplitude={flowing ? 1.5 : 0.7}
        phase={t * 4}
        water={study ? "fill-destructive/75" : "fill-success"}
      />
      <Bounce
        x={tankLeft + tankWidth / 2}
        y={deep ? level + 21 : level - 9}
        scale={kick(t, AT.saved, B4 + 8, B5 + 8)}
        className={cn("text-[15px]", deep && "fill-primary-foreground")}
      >
        {money(roundTen(saved))}
      </Bounce>
      <SvgText kind="label" x={tankLeft + tankWidth / 2} y={height - 5} textAnchor="middle">
        sua reserva
      </SvgText>

      {t >= AT.saving && !(climbing && rung > 0) && !(idle && t < B6 && rung === 0) ? (
        <SvgText kind="label" x={0} y={zoneTop - 2}>
          {ordinalYear(year)}
        </SvgText>
      ) : null}
      {/* O total que a bolsa tira da reserva */}
      {shortfall && t >= shortfall.at ? (
        <g opacity={settle(t, shortfall.at)}>
          <SvgText kind="label" x={0} y={mid + 54}>
            {`${money(shortfall.data.shortfall)} × ${shortfall.data.years * 12} meses`}
          </SvgText>
          <Bounce
            x={0}
            y={mid + 76}
            anchor="start"
            kind="total"
            scale={kick(t, shortfall.at + 0.3)}
            className="fill-destructive"
          >
            {`−${money(shortfall.data.totalShortfall)}`}
          </Bounce>
        </g>
      ) : null}
    </g>
  );
}

/** A corrida: tudo o que entrou em cada uma das quatro carreiras, ano a ano. */
function Race({ t, width, height, base }: FloorProps) {
  const { column, left } = stage(t, width);
  const year = transform(
    t,
    [
      AT.go,
      AT.mastersTie,
      AT.afterMastersTie,
      AT.shortHorizon,
      AT.afterShortHorizon,
      AT.doctorateTie,
      AT.afterDoctorateTie,
      AT.longHorizon,
    ],
    [0, MASTERS_TIE, MASTERS_TIE, CAREER.shortHorizon, CAREER.shortHorizon, DOCTORATE_TIE, DOCTORATE_TIE, CAREER.years],
  );
  const top = base + 62;
  const bottom = height - 40;
  const totals = CAREER.totals.map((total) => atYear(total, year));
  const leader = t < AT.mastersTie ? -1 : totals.indexOf(Math.max(...totals));
  const stops = [AT.mastersTie, AT.shortHorizon, AT.doctorateTie, AT.longHorizon] as const;
  const clock =
    t >= AT.longHorizon
      ? `${CAREER.years} anos`
      : t >= AT.doctorateTie && t < AT.afterDoctorateTie
        ? ordinalYear(DOCTORATE_TIE)
        : t >= AT.shortHorizon && t < AT.afterShortHorizon
          ? `${CAREER.shortHorizon} anos`
          : t >= AT.mastersTie && t < AT.afterMastersTie
            ? ordinalYear(MASTERS_TIE)
            : ordinalYear(year);

  return (
    <g opacity={settle(t, AT.fall, 0.6)}>
      {RUNGS.map(({ name }, index) => {
        const x = left(index) + 8;
        const tankWidth = column - 16;
        const winner = index === leader;
        const level = bottom - (totals[index]! / RACE_FULL) * (bottom - top);
        return (
          <g key={name}>
            <Tank
              x={x}
              width={tankWidth}
              top={top - 6}
              bottom={bottom}
              level={level}
              amplitude={t < AT.longHorizon ? 1.3 : 0.5}
              phase={t * 4 + index}
              water={winner ? "fill-success" : "fill-primary/60"}
            />
            <Bounce
              x={x + tankWidth / 2}
              y={bottom + 17}
              scale={winner ? kick(t, ...stops) : 1}
              className={cn(winner && "fill-success")}
            >
              {shortTotal(totals[index]!)}
            </Bounce>
            {winner ? (
              <SvgText kind="label" x={x + tankWidth / 2} y={level - 9} textAnchor="middle" className="fill-success">
                na frente
              </SvgText>
            ) : null}
          </g>
        );
      })}
      <SvgText kind="label" x={0} y={base + 44}>
        tudo o que entrou
      </SvgText>
      <Bounce x={width} y={base + 45} anchor="end" kind="total" scale={kick(t, ...stops)}>
        {clock}
      </Bounce>
      <SvgText kind="label" x={0} y={height - 4}>
        Em valores de hoje, já sem a mensalidade e sem contar rendimento
      </SvgText>
    </g>
  );
}

/** A caixa de um lado do cano: quem paga o mês ou para onde vai a despesa. */
function FlowBox({
  x,
  y,
  width,
  icon: Icon,
  label,
  value,
  study = false,
  opacity,
}: {
  x: number;
  y: number;
  width: number;
  icon: LucideIcon;
  label: string;
  value: string;
  study?: boolean;
  opacity?: number;
}) {
  return (
    <g opacity={opacity}>
      <Block
        x={x}
        y={y - 31}
        width={width}
        height={62}
        radius={10}
        className={cn("fill-card", study ? "stroke-chart-4" : "stroke-input")}
      />
      <Icon x={x + 10} y={y - 22} size={18} strokeWidth={2.2} className={study ? "text-chart-4" : "text-foreground"} />
      <SvgText kind="label" x={x + 34} y={y - 9} className="fill-foreground">
        {label}
      </SvgText>
      <SvgText kind="value" x={x + 12} y={y + 17} className={study ? "fill-chart-4" : undefined}>
        {value}
      </SvgText>
    </g>
  );
}

/** Tanque aberto em cima, com a água ondulando na altura `level`. */
function Tank({
  x,
  width,
  top,
  bottom,
  level,
  amplitude,
  phase,
  water,
}: {
  x: number;
  width: number;
  top: number;
  bottom: number;
  level: number;
  amplitude: number;
  phase: number;
  water: string;
}) {
  const inner = width - 6;
  const wave = Array.from({ length: 8 }, (_, i) => {
    const waveY = level + amplitude * Math.sin((i + 1) * 1.4 + phase);
    return `L${x + 3 + (inner * (i + 1)) / 8},${waveY}`;
  }).join(" ");

  return (
    <g>
      <Block x={x} y={top + 2} width={width} height={bottom - top - 2} className="fill-card" />
      {bottom - level > 0.5 ? <path d={`M${x + 3},${level} ${wave} V${bottom} H${x + 3} Z`} className={water} /> : null}
      <path
        d={`M${x},${top} V${bottom} H${x + width} V${top}`}
        strokeLinecap="round"
        strokeLinejoin="round"
        className="fill-none stroke-secondary-foreground stroke-[2.5px]"
      />
    </g>
  );
}

/** Quem sobe a escada, de capelo, com os pés no ponto dado. */
function Climber({ x, y, scale }: { x: number; y: number; scale: number }) {
  return (
    <g transform={`translate(${x},${y}) scale(${scale})`}>
      <path d="M-9 0V-6a9 9 0 0 1 18 0V0Z" className="fill-foreground" />
      <circle cy={-20} r={6.5} className="fill-card stroke-foreground stroke-2" />
      <path d="M0 -32L12 -27L0 -22L-12 -27Z" className="fill-foreground" />
      <path d="M10 -27V-19" className="stroke-foreground stroke-[1.6px]" />
    </g>
  );
}
