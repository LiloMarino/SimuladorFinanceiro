import { Pause, Play } from "lucide-react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { Button } from "@/shared/components/ui/button";
import { Spinner } from "@/shared/components/ui/spinner";
import type { BankPauseRequest } from "@/types";
import { useChangeBankPlan } from "../hooks/mutations/useChangeBankPlan";

const LABEL = {
  credit: { pause: "Pausar crédito", resume: "Retomar crédito" },
  capture: { pause: "Pausar captação", resume: "Retomar captação" },
} as const;

type PauseButtonProps = {
  bankId: number;
  area: BankPauseRequest["area"];
  paused: boolean;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

/** Pausa ou retoma o crédito ou a captação, com efeito na hora do clique. */
export function PauseButton({ bankId, area, paused, frozenReason }: PauseButtonProps) {
  const change = useChangeBankPlan(bankId, "pause");
  const Icon = paused ? Play : Pause;

  return (
    <DisabledHint reason={frozenReason}>
      <Button
        variant="outline"
        size="sm"
        disabled={frozenReason !== null || change.isPending}
        onClick={() => change.mutate({ area, paused: !paused })}
      >
        {change.isPending ? <Spinner /> : <Icon />}
        {LABEL[area][paused ? "resume" : "pause"]}
      </Button>
    </DisabledHint>
  );
}
