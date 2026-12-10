import type { FundDetails } from "@/types";
import { myInviteOf, type Comanager } from "./fund-comanagers";
import { votesToCastOf, type AssemblyCurrent } from "./fund-assembly";
import type { DirectedOffer } from "./fund-directed";

type Issuance = NonNullable<FundDetails["issuance"]>;

/** O que ainda resta do direito de preferência do jogador na emissão; 0 sem direito ou com tudo usado. */
export const rightsLeftOf = (issuance: Pick<Issuance, "my_rights" | "my_bought">) =>
  issuance.my_rights === null ? 0 : Math.max(Number(issuance.my_rights) - Number(issuance.my_bought ?? 0), 0);

/** O direito que o jogador ainda pode comprar agora: só a emissão aberta na fase de preferência o tem; fora dela, 0. */
export const preferenceLeftOf = (issuance: Pick<Issuance, "closed_on" | "phase" | "my_rights" | "my_bought"> | null) =>
  issuance !== null && issuance.closed_on === null && issuance.phase === "preference" ? rightsLeftOf(issuance) : 0;

export type FundPending = {
  /** O convite de co-gestão feito ao jogador */
  invite: Comanager | undefined;
  /** A oferta de cotas dirigida ao jogador, a quem ele responde */
  directed: DirectedOffer | undefined;
  /** O direito de preferência que ainda resta na emissão aberta, em cotas */
  preferenceLeft: number;
  /** As votações abertas que esperam o voto do jogador */
  votes: AssemblyCurrent[];
};

/** O que espera decisão do jogador nesta gestora: convite, oferta dirigida, preferência da emissão e votação aberta. */
export function fundPending(fund: FundDetails, playerId: number): FundPending {
  const directed = fund.directed_issuance;

  return {
    invite: myInviteOf(fund, playerId),
    directed: directed !== null && directed.buyer_player_id === playerId ? directed : undefined,
    preferenceLeft: preferenceLeftOf(fund.issuance),
    votes: votesToCastOf(fund.assembly),
  };
}

export const fundPendingCount = (pending: FundPending) =>
  (pending.invite ? 1 : 0) + (pending.directed ? 1 : 0) + (pending.preferenceLeft > 0 ? 1 : 0) + pending.votes.length;
