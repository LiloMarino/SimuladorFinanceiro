import { displayMoneyWhole } from "@/shared/lib/utils/display";
import type { GuidedScript } from "../script-types";
import { frames, recording } from "./loan.frames";

/**
 * Roteiro dos testes do motor: contratar um empréstimo e deixar dois meses passarem na passagem rápida.
 * Fica fora do registro dos tutoriais.
 */
const amount = Number(recording.amount);
const { termMonths, frameOf } = recording;
const loan = `${displayMoneyWhole(amount)} em ${termMonths} meses`;

export const script: GuidedScript = {
  id: "loan",
  simulationId: recording.simulationId,
  screens: ["portfolio", "credit"],
  intro: "Um objetivo de cada vez.",
  frames,
  answers: [],
  objectives: [
    {
      id: "contract-loan",
      title: "Contratar um empréstimo",
      hint: `Em Crédito, pegue ${loan}.`,
      trigger: {
        kind: "request",
        method: "post",
        url: "/api/credit/loans",
        body: { amount, term_months: termMonths },
        frame: frameOf.loan,
        refusal: `Este tutorial pede ${loan}.`,
      },
      completed: () => `Pegou ${loan}: o dinheiro entrou no caixa.`,
      summary: () => `Pegou ${loan}.`,
      holdTime: "O tempo anda depois do empréstimo.",
      pointers: [{ screen: "/credit", target: "loan-submit", balloon: `Pegue ${loan}.` }],
    },
    {
      id: "two-months",
      title: "Deixar dois meses passarem",
      hint: "Aperte o play no topo.",
      trigger: { kind: "time", frame: frameOf.arrival },
      completed: () => "Dois meses passaram.",
      summary: () => "Março chegou.",
      holdTime: "Aperte o play para o tempo andar.",
      pointers: [{ screen: "", target: "play", balloon: "Aperte o play." }],
    },
  ],
  finish: () => "Fim do roteiro.",
};
