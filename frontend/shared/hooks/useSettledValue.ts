import { useDebounce } from "use-debounce";
import { sameContent } from "@/shared/lib/utils/same-content";

/**
 * O valor depois que o jogador para de mexer nele. A comparação é pelo conteúdo: um objeto
 * montado de novo a cada render com os mesmos campos mantém a espera em curso, e só uma mudança
 * de verdade a recomeça.
 */
export function useSettledValue<T>(value: T, delayMs: number): T {
  const [settled] = useDebounce(value, delayMs, { equalityFn: sameContent });
  return settled;
}
