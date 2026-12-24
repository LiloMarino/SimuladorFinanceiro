import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Bounce } from "./shapes";
import { SvgText } from "./svg-text";

// O topo de uma cena de sinal: a legenda das linhas à esquerda e o dinheiro de quem segue a regra à direita

export function SceneLegend({
  items,
}: {
  items: readonly { x: number; label: string; width: number; className: string; opacity?: number }[];
}) {
  return (
    <>
      {items.map((item) => (
        <g key={item.label} opacity={item.opacity}>
          <line x1={item.x} x2={item.x + 16} y1={9} y2={9} className={item.className} strokeWidth={item.width} />
          <SvgText kind="label" x={item.x + 22} y={13}>
            {item.label}
          </SvgText>
        </g>
      ))}
    </>
  );
}

export function MoneyReadout({
  width,
  money,
  tone,
  scale,
  opacity,
}: {
  width: number;
  money: number;
  tone: string;
  scale: number;
  opacity: number;
}) {
  if (opacity <= 0) return null;

  return (
    <g opacity={opacity}>
      <SvgText kind="label" x={width - 92} y={13} textAnchor="end">
        seu dinheiro
      </SvgText>
      <Bounce x={width - 1} y={14} anchor="end" scale={scale} className={cn(tone, "text-[15px]")}>
        {displayMoneyWhole(money)}
      </Bounce>
    </g>
  );
}
