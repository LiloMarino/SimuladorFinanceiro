import { Button } from "@/shared/components/ui/button";
import { newEntriesLabel } from "../lib/statement-filters";

type NewEntriesBarProps = {
  count: number;
  onRefresh: () => void;
};

/** O aviso de lançamentos que chegaram depois da última leitura; o clique relê o extrato. */
export function NewEntriesBar({ count, onRefresh }: NewEntriesBarProps) {
  if (count === 0) return null;
  return (
    <div
      role="status"
      className="flex items-center justify-center gap-2 border-b border-border bg-info-soft px-4 py-2 text-[13px] text-info"
    >
      {newEntriesLabel(count)}
      <span aria-hidden>·</span>
      <Button type="button" variant="link" size="sm" onClick={onRefresh}>
        Atualizar
      </Button>
    </div>
  );
}
