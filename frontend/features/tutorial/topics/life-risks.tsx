import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyCompact, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { MONTHS, signedMoney } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { LIFE_RISKS, LIFE_RISKS_TIMELINE, lifeCash, lifeRisksExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const MIN = -5_000;
const MAX = 42_000;
const TICKS = [0, 10_000, 20_000, 30_000, 40_000];
/** Meses com o caixa escrito sobre a coluna. */
const READ = [0, 3, 6, 11];

/** Um ano do caixa, mês a mês: o salário, o que o sorteio tira e o saldo que sobra. */
export default function LifeRisksIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

const thousands = (value: number) => `${value < 0 ? "−" : ""}${Math.abs(Math.round(value / 1_000))}`;
const short = (value: number) => `${thousands(value)} mil`;

function Scene({ beat }: { beat: number }) {
  const now = LIFE_RISKS_TIMELINE[beat] ?? LIFE_RISKS_TIMELINE[0];
  const months = useTweenNumber(now.months, now.move, "linear");
  const layoff = useTweenNumber(now.layoff, now.move, "linear");
  const health = useTweenNumber(now.health, now.move, "linear");
  const overtime = useTweenNumber(now.overtime, now.move, "linear");
  const example = lifeRisksExample();
  const cash = lifeCash({ layoff, health, overtime });
  const { salary, layoffMonth, healthMonth, overtimeRate } = LIFE_RISKS;
  const healthBill = now.overtime ? example.overtimeHealth : example.health;

  const columns = cash.map((full, month) => {
    // A altura e a leitura da coluna saem deste valor, que cresce com o mês
    const value = full * Math.min(1, Math.max(0, months - month));
    const shown = month < Math.ceil(months);
    const fired = month === layoffMonth && now.layoff === 1;
    const pay = fired ? 0 : salary * (1 + (month >= healthMonth && now.overtime ? overtimeRate : 0));
    const drawn = month === layoffMonth && now.step === 2;
    const read = READ.includes(month) && month < months;
    const cap = read ? short(value) : undefined;
    return {
      id: MONTHS[month]!,
      label: MONTHS[month]!,
      segments: [{ value: shown ? Math.max(0, value) : 0, tone: "soft" as const }],
      ...(value >= 0 && cap && { cap: <span className="rounded-[3px] bg-card px-0.5">{cap}</span> }),
      dip: {
        segments: [{ value: Math.max(0, -value), tone: "danger" as const }],
        shown: shown && value < 0,
        ...(value < 0 && cap && { cap: <span className="text-destructive">{cap}</span> }),
      },
      note: (
        <span className={cn("grid grid-cols-[minmax(0,1fr)] gap-0.5", !shown && "invisible")}>
          <span
            className={cn(
              "rounded-[3px] border font-mono text-xs whitespace-nowrap",
              fired
                ? "border-dashed border-destructive text-destructive"
                : pay > salary
                  ? "border-primary bg-primary text-primary-foreground"
                  : "bg-card",
              drawn && "border-destructive",
            )}
          >
            {pay ? thousands(pay) : "zero"}
          </span>
          <span className="relative flex h-5 justify-center *:absolute">
            {month === layoffMonth - 1 && now.layoff === 1 && <Badge variant="destructive">demissão</Badge>}
            {month === healthMonth && now.health === 1 && (
              <Badge variant="warning">saúde: {signedMoney(-healthBill)}</Badge>
            )}
          </span>
        </span>
      ),
    };
  });

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>
          {now.exempt ? "O mesmo ano, numa profissão que não é demitida" : "Um ano do seu caixa"}
        </Figure.Heading>
        <Badge variant="label" size="chip" numeric>
          Saúde {displayMoneyWhole(healthBill)}
        </Badge>
      </div>
      <div className="grid min-h-6.5 justify-items-end *:[grid-area:1/1]">
        <Figure.Seal show={now.seal === 1} variant="success">
          sobram {displayMoneyWhole(example.saved)} por mês
        </Figure.Seal>
        <Figure.Seal show={now.seal === 2} variant="destructive">
          abril sem salário: {signedMoney(-salary)}
        </Figure.Seal>
        <Figure.Seal show={now.seal === 3} variant="warning">
          um sorteio leva dois meses de despesa
        </Figure.Seal>
        <Figure.Seal show={now.seal === 4} variant="destructive">
          com hora extra: caixa em {signedMoney(example.worst[healthMonth]!)}
        </Figure.Seal>
        <Figure.Seal show={now.seal === 5} variant="success">
          mesmo sorteio, abril com salário
        </Figure.Seal>
      </div>

      <span className="text-xs text-muted-foreground">Salário (em R$ mil) e sorteio de cada mês; embaixo, o caixa</span>
      <div className="relative flex min-h-0 flex-1 flex-col">
        <Figure.Columns
          max={MAX}
          min={MIN}
          ticks={TICKS}
          format={displayMoneyCompact}
          columns={columns}
          dense
          live
          guide={{
            values: example.calm.map((value) => (now.step > 0 ? value : undefined)),
          }}
          overlay={
            <>
              {now.step > 0 && (
                <div className="pointer-events-none absolute top-0 right-1">
                  <Figure.Legend
                    items={[{ swatch: "dash", label: `sem imprevisto: ${displayMoneyWhole(example.calm[11]!)}` }]}
                  />
                </div>
              )}
              {now.overtime === 1 && (
                <span className="pointer-events-none absolute bottom-0 left-1 text-xs text-destructive">
                  abaixo de zero: cheque especial
                </span>
              )}
              {/* Chance de demissão */}
              <Figure.Reveal show={now.odds} className="absolute top-1 left-1 z-20">
                <div className="grid gap-0.5 rounded-lg border bg-card px-3 py-1.5 text-xs">
                  <b className="font-semibold">Chance de demissão no ano</b>
                  {example.odds.map((odd) => (
                    <span key={odd.rate} className="flex justify-between gap-4">
                      <span>desemprego {displayNumber(odd.rate * 100, (odd.rate * 100) % 1 ? 1 : 0)}%</span>
                      <b className="font-mono font-semibold text-destructive">{odd.inHundred} em 100</b>
                    </span>
                  ))}
                </div>
              </Figure.Reveal>
            </>
          }
        />
      </div>
    </div>
  );
}
