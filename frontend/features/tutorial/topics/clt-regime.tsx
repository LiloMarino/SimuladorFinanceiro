import { Lock, LockOpen } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useTweenNumber } from "../figure/motion-core";
import { HATCH_PRIMARY, SWATCH } from "../figure/tones";
import { CLT_REGIME, CLT_TIMELINE, cltRegimeExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const MAX = 64_000;
const TICKS = [0, 20_000, 40_000, 60_000];
// A barra do contracheque tem folga para a hora extra
const PAY_MAX = CLT_REGIME.salary * (1 + CLT_REGIME.overtimeRate);

/** Os dois lugares onde a empresa põe dinheiro: o caixa, aberto, e o FGTS, trancado. */
export default function CltRegimeIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function monthChip(month: number) {
  if (month % 12 !== 0) return `mês ${month}`;
  return month === 12 ? "1 ano" : `${month / 12} anos`;
}

function Scene({ beat }: { beat: number }) {
  const now = CLT_TIMELINE[beat] ?? CLT_TIMELINE[0];
  const clock = useTweenNumber(now.month, now.move, "linear");
  const overtime = useTweenNumber(now.overtime, now.move, "linear");
  const health = useTweenNumber(now.health, now.move, "linear");
  const fine = useTweenNumber(now.fine, now.move, "linear");
  const open = useTweenNumber(now.open, now.move, "linear");
  const example = cltRegimeExample();
  const { salary } = CLT_REGIME;
  const month = Math.floor(clock);
  // Com o mês de hora extra depositado, o fundo passa do saldo dos 5 anos
  const balance = now.step >= 2 ? example.fund : example.balance[month]!;
  const fund = balance * (1 - open);
  const cash = example.cash - example.bill * health + example.released * open;
  // Os depósitos correm do primeiro mês até a demissão
  const running = beat > 0 && !now.fired;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>Os dois lugares onde a empresa põe dinheiro</Figure.Heading>
        <Badge variant="label" size="chip" numeric>
          {monthChip(Math.max(1, month))}
        </Badge>
      </div>

      {/* A empresa */}
      <div
        className={cn(
          "flex items-center gap-4 rounded-lg border bg-card px-3 py-1.5",
          now.fired && "border-destructive",
        )}
      >
        <span className="grid shrink-0 text-xs">
          <b className={cn("font-semibold", now.fired && "text-destructive")}>{now.fired ? "Demissão" : "Empresa"}</b>
          <span className="text-muted-foreground">{now.fired ? "o próximo salário não entra" : "paga todo mês"}</span>
        </span>
        <span className={cn("flex h-5 min-w-0 flex-1 gap-px", now.fired && "invisible")}>
          <span
            className={cn(
              "grid place-items-center rounded-[3px] font-mono text-xs text-primary-foreground",
              SWATCH.strong,
            )}
            style={{ width: `${(salary / PAY_MAX) * 100}%` }}
          >
            {displayMoneyWhole(salary)}
          </span>
          <span
            className={cn("rounded-[3px]", HATCH_PRIMARY)}
            style={{ width: `${((example.overtimePay * overtime) / PAY_MAX) * 100}%` }}
          />
        </span>
        <span className="w-48 shrink-0 text-right text-xs">
          {now.overtime ? `+${displayMoneyWhole(example.overtimePay)} de hora extra` : "salário bruto"}
        </span>
      </div>

      {/* Os dois tanques, na mesma régua, com os canos que saem da empresa */}
      <div className="-mt-2 grid min-h-0 flex-1 grid-cols-[auto_1fr_5rem_1fr] grid-rows-[2.5rem_minmax(0,1fr)_auto] gap-x-3 gap-y-1 pr-20">
        <span />
        <div className="col-span-3 grid min-h-6.5 content-center justify-items-center *:[grid-area:1/1]">
          <Figure.Seal show={now.seal === 1} variant="info">
            +{displayMoneyWhole(example.monthlyDeposit)} por mês no FGTS
          </Figure.Seal>
          <Figure.Seal show={now.seal === 2} variant="destructive">
            saúde em dobro: −{displayMoneyWhole(example.bill)}
          </Figure.Seal>
          <Figure.Seal show={now.seal === 3} variant="label">
            PIB negativo: a hora extra é cortada
          </Figure.Seal>
          <Figure.Seal show={now.seal === 4} variant="success">
            +{displayMoneyWhole(example.released)} no seu caixa
          </Figure.Seal>
        </div>

        <div className="relative w-14">
          {TICKS.map((tick) => (
            <span
              key={tick}
              className="absolute right-0 translate-y-1/2 font-mono text-xs text-muted-foreground"
              style={{ bottom: `${(tick / MAX) * 100}%` }}
            >
              {tick ? `${tick / 1_000} mil` : "0"}
            </span>
          ))}
        </div>
        <Figure.Tank max={MAX} level={cash} tone="strong" inflow={{ running }}>
          <span className={cn(cash < 0 && "text-destructive")}>
            {cash < 0 ? "−" : ""}
            {displayMoneyWhole(Math.abs(cash))}
          </span>
        </Figure.Tank>
        {/* Cano entre os tanques, com o cadeado */}
        <div className="relative">
          <div className="absolute -inset-x-3 bottom-2 grid h-10 place-items-center">
            <span className={cn("absolute inset-x-0 h-3", open > 0 ? "bg-success" : "bg-input")} />
            <span
              className={cn(
                "relative grid size-10 place-items-center rounded-full border-2 bg-card",
                open > 0 ? "border-success text-success" : "border-foreground",
              )}
            >
              {open > 0 ? <LockOpen className="size-5" /> : <Lock className="size-5" />}
            </span>
          </div>
          <span className="absolute inset-x-0 bottom-13 text-center text-xs">{open > 0 ? "aberto" : "trancado"}</span>
        </div>
        <Figure.Tank
          max={MAX}
          level={fund}
          tone="gain"
          inflow={{ running }}
          lid={open === 0}
          slices={[{ value: example.fine * fine * (1 - open), tone: "fee" }]}
          marker={{
            value: example.atCdi,
            shown: now.cdi,
            label: (
              <span className="grid font-mono">
                <span>no CDI</span>
                <span>{displayMoneyWhole(example.atCdi)}</span>
                <b className="font-semibold text-destructive">−{displayMoneyWhole(example.cdiGap)}</b>
              </span>
            ),
          }}
        >
          {fine === 1 && open === 0 ? (
            <span className="grid justify-items-center">
              <span className="text-xs">multa +{displayMoneyWhole(example.fine)}</span>
              {displayMoneyWhole(fund)}
            </span>
          ) : (
            displayMoneyWhole(fund)
          )}
        </Figure.Tank>
        <span />
        <span className="grid justify-items-center text-xs">
          <b className="font-semibold">Seu caixa</b>
          <span className={cn(cash < 0 && "text-destructive")}>
            {cash < 0 ? "no cheque especial" : "abre quando você quiser"}
          </span>
        </span>
        <span />
        <span className="grid justify-items-center text-xs">
          <b className="font-semibold">FGTS</b>
          <span>{now.open ? "a demissão abriu" : "abre ao sair do emprego"}</span>
        </span>
      </div>
    </div>
  );
}
