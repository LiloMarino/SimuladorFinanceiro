import { Badge } from "@/shared/components/ui/badge";
import type { CompanySummary } from "@/types";

/** A nota de risco da empresa; um traço enquanto ela ainda não tem como receber nota. */
export function GradeBadge({ grade }: { grade: CompanySummary["grade"] }) {
  if (grade === null) return <span className="text-muted-foreground">—</span>;
  return (
    <Badge variant="outline" size="sm">
      <span className="font-mono">{grade}</span>
    </Badge>
  );
}
