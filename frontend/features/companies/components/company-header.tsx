import { Check, Factory } from "lucide-react";
import { Link } from "react-router-dom";
import { FundMark } from "@/shared/components/fund-mark";
import { Badge } from "@/shared/components/ui/badge";
import { displayIsoDate, displayPercent } from "@/shared/lib/utils/display";
import type { CompanyShares, CompanySummary } from "@/types";
import { SECTORS } from "@/shared/lib/company-sectors";

type CompanyHeaderProps = {
  company: CompanySummary;
  owner: boolean;
  /** As ações vistas pelo dono, para a parte dele; indefinido enquanto carregam e para o visitante */
  shares?: CompanyShares | undefined;
};

/** A parte das ações que está com quem consulta. */
const ownerPart = (shares: CompanyShares) => {
  const total = Number(shares.quotas);
  return displayPercent(total > 0 ? Number(shares.my_quotas) / total : 0, 1);
};

/** O nome da empresa, a ação, o setor, o capital e de quem ela é. */
export function CompanyHeader({ company, owner, shares }: CompanyHeaderProps) {
  return (
    <header className="flex flex-wrap items-start justify-between gap-3">
      <div className="flex min-w-0 items-center gap-3">
        <FundMark name={company.name} palette="company" icon={Factory} size="lg" />
        <div className="grid min-w-0 gap-1">
          <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
            {company.name}
            <Badge variant="company">{company.ticker}</Badge>
            <Badge variant="secondary" size="tag">
              {SECTORS[company.sector].label}
            </Badge>
            <Badge variant="outline" size="tag">
              {company.listed ? "Capital aberto" : "Capital fechado"}
            </Badge>
          </h1>
          <p className="text-[13px] text-muted-foreground">
            {owner
              ? "Sua empresa."
              : `Empresa de ${company.owner_nickname}. O preço, a produção e as fábricas são decisões do dono.`}
            {company.listed && (
              <>
                {" "}
                A ação dela é negociada na{" "}
                <Link className="font-semibold text-primary" to={`/variable-income/${company.ticker}`}>
                  renda variável
                </Link>
                .
              </>
            )}
          </p>
        </div>
      </div>
      {owner && (
        <div className="grid justify-items-end gap-1">
          <Badge variant="outline">
            <Check aria-hidden />
            Você é o dono
          </Badge>
          <span className="text-xs text-muted-foreground">
            {shares ? `${ownerPart(shares)} das ações, desde` : "desde"} {displayIsoDate(company.founded_on)}
          </span>
        </div>
      )}
    </header>
  );
}
