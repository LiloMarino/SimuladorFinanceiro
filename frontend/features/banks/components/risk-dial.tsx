import type { ReactNode } from "react";
import { Slider } from "@/shared/components/ui/slider";
import { zoneIndex, type DialZone } from "../lib/bank-dials";

type RiskDialProps = {
  label: string;
  /** A dica ao lado do nome */
  hint: ReactNode;
  value: number;
  /** O valor escrito em destaque */
  text: ReactNode;
  min: number;
  max: number;
  step: number;
  zones: readonly DialZone[];
  /** O que fica embaixo das pontas da trilha e no meio dela */
  ends: ReactNode[];
  note: ReactNode;
  disabled: boolean;
  onChange: (value: number) => void;
};

/** Um controle de risco: a trilha em trechos de cor e, embaixo, o que o trecho escolhido quer dizer. */
export function RiskDial({
  label,
  hint,
  value,
  text,
  min,
  max,
  step,
  zones,
  ends,
  note,
  disabled,
  onChange,
}: RiskDialProps) {
  const active = zoneIndex(zones, value);

  return (
    <div className="grid gap-1.5">
      <div className="flex items-baseline justify-between gap-3">
        <span className="flex items-center gap-1 text-[13px] font-semibold">
          {label}
          {hint}
        </span>
        <span className="text-right font-mono text-[15px] font-semibold">{text}</span>
      </div>
      <Slider
        aria-label={label}
        value={value}
        onValueChange={onChange}
        min={min}
        max={max}
        step={step}
        disabled={disabled}
        zones={{ segments: zones, active }}
      />
      <div className="flex justify-between text-xs text-muted-foreground">
        {ends.map((end, index) => (
          <span key={index}>{end}</span>
        ))}
      </div>
      <p className="text-[13px] leading-snug">{zones[active]?.phrase}</p>
      <p className="text-xs leading-snug text-muted-foreground">{note}</p>
    </div>
  );
}
