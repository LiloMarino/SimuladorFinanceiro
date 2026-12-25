import type { GuidedScript } from "../lib/script-types";

export type GuidedTutorialMeta = {
  id: string;
  title: string;
  /** O que o jogador aprende, em uma frase. */
  teaches: string;
  /** Tempo médio de jogo. */
  duration: string;
  /** O roteiro gravado é grande: só é baixado quando o tutorial abre. */
  load: () => Promise<GuidedScript>;
};

/** Cada tutorial é um arquivo de roteiro; o novo entra aqui com o título e o que ensina. */
export const guidedTutorials: readonly GuidedTutorialMeta[] = [
  {
    id: "first-match",
    title: "Primeira partida",
    teaches: "Comprar uma ação, aplicar em renda fixa, deixar o mês virar e comparar com o CDI.",
    duration: "5 min",
    load: () => import("./first-match").then((module) => module.script),
  },
  {
    id: "election",
    title: "Ganhe a eleição",
    teaches: "Fundar um partido, prometer, fazer campanha, ler as pesquisas, vencer o 2º turno e tomar posse.",
    duration: "7 min",
    load: () => import("./election").then((module) => module.script),
  },
  {
    id: "government",
    title: "Governe o país",
    teaches: "Aprovar uma medida no Congresso, ler o efeito na aprovação e nas contas e disputar a reeleição.",
    duration: "7 min",
    load: () => import("./government").then((module) => module.script),
  },
  {
    id: "fund",
    title: "Abra a sua gestora",
    teaches: "Fundar uma gestora, abrir a oferta, render acima do CDI e emitir cotas, vendo a taxa e a diluição.",
    duration: "7 min",
    load: () => import("./fund").then((module) => module.script),
  },
];
