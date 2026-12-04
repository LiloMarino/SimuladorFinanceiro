import type { ReactNode } from "react";
import { Button } from "@/shared/components/ui/button";

type FilterBlockProps = {
  title: string;
  /** Sem isto o bloco não tem o "limpar" */
  onClear?: () => void;
  /** O "limpar" só aparece quando o bloco está filtrando */
  active?: boolean;
  children: ReactNode;
};

/** Um bloco da coluna de filtros: o título, o "limpar" do bloco e os controles. */
export function FilterBlock({ title, onClear, active = false, children }: FilterBlockProps) {
  return (
    <section className="grid gap-2 border-b border-border px-4 py-3">
      <div className="flex h-5 items-center justify-between">
        <h3 className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">{title}</h3>
        {onClear && active && (
          <Button type="button" variant="link-muted" size="xs" onClick={onClear}>
            limpar
          </Button>
        )}
      </div>
      {children}
    </section>
  );
}
