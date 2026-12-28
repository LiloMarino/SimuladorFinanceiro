import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import type { HistoryWindow } from "../lib/bank-history";

type WindowToggleProps = { value: HistoryWindow; onChange: (value: HistoryWindow) => void };

/** O trecho da história que os gráficos mostram. */
export function WindowToggle({ value, onChange }: WindowToggleProps) {
  return (
    <ToggleGroup
      variant="segmented"
      aria-label="Período dos gráficos"
      value={[value]}
      onValueChange={(values) => values[0] && onChange(values[0] as HistoryWindow)}
    >
      <ToggleGroupItem value="year">12 meses</ToggleGroupItem>
      <ToggleGroupItem value="all">Desde a fundação</ToggleGroupItem>
    </ToggleGroup>
  );
}
