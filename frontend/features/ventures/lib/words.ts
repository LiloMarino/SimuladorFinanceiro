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

export const capitalize = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);
