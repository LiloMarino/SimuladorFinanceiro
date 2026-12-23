import { Fragment } from "react";
import { Pause, Play, RotateCcw } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { cn } from "@/shared/lib/utils";
import type { Player } from "../hooks/usePlayer";
import { formatClock } from "../lib/player";
import type { Topic } from "../lib/topics";

/** `**trecho**` vira negrito. */
function RichText({ text }: { text: string }) {
  return text
    .split("**")
    .map((part, index) => (index % 2 ? <b key={index}>{part}</b> : <Fragment key={index}>{part}</Fragment>));
}

/** Lista de passos que também é o reprodutor: botão de pausa, relógio e a barra do passo em cena. */
export function StepList({ topic, player }: { topic: Topic; player: Player }) {
  return (
    <div className="grid gap-1.5">
      {/* Controle do reprodutor */}
      <div className="flex items-center gap-2.5">
        {player.ended ? (
          <Button variant="secondary" size="sm" onClick={player.toggle}>
            <RotateCcw />
            Rever
          </Button>
        ) : (
          <Button
            variant="secondary"
            size="icon-sm"
            aria-label={player.playing ? "Pausar a animação" : "Tocar a animação"}
            onClick={player.toggle}
          >
            {player.playing ? <Pause /> : <Play />}
          </Button>
        )}
        <b className="text-[13px]">Passos</b>
        <span className="ml-auto font-mono text-xs text-muted-foreground">
          {formatClock(player.elapsed)} / {formatClock(player.duration)}
        </span>
      </div>

      {/* Passos */}
      <ol className="grid gap-1 short:gap-px">
        {topic.steps.map((text, index) => {
          const current = index === player.step;
          return (
            <li key={text} className="relative">
              <button
                type="button"
                aria-current={current ? "step" : undefined}
                className={cn(
                  "grid w-full grid-cols-[28px_1fr] items-start gap-2.5 rounded-lg p-2 text-left transition-colors short:grid-cols-[24px_1fr] short:px-2.5 short:py-1 short:text-[13px] short:leading-[1.42]",
                  current ? "bg-info-soft pb-4 short:pb-3 ring-1 ring-info-border" : "hover:bg-muted/60",
                )}
                onClick={() => player.jumpToStep(index)}
              >
                <b
                  className={cn(
                    "inline-flex size-7 items-center justify-center rounded-full text-[13px] short:size-6 short:text-xs",
                    current
                      ? "bg-primary text-primary-foreground"
                      : index < player.step
                        ? "bg-info-soft text-info"
                        : "bg-secondary",
                  )}
                >
                  {index + 1}
                </b>
                <span className="pt-1 short:pt-0.5">
                  <RichText text={text} />
                </span>
              </button>
              {current && (
                <Progress
                  value={Math.round(player.progressOf(index) * 100)}
                  size="sm"
                  tone="info"
                  aria-label={`Andamento do passo ${index + 1}`}
                  className="pointer-events-none absolute right-3 bottom-1.5 left-[52px] w-auto short:bottom-1 short:left-[46px]"
                />
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}
