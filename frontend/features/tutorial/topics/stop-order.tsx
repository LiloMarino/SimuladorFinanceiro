import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

// O preço do exemplo, pregão a pregão: oscila acima do gatilho, toca R$ 18 no pregão 6 e segue caindo até R$ 15
const PRICES = [20, 20.4, 19.6, 19.9, 19.1, 18.6, 18, 17.2, 16.4, 15.6, 15];
const TOUCH = 6;
const REVEAL = [0.15, TOUCH / (PRICES.length - 1) - 0.12, TOUCH / (PRICES.length - 1), 1];

const money = (value: number) => `R$ ${value}`;

/** O preço oscila acima do gatilho, toca R$ 18 e a venda executa; sem ela, a queda seguiria até R$ 15. */
export default function StopOrderIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Comprou a R$ 20,00 com uma venda com gatilho em R$ 18,00</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: "Gatilho",
            value: "R$ 18,00",
            note: step >= 2 ? "Tocou: vendeu com −10%" : "A ordem espera",
            lit: step <= 2,
          },
          {
            label: "Sem o gatilho",
            value: "R$ 15,00",
            note: "Perda de 25%",
            tone: "danger",
            lit: step === 3,
          },
        ]}
      />
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={PRICES.length}
          yMin={14}
          yMax={21}
          yTicks={[15, 18, 20]}
          formatY={money}
          series={[{ id: "price", values: PRICES, tone: "strong", reveal: REVEAL[step] ?? 1 }]}
          refs={[{ value: 18, label: "Gatilho", lit: true, hatch: "below" }]}
          marks={[{ x: TOUCH, value: 18, label: "Vendeu", lit: step >= 2 }]}
        />
      </div>
    </Figure.Frame>
  );
}
