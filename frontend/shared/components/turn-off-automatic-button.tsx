import { useState } from "react";
import { Button } from "@/shared/components/ui/button";
import { StrategyModeDialog } from "@/shared/components/strategy-mode-dialog";
import { useSetMyStrategy } from "@/shared/hooks/mutations/useSetMyStrategy";
import { useMyStrategy } from "@/shared/hooks/queries/useMyStrategy";
import { useStrategies } from "@/shared/hooks/queries/useStrategies";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";

/** Desliga o automático da conta do topo depois da mesma confirmação de Estratégias, que avisa das ordens abertas que serão canceladas. `mandateEnd` é o fim do mandato que congela a carteira da gestora; nulo na conta pessoal. */
export function TurnOffAutomaticButton({ mandateEnd }: { mandateEnd: string | null }) {
  const { fund } = useActiveAccount();
  const strategies = useStrategies({ fund: fund !== null });
  const mine = useMyStrategy({ activeAccount: true });
  const setStrategy = useSetMyStrategy();
  const [asking, setAsking] = useState(false);

  return (
    <>
      <Button size="sm" disabled={!strategies.data || !mine.data} onClick={() => setAsking(true)}>
        Desligar o automático
      </Button>
      <StrategyModeDialog
        change={asking ? { kind: "manual" } : null}
        strategies={strategies.data ?? []}
        activeKey={mine.data?.active?.key}
        openOrders={mine.data?.open_orders ?? 0}
        fund={fund}
        mandateEnd={mandateEnd}
        pending={setStrategy.isPending}
        onCancel={() => setAsking(false)}
        onConfirm={() => setStrategy.mutate({ key: null, params: {} }, { onSuccess: () => setAsking(false) })}
      />
    </>
  );
}
