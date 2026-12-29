import { buttonVariants } from "@/shared/components/ui/variants/buttonVariants";
import { cn } from "@/shared/lib/utils";
import type { FundAccount } from "@/types";

export const fundAccount: FundAccount = {
  fund_id: 3,
  name: "Aurora Gestão",
  ticker: "AURO11",
  cash: "96300.00",
  frozen_until: null,
  automatic: false,
  eliminated_on: null,
  eliminated_by_break: false,
  role: "manager",
};

export const sovereignAccount: FundAccount = { ...fundAccount, fund_id: 9, name: "Fundo Soberano", role: "president" };

const unescape = (markup: string) => markup.replaceAll("&amp;", "&").replaceAll("&gt;", ">").replaceAll("&#x27;", "'");

/** O texto da marcação, com o espaço fixo do dinheiro trocado pelo comum. */
export const textOf = (markup: string) =>
  unescape(markup.replace(/<!-- -->/g, "").replace(/<[^>]+>/g, " ")).replace(/\s+/g, " ");

/** O botão com o rótulo pedido: as classes (cor e tamanho), o tipo e se está apagado. */
export function buttonOf(html: string, label: string) {
  const found = [...html.matchAll(/<button([^>]*)>(.*?)<\/button>/gs)].find(
    ([, , content]) => textOf(content ?? "").trim() === label,
  );
  if (!found) throw new Error(`Sem o botão "${label}"`);
  const attributes = unescape(found[1] ?? "");
  return {
    className: /class="([^"]*)"/.exec(attributes)?.[1],
    type: /type="([^"]*)"/.exec(attributes)?.[1],
    disabled: / disabled=""/.test(attributes),
  };
}

export const buttonClass = (...options: Parameters<typeof buttonVariants>) => cn(buttonVariants(...options));
