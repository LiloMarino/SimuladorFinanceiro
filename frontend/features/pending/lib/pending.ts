import { payOverdueLink } from "@/shared/lib/credit";
import { roomPath } from "@/shared/lib/venture-kinds";
import type { Pending, PendingType } from "@/types";

/** A ação que resolve a pendência: o texto do botão e a rota (com o diálogo que a página abre ao chegar). */
export type PendingTarget = {
  label: string;
  to: string;
  state?: { dialog: "vice" | "campaign" | "contribution" | "federation-answer" };
};

/** A página da gestora de uma pendência que carrega `fund_id`; as pessoais seguem para o destino dado. */
const fundLink = (item: Pending, fallback: string) => (item.fund_id === null ? fallback : `/funds/${item.fund_id}`);

const TARGETS: Record<PendingType, (item: Pending) => PendingTarget> = {
  OVERDUE_INSTALLMENT: (item) => ({
    label: "Pagar",
    to: item.fund_id !== null ? fundLink(item, "/credit") : item.loan_id ? payOverdueLink(item.loan_id) : "/credit",
  }),
  NEGATIVE_CASH: () => ({ label: "Ver carteira", to: "/portfolio" }),
  // A chave da chamada é "MARGIN_CALL:<ticker>"; a da conta de uma gestora leva à carteira dela
  MARGIN_CALL: (item) =>
    item.fund_id === null
      ? { label: "Ver ativo", to: `/variable-income/${item.key.split(":")[1]}` }
      : { label: "Ver carteira da gestora", to: `/funds/${item.fund_id}?tab=portfolio` },
  DERIVATIVE_CALL: (item) => ({ label: "Ver carteira", to: fundLink(item, "/portfolio") }),
  IMPEACHMENT_RISK: () => ({ label: "Ver governo", to: "/government" }),
  SELIC_MEETING: () => ({ label: "Marcar a Selic", to: "/government?tab=accounts" }),
  CASH_SHORT: (item) => ({ label: "Ver crédito", to: fundLink(item, "/credit") }),
  STRATEGY_ERROR: () => ({ label: "Religar", to: "/strategies" }),
  UNGUIDED_VOTE: () => ({ label: "Orientar", to: "/government?tab=congress" }),
  VICE_INVITE: () => ({ label: "Responder", to: "/election", state: { dialog: "vice" } }),
  FEDERATION_PROPOSAL: () => ({ label: "Responder", to: "/election", state: { dialog: "federation-answer" } }),
  DEAL_PROPOSAL: () => ({ label: "Responder", to: "/government?tab=accounts&deal=answer" }),
  DEAL_DEMAND: () => ({ label: "Responder", to: "/government?tab=accounts" }),
  CAMPAIGN_OPEN: () => ({ label: "Ver eleição", to: "/election", state: { dialog: "campaign" } }),
  UNPAID_CONTRIBUTION: () => ({ label: "Mudar valor", to: "/election", state: { dialog: "contribution" } }),
  // A chave do convite é "FUND_ASSEMBLY_INVITE:<id da gestora>"
  FUND_ASSEMBLY_INVITE: (item) => ({ label: "Responder", to: `/funds/${item.key.split(":")[1]}` }),
  FUND_ASSEMBLY_VOTE: (item) => ({
    label: "Votar",
    to: item.fund_id === null ? roomPath("fund") : `/funds/${item.fund_id}?tab=assembly`,
  }),
  // A chave das duas é "BANK_ASSEMBLY_…:<id do banco>"
  BANK_ASSEMBLY_INVITE: (item) => ({ label: "Responder", to: `/banks/${item.key.split(":")[1]}?tab=assembly` }),
  BANK_ASSEMBLY_VOTE: (item) => ({ label: "Votar", to: `/banks/${item.key.split(":")[1]}?tab=assembly` }),
  // A chave das duas é "COMPANY_ASSEMBLY_…:<id da empresa>"
  COMPANY_ASSEMBLY_INVITE: (item) => ({ label: "Responder", to: `/companies/${item.key.split(":")[1]}?tab=assembly` }),
  COMPANY_ASSEMBLY_VOTE: (item) => ({ label: "Votar", to: `/companies/${item.key.split(":")[1]}?tab=assembly` }),
  // A chave da proposta é "SUPPLY_PROPOSAL:<id da empresa que recebe>:<id do contrato>"
  SUPPLY_PROPOSAL: (item) => ({ label: "Responder", to: `/companies/${item.key.split(":")[1]}?tab=contracts` }),
  // A chave do convite é "COMANAGER_INVITE:<id da gestora>"
  COMANAGER_INVITE: (item) => ({ label: "Responder", to: `/funds/${item.key.split(":")[1]}` }),
  DIRECTED_ISSUANCE_OFFER: (item) => ({ label: "Responder", to: fundLink(item, roomPath("fund")) }),
  // A chave do aviso é "FUND_DISTRIBUTION_SHORT_CASH:<id da gestora>"
  FUND_DISTRIBUTION_SHORT_CASH: (item) => ({ label: "Ver rendimento", to: `/funds/${item.key.split(":")[1]}` }),
};

export function pendingTarget(item: Pending): PendingTarget {
  return TARGETS[item.type](item);
}

/** Quantas pendências são graves: a contagem do cabeçalho e a cor do número no menu. */
export function severeCount(items: Pending[]): number {
  return items.filter((item) => item.severity === "SEVERE").length;
}

/** "3 graves" ou "1 grave" */
export function severeLabel(count: number): string {
  return `${count} ${count === 1 ? "grave" : "graves"}`;
}

/** As pendências que nasceram entre duas leituras da lista, pela chave. */
export function bornSince(before: ReadonlySet<string>, items: Pending[]): Pending[] {
  return items.filter((item) => !before.has(item.key));
}

/**
 * A gravidade que o ponto do item do menu mostra: a pior entre as pendências cujo botão leva à página dele.
 * O destino decide o item: vermelho se alguma é grave, âmbar se são só avisos. A de um negócio acende só a linha
 * dele em Meus negócios; a de um negócio que o jogador não comanda fica em Pendências.
 */
export function menuDotSeverity(items: Pending[] | undefined, endpoint: string): Pending["severity"] | undefined {
  const mine = (items ?? []).filter((item) => {
    const [path = ""] = pendingTarget(item).to.split("?");
    return path === endpoint || path.startsWith(`${endpoint}/`);
  });
  if (mine.length === 0) return undefined;
  return mine.some((item) => item.severity === "SEVERE") ? "SEVERE" : "WARNING";
}
