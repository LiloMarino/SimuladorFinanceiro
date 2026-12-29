import type { ReactNode } from "react";
import { Card } from "@/shared/components/ui/card";

/** A faixa de quatro números no topo da página de um banco ou de uma empresa. */
export function KpiStrip({ children }: { children: ReactNode }) {
  return (
    <Card size="flush">
      <div className="grid grid-cols-2 *:px-4 *:py-3.5 *:nth-[2n]:border-l xl:grid-cols-4 xl:*:not-first:border-l">
        {children}
      </div>
    </Card>
  );
}
