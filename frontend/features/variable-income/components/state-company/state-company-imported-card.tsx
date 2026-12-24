import { Card, CardContent } from "@/shared/components/ui/card";
import type { StateCompanyDetail } from "@/types";
import { DividendsKpi } from "./state-company-metrics-row";
import { StateCompanyPolicySections } from "./state-company-policy-card";

/** A estatal que já existia na bolsa cabe num cartão: os dividendos de um lado e a política do outro. */
export function StateCompanyImportedCard({ company }: { company: StateCompanyDetail }) {
  const government =
    company.privatized_on === null ? ", e o governo mexe neles com o controle de preço e a política ao lado" : "";

  return (
    <Card>
      <div className="grid gap-x-5 gap-y-6 md:grid-cols-2">
        {/* Dividendos */}
        <CardContent>
          <div className="grid gap-3">
            <DividendsKpi company={company} />
            <p className="text-xs text-muted-foreground">
              Esta estatal já existia na bolsa: o preço e os dividendos seguem a história{government}.
            </p>
          </div>
        </CardContent>

        {/* Política */}
        <div className="grid content-start gap-(--card-spacing)">
          <StateCompanyPolicySections company={company} />
        </div>
      </div>
    </Card>
  );
}
