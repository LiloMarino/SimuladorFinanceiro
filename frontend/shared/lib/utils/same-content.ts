import { hashKey } from "@tanstack/react-query";

/** Dois valores têm o mesmo conteúdo: a ordem das chaves dos objetos e a escrita do número ficam de fora. */
export const sameContent = (left: unknown, right: unknown) =>
  hashKey([{ value: left }]) === hashKey([{ value: right }]);
