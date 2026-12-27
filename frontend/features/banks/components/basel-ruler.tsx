import { displayPercent } from "@/shared/lib/utils/display";

type BaselRulerProps = {
  basel: number | null;
  critical: number;
  minimum: number;
  target: number;
};

/** A Basileia de hoje contra os dois degraus da corrida e o alvo, numa régua só. */
export function BaselRuler({ basel, critical, minimum, target }: BaselRulerProps) {
  // A régua vai de zero a um topo entre 30% e 60%; o que passa dele preenche tudo
  const scale = Math.min(Math.max(0.3, (basel ?? 0) * 1.15, target * 1.3), 0.6);
  const at = (value: number) => `${Math.min(Math.max(value / scale, 0), 1) * 100}%`;
  const legend = [
    { label: "Hoje", value: basel, swatch: "bg-expansion-bank" },
    { label: "Crítico", value: critical, swatch: "bg-destructive" },
    { label: "Mínimo", value: minimum, swatch: "bg-warning" },
    { label: "Alvo", value: target, swatch: "bg-foreground" },
  ];

  return (
    <div className="grid gap-2">
      <div className="relative h-5 overflow-hidden rounded-md bg-muted" role="img" aria-label="Régua da Basileia">
        <span className="absolute inset-y-0 left-0 bg-warning-soft" style={{ width: at(minimum) }} />
        <span className="absolute inset-y-0 left-0 bg-destructive-soft" style={{ width: at(critical) }} />
        {basel !== null && (
          <span className="absolute inset-y-1.5 left-0 rounded-r-sm bg-expansion-bank" style={{ width: at(basel) }} />
        )}
        <span className="absolute inset-y-0 w-0.5 bg-destructive" style={{ left: at(critical) }} />
        <span className="absolute inset-y-0 w-0.5 bg-warning" style={{ left: at(minimum) }} />
        <span className="absolute inset-y-0 w-0.5 bg-foreground" style={{ left: at(target) }} />
      </div>
      <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">
        {legend.map((item) => (
          <span key={item.label} className="inline-flex items-center gap-1.5">
            <span className={`size-2.5 rounded-sm ${item.swatch}`} />
            {item.label} {item.value === null ? "sem crédito" : displayPercent(item.value, 1)}
          </span>
        ))}
      </div>
    </div>
  );
}
