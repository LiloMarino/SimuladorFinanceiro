import { BankPreferenceDialog } from "@/features/banks/components/shares/bank-preference-dialog";
import { useBankShares } from "@/features/banks/hooks/queries/useBankShares";
import { CompanyPreferenceDialog } from "@/features/companies/components/shares/company-preference-dialog";
import { useCompanyShares } from "@/features/companies/hooks/queries/useCompanyShares";
import { PreferenceDialog } from "@/features/funds/components/preference-dialog";
import type { VentureOffers } from "@/types";

type BankDialogProps = { bankId: number; onClose: () => void };

/** Resolve as ações do banco e abre o diálogo com elas prontas. */
function BankDialog({ bankId, onClose }: BankDialogProps) {
  const { data: shares } = useBankShares(bankId);
  if (!shares) return null;
  return <BankPreferenceDialog open onOpenChange={onClose} shares={shares} />;
}

type CompanyDialogProps = { companyId: number; onClose: () => void };

/** Resolve as ações da empresa e abre o diálogo com elas prontas. */
function CompanyDialog({ companyId, onClose }: CompanyDialogProps) {
  const { data: shares } = useCompanyShares(companyId);
  if (!shares) return null;
  return <CompanyPreferenceDialog open onOpenChange={onClose} shares={shares} />;
}

type OfferPreferenceDialogProps = {
  offer: Pick<VentureOffers["preference"][number], "issuer_kind" | "issuer_id">;
  onClose: () => void;
};

/** A compra da preferência: cada tipo de emissor tem o seu diálogo. */
export function OfferPreferenceDialog({ offer, onClose }: OfferPreferenceDialogProps) {
  if (offer.issuer_kind === "bank") return <BankDialog bankId={offer.issuer_id} onClose={onClose} />;
  if (offer.issuer_kind === "company") return <CompanyDialog companyId={offer.issuer_id} onClose={onClose} />;
  return <PreferenceDialog fundId={offer.issuer_id} open onOpenChange={onClose} />;
}
