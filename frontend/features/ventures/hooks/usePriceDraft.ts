import { useDeferredValue, useState } from "react";
import { normalizeNumberString } from "@/shared/lib/utils";

/** O preço que o jogador digita, em decimal como a API lê; `deferred` é o que a prévia já acompanha. */
export function usePriceDraft() {
  const [text, setText] = useState("");
  const value = normalizeNumberString(text) || "0";
  const deferred = useDeferredValue(value);
  return { text, setText, value, deferred };
}

export type PriceDraft = ReturnType<typeof usePriceDraft>;
