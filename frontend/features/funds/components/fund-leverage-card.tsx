import { FundSection } from "@/shared/components/fund-section";
import { FundLeverageHint } from "@/shared/components/fund-leverage-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { Button } from "@/shared/components/ui/button";
import { leverageUsage, RISK_TYPE_LABEL } from "@/shared/lib/fund-risk";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type FundLeverageCardProps = {
  fund: FundDetails;
  /** Abre a troca de tipo; só quem gere a gestora recebe */
  onChangeType?: () => void;
};

/** O tipo de risco da gestora, o limite dele e quanto está em uso. */
export function FundLeverageCard({ fund, onChangeType }: FundLeverageCardProps) {
  const { leverage } = fund;

  return (
    <FundSection
      title={
        <span className="flex items-center gap-1.5">
          Operações alavancadas
          <FundLeverageHint leverage={leverage} />
        </span>
      }
      action={
        onChangeType && (
          <Button size="xs" variant="outline" onClick={onChangeType}>
            Mudar o tipo
          </Button>
        )
      }
    >
      <div>
        <KeyValueRow label="Tipo de risco" value={RISK_TYPE_LABEL[leverage.risk_type]} />
        <KeyValueRow
          label="Limite"
          note={`${displayPercent(leverage.limit, 0)} do patrimônio de hoje`}
          value={displayMoney(leverage.limit_amount)}
        />
        <KeyValueRow
          label="Dinheiro da gestora preso em operações"
          note={leverageUsage(leverage)}
          value={displayMoney(Number(leverage.used) + Number(leverage.pending))}
        />
        {Number(leverage.pending) > 0 && (
          <p className="pt-1 text-xs text-muted-foreground">
            {displayMoney(leverage.pending)} disso está reservado por ordens pendentes.
          </p>
        )}
      </div>
    </FundSection>
  );
}
