import type { FundDetails } from "@/types";
import { myInviteOf, type Comanager } from "./fund-comanagers";
import { votesToCastOf, type AssemblyCurrent } from "./fund-assembly";
import type { DirectedOffer } from "./fund-directed";
import { preferenceLeftOf } from "@/features/ventures/lib/preference";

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
