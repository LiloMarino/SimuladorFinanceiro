import { useState } from "react";
import { ChevronDownIcon, ChevronRightIcon } from "lucide-react";
import { Checkbox } from "@/shared/components/ui/checkbox";
import type { CashflowEventType, StatementFacets } from "@/types";
import { checkState, statementGroups, toggleTypes } from "../lib/statement-types";
import { FilterBlock } from "./filter-block";

type TypeFilterProps = {
  selected: CashflowEventType[];
  counts: StatementFacets["types"];
  onChange: (types: CashflowEventType[]) => void;
};

type CheckRowProps = {
  label: string;
  count: number;
  types: CashflowEventType[];
  selected: CashflowEventType[];
  onChange: (types: CashflowEventType[]) => void;
};

function CheckRow({ label, count, types, selected, onChange }: CheckRowProps) {
  const state = checkState(selected, types);
  return (
    <label className="flex flex-1 cursor-pointer items-center gap-2 py-1 text-[13px]">
      <Checkbox
        checked={state === "checked"}
        indeterminate={state === "partial"}
        onCheckedChange={() => onChange(toggleTypes(selected, types))}
      />
      <span className="min-w-0 flex-1">{label}</span>
      <span className="font-mono text-xs text-muted-foreground tabular-nums">{count}</span>
    </label>
  );
}

/** Os tipos em grupos que abrem nos subtipos; o grupo fica parcial quando só alguns subtipos estão marcados. */
export function TypeFilter({ selected, counts, onChange }: TypeFilterProps) {
  const [open, setOpen] = useState<ReadonlySet<string>>(new Set());
  const countOf = new Map(counts.map((entry) => [entry.event_type, entry.count]));
  const groups = statementGroups(counts.map((entry) => entry.event_type));
  const sum = (types: CashflowEventType[]) => types.reduce((total, type) => total + (countOf.get(type) ?? 0), 0);

  const toggleOpen = (id: string) =>
    setOpen((current) => {
      const next = new Set(current);
      if (!next.delete(id)) next.add(id);
      return next;
    });

  return (
    <FilterBlock title="Tipo" active={selected.length > 0} onClear={() => onChange([])}>
      <div>
        {groups.map((group) => {
          const types = group.subtypes.flatMap((subtype) => subtype.types);
          const expandable = group.subtypes.length > 1;
          const expanded = open.has(group.id);
          const Caret = expanded ? ChevronDownIcon : ChevronRightIcon;
          return (
            <div key={group.id}>
              <div className="flex items-center gap-1">
                {expandable ? (
                  <button
                    type="button"
                    aria-label={expanded ? `Recolher ${group.label}` : `Abrir ${group.label}`}
                    aria-expanded={expanded}
                    className="text-muted-foreground"
                    onClick={() => toggleOpen(group.id)}
                  >
                    <Caret className="size-3.5" />
                  </button>
                ) : (
                  <span className="size-3.5" />
                )}
                <CheckRow
                  label={group.label}
                  count={sum(types)}
                  types={types}
                  selected={selected}
                  onChange={onChange}
                />
              </div>
              {expandable && expanded && (
                <div className="pl-6">
                  {group.subtypes.map((subtype) => (
                    <div key={subtype.label} className="flex">
                      <CheckRow
                        label={subtype.label}
                        count={sum(subtype.types)}
                        types={subtype.types}
                        selected={selected}
                        onChange={onChange}
                      />
                    </div>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </FilterBlock>
  );
}
