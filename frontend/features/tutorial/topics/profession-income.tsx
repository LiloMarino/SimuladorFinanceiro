import { displayMoneyCompact, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import { signedNumber } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { PROFESSION_INCOME, PROFESSION_INCOME_TIMELINE, professionIncomeExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const TICKS = [0, 4_000, 8_000, 12_000];
const MAX = 12_500;

/** O contracheque do Servidor: as profissões no mesmo salário e, depois, dez anos de renda contra os preços. */
export default function ProfessionIncomeIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PROFESSION_INCOME_TIMELINE[beat] ?? PROFESSION_INCOME_TIMELINE[0];
  const grow = useTweenNumber(now.grow, now.move, "linear");
  const years = useTweenNumber(now.years, now.move, "linear");
  const tax = useTweenNumber(now.tax, now.move, "linear");
  const raise = useTweenNumber(now.raise, now.move, "linear");
  const example = professionIncomeExample(raise, tax);
  const { salary, professions, inflation, extraTax } = PROFESSION_INCOME;

  const columns = now.yearly
    ? example.timeline.map((year, index) => ({
        id: `y${index}`,
        label: `${index + 1}º`,
        shown: index < Math.ceil(years),
        segments: [
          { value: Math.min(year.net, year.price), tone: "strong" as const },
          { value: Math.max(0, year.net - year.price), tone: "gain" as const },
          { value: year.lost, tone: "taxed" as const },
        ],
      }))
    : professions.map((profession, index) => ({
        id: profession.id,
        label: `${profession.name} ${displayNumber(profession.factor, profession.factor === 1 ? 0 : 2)}×`,
        lit: !now.picked || index === 0,
        segments: [
          {
            value: salary * profession.factor * grow,
            tone: index === 0 ? ("strong" as const) : ("base" as const),
            text: grow === 1 ? displayMoneyWhole(salary * profession.factor) : "",
          },
        ],
      }));
  const second = now.step >= 1;
  const rows = [
    { name: "Salário da partida", value: displayMoneyWhole(salary), shown: true },
    {
      name: `Profissão (${professions[0].name}, ${displayNumber(professions[0].factor)}×)`,
      value: signedNumber(example.cut, 0),
      shown: true,
    },
    {
      name: `Inflação do ano (IPCA de ${inflation * 100}%)`,
      value: signedNumber(example.inflationGain, 0),
      shown: second,
    },
    {
      name: `Reajuste acima da inflação (${now.step === 3 ? "zero" : "+1%"})`,
      value: now.step === 3 && raise === 0 ? "R$ 0" : signedNumber(example.raiseGain, 0),
      shown: second,
    },
    {
      name: `Imposto do governo (${now.step === 2 ? `+${extraTax * 100} pontos` : "no normal"})`,
      value: tax === 0 ? "R$ 0" : signedNumber(-example.taxLoss, 0),
      shown: now.step >= 2,
      lost: tax > 0,
    },
  ];

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Heading>
          {now.yearly ? "O contracheque do Servidor, ano a ano" : "O que entra no contracheque do Servidor"}
        </Figure.Heading>
        <div className="grid min-h-6.5 justify-items-end *:[grid-area:1/1]">
          <Figure.Seal show={now.seal === 1} variant="info">
            {displayNumber(professions[0].factor)}× de {displayMoneyWhole(salary)}
          </Figure.Seal>
          <Figure.Seal show={now.seal === 2} variant="success">
            10º ano: {displayMoneyWhole(example.ahead)} acima dos preços
          </Figure.Seal>
          <Figure.Seal show={now.seal === 3} variant="destructive">
            {extraTax * 100}% da renda, todo mês
          </Figure.Seal>
          <Figure.Seal show={now.seal === 4} variant="label">
            compra o mesmo que no 1º ano
          </Figure.Seal>
        </div>
      </div>

      <div className="flex min-h-0 flex-1 flex-col">
        <Figure.Columns
          max={MAX}
          ticks={TICKS}
          format={displayMoneyCompact}
          columns={columns}
          dense={now.yearly}
          guide={{
            values: now.yearly
              ? example.timeline.map((year, index) => (index < Math.ceil(years) ? year.price : undefined))
              : professions.map(() => salary),
          }}
          overlay={
            <div className="pointer-events-none absolute top-0 left-1 text-xs text-secondary-foreground">
              <Figure.Legend
                items={[
                  {
                    swatch: "dash",
                    label: now.yearly
                      ? `mesma compra: ${displayMoneyWhole(example.timeline[Math.ceil(years) - 1]!.price)}`
                      : `salário da partida: ${displayMoneyWhole(salary)}`,
                  },
                ]}
              />
              {now.yearly && (
                <b className="block font-semibold text-foreground">
                  sua renda: {displayMoneyWhole(example.timeline[Math.ceil(years) - 1]!.net)}
                </b>
              )}
            </div>
          }
        />
      </div>

      {/* Contracheque */}
      <div className="shrink-0 rounded-lg border bg-card px-3 py-1 text-xs">
        <div className="flex justify-between border-b py-0.5 font-semibold">
          <span>Contracheque</span>
          <span>{second ? "2º ano" : "1º ano"}</span>
        </div>
        {rows.map((row) => (
          <div key={row.name} className={cn("flex justify-between leading-4.5", !row.shown && "invisible")}>
            <span>{row.name}</span>
            <b className={cn("font-mono font-semibold", row.lost && "text-destructive")}>{row.value}</b>
          </div>
        ))}
        <div className="flex justify-between border-t py-0.5 font-semibold">
          <span>Cai no seu caixa por mês</span>
          <b className="font-mono">{displayMoneyWhole(second ? example.second.net : example.start)}</b>
        </div>
      </div>
    </div>
  );
}
