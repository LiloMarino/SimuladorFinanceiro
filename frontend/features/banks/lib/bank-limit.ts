import type { BankPanel } from "@/types";

export type LendingStatus = { title: string; action: string; blocked: boolean };

/** O que segura o crédito hoje e o que o dono faz a respeito. */
export function lendingStatus({
  basel,
  minimum_basel: minimum,
  limit,
}: Pick<BankPanel, "basel" | "minimum_basel" | "limit">): LendingStatus {
  // Abaixo do mínimo o banco para de emprestar, de pagar lucro e de captar do público
  if (basel !== null && Number(basel) < Number(minimum)) {
    return {
      title: "A Basileia está abaixo do mínimo: o banco parou de emprestar, de pagar lucro e de captar do público.",
      action: "Aporte dinheiro seu agora, ou espere o crédito em aberto ser pago.",
      blocked: true,
    };
  }
  switch (limit) {
    case "basel":
      return {
        title: "A Basileia segura o crédito: falta dinheiro do próprio banco para emprestar mais.",
        action: "Aporte, deixe mais lucro no banco ou baixe a Basileia alvo na aba Crédito.",
        blocked: false,
      };
    case "cash":
      return {
        title: "O caixa segura o crédito: não sobra dinheiro livre para emprestar.",
        action: "Capte mais na aba Captação, com taxa ou volume maiores.",
        blocked: false,
      };
    case "demand":
      return {
        title: "A procura segura o crédito: o público não tomou tudo o que o banco ofereceu.",
        action: "Mude a divisão entre as notas e as linhas na aba Crédito.",
        blocked: false,
      };
    case null:
      return {
        title: "O banco ainda não emprestou.",
        action: "O primeiro crédito sai no próximo pregão.",
        blocked: false,
      };
  }
}
