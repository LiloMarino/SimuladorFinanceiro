import { useNavigate } from "react-router-dom";
import { CompanyRanking } from "@/features/companies/components/company-ranking";
import { useCompanyRanking } from "@/features/companies/hooks/queries/useCompanyRanking";
import { SECTORS } from "@/shared/lib/company-sectors";
import { MARKET_SHARE } from "@/features/companies/lib/company-metrics";
import { CardState } from "@/shared/components/card-state";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { MetricHint } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Card } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayIsoDate, displayMoneyCompact } from "@/shared/lib/utils/display";
import { venturePath } from "@/shared/lib/venture-kinds";
import type { CompanyRoom } from "@/types";
import { byEquity } from "../lib/by-equity";
import { NameCell, OpenCell, OpenHead, RankCell, RankHead } from "./room-cells";
import { RoomEmpty } from "./room-empty";

type Company = CompanyRoom["companies"][number];

/** O ranking dos setores, com o próprio carregamento: a tabela não espera por ele. */
function SectorRankings() {
  const { data: ranking, error, refetch } = useCompanyRanking();

  if (!ranking) {
    return (
      <CardState
        title="Ranking dos setores"
        label="Carregando o ranking dos setores"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar o ranking"
      >
        <Skeleton className="h-48" />
      </CardState>
    );
  }

  return <CompanyRanking ranking={ranking} />;
}

/** A linha de uma empresa; a que quebrou fica sem posição no ranking. */
function CompanyRow({ company, position }: { company: Company; position: number | null }) {
  const navigate = useNavigate();
  const broken = company.broken_on !== null;
  const owner = company.is_mine ? `${company.owner_nickname} (você)` : company.owner_nickname;

  return (
    <TableRow
      variant={company.is_mine && !broken ? "current" : "default"}
      onActivate={() => void navigate(venturePath("company", company.company_id))}
    >
      <RankCell position={position} />
      <NameCell kind="company" name={company.name} ticker={company.ticker} subtitle={owner} />
      <TableCell wrap>
        <span className="flex flex-wrap items-center gap-2">
          {SECTORS[company.sector].label}
          {company.broken_on !== null && (
            <Badge variant="destructive" size="sm">
              Quebrou em {displayIsoDate(company.broken_on)}
            </Badge>
          )}
        </span>
      </TableCell>
      <TableCell numeric>{company.equity === null ? "—" : displayMoneyCompact(company.equity)}</TableCell>
      <TableCell numeric>{broken ? "—" : MARKET_SHARE.format(company.market_share)}</TableCell>
      <TableCell>
        {company.grade === null ? (
          <span className="text-muted-foreground">—</span>
        ) : (
          <CreditGradeMark grade={company.grade} size="sm" />
        )}
      </TableCell>
      <OpenCell />
    </TableRow>
  );
}

/** A aba Empresas: as empresas da sala do maior patrimônio para o menor e o ranking de cada setor. */
export function CompanyTab({ companies }: { companies: Company[] }) {
  const active = byEquity(
    companies.filter((company) => company.broken_on === null),
    (company) => (company.equity === null ? null : Number(company.equity)),
  );
  const broken = companies.filter((company) => company.broken_on !== null);

  return (
    <div className="grid gap-5">
      {companies.length === 0 ? (
        <RoomEmpty title="Nenhuma empresa na sala" />
      ) : (
        <Card size="flush">
          <Table>
            <TableHeader>
              <TableRow>
                <RankHead />
                <TableHead>Nome</TableHead>
                <TableHead>Setor</TableHead>
                <TableHead numeric>Patrimônio</TableHead>
                <TableHead numeric>
                  <span className="inline-flex items-center gap-1">
                    {MARKET_SHARE.label}
                    <MetricHint metric={MARKET_SHARE} />
                  </span>
                </TableHead>
                <TableHead>Nota de risco</TableHead>
                <OpenHead />
              </TableRow>
            </TableHeader>
            <TableBody>
              {active.map((company, index) => (
                <CompanyRow key={company.company_id} company={company} position={index + 1} />
              ))}
              {broken.map((company) => (
                <CompanyRow key={company.company_id} company={company} position={null} />
              ))}
            </TableBody>
          </Table>
        </Card>
      )}

      <SectorRankings />
    </div>
  );
}
