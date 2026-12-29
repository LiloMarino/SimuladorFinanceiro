import { OfferDialog as VentureOfferDialog } from "@/features/ventures/components/offer-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { plural } from "@/shared/lib/strategy-orders";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { useOpenFundOffer } from "../hooks/mutations/useOpenFundOffer";
import { offerControl } from "../lib/fund-math";
import { FUND_WORDS } from "../lib/fund-words";
import { InvestorMoneyRow } from "./investor-money-row";

type OfferDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  fundId: number;
  fundName: string;
  /** Patrimônio por cota de hoje: o preço fixo da oferta */
  nav: number;
  /** Pregões da oferta, contando o da abertura */
  sessions: FundDetails["share_rules"]["offer_sessions"];
  /** As cotas do gestor e o total em circulação, para a conta do controle */
  managerQuotas: number;
  totalQuotas: number;
  /** Nulo com o limite desligado na partida */
  investorMoney: FundDetails["investor_money"];
  riskType: FundDetails["leverage"]["risk_type"];
};

/** A oferta pública da gestora, com o dinheiro dos investidores que paga o formador de mercado. */
export function OfferDialog({
  open,
  onOpenChange,
  fundId,
  fundName,
  nav,
  sessions,
  managerQuotas,
  totalQuotas,
  investorMoney,
  riskType,
}: OfferDialogProps) {
  const draft = useCountDraft();
  const openOffer = useOpenFundOffer(fundId);
  const { value: quotas, valid } = draft;
  const control = offerControl(managerQuotas, totalQuotas, valid ? quotas : 0);
  const covered = investorMoney?.offer_quotas_covered;
  const makerBuysLess = valid && covered !== null && covered !== undefined && quotas > Number(covered);

  return (
    <VentureOfferDialog
      open={open}
      onOpenChange={onOpenChange}
      words={FUND_WORDS}
      title={`Oferta pública de ${fundName}`}
      description={`A sala tem ${plural(sessions, "pregão", "pregões")} para comprar cotas novas ao patrimônio por cota de hoje. Só nascem as cotas vendidas, e cada bot compra no máximo 20% da gestora.`}
      draft={draft}
      totalQuotas={totalQuotas}
      nav={nav}
      sessions={sessions}
      raised={valid ? displayMoney(quotas * nav) : null}
      rows={investorMoney && <InvestorMoneyRow money={investorMoney} riskType={riskType} />}
      note={
        makerBuysLess && (
          <p className="text-xs text-muted-foreground">
            O formador de mercado compra menos na abertura, porque o dinheiro dos investidores livre não paga a parte
            inteira dele. A sua oferta segue normalmente.
          </p>
        )
      }
      control={
        valid
          ? { mine: managerQuotas, total: totalQuotas + quotas, share: control.share, keeps: control.keepsControl }
          : null
      }
      pending={openOffer.isPending}
      onSubmit={(count) => openOffer.mutate({ quotas: count }, { onSuccess: () => onOpenChange(false) })}
    />
  );
}
