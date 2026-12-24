import { Clock, Pencil } from "lucide-react";
import { useState } from "react";
import { CommandStateCompanyDialog } from "@/shared/components/command-state-company-dialog";
import { MetricHint } from "@/shared/components/metric-hint";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import { POLICY_LABEL } from "@/shared/lib/state-company";
import { cn } from "@/shared/lib/utils";
import { displayMonthYear } from "@/shared/lib/utils/display";
import type { StateCompanyDetail } from "@/types";
import { nextOrderNotice, policyRows } from "../../lib/state-company";
import { STATE_DIVIDEND_POLICY } from "../../lib/state-company-metrics";

type StateCompanyPolicyProps = { company: StateCompanyDetail };

/** O cabeçalho e o corpo da política de dividendos, para o cartão próprio e para o da importada. */
export function StateCompanyPolicySections({ company }: StateCompanyPolicyProps) {
  const [commanding, setCommanding] = useState(false);

  if (company.privatized_on !== null) {
    return (
      <>
        <CardHeader>
          <CardTitle>Política de dividendos</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Vendida em {displayMonthYear(company.privatized_on)}: o governo não decide mais o dividendo dela.
          </p>
        </CardContent>
      </>
    );
  }

  const notice = company.next_order && nextOrderNotice(company, company.next_order);

  return (
    <>
      <CardHeader>
        <CardTitle>
          <span className="inline-flex items-center gap-1">
            Política de dividendos
            <MetricHint metric={STATE_DIVIDEND_POLICY} />
          </span>
        </CardTitle>
        <CardDescription>
          {company.can_command ? "Você escolhe, e a ordem começa sempre num dia 1º." : "Quem escolhe é o presidente."}
        </CardDescription>
        {company.can_command && (
          <CardAction>
            <Button variant="outline" size="xs" onClick={() => setCommanding(true)}>
              <Pencil />
              Mudar
            </Button>
          </CardAction>
        )}
      </CardHeader>
      <CardContent>
        <div className="grid gap-3">
          {/* Ordem que ainda não valeu */}
          {notice && (
            <Alert variant="info" size="sm">
              <Clock />
              <AlertTitle>{notice.title}</AlertTitle>
              {notice.detail && <AlertDescription>{notice.detail}</AlertDescription>}
            </Alert>
          )}

          {/* Linhas das políticas */}
          <div>
            {policyRows(company).map((row) => {
              const active = row.policy === company.dividend_policy;
              return (
                <div
                  key={row.policy}
                  className="grid grid-cols-[88px_minmax(0,1fr)_40px] items-center gap-x-3 gap-y-0.75 border-t border-muted py-2.5 text-[13px] text-muted-foreground"
                >
                  <span className={cn(active && "font-semibold text-foreground")}>{POLICY_LABEL[row.policy]}</span>
                  <Progress
                    value={Math.min(row.fraction * 100, 100)}
                    size="md"
                    indicatorTone={active ? "default" : "muted"}
                    aria-label={`${POLICY_LABEL[row.policy]}: ${row.value}`}
                  />
                  <span className={cn("text-right font-mono", active && "font-semibold text-foreground")}>
                    {row.value}
                  </span>
                  <span className={cn("col-span-2 col-start-2 text-xs", active && "text-foreground")}>
                    {active && <b className="font-semibold">Em vigor. </b>}
                    {row.effect}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </CardContent>
      {commanding && <CommandStateCompanyDialog ticker={company.ticker} onClose={() => setCommanding(false)} />}
    </>
  );
}

/** As políticas de dividendos, com a que vale hoje marcada; o presidente muda por aqui. */
export function StateCompanyPolicyCard({ company }: StateCompanyPolicyProps) {
  return (
    <Card>
      <StateCompanyPolicySections company={company} />
    </Card>
  );
}
