import { TriangleAlert } from "lucide-react";
import { Link } from "react-router-dom";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { displayIsoDate, displayMoney, displaySignedMoney } from "@/shared/lib/utils/display";
import type { CompanySummary } from "@/types";
import { useCompanyClaims } from "../hooks/queries/useCompanyClaims";
import { claimStory, liquidationStory } from "../lib/company-debt";
import { SECTORS } from "@/shared/lib/company-sectors";
import { ClosedMonthsCard } from "./closed-months-card";

type CompanyBrokenProps = {
  company: CompanySummary;
  /** O último dia em que quem consulta ainda não pode fundar outra; nulo quando já pode */
  blockedUntil: string | null;
};

/** O acerto da quebra: o que a empresa tinha, o que a venda rendeu e o que os credores receberam. */
function LiquidationCard({ liquidation }: { liquidation: NonNullable<CompanySummary["liquidation"]> }) {
  const left = Number(liquidation.cash) + Number(liquidation.proceeds) - Number(liquidation.paid);

  return (
    <Card>
      <CardHeader>
        <CardTitle>O acerto da quebra</CardTitle>
      </CardHeader>
      <CardContent>
        <KeyValueRow label="Caixa no último dia" value={displaySignedMoney(liquidation.cash)} />
        <KeyValueRow label="Venda do estoque e das fábricas" value={displayMoney(liquidation.proceeds)} />
        <KeyValueRow label="Devia em debêntures" value={displayMoney(liquidation.owed)} />
        <KeyValueRow label="Pago aos credores" value={displayMoney(liquidation.paid)} />
        <KeyValueRow label="Sobrou para os donos das ações" value={displayMoney(Math.max(0, left))} total />
        <p className="pt-2 text-xs text-muted-foreground">{liquidationStory(liquidation)}</p>
      </CardContent>
    </Card>
  );
}

/** A empresa que quebrou: o que aconteceu e o acerto com os credores. O dono vê também os meses dela e
 * quando pode fundar outra. */
export function CompanyBroken({ company, blockedUntil }: CompanyBrokenProps) {
  usePageLabel(company.name);
  // Quem tinha debêntures dela vê quanto recebeu
  const { data: claims = [] } = useCompanyClaims(company.company_id);

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <header className="grid gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {company.name}
          <Badge variant="company">{company.ticker}</Badge>
        </h1>
        <p className="text-[13px] text-muted-foreground">
          {company.is_mine ? "Sua empresa" : `Empresa de ${company.owner_nickname}`}, no setor{" "}
          {SECTORS[company.sector].label.toLowerCase()}, fundada em {displayIsoDate(company.founded_on)}.
        </p>
      </header>

      {/* O que aconteceu */}
      <Alert variant="destructive">
        <TriangleAlert />
        <AlertTitle>A empresa quebrou em {displayIsoDate(company.broken_on ?? company.founded_on)}.</AlertTitle>
        <AlertDescription>
          <p>
            O caixa não deu para o que ela tinha a pagar. O estoque e as fábricas foram vendidos pela metade do valor
            para pagar os credores, e ela saiu do mercado e da bolsa.
          </p>
          {claims.map((claim) => (
            <p key={claim.claim_id}>{claimStory(claim)}</p>
          ))}
          {company.is_mine &&
            (blockedUntil === null ? (
              <div className="flex flex-wrap items-center gap-3">
                <span>Você já pode fundar outra empresa.</span>
                <Button variant="company" size="sm" nativeButton={false} render={<Link to="/companies/new" />}>
                  Fundar outra empresa
                </Button>
              </div>
            ) : (
              <p>Você poderá fundar outra empresa depois de {displayIsoDate(blockedUntil)}.</p>
            ))}
        </AlertDescription>
      </Alert>

      {company.liquidation && <LiquidationCard liquidation={company.liquidation} />}

      {/* O caminho até a quebra, só para o dono */}
      {company.is_mine && <ClosedMonthsCard companyId={company.company_id} />}
    </div>
  );
}
