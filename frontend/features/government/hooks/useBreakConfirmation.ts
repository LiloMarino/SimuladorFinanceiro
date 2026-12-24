import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";

/**
 * O Não que rompe o acordo com o governo espera a confirmação. `asking` vale enquanto há acordo a romper; sair da
 * tela com a confirmação aberta mantém o Sim e avisa.
 */
export function useBreakConfirmation(abbr: string, byDeal: boolean) {
  const [confirming, setConfirming] = useState(false);
  const asking = confirming && byDeal;
  const askingRef = useRef(false);

  useEffect(() => {
    askingRef.current = asking;
  }, [asking]);

  useEffect(
    () => () => {
      if (askingRef.current)
        toast.info(`Orientação não alterada: o ${abbr} segue Sim, porque o rompimento não foi confirmado.`);
    },
    [abbr],
  );

  return { asking, setConfirming };
}
