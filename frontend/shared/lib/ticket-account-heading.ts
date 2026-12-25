import { isSovereignAccount } from "@/shared/lib/active-account";
import type { FundAccount } from "@/types";

/** O cabeçalho da boleta de uma conta que opera: a gestora ou o Fundo Soberano, com o papel de co-gestor quando é o caso. */
export function ticketAccountHeading(account: Pick<FundAccount, "fund_id" | "name" | "role">) {
  const owner = isSovereignAccount(account) ? `pelo ${account.name}` : `pela ${account.name}`;
  return `Operando ${owner}${account.role === "comanager" ? " · você é co-gestor" : ""}`;
}
