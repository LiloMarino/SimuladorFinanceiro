import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

/** A causa que a figura acompanha, com o valor dela agora; acende no trecho em que age. */
export function Cause({
  icon: Icon,
  label,
  lit = false,
  children,
}: {
  icon: LucideIcon;
  label: string;
  lit?: boolean;
  children: ReactNode;
}) {
  return (
    <span
      className={cn(
        "inline-flex h-8 items-center gap-1.5 rounded-lg border bg-card px-2.5 text-[13px] whitespace-nowrap text-secondary-foreground transition-shadow duration-300 motion-reduce:transition-none",
        lit && "border-primary ring-3 ring-primary/15",
      )}
    >
      <Icon className="size-3.5 shrink-0 text-primary" />
      {label}: <b className="font-mono font-semibold text-foreground">{children}</b>
    </span>
  );
}
