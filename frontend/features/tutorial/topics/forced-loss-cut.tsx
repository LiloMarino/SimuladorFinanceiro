import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { CALL_FLOOR, callPrice, leftAfterSale, MARGIN_EXAMPLE, ownShare } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { callDay, saleDay } = MARGIN_EXAMPLE;
const prices: readonly number[] = MARGIN_EXAMPLE.prices;
const DAYS = ["Compra", "Dia 1", "Dia 2", "Dia 3", "Dia 4", "Dia 5"];
const LAST_POINT = prices.length - 1;

// Dia (índice de `prices`) que cada trecho da linha do tempo mostra: compra, queda, chamada e venda
const DAY_OF_BEAT = [0, 3, callDay, saleDay] as const;
const CALL_BEAT = 2;

const STATUS = ["Aberta", "Aberta", "Chamada de margem", "Vendida na abertura"] as const;

/** O preço caindo dia a dia contra a linha da chamada, e a parte do jogador na operação a cada passo. */
export default function ForcedLossCutIllustration({ beat }: IllustrationProps) {
  const day = DAY_OF_BEAT[beat] ?? 0;
  const price = prices[day] ?? 0;
  const call = callPrice();

  return (
    <Figure.Frame>
      <Figure.Heading>100 ações compradas a R$ 40, com R$ 2.000 emprestados</Figure.Heading>
      <Figure.Lines
        points={prices.length}
        xLabels={DAYS}
        yMin={24}
        yMax={42}
        yTicks={[25, 30, 35, 40]}
        formatY={(value) => displayMoney(value)}
        series={[{ id: "price", values: prices, tone: "strong", reveal: day / LAST_POINT }]}
        refs={[{ value: call, label: `Chamada ${displayMoney(call)}`, lit: beat >= CALL_BEAT, hatch: "below" }]}
        marks={[
          { x: 0, value: prices[0] ?? 0, label: `Compra ${displayMoney(prices[0] ?? 0)}`, lit: true },
          {
            x: DAY_OF_BEAT[1],
            value: prices[DAY_OF_BEAT[1]] ?? 0,
            label: displayMoney(prices[DAY_OF_BEAT[1]] ?? 0),
            lit: beat === 1,
          },
          {
            x: callDay,
            value: prices[callDay] ?? 0,
            label: `Fechou ${displayMoney(prices[callDay] ?? 0)}`,
            lit: beat === CALL_BEAT,
          },
          {
            x: saleDay,
            value: prices[saleDay] ?? 0,
            label: `Venda ${displayMoney(prices[saleDay] ?? 0)}`,
            lit: beat === 3,
            below: true,
          },
        ]}
      />
      <Figure.Readout
        items={[
          { label: "Preço da ação", value: displayMoney(price) },
          {
            label: "Sua parte na operação",
            value: displayPercent(ownShare(price), 1),
            note: beat >= CALL_BEAT ? "abaixo dos 30%" : "mínimo de 30%",
            tone: ownShare(price) < CALL_FLOOR ? "danger" : "default",
          },
          beat === 3
            ? { label: STATUS[beat], value: `Sobram ${displayMoney(leftAfterSale(price))}`, tone: "danger" }
            : { label: "Situação", value: STATUS[beat] ?? STATUS[0], tone: beat === CALL_BEAT ? "danger" : "default" },
        ]}
      />
    </Figure.Frame>
  );
}
