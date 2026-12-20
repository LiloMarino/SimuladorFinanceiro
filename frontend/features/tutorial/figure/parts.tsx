import { cn } from "@/shared/lib/utils";
import { Part } from "./frame";
import { HATCH } from "./tones";

interface PartData {
  name: string;
  /** Quanto a parte pode valer. */
  max: number;
  /** Quanto o exemplo fez. */
  got: number;
  detail: string;
  lit?: boolean;
}

/** Uma barra por parte, com a largura proporcional ao máximo: o que se fez em azul e o que se perdeu hachurado. */
export function Parts({ parts }: { parts: readonly PartData[] }) {
  return (
    <div className="flex gap-1">
      {parts.map((part) => (
        <div key={part.name} className="grid content-start gap-1.5" style={{ flex: part.max }}>
          <Part lit={part.lit} className="grid gap-1.5">
            <div className={cn("flex h-11 overflow-hidden rounded-md", HATCH)}>
              <div
                className="grid place-items-center bg-primary font-mono text-sm font-semibold text-primary-foreground"
                style={{ flex: part.got }}
              >
                {part.got}
              </div>
              {part.got < part.max && (
                <div
                  className="grid place-items-center font-mono text-xs font-semibold text-secondary-foreground"
                  style={{ flex: part.max - part.got }}
                >
                  −{part.max - part.got}
                </div>
              )}
            </div>
            <p className="text-xs text-secondary-foreground">
              <b className="block text-[13px] font-semibold text-foreground">{part.name}</b>
              até {part.max} · {part.detail}
            </p>
          </Part>
        </div>
      ))}
    </div>
  );
}
