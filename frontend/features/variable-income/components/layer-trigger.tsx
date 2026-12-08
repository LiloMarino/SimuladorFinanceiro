import type { ReactNode } from "react";
import { ChevronDown } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { PopoverTrigger } from "@/shared/components/ui/popover";

interface LayerTriggerProps {
  icon: ReactNode;
  name: string;
  /** Quantos itens da camada aparecem no gráfico */
  count: number;
  /** A camada está ligada: o botão ganha o tom info */
  active: boolean;
}

/** O gatilho de uma camada do gráfico (padrões, indicadores): ícone, nome, contagem e seta. */
export function LayerTrigger({ icon, name, count, active }: LayerTriggerProps) {
  return (
    <PopoverTrigger render={<Button variant="layer" size="field-sm" data-active={active ? "" : undefined} />}>
      {icon}
      {name}
      {count > 0 && (
        <Badge variant="info" size="sm" numeric>
          {count}
        </Badge>
      )}
      <ChevronDown />
    </PopoverTrigger>
  );
}
