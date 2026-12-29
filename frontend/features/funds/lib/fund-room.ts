import type { FundRoomItem, Pending } from "@/types";

/** A gestora é do jogador (conta para fundar outra): ele a gere ou a tem em licença pela presidência. */
export const isHeldBy = (fund: Pick<FundRoomItem, "manager_player_id" | "leave_manager_player_id">, playerId: number) =>
  fund.manager_player_id === playerId || fund.leave_manager_player_id === playerId;

/** O jogador opera a gestora: ela é dele, ou ele é co-gestor ativo dela. */
export const operates = (fund: FundRoomItem, playerId: number) => isHeldBy(fund, playerId) || fund.i_comanage;

/** O patrimônio da gestora: o patrimônio por cota vezes as cotas; nulo enquanto não há patrimônio por cota. */
export const roomNetWorth = (fund: Pick<FundRoomItem, "nav" | "quotas">) =>
  fund.nav === null ? null : Number(fund.nav) * Number(fund.quotas);

/** A fração das cotas em circulação que o jogador tem (0 a 1). */
export const roomShareOf = (fund: Pick<FundRoomItem, "my_quotas" | "quotas">) =>
  Number(fund.quotas) > 0 ? Number(fund.my_quotas) / Number(fund.quotas) : 0;

/** A gestora que o jogador fundou e perdeu para a assembleia; só existe enquanto ele não tem outra. */
export function roomLostFund(funds: FundRoomItem[], playerId: number): FundRoomItem | undefined {
  if (funds.some((fund) => isHeldBy(fund, playerId))) return undefined;
  return funds.find((fund) => fund.founder_player_id === playerId);
}

// As pendências que pedem decisão do jogador numa gestora
const FUND_DECISIONS: Pending["type"][] = [
  "FUND_ASSEMBLY_INVITE",
  "FUND_ASSEMBLY_VOTE",
  "COMANAGER_INVITE",
  "DIRECTED_ISSUANCE_OFFER",
];

/** Quantas decisões pendentes o jogador tem na gestora: convites, votação aberta e oferta dirigida. */
export const roomPendingCount = (pending: Pending[], fundId: number) =>
  pending.filter((item) => item.fund_id === fundId && FUND_DECISIONS.includes(item.type)).length;
