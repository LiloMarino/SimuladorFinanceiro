import type { ComponentProps } from "react";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { CLOSES } from "../lib/indicator-examples";

type LinesProps = ComponentProps<typeof Figure.Lines>;

/** O fechamento dos 70 pregões do exemplo, em cima, com as linhas e os pontos que o tópico pede. */
export function PricePanel({
  reveal,
  lit = true,
  series = [],
  marks = [],
  refs = [],
}: {
  reveal: number;
  lit?: boolean;
  series?: LinesProps["series"];
  marks?: LinesProps["marks"];
  refs?: LinesProps["refs"];
}) {
  return (
    <Figure.Lines
      points={CLOSES.length}
      yMin={22}
      yMax={40}
      yTicks={[24, 30, 36]}
      formatY={displayMoneyWhole}
      series={[{ id: "price", values: CLOSES, tone: "strong", reveal, lit }, ...series]}
      marks={marks}
      refs={refs}
    />
  );
}
