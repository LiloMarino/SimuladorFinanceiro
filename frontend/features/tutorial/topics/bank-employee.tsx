import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import { useTweenNumber } from "../figure/motion-core";
import { SWATCH, type Swatch } from "../figure/tones";
import {
  BANK_EMPLOYEE,
  BANK_TIMELINE,
  bankEmployeeExample,
  bankIncome,
  houseCdbRate,
  prefixedRate,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const [LOW_SELIC, HIGH_SELIC] = BANK_EMPLOYEE.selic;
const SELICS = Array.from({ length: HIGH_SELIC - LOW_SELIC + 1 }, (_, index) => LOW_SELIC + index);
const LABELS = SELICS.map((selic) => `${selic}%`);

/** Uma Selic movendo duas coisas: a renda do Bancário, em cima, e as taxas de 3 anos, embaixo. */
export default function BankEmployeeIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

const rate = (value: number) => `${displayNumber(value)}%`;
/** Fração do trilho que a maior barra de juros ocupa. */
const LONGEST_BAR = 0.88;

function Scene({ beat }: { beat: number }) {
  const now = BANK_TIMELINE[beat] ?? BANK_TIMELINE[0];
  const selic = useTweenNumber(now.selic, now.move, "linear");
  const drawn = useTweenNumber(now.drawn, now.move, "linear");
  const rates = useTweenNumber(now.rates, now.move, "linear");
  const house = useTweenNumber(now.house, now.move, "linear");
  const result = useTweenNumber(now.result, now.move, "linear");
  const example = bankEmployeeExample();
  const barScale = Math.max(example.treasuryInterest, example.houseInterest) / LONGEST_BAR;
  const cursor = selic - LOW_SELIC;
  const bars = [
    { name: "Tesouro", tone: "bot", interest: example.treasuryInterest, total: example.treasury },
    { name: "CDB da casa", tone: "gain", interest: example.houseInterest, total: example.house },
  ] as const satisfies readonly { name: string; tone: Swatch; interest: number; total: number }[];
  const legend = [
    { name: "Selic", tone: "muted", value: selic, shown: rates > 0 },
    { name: "Tesouro", tone: "bot", value: prefixedRate(selic), shown: rates > 0 },
    { name: now.bought ? "CDB novo" : "CDB da casa", tone: "gain", value: houseCdbRate(selic), shown: house > 0 },
  ] as const;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>O que a Selic faz com o Bancário</Figure.Heading>
        <Badge variant="label" size="chip" numeric>
          Selic {rate(selic)}
        </Badge>
      </div>
      <div className="grid min-h-6.5 justify-items-end *:[grid-area:1/1]">
        <Figure.Seal show={now.seal === 1} variant="success">
          +{displayMoneyWhole(example.perPoint)} por ponto · {example.high - example.low} pontos: +
          {displayMoneyWhole(example.gain)}
        </Figure.Seal>
        <Figure.Seal show={now.seal === 2} variant="info">
          Selic +{example.high - example.low} pontos · Tesouro +
          {displayNumber(example.treasuryHigh - example.treasuryLow)} ponto
        </Figure.Seal>
        <Figure.Seal show={now.seal === 3} variant="label">
          teto de 1 salário: {displayMoneyWhole(example.highIncome)} por {BANK_EMPLOYEE.years} anos
        </Figure.Seal>
        <Figure.Seal show={now.seal === 4} variant="success">
          +{displayMoneyWhole(example.extra)} no CDB da casa
        </Figure.Seal>
        <Figure.Seal show={now.seal === 5} variant="destructive">
          renda −{displayMoneyWhole(example.gain)} por mês
        </Figure.Seal>
      </div>

      <span className="text-xs text-secondary-foreground">
        Sua renda por mês, conforme a Selic:{" "}
        <b className="font-mono font-semibold text-primary">{displayMoneyWhole(bankIncome(selic))}</b>
      </span>
      <div className="flex min-h-0 flex-2 flex-col">
        <Figure.Lines
          points={SELICS.length}
          yMin={7_000}
          yMax={10_500}
          yTicks={[8_000, 9_000, 10_000]}
          formatY={(value) => `${value / 1_000} mil`}
          series={[{ id: "income", values: SELICS.map(bankIncome), tone: "strong", reveal: drawn }]}
          cursor={drawn === 1 ? cursor : undefined}
          marks={[{ id: "income", x: cursor, value: bankIncome(selic), label: "", lit: drawn === 1 }]}
        />
      </div>

      <div className="flex flex-wrap gap-x-4 text-xs text-secondary-foreground">
        <span>Taxa de 3 anos, ao ano</span>
        {legend.map((item) => (
          <span key={item.tone} className={cn("inline-flex items-center gap-1.5", !item.shown && "invisible")}>
            <span className={cn("h-0.5 w-4", SWATCH[item.tone])} />
            {item.name} <b className="font-mono font-semibold">{rate(item.value)}</b>
          </span>
        ))}
      </div>
      <div className="flex min-h-0 flex-3 flex-col">
        <Figure.Lines
          points={SELICS.length}
          xLabels={LABELS}
          yMin={8}
          yMax={16.6}
          yTicks={[10, 12, 14, 16]}
          formatY={(value) => `${value}%`}
          series={[
            { id: "selic", values: SELICS, tone: "muted" as const, reveal: rates, dashed: true },
            { id: "treasury", values: SELICS.map(prefixedRate), tone: "bot" as const, reveal: rates },
            { id: "house", values: SELICS.map(houseCdbRate), tone: "gain" as const, reveal: house },
          ].filter((line) => line.reveal > 0)}
          cursor={rates === 1 ? cursor : undefined}
          refs={[
            {
              value: example.houseHigh,
              label: `seu CDB: ${rate(example.houseHigh)} até vencer`,
              lit: now.bought,
              tone: "gain",
            },
          ]}
          marks={[
            { id: "treasury", x: cursor, value: prefixedRate(selic), label: "", lit: rates === 1 },
            { id: "house", x: cursor, value: houseCdbRate(selic), label: "", lit: house === 1 },
          ]}
        />
      </div>

      {/* Um salário aplicado */}
      <div className={cn("grid shrink-0 gap-1 text-xs", !now.deposit && "opacity-30")}>
        <span className="text-secondary-foreground">1 salário aplicado por {BANK_EMPLOYEE.years} anos</span>
        {bars.map((bar) => (
          <div key={bar.name} className="grid grid-cols-[6rem_minmax(0,1fr)_5rem] items-center gap-2">
            <b className="font-semibold">{bar.name}</b>
            <span className="h-4 rounded-[4px] border bg-card">
              <span
                className={cn(
                  "flex h-full items-center rounded-[3px] px-2 font-mono whitespace-nowrap",
                  SWATCH[bar.tone],
                )}
                style={{ width: `${((bar.interest * result) / barScale) * 100}%` }}
              >
                {result === 1 && <span className="text-white">+{displayMoneyWhole(bar.interest)} de juros</span>}
              </span>
            </span>
            <b className="text-right font-mono font-semibold">{result === 1 ? displayMoneyWhole(bar.total) : ""}</b>
          </div>
        ))}
      </div>
    </div>
  );
}
