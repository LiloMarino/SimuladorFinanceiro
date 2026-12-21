import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { cdbPath, LIQUIDITY } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const DAILY = cdbPath(LIQUIDITY.daily);
const LOCKED = cdbPath(LIQUIDITY.locked);
const MONTHS = DAILY.map((_, month) => (month % 6 === 0 ? `Mês ${month}` : ""));

const thousands = (value: number) => `${(value / 1000).toLocaleString("pt-BR")} mil`;

/** O saldo dos dois CDBs mês a mês, com o mês em que o dinheiro faz falta. */
export default function LiquidityIllustration({ step }: IllustrationProps) {
  // As linhas aparecem inteiras no segundo passo; o primeiro só apresenta os dois títulos
  const reveal = step === 0 ? 0 : 1;

  return (
    <Figure.Frame>
      <Figure.Heading>R$ 10.000 em cada CDB, com o CDI a 10% ao ano</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: "Liquidez diária, 100% do CDI",
            value: displayMoneyWhole(DAILY.at(-1) ?? 0),
            note: "Resgata em qualquer pregão",
          },
          {
            label: "Vence em 2 anos, 115% do CDI",
            value: displayMoneyWhole(LOCKED.at(-1) ?? 0),
            note: step >= 2 ? "Só devolve no vencimento" : "Rende mais",
            tone: step >= 2 ? "danger" : "default",
          },
        ]}
      />
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={DAILY.length}
          xLabels={MONTHS}
          yMin={10_000}
          yMax={12_500}
          yTicks={[10_000, 11_000, 12_000]}
          formatY={thousands}
          series={[
            { id: "daily", values: DAILY, tone: "ink", reveal },
            { id: "locked", values: LOCKED, tone: "strong", reveal },
          ]}
          marks={[
            {
              x: LIQUIDITY.needMonth,
              value: DAILY[LIQUIDITY.needMonth] ?? 0,
              label: "Precisa de R$ 3.000",
              lit: step >= 2,
              below: true,
            },
          ]}
        />
      </div>
      <Figure.Legend
        items={[
          { swatch: "ink", label: "Liquidez diária" },
          { swatch: "strong", label: "Vence em 2 anos" },
        ]}
      />
    </Figure.Frame>
  );
}
