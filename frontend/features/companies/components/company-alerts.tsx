import { Factory, Wallet } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import type { CompanyPanel } from "@/types";
import { companyAlerts } from "../lib/company-alerts";

const ICON = { cash: Wallet, idle: Factory } as const;

/** Os avisos do painel: caixa para menos de 3 meses e fábrica parada. */
export function CompanyAlerts({ panel }: { panel: CompanyPanel }) {
  const alerts = companyAlerts(panel);
  if (alerts.length === 0) return null;

  return (
    <div className="grid gap-3">
      {alerts.map((alert) => {
        const Icon = ICON[alert.key];
        return (
          <Alert key={alert.key} variant="warning">
            <Icon />
            <AlertDescription>
              <b className="font-semibold">{alert.title}</b> {alert.detail}
            </AlertDescription>
          </Alert>
        );
      })}
    </div>
  );
}
