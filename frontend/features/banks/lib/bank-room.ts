import type { BankRoom, Pending } from "@/types";

type Bank = BankRoom["banks"][number];

/** Abaixo desta Basileia (fração) o banco está perto do mínimo e a lista avisa. */
export const TIGHT_BASEL = 0.125;

/** Separa a sala no banco do jogador e nos outros, na ordem em que o servidor manda. */
export function bankBlocks(banks: Bank[], playerId: number) {
  return {
    own: banks.filter((bank) => bank.owner_player_id === playerId),
    others: banks.filter((bank) => bank.owner_player_id !== playerId),
  };
}

/** A etapa do capital: oferta de abertura correndo, ação na bolsa ou banco fechado. */
export function bankStage(bank: Pick<Bank, "offer_quotas" | "listed_on">): "offer" | "listed" | "closed" {
  if (bank.offer_quotas !== null) return "offer";
  return bank.listed_on === null ? "closed" : "listed";
}

/** O selo de cada etapa do capital. */
export const BANK_STAGE = {
  closed: { label: "Capital fechado", variant: "secondary" },
  offer: { label: "Oferta aberta", variant: "info" },
  listed: { label: "Na bolsa", variant: "success" },
} as const;

/** A soma do crédito dado pelos bancos da sala, em reais. */
export const roomTotalCredit = (banks: Bank[]) => banks.reduce((sum, bank) => sum + Number(bank.credit), 0);

// As pendências que pedem decisão do jogador num banco
const BANK_DECISIONS: Pending["type"][] = ["BANK_ASSEMBLY_INVITE", "BANK_ASSEMBLY_VOTE"];

/** Quantas decisões pendentes o jogador tem no banco; a chave da pendência termina no id dele. */
export const bankPendingCount = (pending: Pending[], bankId: number) =>
  pending.filter((item) => BANK_DECISIONS.some((type) => item.key === `${type}:${bankId}`)).length;
