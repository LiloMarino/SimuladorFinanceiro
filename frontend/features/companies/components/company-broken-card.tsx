import { TriangleAlert } from "lucide-react";
import { Link } from "react-router-dom";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";
import type { CompanyPanel, DebentureClaim } from "@/types";
import { claimStory } from "../lib/company-debt";

type CompanyBrokenCardProps = {
  panel: CompanyPanel;
  /** O último dia em que o dono ainda não pode fundar outra; nulo quando já pode */
  blockedUntil: string | null;
};

/** O dono da empresa quebrada: o que aconteceu, o que ficou com os credores e quando dá para fundar outra. */
export function CompanyBrokenCard({ panel, blockedUntil }: CompanyBrokenCardProps) {
  const debt = Number(panel.balance.debt);

  return (
    <Alert variant="destructive">
      <TriangleAlert />
      <AlertTitle>A empresa quebrou em {displayIsoDate(panel.broken_on ?? panel.founded_on)}.</AlertTitle>
      <AlertDescription>
        <p>
          O caixa não pagou o que a empresa devia, e ela foi liquidada: o estoque e as fábricas foram vendidos para
          pagar os credores. As decisões pararam, e os números abaixo são os do último dia dela.
        </p>
        <div className="mb-4 max-w-110">
          <KeyValueRow label="Caixa no último dia" value={displayMoney(panel.balance.cash)} />
          <KeyValueRow label="Devia em debêntures" value={displayMoney(debt)} />
        </div>
        <p>
          {debt > 0
            ? "Os credores recebem o que a venda do estoque e das fábricas render, até o valor que ela devia."
            : "Ela não devia nada em debêntures: não havia credor a pagar."}
        </p>
        {blockedUntil === null ? (
          <div className="flex flex-wrap items-center gap-3">
            <span>Você já pode fundar outra empresa.</span>
            <Button variant="company" size="sm" nativeButton={false} render={<Link to="/companies/new" />}>
              Fundar outra empresa
            </Button>
          </div>
        ) : (
          <p>Você poderá fundar outra empresa depois de {displayIsoDate(blockedUntil)}.</p>
        )}
      </AlertDescription>
    </Alert>
  );
}

/** O credor da empresa quebrada: quanto ela devia a ele e quanto a liquidação pagou ou ainda vai pagar. */
export function CreditorClaims({ claims }: { claims: DebentureClaim[] }) {
  if (claims.length === 0) return null;
  return (
    <div className="grid gap-1">
      {claims.map((claim) => (
        <p key={claim.claim_id}>{claimStory(claim)}</p>
      ))}
    </div>
  );
}
