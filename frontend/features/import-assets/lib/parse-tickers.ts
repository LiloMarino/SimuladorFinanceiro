/** Os códigos do campo: separados por vírgula, em maiúsculas, sem vazios e sem repetidos, na ordem digitada. */
export function parseTickers(text: string): string[] {
  const codes = text
    .split(",")
    .map((code) => code.trim().toUpperCase())
    .filter(Boolean);
  return [...new Set(codes)];
}
