import { ArrowRight } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { signedMoney, signedNumber } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { CAPITAL_TIMELINE, COMPANY_CAPITAL, companyCapitalExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const MAX = 44_000;
const TICKS = [0, 10_000, 20_000, 30_000, 40_000];

/** O caixa e a empresa do Empreendedor: o lucro que se divide, o que rende, o que se vende e o que encolhe. */
export default function CompanyCapitalIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

const percent = (value: number) => `${signedNumber(value * 100, 1)}%`;

function Scene({ beat }: { beat: number }) {
  const now = CAPITAL_TIMELINE[beat] ?? CAPITAL_TIMELINE[0];
  const split = useTweenNumber(now.split, now.move, "linear");
  const yielded = useTweenNumber(now.yielded, now.move, "linear");
  const sale = useTweenNumber(now.sale, now.move, "linear");
  const slump = useTweenNumber(now.slump, now.move, "linear");
  const example = companyCapitalExample();
  const { profit, reinvested, previous, growth, discount, sold } = COMPANY_CAPITAL;
  const falling = now.step === 3;
  const rate = falling ? COMPANY_CAPITAL.slump : growth;
  const cash = example.paid * split + example.yielded * yielded + example.proceeds * sale;
  const capital = previous + example.kept * split - example.sale * sale - example.lost * slump;

  const flow = [
    {
      from: "lucro",
      text: `${displayPercent(1 - reinvested, 0)}: ${displayMoneyWhole(example.paid)} para o caixa`,
      then: `${displayPercent(reinvested, 0)}: ${displayMoneyWhole(example.kept)} para a empresa`,
    },
    {
      from: "rendimento",
      text: `${displayPercent(growth.monthly, 1)} de ${displayMoneyWhole(example.capital)}`,
      then: `${signedMoney(example.yielded)} no caixa`,
    },
    {
      from: "venda",
      text: `vende ${displayPercent(sold, 0)}: ${displayMoneyWhole(example.sale)}`,
      then: `desconto de ${displayPercent(discount, 0)}: ${displayMoneyWhole(example.proceeds)} no caixa`,
    },
    {
      from: "queda",
      text: `${displayPercent(-COMPANY_CAPITAL.slump.monthly, 1)} de ${displayMoneyWhole(example.left)}`,
      then: "nada cai no caixa",
    },
  ][now.step]!;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>O seu caixa e a empresa</Figure.Heading>
        <Badge variant="label" size="chip" numeric>
          PIB 12 meses {percent(rate.gdp)}
        </Badge>
      </div>
      <div className="grid min-h-6.5 justify-items-end *:[grid-area:1/1]">
        <Figure.Seal show={now.seal === 1} variant="info">
          {displayPercent(reinvested, 0)} ficam na empresa
        </Figure.Seal>
        <Figure.Seal show={now.seal === 2} variant="success">
          {signedMoney(example.yielded)} no caixa
        </Figure.Seal>
        <Figure.Seal show={now.seal === 3} variant="destructive">
          {displayMoneyWhole(example.discounted)} perdidos no desconto
        </Figure.Seal>
        <Figure.Seal show={now.seal === 4} variant="destructive">
          capital {signedMoney(-example.lost)}
        </Figure.Seal>
      </div>

      {/* O movimento do trecho */}
      <div className="grid justify-items-center gap-1 rounded-lg border bg-card px-3 py-1.5 text-xs">
        <b className="font-semibold">Lucro do mês: {displayMoneyWhole(profit)}</b>
        <span className="flex flex-wrap items-center justify-center gap-2 font-mono">
          {flow.text}
          <ArrowRight className="size-3.5" />
          <b className="font-semibold">{flow.then}</b>
        </span>
      </div>

      {/* Os dois tanques, na mesma régua */}
      <div className="grid min-h-0 flex-1 grid-cols-[auto_1fr_1fr] grid-rows-[minmax(0,1fr)_auto] gap-x-12 gap-y-1 px-4 pt-2">
        <div className="relative w-12">
          {TICKS.map((tick) => (
            <span
              key={tick}
              className="absolute right-0 translate-y-1/2 font-mono text-xs whitespace-nowrap text-muted-foreground"
              style={{ bottom: `${(tick / MAX) * 100}%` }}
            >
              {tick ? `${tick / 1_000} mil` : "0"}
            </span>
          ))}
        </div>
        <Figure.Tank max={MAX} level={cash} tone="strong">
          {displayMoneyWhole(cash)}
        </Figure.Tank>
        <Figure.Tank
          max={MAX}
          level={capital}
          tone="market"
          slices={[
            { value: now.step === 2 ? example.sale * sale : 0, tone: "lost" },
            { value: falling ? example.lost * slump : 0, tone: "danger" },
          ]}
        >
          {displayMoneyWhole(capital)}
        </Figure.Tank>
        <span />
        <b className="text-center text-xs font-semibold">Seu caixa</b>
        <span className="grid justify-items-center text-xs">
          <b className="font-semibold">Capital da empresa</b>
          <span className={cn(falling && "text-destructive", now.step === 0 && "invisible")}>
            rende {percent(rate.monthly)} ao mês
          </span>
        </span>
      </div>
    </div>
  );
}
