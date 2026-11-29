export interface ParsedLine {
  readonly words: readonly string[];
  /** O pedaço da palavra em curso já digitado; vazio quando a palavra em curso é nova. */
  readonly token: string;
  /** O índice da palavra em curso: 0 é o nome do comando, 1 em diante são os argumentos. */
  readonly position: number;
}

/** Separa a linha em palavras e acha a palavra em curso. */
export function parseLine(line: string): ParsedLine {
  const words = line.split(/\s+/).filter(Boolean);
  // Linha vazia ou terminada em espaço: a palavra em curso é uma nova, ainda vazia
  const fresh = line === "" || /\s$/.test(line);
  return {
    words,
    token: fresh ? "" : (words.at(-1) ?? ""),
    position: fresh ? words.length : words.length - 1,
  };
}
