/** A tela do caminho é uma das que o roteiro abre; a raiz é a carteira. */
export function isGuidedScreen(screens: readonly string[], pathname: string) {
  const first = pathname.split("/")[1] ?? "";
  return screens.includes(first === "" ? "portfolio" : first);
}
