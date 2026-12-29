import { VENTURE_KIND, VENTURE_KIND_LIST } from "@/shared/lib/venture-kinds";
import type { MyVentures } from "@/types";

/**
 * A chave do menu que a página aberta acende. A página de um negócio do jogador acende a linha dele,
 * a do negócio de outro acende Negócios da sala, e o formulário de fundar acende Fundar negócio.
 */
export function activeMenuPage(activePage: string, ventures: MyVentures["ventures"]): string {
  const [section, id] = activePage.split("/");
  const kind = VENTURE_KIND_LIST.find((candidate) => VENTURE_KIND[candidate].path === `/${section}`);
  if (!kind) return activePage;
  if (id === "new") return "ventures/new";
  const own = ventures.some((venture) => venture.kind === kind && String(venture.id) === id);
  return own ? `${section}/${id}` : "ventures";
}
