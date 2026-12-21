import { displayMoney } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { AVERAGE_LOTS, averagePrice } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { average } = averagePrice(AVERAGE_LOTS);
const SALE = 25;
const MAX = 30;
const TICKS = [0, 10, 20, 30];

const money = (value: number) => `R$ ${value}`;

/** O preço de cada compra, o preço médio entre elas e o lucro por ação de uma venda acima dele. */
export default function AveragePriceIllustration({ step }: IllustrationProps) {
  const [first, second] = AVERAGE_LOTS;

  return (
    <Figure.Frame>
      <Figure.Heading>Preço por ação</Figure.Heading>
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={money}
        columns={[
          {
            id: "first",
            label: "1ª compra, 100",
            note: <b className="font-mono">{displayMoney(first.price)}</b>,
            lit: step === 0 || step === 2,
            segments: [{ value: first.price, tone: "base" }],
          },
          {
            id: "second",
            label: "2ª compra, 100",
            note: <b className="font-mono">{displayMoney(second.price)}</b>,
            shown: step >= 1,
            lit: step === 1 || step === 2,
            segments: [{ value: second.price, tone: "base" }],
          },
          {
            id: "average",
            label: "Preço médio",
            note: <b className="font-mono">{displayMoney(average)}</b>,
            shown: step >= 2,
            lit: step >= 2,
            segments: [{ value: average, tone: "strong" }],
          },
          {
            id: "sale",
            label: "Venda",
            note: <b className="font-mono">+R$ 3,00 por ação</b>,
            shown: step >= 3,
            lit: step >= 3,
            segments: [
              { value: average, tone: "base" },
              { value: SALE - average, tone: "strong", text: "+3" },
            ],
          },
        ]}
      />
    </Figure.Frame>
  );
}
