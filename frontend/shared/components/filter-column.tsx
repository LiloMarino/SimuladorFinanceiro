import type { ComponentProps, ReactNode } from "react";
import { Checkbox } from "@/shared/components/ui/checkbox";
import { Switch } from "@/shared/components/ui/switch";
import { cn } from "@/shared/lib/utils";

const COUNT = "ml-auto font-mono text-xs text-muted-foreground tabular-nums";

/** A coluna de filtros ao lado de uma lista. */
export function FilterColumn({ className, ...props }: ComponentProps<"aside">) {
  return (
    <aside
      aria-label="Filtros"
      className={cn("grid w-[220px] shrink-0 content-start gap-5 border-r border-border bg-subtle p-4", className)}
      {...props}
    />
  );
}

export function FilterGroup({ title, titleId, children }: { title: string; titleId: string; children: ReactNode }) {
  return (
    <div className="grid gap-1">
      <span id={titleId} className="px-1 pb-1 text-xs font-semibold text-muted-foreground">
        {title}
      </span>
      {children}
    </div>
  );
}

type FilterOptionProps = {
  checked: boolean;
  onCheckedChange: (checked: boolean) => void;
  /** Quantos itens da lista o filtro alcança */
  count: number;
  children: ReactNode;
};

/** O filtro de liga e desliga que abre a coluna. */
export function FilterSwitch({ checked, onCheckedChange, count, children }: FilterOptionProps) {
  return (
    <label className="flex h-10 cursor-pointer items-center gap-2 rounded-lg border border-input bg-card px-3 text-sm font-medium">
      <Switch checked={checked} onCheckedChange={onCheckedChange} />
      {children}
      <span className={COUNT}>{count}</span>
    </label>
  );
}

/** Uma opção marcável de um grupo de filtros. */
export function FilterCheckbox({ checked, onCheckedChange, count, children }: FilterOptionProps) {
  return (
    <label className="flex min-h-9 cursor-pointer items-center gap-2 rounded-lg px-3 py-1 text-[13px] font-medium text-faint-foreground hover:bg-muted hover:text-foreground">
      <Checkbox checked={checked} onCheckedChange={(value) => onCheckedChange(value === true)} />
      {children}
      <span className={COUNT}>{count}</span>
    </label>
  );
}
