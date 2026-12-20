import { useSyncExternalStore } from "react";
import { guidedTransport, subscribeGuidedTransport } from "@/shared/lib/guided-transport";

/** A partida guiada está em curso neste navegador. */
export function useIsGuided() {
  return useSyncExternalStore(subscribeGuidedTransport, () => guidedTransport() !== null);
}
