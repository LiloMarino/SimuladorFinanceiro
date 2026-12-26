import { displayPercent } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";

type PayoffLine = NonNullable<OptionPreview["payoff"]>["line"];

/** O valor de uma linha quebrada num preço: interpola entre os pontos e segue a última inclinação além deles. */
export function valueAt(line: PayoffLine, price: number) {
  const points = line.map((point) => ({ price: Number(point.price), result: Number(point.result) }));
  const after = points.findIndex((point) => point.price >= price);
  const end = points[after === -1 ? points.length - 1 : Math.max(after, 1)]!;
  const start = points[after === -1 ? points.length - 2 : Math.max(after, 1) - 1]!;
  const slope = (end.result - start.result) / (end.price - start.price);
  return start.result + slope * (price - start.price);
}

type PayoffOutcome = NonNullable<OptionPreview["payoff"]>["outcomes"][number];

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
