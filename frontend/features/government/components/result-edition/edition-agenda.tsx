import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

/** Uma linha da agenda: o dia ou o assunto, e o que acontece. */
export type AgendaItem = { key: string; content: ReactNode };

export function EditionAgenda({ items }: { items: AgendaItem[] }) {
  return (
    <ul className="grid gap-2 text-[13px]">
      {items.map((item) => (
        <li key={item.key} className="grid grid-cols-[78px_minmax(0,1fr)] gap-2.5">
          <b className={cn("font-semibold", /\d/.test(item.key) && "font-mono")}>{item.key}</b>
          <span>{item.content}</span>
        </li>
      ))}
    </ul>
  );
}
