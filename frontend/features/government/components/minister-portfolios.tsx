import { Kpi } from "@/shared/components/kpi";
import { TruncatedText } from "@/shared/components/truncated-text";
import { Card, CardContent } from "@/shared/components/ui/card";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import type { GovernmentPanel } from "@/types";
import { MINISTRY } from "../lib/ministry";
import { PortfolioSlices } from "./frozen-portfolio-card";

/** A carteira de cada ministro, pública para a sala enquanto ele está no cargo. */
export function MinisterPortfolios({ ministers }: { ministers: GovernmentPanel["ministers"] }) {
  if (ministers.length === 0) return null;

  return (
    <div className="grid gap-5 xl:grid-cols-2">
      {ministers.map((minister) => (
        <Card key={minister.ministry}>
          <CardContent>
            <div className="grid min-w-0 content-start gap-3.5">
              <h2 className="text-[15px] font-semibold">
                Carteira de <TruncatedText inline>{minister.nickname}</TruncatedText>, do{" "}
                {MINISTRY[minister.ministry].title}
              </h2>
              <Kpi
                label="Patrimônio"
                value={displayMoneyWhole(minister.total_networth)}
                note="Pública enquanto está no cargo. O ministro segue comprando e vendendo."
              />
              <PortfolioSlices slices={minister.slices} />
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
