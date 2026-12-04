import { Badge } from "@/shared/components/ui/badge";
import type { DayHeadlines } from "../../lib/chart-news";
import { NEWS_BOX_WIDTH } from "./chart-config";

type NewsHoverBoxProps = {
  headlines: DayHeadlines;
  /** A posição do pregão apontado e a largura do gráfico, em px */
  barX: number;
  width: number;
  /** A distância da caixa à base do gráfico, em px */
  bottom: number;
};

/** As manchetes do pregão sob a mira, numa caixa acima do selo de notícia. */
export function NewsHoverBox({ headlines, barX, width, bottom }: NewsHoverBoxProps) {
  // A caixa se centra no selo e não passa das bordas do gráfico
  const left = Math.min(Math.max(barX - NEWS_BOX_WIDTH / 2, 4), Math.max(width - NEWS_BOX_WIDTH - 4, 4));

  return (
    <div
      className="pointer-events-none absolute z-30 grid gap-1.5 rounded-xl border bg-popover px-3 py-2.5 text-xs shadow-lg"
      style={{ left, bottom, width: NEWS_BOX_WIDTH }}
    >
      <b className="flex items-center gap-1.5">
        <Badge variant="secondary">N</Badge>
        {headlines.shown.length + headlines.more > 1 ? "Notícias do dia" : "Notícia do dia"}
      </b>
      <ul className="grid gap-1">
        {headlines.shown.map((item) => (
          <li key={item.id}>{item.headline}</li>
        ))}
      </ul>
      {headlines.more > 0 && <span className="text-muted-foreground">mais {headlines.more}</span>}
    </div>
  );
}
