import { BASEL } from "@/shared/lib/bank-metrics";
import type { BankShares } from "@/types";

/** A Basileia por extenso; sem crédito dado não há índice. */
export const baselText = (basel: string | null) => (basel === null ? "sem crédito" : BASEL.format(basel));

/** Por que o banco está sem folga para recomprar e o que o dono faz a respeito. */
export function noBuybackRoom({
  basel,
  minimum_basel: minimum,
  credit_paused: paused,
}: Pick<BankShares, "basel" | "minimum_basel" | "credit_paused">): string {
  if (basel !== null && Number(basel) < Number(minimum)) {
    return "A Basileia está abaixo do mínimo: o banco não recompra as próprias ações.";
  }
  if (paused) return "O crédito está pausado: a folga aparece conforme os empréstimos são pagos.";
  return "O dinheiro do banco está emprestado. Pause o crédito para o caixa e a Basileia subirem e abrirem folga.";
}
