import { IssuanceDialog as VentureIssuanceDialog } from "@/features/ventures/components/issuance-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { OFFER_COMMISSION, PREFERENCE_RIGHT } from "@/shared/lib/fund-metrics";
import type { FundDetails } from "@/types";
import { useAnnounceFundIssuance } from "../hooks/mutations/useAnnounceFundIssuance";
import { useFundIssuancePreview } from "../hooks/queries/useFundIssuancePreview";
import { FUND_WORDS } from "../lib/fund-words";
import { InvestorMoneyRow } from "./investor-money-row";
import { IssuanceEstimate } from "./issuance-estimate";

type IssuanceDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  fundId: number;
  fundName: string;
  /** Patrimônio por cota de hoje: o preço fixo da emissão */
  nav: number;
  totalQuotas: number;
  rules: FundDetails["issuance_rules"];
  /** Nulo com o limite desligado na partida */
  investorMoney: FundDetails["investor_money"];
  riskType: FundDetails["leverage"]["risk_type"];
};

/** A emissão de cotas da gestora, com o dinheiro dos investidores e a captação estimada. */
export function IssuanceDialog({
  open,
  onOpenChange,
  fundId,
  fundName,
  nav,
  totalQuotas,
  rules,
  investorMoney,
  riskType,
}: IssuanceDialogProps) {
  const draft = useCountDraft();
  const { preview, isPlaceholderData } = useFundIssuancePreview(fundId, draft.deferred);
  const announce = useAnnounceFundIssuance(fundId);

  return (
    <VentureIssuanceDialog
      open={open}
      onOpenChange={onOpenChange}
      words={FUND_WORDS}
      name={fundName}
      nav={nav}
      totalQuotas={totalQuotas}
      rules={rules}
      draft={draft}
      preview={preview}
      stale={isPlaceholderData}
      rows={
        <>
          {investorMoney && <InvestorMoneyRow money={investorMoney} riskType={riskType} />}
          {draft.valid && preview?.estimate && (
            <IssuanceEstimate
              estimate={preview.estimate}
              decidesAt={`no último dos ${rules.leftover_sessions} pregões da sobra`}
            />
          )}
        </>
      }
      commissionMetric={OFFER_COMMISSION}
      preferenceMetric={PREFERENCE_RIGHT}
      pending={announce.isPending}
      onSubmit={(quotas) => announce.mutate({ quotas }, { onSuccess: () => onOpenChange(false) })}
    />
  );
}
