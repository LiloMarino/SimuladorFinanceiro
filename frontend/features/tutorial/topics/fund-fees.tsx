import { motion, useTransform, type MotionValue } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useTween } from "../figure/motion-core";
import { valueAtIndex } from "../figure/plot";
import { HATCH } from "../figure/tones";
import { FUND_FEES, FUND_FEES_TIMELINE, fundFeesExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const FEES = fundFeesExample();
const { initial, firstSemester, secondSemester, thirdSemester, cash, income, cdiPerSemester } = FUND_FEES;
const MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
const DATES = Array.from({ length: 19 }, (_, index) => `${MONTHS[index % 12]}/${2026 + Math.floor(index / 12)}`);
const TICKS = [10_000, 10_500, 11_000, 11_500, 12_000, 12_500];
// O tanque vai de R$ 9.750 a R$ 12.500; abaixo disso ele aparece resumido, sob o corte
const LOW = 9_750;
const HIGH = 12_500;
const BREAK = 10;
const height = (value: number) => (1 - (value - LOW) / (HIGH - LOW)) * (100 - BREAK);
const top = (value: number) => `${height(value)}%`;
const SEMESTERS = [
  { name: "1º semestre", year: 2026, over: FEES.firstLine, value: firstSemester[6], fee: FEES.firstFee },
  { name: "2º semestre", year: 2026, over: FEES.secondLine, value: secondSemester[6], fee: FEES.secondFee },
  { name: "3º semestre", year: 2027, over: FEES.thirdLine, value: thirdSemester[6], fee: FEES.thirdFee },
];

/** O valor das cotas no mês do relógio; a performance sai no fim do 1º e do 3º semestre. */
function quotasAt(month: number, firstCut: number, secondCut: number) {
  if (month <= 6) return valueAtIndex(firstSemester, month) - (month >= 6 ? FEES.firstFee * firstCut : 0);
  if (month <= 12) return valueAtIndex(secondSemester, month - 6);
  return valueAtIndex(thirdSemester, month - 12) - (month >= 18 ? FEES.thirdFee * secondCut : 0);
}

/** A linha d'água: a marca corrigida pelo CDI, que na cobrança salta para a cota que sobrou. */
function lineAt(month: number, drawn: number, firstCut: number, secondCut: number) {
  const before = initial + (FEES.firstLine - initial) * drawn;
  if (firstCut < 1) return before + (FEES.firstMark - before) * firstCut;
  const rising = FEES.firstMark * (1 + cdiPerSemester) ** ((Math.max(6, month) - 6) / 6);
  return rising + (FEES.secondMark - rising) * secondCut;
}

/** As 100 cotas como um tanque: a linha d'água sobe com o CDI, e só o que passa dela paga performance. */
export default function FundFeesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUND_FEES_TIMELINE[beat] ?? FUND_FEES_TIMELINE[0];
  const month = useTween(now.month, now.move, "easeInOut");
  const drawn = useTween(now.line ? 1 : 0, 1, "easeOut");
  const firstCut = useTween(now.firstCut ? 1 : 0, 0.5, "easeInOut");
  const secondCut = useTween(now.secondCut ? 1 : 0, 0.5, "easeInOut");
  const level = useTransform([month, firstCut, secondCut], ([at = 0, one = 0, two = 0]: number[]) =>
    quotasAt(at, one, two),
  );
  const line = useTransform([month, drawn, firstCut, secondCut], ([at = 0, ink = 0, one = 0, two = 0]: number[]) =>
    lineAt(at, ink, one, two),
  );
  const date = useTransform(month, (value) =>
    now.cash >= 3 ? DATES.length - 1 : Math.max(0, Math.ceil(value - 0.001) - 1),
  );
  const mark = now.secondCut ? FEES.secondMark : now.firstCut ? FEES.firstMark : initial;
  const performance = (now.firstCut ? FEES.firstFee : 0) + (now.secondCut ? FEES.thirdFee : 0);

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>
          {now.cash > 0
            ? "A parte das suas 100 cotas no caixa e na taxa"
            : `Suas 100 cotas · CDI de ${cdiPerSemester * 100}% por semestre`}
        </Figure.Heading>
        <Figure.DayChip day={date} labels={DATES} />
      </div>

      {now.cash > 0 ? (
        <Debt stage={now.cash} />
      ) : (
        <div className="flex min-h-0 flex-1 gap-2">
          <Tank level={level} line={line} mark={mark} showLine={now.line} slice={now.slice} />

          {/* Os três semestres */}
          <div className="flex w-46 shrink-0 flex-col divide-y rounded-lg border bg-card">
            {SEMESTERS.map((semester, index) => (
              <Semester
                key={semester.name}
                {...semester}
                index={index}
                month={month}
                closed={now.results > index}
                running={now.month > index * 6}
              />
            ))}
          </div>
        </div>
      )}

      <Figure.Readout
        items={[
          { label: "Suas cotas", value: <Figure.Live of={[level]} format={displayMoneyWhole} /> },
          { label: "Linha d'água", value: <Figure.Live of={[line]} format={displayMoneyWhole} /> },
          {
            label: "Administração",
            value: (
              <Figure.Live of={[month]} format={(value) => displayMoneyWhole(FEES.management(Math.floor(value)))} />
            ),
            note: `${displayMoney(FEES.monthlyManagement)} no 1º mês`,
          },
          {
            label: "Performance",
            value: <Figure.Counting value={performance} format={displayMoneyWhole} bump />,
          },
        ]}
      />
    </>
  );
}

function Tank({
  level,
  line,
  mark,
  showLine,
  slice,
}: {
  level: MotionValue<number>;
  line: MotionValue<number>;
  mark: number;
  showLine: boolean;
  slice: number;
}) {
  const surface = useTransform(level, top);
  const lineTop = useTransform(line, top);
  const above = useTransform(
    [level, line],
    ([value = 0, limit = 0]: number[]) => `${Math.max(0, height(limit) - height(value))}%`,
  );
  const below = useTransform(
    [level, line],
    ([value = 0, limit = 0]: number[]) => `${Math.max(0, height(value) - height(limit))}%`,
  );
  // A marca só ganha rótulo próprio quando se afasta da linha o bastante para os dois caberem
  const apart = useTransform(line, (value): number => (!showLine || Math.abs(value - mark) > 320 ? 1 : 0));

  return (
    <div className="relative my-2 min-w-0 flex-1">
      <div className="absolute inset-y-0 right-22 left-16">
        <Figure.Grid ticks={TICKS} y={height} format={displayMoneyWhole} />
        <span className="absolute right-full bottom-0 pr-2 font-mono whitespace-nowrap text-xs text-secondary-foreground">
          R$ 0
        </span>

        <div className="absolute inset-0 overflow-hidden border-x-2 border-b-2 border-foreground/60">
          <motion.i className="absolute inset-x-0 bottom-0 bg-primary/15" style={{ top: surface }} />
          {showLine && (
            <>
              <motion.i className="absolute inset-x-0 bg-warning/45" style={{ top: surface, height: above }} />
              <motion.i className={cn("absolute inset-x-0", HATCH)} style={{ top: lineTop, height: below }} />
            </>
          )}
          <motion.i className="absolute inset-x-0 border-t-[2.5px] border-primary/60" style={{ top: surface }} />
          {/* O corte do eixo */}
          <i
            className="absolute inset-x-0 h-2 -skew-y-3 border-y border-input bg-background"
            style={{ bottom: `${BREAK / 2}%` }}
          />
          <span className="absolute inset-x-0 bottom-0 text-center text-xs text-secondary-foreground">
            suas 100 cotas
          </span>
        </div>

        {/* Marca d'água */}
        <i className="absolute inset-x-0 border-t-2 border-dotted border-info" style={{ top: top(mark) }} />
        <motion.span
          className="absolute left-full grid -translate-y-1/2 pl-2 font-mono text-xs whitespace-nowrap text-info"
          style={{ top: top(mark), opacity: apart }}
        >
          <span>marca d'água</span>
          <b>{displayMoneyWhole(mark)}</b>
        </motion.span>

        {/* Linha d'água */}
        {showLine && (
          <>
            <motion.i className="absolute inset-x-0 border-t-2 border-dashed border-primary" style={{ top: lineTop }} />
            <motion.span
              className="absolute left-full grid -translate-y-1/2 pl-2 font-mono text-xs whitespace-nowrap text-primary"
              style={{ top: lineTop }}
            >
              <span>linha d'água</span>
              <b>
                <Figure.Live of={[line]} format={displayMoneyWhole} />
              </b>
            </motion.span>
          </>
        )}

        {/* A fatia do gestor */}
        <Figure.Pin
          show={slice > 0}
          left={50}
          top={height(slice === 3 ? thirdSemester[6] : firstSemester[6])}
          anchor="-translate-x-1/2 -translate-y-full"
        >
          <Badge variant="warning" size="chip" numeric>
            20%: {displayMoneyWhole(slice === 3 ? FEES.thirdFee : FEES.firstFee)}
          </Badge>
        </Figure.Pin>
      </div>
    </div>
  );
}

function MonthCell({ month, index, label }: { month: MotionValue<number>; index: number; label: string }) {
  const filled = useTransform(month, (value) => Math.min(1, Math.max(0, value - index)));
  return (
    <span className="relative overflow-hidden rounded-[3px] border text-center font-mono text-xs">
      <motion.i className="absolute inset-0 origin-left bg-warning/25" style={{ scaleX: filled }} />
      <span className="relative">{label}</span>
    </span>
  );
}

function Semester({
  name,
  year,
  value,
  over,
  fee,
  index,
  month,
  closed,
  running,
}: {
  name: string;
  year: number;
  value: number;
  over: number;
  fee: number;
  index: number;
  month: MotionValue<number>;
  closed: boolean;
  running: boolean;
}) {
  const excess = Math.max(0, value - over);
  return (
    <div className="flex min-h-0 flex-1 flex-col justify-center gap-1.5 px-2.5">
      <div className={cn("flex justify-between text-xs font-semibold", !running && "text-muted-foreground")}>
        {name}
        <span className="font-mono font-normal">{year}</span>
      </div>
      <div className="grid grid-cols-6 gap-0.5">
        {Array.from({ length: 6 }, (_, cell) => (
          <MonthCell key={cell} month={month} index={index * 6 + cell} label={MONTHS[(index * 6 + cell) % 12] ?? ""} />
        ))}
      </div>
      <Figure.Reveal show={closed} enter="pop" className="flex items-end justify-between gap-1">
        <span className="text-xs leading-tight text-secondary-foreground">
          {excess > 0 ? `${displayMoneyWhole(excess)} acima` : "abaixo da linha"}
          <br />
          vai ao gestor
        </span>
        <b className={cn("font-mono text-base font-semibold", fee > 0 ? "text-warning" : "text-success")}>
          {displayMoneyWhole(fee)}
        </b>
      </Figure.Reveal>
    </div>
  );
}

/** A taxa maior que o caixa: paga o que há, fica devendo o resto, e o dinheiro que entra quita a dívida primeiro. */
function Debt({ stage }: { stage: number }) {
  const paid = stage >= 4 ? FEES.due : stage >= 2 ? FEES.paidNow : 0;
  const balance = stage >= 4 ? FEES.left : stage >= 3 ? income : stage >= 2 ? cash - FEES.paidNow : cash;
  const owed = FEES.due - paid;

  return (
    <Figure.Columns
      max={120}
      ticks={[0, 50, 100]}
      format={displayMoneyWhole}
      columns={[
        {
          id: "cash",
          label: "caixa",
          note: stage === 3 && (
            <Badge variant="outline" size="chip" numeric>
              +{displayMoneyWhole(income)} de dividendos
            </Badge>
          ),
          segments: [{ value: balance, tone: "soft" }],
          cap: <Figure.Counting value={balance} format={displayMoneyWhole} />,
        },
        {
          id: "fee",
          label: "performance",
          note: stage >= 4 && (
            <Badge variant="success" size="chip">
              dívida quitada
            </Badge>
          ),
          segments: [
            { value: paid, tone: "fee", text: paid > 0 && `pago ${displayMoneyWhole(paid)}` },
            {
              value: owed,
              tone: "late",
              text: owed > 0 && `${stage >= 2 ? "falta" : "a pagar"} ${displayMoneyWhole(owed)}`,
            },
          ],
          cap: displayMoneyWhole(FEES.due),
        },
      ]}
    />
  );
}
