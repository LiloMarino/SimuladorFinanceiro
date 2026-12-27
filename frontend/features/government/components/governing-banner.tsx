import { Lock } from "lucide-react";
import { useGovernmentStatus } from "@/shared/hooks/queries/useGovernmentStatus";
import { useOwnBank } from "@/shared/hooks/useOwnBank";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { displayMoneyWhole, displayShortDate } from "@/shared/lib/utils/display";

/** Faixa sob a topbar enquanto o jogador governa: a carteira congelada e até quando. */
export function GoverningBanner() {
  const { data: status } = useGovernmentStatus();
  const { simulation } = useSimulation();
  const governing = !!status?.is_president && !!status.frozen_until;
  const ownBank = useOwnBank({ enabled: governing && !!simulation?.simulation?.bank_enabled });
  if (!status?.is_president || !status.frozen_until) return null;
  // Sem Vida e profissão o cargo não paga salário
  const salary = Number(status.monthly_salary);

  return (
    <div className="flex items-center gap-2.5 border-t border-warning-soft bg-warning-soft px-7 py-2 text-[13px]">
      <Lock className="size-3.5 shrink-0 text-warning" />
      <b>Você governa: sua carteira está congelada até {displayShortDate(status.frozen_until)}.</b>
      <span className="text-muted-foreground">
        Comprar e vender ficam bloqueados; a sala vê o que você tem.
        {ownBank && " Seu banco segue sozinho com o último plano."}
        {salary > 0 && ` O cargo paga ${displayMoneyWhole(salary)} por mês.`}
      </span>
    </div>
  );
}
