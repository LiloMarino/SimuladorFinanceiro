import { displayPercent } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";

type Payoff = NonNullable<OptionPreview["payoff"]>;
type PayoffLine = Payoff["line"];
type PayoffOutcome = Payoff["outcomes"][number];

/** O valor de uma linha quebrada num preço: interpola entre os pontos e segue a última inclinação além deles. */
export function valueAt(line: PayoffLine, price: number) {
  const points = line.map((point) => ({ price: Number(point.price), result: Number(point.result) }));
  const after = points.findIndex((point) => point.price >= price);
  const end = points[after === -1 ? points.length - 1 : Math.max(after, 1)]!;
  const start = points[after === -1 ? points.length - 2 : Math.max(after, 1) - 1]!;
  const slope = (end.result - start.result) / (end.price - start.price);
  return start.result + slope * (price - start.price);
}

/** Como a tabela do vencimento chama cada final: "cai 20%", "no empate". */
export function outcomeName({ kind, change }: Pick<PayoffOutcome, "kind" | "change">) {
  const size = displayPercent(Math.abs(Number(change)), 0);
  const names: Record<PayoffOutcome["kind"], string> = {
    fall: `cai ${size}`,
    today: "no preço de hoje",
    strike: "no combinado",
    break_even: "no empate",
    rise: `sobe ${size}`,
  };
  return names[kind];
}

/**
 * Os pontos do gráfico de vencimento. A linha do servidor traz os preços em que o resultado dobra ou
 * cruza o zero, então o ganho e a perda saem dela direto; o resultado só das ações é uma reta.
 */
export function payoffSeries(line: PayoffLine, sharesOnly: PayoffLine | null) {
  return line.map((point) => {
    const price = Number(point.price);
    const result = Number(point.result);
    return {
      price,
      result,
      gain: Math.max(result, 0),
      loss: Math.min(result, 0),
      shares: sharesOnly ? valueAt(sharesOnly, price) : null,
    };
  });
}

/** O final que o card aponta de início: a ponta em que a opção tem valor, alta na call e queda na put. */
export function startingPrice(payoff: Payoff, kind: OptionPreview["order"]["kind"]) {
  return Number(payoff.outcomes[kind === "CALL" ? payoff.outcomes.length - 1 : 0]!.price);
}

// A fração da faixa de preços em que o mouse gruda num final da tabela
const SNAP_REACH = 0.01;

/** O preço sob o mouse, dentro da faixa do gráfico e em centavos; perto de um final da tabela, o preço dele. */
export function snapToOutcome({ outcomes }: Payoff, price: number) {
  const prices = outcomes.map((outcome) => Number(outcome.price));
  const [low, high] = [Math.min(...prices), Math.max(...prices)];
  const near = prices.find((candidate) => Math.abs(candidate - price) <= (high - low) * SNAP_REACH);
  return near ?? Math.round(Math.min(high, Math.max(low, price)) * 100) / 100;
}

/** O resultado num preço e como a tela chama esse final: "cai 20%", "no empate", "sobe 7%". */
export function outcomeAt(payoff: Payoff, spot: string, price: number) {
  const listed = payoff.outcomes.find((outcome) => Number(outcome.price) === price);
  if (listed) return { price, result: Number(listed.result), name: outcomeName(listed) };

  const change = price / Number(spot) - 1;
  const kind = change < 0 ? "fall" : "rise";
  return {
    price,
    result: Math.round(valueAt(payoff.line, price) * 100) / 100,
    name: outcomeName({ kind, change: String(change) }),
  };
}
