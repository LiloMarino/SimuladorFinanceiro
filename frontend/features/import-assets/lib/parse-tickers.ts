/** Os códigos do texto: separados por vírgula, em maiúsculas, sem vazios e sem repetidos, na ordem digitada. */
export function parseTickers(text: string): string[] {
  const codes = text
    .split(",")
    .map((code) => code.trim().toUpperCase())
    .filter(Boolean);
  return [...new Set(codes)];
}

/** Os códigos já fechados mais os do texto, na ordem de entrada e sem repetidos. */
export function addTickers(codes: readonly string[], text: string): string[] {
  return parseTickers([...codes, text].join(","));
}

/** O texto do campo vira pílulas até a última vírgula; o que vem depois dela é o código em digitação. */
export function closeDraft(codes: readonly string[], text: string): { codes: string[]; draft: string } {
  const parts = text.split(",");
  const draft = (parts.pop() ?? "").trim();
  return { codes: addTickers(codes, parts.join(",")), draft };
}
