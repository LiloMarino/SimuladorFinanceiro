import type { ReactNode } from "react";
import { Separator } from "@/shared/components/ui/separator";
import { displayMoney } from "@/shared/lib/utils/display";
import type { StockDetails } from "@/types";
import { DayChange } from "../day-change";

/** O que o cabeçalho da tela cheia mostra do ativo. */
export type ChartAsset = Pick<StockDetails, "name" | "close" | "change" | "change_pct">;

type FullscreenHeaderProps = {
  ticker: string;
  asset: ChartAsset;
  /** A legenda da vela sob a mira */
  legend: ReactNode;
};

/** O ativo e a legenda da vela, com o espaço do X do diálogo à direita. */
export function FullscreenHeader({ ticker, asset, legend }: FullscreenHeaderProps) {
  return (
    <header className="flex h-12 min-w-0 items-center gap-3 border-b pr-14 pl-3">
      <div className="flex min-w-0 items-baseline gap-2 whitespace-nowrap">
        <span className="font-mono text-[17px] font-bold">{ticker}</span>
        <span className="truncate text-[13px] text-muted-foreground">{asset.name}</span>
        <span className="font-mono text-base font-semibold tabular-nums">{displayMoney(asset.close)}</span>
        <DayChange change={asset.change} change_pct={asset.change_pct} />
      </div>
      <Separator orientation="vertical" className="h-6 self-center" />
      {legend}
    </header>
  );
}
