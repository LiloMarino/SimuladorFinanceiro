import type { ReactNode } from "react";
import { Donut } from "@/shared/components/donut";
import { HOLDING_CLASSES } from "@/shared/lib/holding-classes";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type HoldingDonutProps = {
  composition: FundDetails["composition"];
  size?: number;
  /** A legenda escreve o dinheiro de cada classe além da fatia */
  values?: boolean;
  /** O texto no miolo do anel */
  children?: ReactNode;
};

/** A carteira da gestora por classe de ativo: o anel e a legenda dele. */
export function HoldingDonut({ composition, size, values = false, children }: HoldingDonutProps) {
  return (
    <div className="flex items-center gap-4">
      <Donut
        {...(size === undefined ? {} : { size })}
        slices={composition.map((item) => ({
          key: item.asset_class,
          fraction: Number(item.fraction),
          color: HOLDING_CLASSES[item.asset_class].fill,
        }))}
      >
        {children}
      </Donut>
      <ul className="min-w-0 flex-1">
        {composition.map((item) => (
          <li
            key={item.asset_class}
            className="flex items-center gap-2.5 border-t border-muted py-1.5 text-[13px] first:border-t-0"
          >
            <span className={cn("size-2.5 shrink-0 rounded-[3px]", HOLDING_CLASSES[item.asset_class].color)} />
            <span className="min-w-0 flex-1">{HOLDING_CLASSES[item.asset_class].label}</span>
            {values && <span className="font-mono text-muted-foreground">{displayMoneyWhole(item.value)}</span>}
            <span className="w-10 text-right font-mono font-semibold">{displayPercent(item.fraction, 0)}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
