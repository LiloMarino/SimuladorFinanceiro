import { displayPercent } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";
import { TIGHT_BASEL } from "./bank-room";

export type HoldNote = {
  tone: "info" | "warning" | "destructive";
  title: string;
  detail: string;
  /** Para onde o botão do aviso leva */
  action: "credit" | "capture" | "contribute";
  /** O banco parou de emprestar, de pagar lucro e de captar do público */
  blocked: boolean;
  /** Conta como decisão à espera do dono */
  urgent: boolean;
};

const percent = (value: string | number) => displayPercent(value, 1);

/** O que segura o crédito hoje e o que o dono faz a respeito. */
export function holdNote({
  basel,
  minimum_basel: minimum,
  limit,
  plan,
}: Pick<BankPanel, "basel" | "minimum_basel" | "limit" | "plan">): HoldNote {
  if (basel !== null && Number(basel) < Number(minimum)) {
    return {
      tone: "destructive",
      title: "A Basileia está abaixo do mínimo.",
      detail:
        "O banco parou de emprestar, de pagar lucro e de captar do público. Aporte dinheiro seu agora ou espere o crédito em aberto ser pago.",
      action: "contribute",
      blocked: true,
      urgent: true,
    };
  }
  if (basel !== null && Number(basel) < TIGHT_BASEL) {
    return {
      tone: "warning",
      title: "O capital segura o crédito.",
      detail: `A Basileia está em ${percent(basel)}, perto do mínimo de ${percent(minimum)}. Aporte dinheiro ou deixe os empréstimos vencerem.`,
      action: "contribute",
      blocked: false,
      urgent: true,
    };
  }

  const info = { tone: "info", blocked: false, urgent: false } as const;
  if (plan.credit_paused) {
    return {
      ...info,
      title: "O crédito está pausado.",
      detail: "Os empréstimos em aberto seguem até vencer. Retome o crédito para voltar a emprestar.",
      action: "credit",
    };
  }
  switch (limit) {
    case "basel":
      return {
        ...info,
        title: "A Basileia segura o crédito.",
        detail: "O banco já emprestou até a Basileia alvo. Aporte, deixe mais lucro no banco ou baixe o alvo.",
        action: "credit",
      };
    case "cash":
      return {
        ...info,
        title: "O caixa segura o crédito.",
        detail: plan.capture_paused
          ? "A captação está pausada. Retome a captação para entrar dinheiro novo."
          : "Falta dinheiro captado para emprestar mais. Pague mais nos títulos ou aumente o limite por mês na Captação.",
        action: "capture",
      };
    case "demand":
      return {
        ...info,
        title: "A procura segura o crédito.",
        detail:
          "O público recusou a maior parte do que o banco ofereceu. Cobre menos ou abra outras notas e linhas no Crédito.",
        action: "credit",
      };
    case null:
      return Object.values(plan.capture).some((capture) => capture.enabled)
        ? {
            ...info,
            title: "O banco ainda não emprestou.",
            detail: "O primeiro crédito sai no próximo pregão.",
            action: "credit",
          }
        : {
            ...info,
            title: "O banco ainda não tem o que emprestar.",
            detail: "Ligue um título na Captação para o dinheiro do público entrar.",
            action: "capture",
            urgent: true,
          };
  }
}
