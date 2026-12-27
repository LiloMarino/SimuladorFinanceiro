import { useState } from "react";
import type { BankPanel } from "@/types";
import { useChangeBankPlan } from "../../hooks/mutations/useChangeBankPlan";
import { captureBody, captureDraft, captureReason, type CaptureDraft } from "../../lib/bank-capture";
import { CaptureCard } from "../capture-card";
import { SaveBar } from "../save-bar";

type CaptureTabProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

export function CaptureTab({ panel, frozenReason }: CaptureTabProps) {
  // Sem edição, os campos seguem o plano que chega do servidor; a edição fica até salvar
  const [edits, setEdits] = useState<CaptureDraft | null>(null);
  const draft = edits ?? captureDraft(panel.plan);
  const change = useChangeBankPlan(panel.id, "capture");

  return (
    <div className="grid gap-5 pt-3">
      <div className="grid items-start gap-5 md:grid-cols-2 2xl:grid-cols-4">
        {panel.products.map((info) => {
          const value = draft[info.product];
          if (!value) return null;
          return (
            <CaptureCard
              key={info.product}
              panel={panel}
              info={info}
              value={value}
              disabled={frozenReason !== null}
              onChange={(next) => setEdits({ ...draft, [info.product]: next })}
            />
          );
        })}
      </div>
      <SaveBar
        label="Salvar captação"
        reason={frozenReason ?? captureReason(draft, panel.products)}
        pending={change.isPending}
        onSave={() => change.mutate(captureBody(draft), { onSuccess: () => setEdits(null) })}
      />
    </div>
  );
}
