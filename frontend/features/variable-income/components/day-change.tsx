import { displayMoney, displaySignedPercent } from "@/shared/lib/utils/display";
import type { StockDetails } from "@/types";

type DayChangeProps = Pick<StockDetails, "change" | "change_pct">;

/** A variação do dia contra o fechamento de ontem, em % e em reais. */
export function DayChange({ change, change_pct }: DayChangeProps) {
  const up = change >= 0;
  return (
    <span className={up ? "text-[13px] text-success" : "text-[13px] text-destructive"}>
      {up ? "▲" : "▼"} {displaySignedPercent(change_pct)} · {up ? "+" : ""}
      {displayMoney(change)} hoje
    </span>
  );
}
