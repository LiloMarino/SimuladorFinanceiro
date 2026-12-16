import { MedalIcon } from "@/shared/components/medal-icon";
import { MEDAL_LABEL, medalStepText } from "@/shared/lib/medals";
import type { MedalStep } from "@/types";

/** Os três degraus do cenário, do bronze ao ouro, cada um com o que pede. */
export function MedalSteps({ medals }: { medals: MedalStep[] }) {
  return (
    <ul className="grid gap-1.5">
      {medals.map((step) => (
        <li key={step.tier} className="flex items-start gap-2 text-[13px]">
          <MedalIcon tier={step.tier} className="mt-0.5" />
          <span>
            <b className="font-semibold">{MEDAL_LABEL[step.tier]}:</b> {medalStepText(step)}
          </span>
        </li>
      ))}
    </ul>
  );
}
