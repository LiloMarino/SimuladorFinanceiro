import { Factory, Plus } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { MetricHint } from "@/shared/components/metric-hint";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/shared/components/ui/empty";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayIsoDate } from "@/shared/lib/utils/display";
import type { CompanyRoom } from "@/types";
import { SECTORS } from "@/shared/lib/company-sectors";
import { MARKET_SHARE } from "../lib/company-metrics";

/** As empresas da sala, a de quem vê primeiro; quem não tem empresa vê o botão de fundar ou até quando espera. */
export function CompanyRoomList({ room }: { room: CompanyRoom }) {
  const navigate = useNavigate();
  const own = room.companies.filter((company) => company.is_mine && company.broken_on === null);
  const companies = [
    ...room.companies.filter((company) => company.is_mine),
    ...room.companies.filter((company) => !company.is_mine),
  ];
  const canFound = own.length === 0 && room.blocked_until === null;
  const found = canFound && (
    <Button variant="company" nativeButton={false} render={<Link to="/companies/new" />}>
      <Plus />
      Fundar minha empresa
    </Button>
  );
  const wait = own.length === 0 && room.blocked_until && (
    <p className="text-[13px] text-muted-foreground">
      Você poderá fundar outra empresa depois de {displayIsoDate(room.blocked_until)}.
    </p>
  );

  return (
    <>
      {/* Cabeçalho */}
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div className="grid gap-1">
          <h1 className="text-2xl font-bold">Empresas da sala</h1>
          <p className="text-[13px] text-muted-foreground">
            Cada empresa produz e vende num setor, contra as outras da sala e os concorrentes do computador.
          </p>
        </div>
        {companies.length > 0 && found}
        {companies.length > 0 && wait}
      </header>

      {companies.length === 0 ? (
        <Empty variant="dashed">
          <EmptyHeader>
            <EmptyMedia>
              <Factory />
            </EmptyMedia>
            <EmptyTitle>Nenhuma empresa na sala agora</EmptyTitle>
            <EmptyDescription>
              Uma empresa compra material, produz numa fábrica e vende ao preço que o dono escolhe. O lucro sai da
              diferença, e a procura do setor sobe e desce com a economia.
            </EmptyDescription>
          </EmptyHeader>
          {found}
          {wait}
        </Empty>
      ) : (
        <Card size="flush">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Empresa</TableHead>
                <TableHead>Dono</TableHead>
                <TableHead>Setor</TableHead>
                <TableHead numeric>
                  <span className="inline-flex items-center gap-1">
                    {MARKET_SHARE.label}
                    <MetricHint metric={MARKET_SHARE} />
                  </span>
                </TableHead>
                <TableHead>Nota de risco</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {companies.map((company) => {
                const broken = company.broken_on !== null;
                return (
                  <TableRow
                    key={company.company_id}
                    variant={company.is_mine && !broken ? "current" : "default"}
                    onActivate={() => void navigate(`/companies/${company.company_id}`)}
                  >
                    <TableCell wrap>
                      <span className="flex flex-wrap items-center gap-2">
                        {company.name}
                        <Badge variant="company" size="sm">
                          {company.ticker}
                        </Badge>
                        {broken && company.broken_on && (
                          <Badge variant="destructive" size="sm">
                            Quebrou em {displayIsoDate(company.broken_on)}
                          </Badge>
                        )}
                        <span className="text-xs text-muted-foreground">
                          {company.is_mine && !broken ? "abrir o painel" : "ver a empresa"}
                        </span>
                      </span>
                    </TableCell>
                    <TableCell>
                      {company.is_mine ? `${company.owner_nickname} (você)` : company.owner_nickname}
                    </TableCell>
                    <TableCell>{SECTORS[company.sector].label}</TableCell>
                    <TableCell numeric>{broken ? "—" : MARKET_SHARE.format(company.market_share)}</TableCell>
                    <TableCell>
                      {company.grade === null ? (
                        <span className="text-muted-foreground">—</span>
                      ) : (
                        <CreditGradeMark grade={company.grade} size="sm" />
                      )}
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </Card>
      )}
    </>
  );
}
