import { Handshake } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth } from "@/shared/lib/utils/display";
import { useGuideBloc } from "../hooks/mutations/useGuideBloc";
import { useBreakConfirmation } from "../hooks/useBreakConfirmation";
import { causeLabel, chanceLabel, orientationLabel, outlook, rangeLabel, type Vote } from "../lib/house";
import { VALUE_INFO } from "@/shared/lib/party-flags";
import { BreakOrientationAlert } from "./break-orientation-alert";

type Guide = NonNullable<Vote["guide"]>;

const CHANCE_TONE = { passes: "text-success", falls: "text-destructive", open: "text-warning" } as const;

type GuideTileProps = {
  guide: Guide;
  /** A medida votada; nulo orienta o pedido de impeachment */
  measureId: number | null;
  /** A orientação já dada à bancada do líder; ausente enquanto vale a padrão */
  current: boolean | undefined;
  /** O que a votação decide, na frase da causa: "a medida" */
  subject: string;
};

/** "Você orienta o PRL": o líder escolhe Sim ou Não vendo a chance de passar em cada cenário. */
export function GuideTile({ guide, measureId, current, subject }: GuideTileProps) {
  const orient = useGuideBloc();
  const { asking, setConfirming } = useBreakConfirmation(guide.abbr, guide.by_deal);
  const pulled = guide.pulled_value ? VALUE_INFO[guide.pulled_value].label : null;
  const locked = guide.led_by !== null;
  const marked = asking ? false : current;

  return (
    <div className="grid gap-3 rounded-lg border border-info/30 bg-info-soft/30 p-3.5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="grid gap-0.5">
          <b className="text-sm">Você orienta o {guide.abbr}</b>
          <span className="text-xs text-muted-foreground">
            {guide.seats} cadeiras ·{" "}
            {locked
              ? `A orientação da federação é do ${guide.led_by}`
              : `muda até o fim de ${displayDayMonth(guide.deadline)}, dia da votação`}
          </span>
        </div>
        <ToggleGroup
          variant="segmented"
          aria-label={`Orientação do ${guide.abbr}`}
          value={marked === undefined ? [] : [marked ? "yes" : "no"]}
          disabled={orient.isPending || locked}
          onValueChange={(values) => {
            const yes = values[0] === "yes";
            if (!values[0]) return;
            // Com acordo em vigor, orientar Não rompe o acordo e pede confirmação
            if (guide.by_deal && !yes) return setConfirming(true);
            setConfirming(false);
            orient.mutate({ measure_id: measureId, yes, break_deal: false });
          }}
        >
          <ToggleGroupItem value="yes">Sim</ToggleGroupItem>
          <ToggleGroupItem value="no">Não</ToggleGroupItem>
        </ToggleGroup>
      </div>

      {asking ? (
        <BreakOrientationAlert
          abbr={guide.abbr}
          pending={orient.isPending}
          onCancel={() => setConfirming(false)}
          onConfirm={() =>
            orient.mutate(
              { measure_id: measureId, yes: false, break_deal: true },
              { onSuccess: () => setConfirming(false) },
            )
          }
        />
      ) : (
        guide.by_deal && (
          <Alert variant="info">
            <Handshake />
            <AlertTitle>A orientação Sim vem do acordo com o governo</AlertTitle>
            <AlertDescription>
              Enquanto o acordo valer, o {guide.abbr} orienta Sim em tudo o que o governo propõe.
            </AlertDescription>
          </Alert>
        )
      )}

      <div className="grid gap-2.5 sm:grid-cols-2">
        {guide.scenarios.map((scenario) => {
          const why = causeLabel(
            {
              abbr: guide.abbr,
              cause: scenario.cause,
              cause_share: scenario.cause_share,
              orientation: scenario.orientation,
            },
            subject,
          );
          return (
            <div key={String(scenario.orientation)} className="rounded-md bg-card px-3 py-2 text-[13px] leading-normal">
              <b>Se {scenario.orientation ? "orientar Sim" : "ficar Não"}</b>
              <b className={cn("block text-lg", CHANCE_TONE[outlook(scenario)])}>{chanceLabel(scenario.pass_chance)}</b>
              Sim {rangeLabel(scenario.low, scenario.high)}.{" "}
              {scenario.expected_defectors === 0
                ? `Ninguém do ${guide.abbr} deve desobedecer.`
                : `Cerca de ${scenario.expected_defectors} do ${guide.abbr} ${scenario.expected_defectors === 1 ? "deve" : "devem"} votar ${orientationLabel(!scenario.orientation)}${why ? `: ${why}` : ""}.`}
            </div>
          );
        })}
      </div>

      <span className="text-xs text-muted-foreground">
        Sem orientação, o {guide.abbr} vota {orientationLabel(guide.default_orientation)}
        {pulled ? `, porque a votação puxa para ${pulled}` : ""}.
      </span>
    </div>
  );
}
