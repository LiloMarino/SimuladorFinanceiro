/** As palavras com que a gestora e o banco falam da mesma coisa: a venda de partes, a recompra e a troca de comando. */
export type VentureWords = {
  /** A cor dos botões e das escolhas */
  tone: "fund" | "bank" | "company";
  unit: string;
  units: string;
  holder: string;
  holders: string;
  chief: string;
  /** O que a assembleia entrega: "a gestão", "o comando" */
  seat: string;
  /** "a gestora", "o banco" */
  theEntity: string;
  /** "da gestora", "do banco" */
  ofEntity: string;
  /** "na gestora", "no banco" */
  inEntity: string;
};

/** O que o banco e a empresa dizem a mais, nas telas das ações. */
export type ShareWords = VentureWords & {
  /** O artigo antes do nome: "do Banco Aurora", "da Lojas Ipê" */
  of: "do" | "da";
  pronoun: "ele" | "ela";
  /** "sozinho", "sozinha" */
  alone: string;
  /** O limite de um comando por jogador, dito a quem convoca */
  oneEach: string;
};

export const capitalize = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);
