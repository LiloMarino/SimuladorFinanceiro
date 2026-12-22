import { displayNumber, displaySignedNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import {
  approvalLoss,
  PREMIUM_APPROVAL_WEIGHTS,
  TREASURY_BASES,
  TREASURY_DEBT_MAX,
  TREASURY_RUNGS,
  TREASURY_TIMELINE,
  treasuryPremium,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

// Escala das barras de taxa, em % ao ano, e das de aprovação, em pontos (6 de prêmio × o maior peso, 2)
const RATE_MAX = 16;
const APPROVAL_MAX = 12;
const TICKS = Array.from({ length: TREASURY_DEBT_MAX / 10 + 1 }, (_, index) => index * 10);
const TOP_PREMIUM = treasuryPremium(TREASURY_DEBT_MAX);

const percent = (value: number) => `${displayNumber(value)}%`;
const premiumText = (premium: number) => (premium < 0.005 ? "0" : displaySignedNumber(premium));

/** O termômetro da dívida sobre o PIB, a régua de prêmios que ele acende e a taxa que cada título novo passa a pagar. */
export default function TreasuryRiskIllustration({ beat, step }: IllustrationProps) {
  const now = TREASURY_TIMELINE[beat] ?? TREASURY_TIMELINE[0];
  // O mercúrio parte do nível do trecho anterior; trecho parado não se move
  const from = now.move === 0 ? now.debt : (TREASURY_TIMELINE[beat - 1]?.debt ?? now.debt);
  const premium = treasuryPremium(now.debt);
  const shown = premiumText(premium);
  const spread = `+ ${premium < 0.005 ? "0" : displayNumber(premium)}`;

  return (
    <Figure.Frame>
      <Figure.Heading>A dívida sobe no termômetro, e o prêmio entra na taxa</Figure.Heading>
      <div className="grid min-h-0 flex-1 grid-cols-[minmax(0,1.12fr)_minmax(0,1fr)] gap-4">
        {/* Termômetro */}
        <div className="flex min-h-0 flex-col">
          <Figure.Thermometer
            max={TREASURY_DEBT_MAX}
            level={now.debt}
            from={from}
            seconds={now.move}
            ticks={TICKS}
            format={(value) => `${value}%`}
            threshold={{ at: 50, above: "acima de 50%, há prêmio", below: "até 50%: sem prêmio" }}
            rungs={TREASURY_RUNGS.map((at) => ({
              at,
              size: treasuryPremium(at) / TOP_PREMIUM,
              label: premiumText(treasuryPremium(at)),
            }))}
            reading={premium / TOP_PREMIUM}
          />
        </div>

        {/* Taxa dos títulos e o governo */}
        <div className="flex min-h-0 flex-col gap-2">
          <Figure.Heading>A taxa dos títulos novos</Figure.Heading>
          <Figure.Rates
            lit={step < 3}
            max={RATE_MAX}
            rates={[
              {
                name: "Prefixado",
                total: percent(TREASURY_BASES.prefixed + premium),
                base: TREASURY_BASES.prefixed,
                premium,
                baseLabel: percent(TREASURY_BASES.prefixed),
                premiumLabel: spread,
              },
              {
                name: "IPCA+",
                total: `IPCA + ${percent(TREASURY_BASES.ipca + premium)}`,
                base: TREASURY_BASES.ipca,
                premium,
                baseLabel: `IPCA + ${percent(TREASURY_BASES.ipca)}`,
                premiumLabel: spread,
              },
              {
                name: "Selic",
                total: `Selic + ${percent(TREASURY_BASES.selic + premium)}`,
                base: TREASURY_BASES.selic,
                premium,
                baseLabel: `Selic + ${percent(TREASURY_BASES.selic)}`,
                premiumLabel: spread,
              },
            ]}
          />
          <Figure.Part lit={step === 3} className="grid gap-1.5 rounded-lg border bg-card px-3 py-2">
            <span className="text-xs text-muted-foreground">O governo</span>
            <b className="text-sm font-semibold">
              {premium < 0.005 ? (
                "não paga prêmio nos títulos novos"
              ) : (
                <>
                  paga <span className="font-mono text-warning">{shown}</span> em cada título novo
                </>
              )}
            </b>
            <span className="text-xs text-secondary-foreground">e perde aprovação:</span>
            <Figure.Impacts
              max={APPROVAL_MAX}
              items={PREMIUM_APPROVAL_WEIGHTS.map(({ group, weight }) => {
                const loss = approvalLoss(premium, weight);
                return { label: group, value: loss, text: loss < 0.05 ? "0" : `−${displayNumber(loss, 1)}` };
              })}
            />
          </Figure.Part>
        </div>
      </div>
    </Figure.Frame>
  );
}
