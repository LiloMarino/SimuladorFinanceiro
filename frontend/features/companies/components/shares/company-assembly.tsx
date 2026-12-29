import { ShareAssembly } from "@/features/ventures/components/share-assembly";
import type { CompanyShares } from "@/types";
import { useAnswerCompanyAssemblyInvite } from "../../hooks/mutations/useAnswerCompanyAssemblyInvite";
import { useCancelCompanyAssembly } from "../../hooks/mutations/useCancelCompanyAssembly";
import { useCastCompanyAssemblyVote } from "../../hooks/mutations/useCastCompanyAssemblyVote";
import { useConveneCompanyAssembly } from "../../hooks/mutations/useConveneCompanyAssembly";
import { useCompanies } from "../../hooks/queries/useCompanies";
import { COMPANY_WORDS } from "../../lib/company-words";

type CompanyAssemblyProps = {
  shares: CompanyShares;
  playerId: number;
  /** A recompra é a defesa do dono durante a votação; nulo quando ele não pode abrir uma */
  onDefend: (() => void) | null;
};

/** A assembleia da empresa: quem pode assumir e o que passa ao novo dono. */
export function CompanyAssembly({ shares, playerId, onDefend }: CompanyAssemblyProps) {
  const { data: room } = useCompanies();
  const companies = room?.companies ?? [];
  const actions = {
    convene: useConveneCompanyAssembly(shares.id),
    cast: useCastCompanyAssemblyVote(shares.id),
    answer: useAnswerCompanyAssemblyInvite(shares.id),
    cancel: useCancelCompanyAssembly(shares.id),
  };

  return (
    <ShareAssembly
      words={COMPANY_WORDS}
      shares={shares}
      playerId={playerId}
      onDefend={onDefend}
      duties="o plano, as fábricas, o aporte, a emissão e a recompra"
      selfAllowed={!companies.some((company) => company.is_mine)}
      taken={companies.map((company) => company.owner_nickname)}
      actions={actions}
    />
  );
}
