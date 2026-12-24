import { Lock, LockOpen, Store, TriangleAlert } from "lucide-react";
import { useId } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, linear, settle } from "../figure/scene-math";
import { Block, Bounce, Coin, Hatch, Plate, Rule, SvgColumn } from "../figure/shapes";
import { WELFARE, WELFARE_TIMELINE, welfareExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const MAX = 4_400;
/** A escala do cofre no mês do depósito, para o teto ficar à vista; acumulando, ele vai até o total guardado. */
const MONTH_SCALE = 600;
/** Meses do calendário por linha. */
const PER_ROW = 12;

const round = (value: number) => Math.round(value / 10) * 10;

/** O mês do Auxílio de um lado e o cofre do Pé-de-Meia, com o calendário até abrir, do outro. */
export default function WelfareIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

/** O cofre no instante `t`: o saldo, o mês do calendário e se está aberto. */
function vault(t: number) {
  const example = welfareExample();
  const b = WELFARE_TIMELINE.map((cue) => cue.start);
  const at = {
    deposit: b[1]! + 1.6,
    yield: b[1]! + 4.2,
    capped: b[1]! + 5.6,
    fill: b[2]! + 0.2,
    open: b[2]! + 2,
    red: b[2]! + 3.3,
    course: b[3]! + 0.6,
    done: b[3]! + 3.4,
  };
  const { releaseMonths, courseMonths } = WELFARE;
  const course = t >= at.course;
  const done = t >= at.done + 0.5;
  const courseMonth = Math.round(clamp((t - at.course) / 2.6) * courseMonths);
  const filled = 1 + Math.round(glide(t, at.fill, 1.6) * (releaseMonths - 1));

  let balance = 0;
  if (t >= at.deposit + 0.7) balance = example.deposit;
  if (t >= at.capped && t <= b[2]!) balance = lerp(example.deposit, example.yieldDeposit, glide(t, at.capped));
  if (t >= at.fill) balance = filled * example.deposit;
  if (t >= at.open) balance = example.saved * (1 - glide(t, at.open + 0.3, 0.8));
  if (course) {
    balance =
      t < at.done ? courseMonth * example.courseDeposit : example.courseSaved * (1 - glide(t, at.done + 0.3, 0.8));
  }
  const month = course ? courseMonth : t >= at.fill ? filled : t >= at.deposit ? 1 : 0;
  return { at, b, balance, month, course, done, open: (t >= at.open && t < at.red) || done };
}

function Scene({ beat }: { beat: number }) {
  const now = WELFARE_TIMELINE[beat] ?? WELFARE_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const { month, course, done } = vault(t);
  const chip = done ? "curso concluído" : course ? `curso: mês ${month || 1}` : `mês ${Math.max(1, month)}`;

  return (
    <Figure.Stage title="O mês do Auxílio e o cofre do Pé-de-Meia" chip={<Figure.DateChip>{chip}</Figure.DateChip>}>
      {(size) => <Month t={t} {...size} />}
    </Figure.Stage>
  );
}

function Month({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const id = useId();
  const example = welfareExample();
  const { at, b, balance, month, course, done, open } = vault(t);
  const { releaseMonths, courseMonths, courseGigFactor, negativeMonth } = WELFARE;

  const left = 52;
  const base = H - 40;
  const top = 56;
  const right = W * 0.55;
  const Y = (value: number) => base - (value / MAX) * (base - top);
  const column = Math.min(96, (right - left - 30) / 2);
  const x1 = left + 10;
  const x2 = x1 + column + 22;
  const jarX = W * 0.6;
  const jarWidth = W - jarX - 4;
  const jarMiddle = jarX + jarWidth / 2;
  const jarTop = 76;
  const jarHeight = base - jarTop - 96;
  const jarBase = jarTop + jarHeight;

  const incomeGrown = settle(t, b[0]! + 0.3, 0.8);
  const billGrown = settle(t, b[0]! + 1.2, 0.8);
  const half = glide(t, at.course, 0.8);
  const hired = glide(t, at.done, 0.9);
  const gig = example.gig * lerp(1, courseGigFactor, half) * (1 - hired);
  const benefit = example.benefit * (1 - hired);
  const salary = example.salary * hired;
  // A despesa entra cheia, a tarifa social tira a parte dela, e o emprego CLT a devolve
  const cut = glide(t, b[0]! + 2.4, 0.7);
  const bill = lerp(lerp(example.fullBill, example.bill, cut), example.fullBill, hired);
  const cutShown = cut * (1 - linear(t, b[1]! + 0.1, 0.4));
  const extra = WELFARE.extraYield * (glide(t, at.yield) - glide(t, b[2]!, 0.3));
  const wouldBe = settle(t, at.capped, 0.4) * (1 - linear(t, b[2]!, 0.3));
  const income = gig + benefit + salary;
  const shownBenefit = benefit * incomeGrown;
  const middle = x1 + column / 2;

  const scale = lerp(MONTH_SCALE, example.saved, glide(t, b[2]!, 0.4));
  const level = (value: number) => Math.min(value / scale, 1) * (jarHeight - 12);
  const fill = level(balance);
  const ceilingY = jarBase - 6 - level(example.depositCeiling);
  const cell = Math.min(15, (jarWidth - 20) / PER_ROW);
  const calendarX = jarX + (jarWidth - cell * PER_ROW) / 2;
  const calendarY = jarBase + 26;
  const jar = [jarMiddle, jarTop + jarHeight / 2] as const;
  const cash = [x2 + column + 10, top - 20] as const;
  const received = done ? example.courseSaved : t >= at.open + 1.2 && !course ? example.saved : 0;
  const sealAt = { left: ((W - 2) / W) * 100, top: (30 / H) * 100, anchor: "-translate-x-full -translate-y-1/2" };

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        <Hatch id={`${id}-left`} tone="success" />
        {[0, 1_000, 2_000, 3_000, 4_000].map((value) => (
          <g key={value}>
            <Rule from={left} to={right} y={Y(value)} className={value ? "stroke-border" : "stroke-input"} />
            <Figure.SvgText textAnchor="end" x={left - 7} y={Y(value) + 4}>
              {value ? `R$ ${value / 1_000} mil` : "0"}
            </Figure.SvgText>
          </g>
        ))}
        <Figure.SvgText kind="label" textAnchor="middle" x={middle} y={base + 16}>
          entra no mês
        </Figure.SvgText>
        <Figure.SvgText kind="label" textAnchor="middle" x={x2 + column / 2} y={base + 16}>
          despesa do mês
        </Figure.SvgText>

        {/* O que entra: benefício embaixo e bico em cima; concluído o curso, um salário só */}
        <SvgColumn x={x1} width={column} from={base} to={Y(shownBenefit)} className="fill-fund" />
        <SvgColumn
          x={x1}
          width={column}
          from={Y(shownBenefit)}
          to={Y((benefit + gig) * incomeGrown)}
          className="fill-info-border"
        />
        <SvgColumn x={x1} width={column} from={base} to={Y(salary)} className="fill-primary" />
        {shownBenefit > 500 ? (
          <Segment x={middle} y={Y(shownBenefit / 2)} label="benefício" value={round(benefit)} light />
        ) : null}
        {gig * incomeGrown > 500 ? (
          <g opacity={incomeGrown}>
            <Segment x={middle} y={Y(benefit + gig / 2)} label={course ? "bico, metade" : "bico"} value={round(gig)} />
          </g>
        ) : null}
        {salary > 1_000 ? (
          <Segment x={middle} y={Y(salary / 2)} label="salário CLT" value={round(salary)} light />
        ) : null}
        <Bounce x={middle} y={Y(income * incomeGrown) - 8} scale={kick(t, b[0]! + 1, at.course + 0.7, at.done + 0.8)}>
          {displayMoneyWhole(round(income * incomeGrown))}
        </Bounce>
        <SvgColumn x={x2} width={column} from={base} to={Y(bill * billGrown)} className="fill-destructive/75" />
        <Bounce x={x2 + column / 2} y={Y(bill * billGrown) - 8} scale={kick(t, at.done + 0.8)}>
          {displayMoneyWhole(round(bill * billGrown))}
        </Bounce>
        {/* A parte que a tarifa social tira */}
        {cutShown > 0 ? (
          <g opacity={cutShown}>
            <rect
              x={x2}
              y={Y(example.fullBill)}
              width={column}
              height={Y(example.bill) - Y(example.fullBill)}
              rx={3}
              className="fill-none stroke-destructive [stroke-dasharray:4_3]"
            />
            <Figure.SvgText kind="value" x={x2 + column + 6} y={(Y(example.fullBill) + Y(example.bill)) / 2 + 4}>
              {displayPercent(-WELFARE.discount, 0)}
            </Figure.SvgText>
          </g>
        ) : null}
        {t > b[1]! + 0.1 ? (
          <g opacity={settle(t, b[1]! + 0.1, 0.5)}>
            <Block
              x={x2}
              y={Y(income)}
              width={column}
              height={Y(bill) - Y(income)}
              radius={3}
              fill={`url(#${id}-left)`}
            />
            <Plate
              x={x2 + column / 2}
              y={(Y(income) + Y(bill)) / 2 + (course ? 18 : 6)}
              className="fill-success"
              stroke="stroke-success/30"
              scale={kick(t, b[1]! + 0.5)}
            >
              {`sobra ${displayMoneyWhole(round(income - bill + extra))}`}
            </Plate>
          </g>
        ) : null}
        {/* O rendimento da renda fixa, somado à sobra */}
        {extra > 0 ? (
          <g>
            <Block
              x={x2}
              y={Y(income + extra)}
              width={column}
              height={Y(income) - Y(income + extra)}
              radius={3}
              className="fill-success/20 stroke-success"
            />
            {extra > WELFARE.extraYield * 0.8 ? (
              <Figure.SvgText kind="label" textAnchor="middle" x={x2 + column / 2} y={Y(income + extra / 2) + 4}>
                {`rende +${displayMoneyWhole(WELFARE.extraYield)}`}
              </Figure.SvgText>
            ) : null}
          </g>
        ) : null}

        {/* O cofre */}
        <Figure.SvgText kind="label" textAnchor="middle" x={jarMiddle} y={jarTop - 12}>
          Pé-de-Meia
        </Figure.SvgText>
        <rect
          x={jarX + 10}
          y={jarTop}
          width={jarWidth - 20}
          height={jarHeight}
          rx={14}
          className={cn("fill-card stroke-[2.5px]", open ? "stroke-success" : "stroke-faint-foreground")}
        />
        <Block
          x={jarX + 15}
          y={jarBase - 6 - fill}
          width={jarWidth - 30}
          height={fill}
          radius={9}
          className="fill-chart-3/70"
        />
        {Array.from({ length: Math.max(0, Math.ceil((fill - 12) / 12)) }, (_, i) => (
          <Rule
            key={i}
            from={jarX + 15}
            to={jarX + jarWidth - 15}
            y={jarBase - 18 - i * 12}
            className="stroke-chart-3 stroke-[1.5px]"
          />
        ))}
        {/* O teto do depósito do mês, e o que passaria dele */}
        {t >= at.yield && t <= b[2]! ? (
          <g opacity={settle(t, at.yield, 0.4)}>
            <Rule from={jarX + 10} to={jarX + jarWidth - 10} y={ceilingY} className="stroke-destructive stroke-2" />
            <Figure.SvgText kind="value" textAnchor="end" x={jarX + jarWidth - 18} y={ceilingY + 16}>
              {`teto ${displayMoneyWhole(example.depositCeiling)}`}
            </Figure.SvgText>
          </g>
        ) : null}
        {wouldBe > 0 ? (
          <g opacity={wouldBe}>
            <rect
              x={jarX + 15}
              y={jarBase - 6 - level(example.yieldShare)}
              width={jarWidth - 30}
              height={level(example.yieldShare) - level(example.depositCeiling)}
              className="fill-none stroke-chart-3 [stroke-dasharray:4_3]"
            />
            <Figure.SvgText kind="label" x={jarX + 18} y={jarBase - 11 - level(example.yieldShare)}>
              {`daria ${displayMoneyWhole(example.yieldShare)}`}
            </Figure.SvgText>
          </g>
        ) : null}
        <circle
          cx={jarMiddle}
          cy={jarTop + 24}
          r={14}
          className={cn("fill-card stroke-2", open ? "stroke-success" : "stroke-faint-foreground")}
        />
        {open ? (
          <LockOpen x={jarMiddle - 8} y={jarTop + 16} width={16} height={16} className="text-success" />
        ) : (
          <Lock x={jarMiddle - 8} y={jarTop + 16} width={16} height={16} className="text-foreground" />
        )}
        <Bounce
          x={jarMiddle}
          y={jarTop + jarHeight / 2 + 8}
          halo
          className="text-xl"
          scale={kick(t, at.deposit + 0.8, at.capped + 0.6, at.fill + 1.6)}
        >
          {displayMoneyWhole(Math.round(balance))}
        </Bounce>

        {/* Calendário do período */}
        <Figure.SvgText kind="label" textAnchor="middle" x={jarMiddle} y={jarBase + 17}>
          {course ? `${courseMonths} meses de curso` : `${releaseMonths} meses até abrir`}
        </Figure.SvgText>
        {Array.from({ length: course ? courseMonths : releaseMonths }, (_, i) => {
          const negative = !course && i === negativeMonth - 1 && t >= at.red;
          return (
            <rect
              key={i}
              x={calendarX + (i % PER_ROW) * cell + 1}
              y={calendarY + Math.floor(i / PER_ROW) * cell + 1}
              width={cell - 2}
              height={cell - 2}
              rx={2}
              className={negative ? "fill-destructive" : i < month ? "fill-success/75" : "fill-border"}
            />
          );
        })}
        {t >= at.red && !course ? (
          <Figure.SvgText
            kind="value"
            textAnchor="middle"
            x={jarMiddle}
            y={calendarY + cell * 2 + 14}
            className="fill-destructive"
            opacity={linear(t, at.red, 0.5)}
          >
            caixa abaixo de zero
          </Figure.SvgText>
        ) : null}

        <Coin t={t} at={at.deposit} from={[jarMiddle, 8]} to={jar} duration={0.9} className="fill-success">
          {`governo +${displayMoneyWhole(example.deposit)}`}
        </Coin>
        <Coin t={t} at={at.open + 0.3} from={jar} to={cash} duration={1} className="fill-success">
          {`+${displayMoneyWhole(example.saved)}`}
        </Coin>
        <Coin t={t} at={at.done + 0.3} from={jar} to={cash} duration={1} className="fill-success">
          {`+${displayMoneyWhole(example.courseSaved)}`}
        </Coin>
        {received ? (
          <Plate x={8} y={top - 30} anchor="start" className="fill-success" stroke="stroke-success/30">
            {`no caixa ${displayMoneyWhole(received)}`}
          </Plate>
        ) : null}
      </svg>

      <Figure.Pin show={t >= b[0]! + 2.4 && t <= b[1]!} {...sealAt}>
        <Badge variant="info" size="chip">
          <Store />
          tarifa social: na vida real, o desconto na conta de luz
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= b[1]! + 0.6 && t < at.deposit + 0.7} {...sealAt}>
        <Badge variant="info" size="chip">
          {`${displayPercent(WELFARE.depositRate, 0)} de ${displayMoneyWhole(example.left)} = ${displayMoneyWhole(example.deposit)}`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.deposit + 0.7 && t < at.yield} {...sealAt}>
        <Badge variant="info" size="chip">
          dinheiro do governo: seu caixa não muda
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.yield && t < at.capped + 0.6} {...sealAt}>
        <Badge variant="info" size="chip">
          {`com o rendimento, ${displayPercent(WELFARE.depositRate, 0)} dariam ${displayMoneyWhole(example.yieldShare)}`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.capped + 0.6 && t <= b[2]!} {...sealAt}>
        <Badge variant="warning" size="chip">
          {`o teto segura: ${displayMoneyWhole(example.yieldDeposit)}, ${displayPercent(WELFARE.depositCap, 0)} da renda`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.open + 0.5 && t < at.red} {...sealAt}>
        <Badge variant="success" size="chip">
          <LockOpen />
          {`${displayMoneyWhole(example.saved)} caem no caixa`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.red + 0.3 && t < b[3]!} {...sealAt}>
        <Badge variant="destructive" size="chip">
          <TriangleAlert />
          {`1 dia negativo: adia ${releaseMonths / 12} anos`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= at.done + 0.9} {...sealAt}>
        <Badge variant="label" size="chip">
          {`sobra ${displayMoneyWhole(example.salaryLeft)}, e o salário cresce com o PIB`}
        </Badge>
      </Figure.Pin>
    </>
  );
}

/** O nome e o valor de um pedaço da coluna do que entra. */
function Segment({
  x,
  y,
  label,
  value,
  light = false,
}: {
  x: number;
  y: number;
  label: string;
  value: number;
  light?: boolean;
}) {
  const color = light ? "fill-primary-foreground" : undefined;
  return (
    <>
      <Figure.SvgText kind="label" textAnchor="middle" x={x} y={y - 2} className={color}>
        {label}
      </Figure.SvgText>
      <Figure.SvgText kind="value" textAnchor="middle" x={x} y={y + 13} className={color}>
        {displayMoneyWhole(value)}
      </Figure.SvgText>
    </>
  );
}
