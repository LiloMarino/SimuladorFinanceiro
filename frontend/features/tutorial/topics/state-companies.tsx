import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useTweenNumber } from "../figure/motion-core";
import { STATE_COMPANY, STATE_COMPANY_TIMELINE, stateCompanyExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const HOLD_TOP = 20;
const MONTHS = Array.from({ length: STATE_COMPANY.months }, (_, index) => index);
const billions = (value: number) =>
  `R$ ${(value / 1e9).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} bi`;
const decimal = (value: number, digits = 1) =>
  value.toLocaleString("pt-BR", { minimumFractionDigits: digits, maximumFractionDigits: digits });

/** Uma alavanca, o preço segurado, mexe no governo, no acionista e na inflação de cada mês. */
export default function StateCompaniesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = STATE_COMPANY_TIMELINE[beat] ?? STATE_COMPANY_TIMELINE[0];
  const hold = useTweenNumber(now.hold, now.move);
  const months = useTweenNumber(now.months, now.move, "linear");
  const data = STATE_COMPANY;
  const example = stateCompanyExample(hold);
  const free = stateCompanyExample(0);
  const held = stateCompanyExample(data.hold);
  const top = free.dividends[2]!;
  const cut = hold > 0.5;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <Figure.Heading>Estatal de combustível: vale R$ 100 bi, lucra R$ 8 bi por ano</Figure.Heading>

      {/* A alavanca do preço e quem é dono */}
      <Figure.Part lit className={cn("rounded-lg border bg-card px-3 py-2", now.step > 1 && "border-primary")}>
        <div className="flex items-center gap-3">
          <span className="w-28 shrink-0 text-xs text-secondary-foreground">Segurar o preço na bomba</span>
          <div className="min-w-0 flex-1 px-4">
            <div className="relative h-6">
              <span className="absolute inset-x-0 top-2.5 h-1 rounded-full bg-muted" />
              <span
                className="absolute top-2.5 left-0 h-1 rounded-full bg-primary"
                style={{ width: `${(hold / HOLD_TOP) * 100}%` }}
              />
              <b
                className="absolute top-0 -translate-x-1/2 rounded-md bg-primary px-2 font-mono text-[13px] leading-6 text-primary-foreground"
                style={{ left: `${(hold / HOLD_TOP) * 100}%` }}
              >
                {Math.round(hold)}%
              </b>
            </div>
            <div className="flex justify-between font-mono text-xs text-muted-foreground">
              <span>0%</span>
              <span>10%</span>
              <span>20%</span>
            </div>
          </div>
        </div>
        <div className="mt-1.5 flex gap-px text-xs text-secondary-foreground">
          <span className="w-[51%] border-b-4 border-foreground">51% do governo, que manda</span>
          <span className="w-[49%] border-b-4 border-chart-2 text-right">49% na bolsa, com você</span>
        </div>
      </Figure.Part>

      <div className="flex min-h-0 flex-1 gap-2">
        {/* O governo */}
        <div className="flex min-w-0 flex-1 flex-col gap-1.5 rounded-lg border bg-card px-3 py-2">
          <b className="text-xs font-semibold">O governo</b>
          <span className="text-xs text-muted-foreground">inflação do ano</span>
          <b className={cn("font-mono text-[17px] font-semibold", cut && "text-success")}>
            {cut ? "-" : ""}
            {decimal(example.inflation)} ponto
          </b>
          <span className="mt-2 text-xs text-muted-foreground">dividendo do Tesouro no ano</span>
          <b className="font-mono text-[17px] font-semibold">{billions(example.treasury)}</b>
          {cut && (
            <span className="font-mono text-xs text-destructive">-{billions(free.treasury - example.treasury)}</span>
          )}
          <span className="mt-auto text-xs text-muted-foreground">
            {cut ? "inflação menor ajuda a aprovação" : "o governo leva 51% do dividendo"}
          </span>
        </div>

        {/* O acionista */}
        <div className="flex min-w-0 flex-1 flex-col gap-1.5 rounded-lg border bg-card px-3 py-2">
          <b className="text-xs font-semibold">Você, com {displayMoneyWhole(data.stake)}</b>
          <span className="flex justify-between text-xs">
            <span className="text-muted-foreground">suas ações valem</span>
            <b className={cn("font-mono", cut && "text-destructive")}>{displayMoneyWhole(example.stake)}</b>
          </span>
          <span className="h-2 bg-muted">
            <span
              className={cn("block h-full", cut ? "bg-destructive" : "bg-chart-2")}
              style={{ width: `${(example.stake / data.stake) * 100}%` }}
            />
          </span>
          <span className="text-xs text-muted-foreground">seu dividendo no ano</span>
          <div className="flex min-h-0 flex-1 gap-2">
            {data.payouts.map((policy, index) => {
              const normal = index === 1;
              const value = normal || now.policies ? example.dividends[index]! : free.dividends[index]!;
              const shown = normal || now.policies || now.step > 1;
              return (
                <div key={policy.label} className="flex min-h-0 flex-1 flex-col items-center">
                  <div className="flex min-h-0 w-full flex-1 flex-col items-center justify-end">
                    {shown && (
                      <>
                        <b className={cn("font-mono text-xs", !normal && !now.policies && "text-muted-foreground")}>
                          {displayMoneyWhole(value)}
                        </b>
                        <span
                          className={cn(
                            "w-8",
                            normal ? (cut ? "bg-destructive" : "bg-primary") : "bg-muted-foreground/30",
                          )}
                          style={{ height: `${(value / top) * 75}%` }}
                        />
                      </>
                    )}
                  </div>
                  <span className={cn("text-xs", normal ? "font-semibold" : "text-muted-foreground")}>
                    {policy.label}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* A inflação mês a mês */}
      <div className="flex shrink-0 flex-col gap-1 rounded-lg border bg-card px-3 py-2">
        <div className="flex items-center justify-between gap-2">
          <span className="text-xs whitespace-nowrap text-secondary-foreground">Na inflação de cada mês</span>
          {/* Os dois selos ocupam o mesmo lugar */}
          <div className="grid min-w-0 justify-items-end">
            <Figure.Seal show={now.seal} variant="warning" className="[grid-area:1/1]">
              Espremer encolhe a empresa: preço -{decimal((1 - data.squeezed) * 100)}% em 4 anos
            </Figure.Seal>
            <Figure.Seal show={now.released} variant="destructive" className="[grid-area:1/1]">
              solta o preço: tudo volta num mês
            </Figure.Seal>
          </div>
        </div>
        <div className="flex h-12 items-end gap-1">
          {MONTHS.map((month) => (
            <div key={month} className="grid flex-1 justify-items-center">
              <span className="font-mono text-xs text-muted-foreground">{month + 1}</span>
              <span className={cn("h-3.5 w-full", month < Math.round(months) ? "bg-success" : "bg-muted")} />
            </div>
          ))}
          <div className="grid w-12 justify-items-center">
            {now.released && (
              <>
                <b className="font-mono text-xs text-destructive">+{decimal(held.inflation)}%</b>
                <span className="h-6 w-6 bg-destructive" />
              </>
            )}
            <span className="font-mono text-xs text-muted-foreground">solta</span>
          </div>
        </div>
        <span className="text-xs text-muted-foreground">
          {months > 0 ? `-${decimal(held.monthly, 2)}% em cada mês segurado` : "sem controle: nada muda nos meses"}
        </span>
      </div>
    </div>
  );
}
