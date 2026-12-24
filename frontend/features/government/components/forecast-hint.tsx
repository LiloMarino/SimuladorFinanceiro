import { useContext, useState } from "react";
import { BookOpen, Info } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/shared/components/ui/popover";
import { PageLabelContext } from "@/shared/context/page-label";
import { TutorialContext } from "@/shared/context/tutorial";
import type { GovernmentPanel } from "@/types";
import { FORECAST } from "../lib/government-metrics";
import { MeasureSteps } from "./measure-steps";

/** O ⓘ do placar previsto: como ler o placar e os passos até a medida valer. */
export function ForecastHint({ panel }: { panel: GovernmentPanel }) {
  const [open, setOpen] = useState(false);
  const tutorial = useContext(TutorialContext);
  const pageLabel = useContext(PageLabelContext)?.label;

  const openTopic = () => {
    setOpen(false);
    if (FORECAST.topic) tutorial?.open(FORECAST.topic, pageLabel);
  };

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger type="button" aria-label={`O que é ${FORECAST.label} e como uma medida vira regra`}>
        <Info className="size-4 align-middle text-muted-foreground" />
      </PopoverTrigger>
      {/* O conteúdo é alto: rola quando a tela é baixa */}
      <PopoverContent side="top" variant="flush" className="max-h-(--available-height) w-auto">
        <div className="grid justify-items-start gap-3 p-3">
          <div className="grid w-80 gap-1 border-b pb-3 text-xs leading-normal">
            <p>{FORECAST.definition}</p>
            <p>{FORECAST.example}</p>
            <p>{FORECAST.reading}</p>
          </div>
          <MeasureSteps panel={panel} />
          <Button variant="outline" size="sm" onClick={openTopic}>
            <BookOpen />
            Como jogar
          </Button>
        </div>
      </PopoverContent>
    </Popover>
  );
}
