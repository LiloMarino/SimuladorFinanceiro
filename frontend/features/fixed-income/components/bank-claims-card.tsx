import { Card, CardFooter, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { InfoHint } from "@/shared/components/info-hint";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";
import type { PortfolioState } from "@/types";

type BankClaimsCardProps = { claims: NonNullable<PortfolioState["bank_claims"]> };

/** O que a conta tem a receber de bancos quebrados: o que o FGC garante, o que depende do rateio e quando sai. */
export function BankClaimsCard({ claims }: BankClaimsCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>A receber de banco quebrado · {displayMoney(claims.value)}</CardTitle>
      </CardHeader>
      <Table density="compact">
        <TableHeader>
          <TableRow>
            <TableHead>Título</TableHead>
            <TableHead numeric>Valia na quebra</TableHead>
            <TableHead numeric>Garantido pelo FGC</TableHead>
            <TableHead numeric>
              <span className="inline-flex items-center gap-1">
                Depende do rateio
                <InfoHint label="O que é o rateio">
                  A divisão do que sobrar do banco entre quem aplicou nele. Ex.: se sobrar o bastante para 40%, de cada
                  R$ 100 que passam da garantia voltam R$ 40.
                </InfoHint>
              </span>
            </TableHead>
            <TableHead numeric>Pagamento a partir de</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {claims.items.map((claim) => (
            <TableRow key={claim.id}>
              <TableCell wrap>
                {claim.title_name}
                <span className="block text-xs text-muted-foreground">
                  {claim.bank_name} quebrou em {displayIsoDate(claim.broken_on)}
                </span>
              </TableCell>
              <TableCell numeric>{displayMoney(claim.value)}</TableCell>
              <TableCell numeric>{displayMoney(claim.covered)}</TableCell>
              <TableCell numeric>{displayMoney(Number(claim.value) - Number(claim.covered))}</TableCell>
              <TableCell numeric>{displayIsoDate(claim.payday)}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
      <CardFooter>
        <p className="text-xs text-muted-foreground">
          O título parou de render no dia da quebra. O dinheiro cai no caixa sozinho, e o imposto sai no pagamento, só
          sobre o que passar do que foi aplicado.
        </p>
      </CardFooter>
    </Card>
  );
}
