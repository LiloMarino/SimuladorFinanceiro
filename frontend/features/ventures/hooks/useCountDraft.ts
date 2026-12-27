import { useDeferredValue, useState } from "react";

/** A quantidade inteira que o jogador digita; `deferred` é a que a prévia do servidor já acompanha. */
export function useCountDraft() {
  const [text, setText] = useState("");
  const value = Number(text);
  const deferred = useDeferredValue(value);
  return { text, setText, value, deferred, valid: Number.isInteger(value) && value > 0 };
}

export type CountDraft = ReturnType<typeof useCountDraft>;
