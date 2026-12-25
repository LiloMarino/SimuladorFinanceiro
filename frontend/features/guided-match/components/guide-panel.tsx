import {
  Check,
  ChevronRight,
  Eye,
  EyeOff,
  Lock,
  LogOut,
  PanelRightClose,
  PanelRightOpen,
  Play,
  Target,
} from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { InfoHint } from "@/shared/components/info-hint";
import { useTutorial } from "@/shared/hooks/useTutorial";
import { cn } from "@/shared/lib/utils";
import { displayIsoDate } from "@/shared/lib/utils/display";
import { setHighlightEnabled, setPanelOpen, useHighlightState } from "../lib/guided-highlight";
import { endGuided, type GuidedSession, useGuidedSnapshot } from "../lib/guided-session";
import type { GuidedSnapshot } from "../lib/guided-engine";
import type { GuidedObjective, GuidedScript } from "../lib/script-types";

type ObjectiveRowProps = {
  objective: GuidedObjective;
  state: "done" | "current" | "pending";
  snapshot: GuidedSnapshot;
  /** Quadro em que o objetivo anterior fechou: a régua de pregões parte dele. */
  startFrame: number;
  frames: GuidedScript["frames"];
};

/** A lista rola até o objetivo em curso quando ele muda */
const reveal = (row: HTMLDivElement | null) => row?.scrollIntoView({ block: "nearest" });

const toggleLabel = (enabled: boolean) => (enabled ? "Ocultar o destaque" : "Mostrar onde");

/** O que falta para o objetivo de tempo, como régua e texto. */
function RemainingDays({
  objective,
  snapshot,
  startFrame,
  frames,
}: Pick<ObjectiveRowProps, "objective" | "snapshot" | "startFrame" | "frames">) {
  const { trigger } = objective;
  if (trigger.kind !== "time") return null;
  const total = Math.max(trigger.frame - startFrame, 1);
  const left = Math.max(trigger.frame - snapshot.cursor, 0);
  // Na passagem rápida um quadro pode valer vários pregões: o texto diz a data de chegada
  const passage = frames.slice(startFrame + 1, trigger.frame + 1).some((frame) => frame.passage);
  const arrival = frames[trigger.frame]?.date ?? "";
  return (
    <div className="mt-2 flex items-center gap-2">
      <Progress value={((total - left) / total) * 100} size="sm" className="flex-1" />
      <span className="font-mono text-xs text-muted-foreground">
        {passage ? `até ${displayIsoDate(arrival)}` : `faltam ${left} ${left === 1 ? "pregão" : "pregões"}`}
      </span>
    </div>
  );
}

function ObjectiveRow({ objective, state, snapshot, startFrame, frames }: ObjectiveRowProps) {
  const { enabled } = useHighlightState();
  const showing = enabled && state === "current";

  return (
    <div
      ref={state === "current" ? reveal : undefined}
      className={cn("flex gap-3 rounded-lg p-3", showing && "bg-info-soft")}
    >
      <span
        className={cn(
          "mt-0.5 flex size-5 shrink-0 items-center justify-center rounded-full border-2",
          state === "done" ? "border-success bg-success text-success-foreground" : "border-border",
        )}
      >
        {state === "done" && <Check className="size-3" strokeWidth={3} />}
      </span>
      <div className="min-w-0 flex-1">
        <div className={cn("text-sm font-semibold", state === "pending" && "text-muted-foreground")}>
          {objective.title}
        </div>
        <p className="mt-1 text-[13px] text-muted-foreground">
          {state === "done" ? objective.summary() : objective.hint}
          {state !== "done" && objective.hintInfo && (
            <>
              {" "}
              <InfoHint label="Entenda o termo" topic={objective.hintTopic}>
                {objective.hintInfo}
              </InfoHint>
            </>
          )}
        </p>
        {state === "current" && (
          <RemainingDays objective={objective} snapshot={snapshot} startFrame={startFrame} frames={frames} />
        )}
        {state === "current" && (
          <Button variant="link" size="xs" className="mt-2 -ml-2" onClick={() => setHighlightEnabled(!enabled)}>
            {toggleLabel(enabled)}
            {!enabled && <ChevronRight />}
          </Button>
        )}
      </div>
    </div>
  );
}

/** O que o cartão do topo diz: o fim, o objetivo que acabou de fechar ou como o tempo anda. */
function TopCard({ guided, snapshot }: { guided: GuidedSession; snapshot: GuidedSnapshot }) {
  const { script } = guided;
  const done = script.objectives.find((objective) => objective.id === snapshot.notice?.objectiveId);

  if (snapshot.finished && snapshot.notice) {
    return (
      <div className="rounded-lg border border-success/30 bg-success-soft p-3.5 text-[13px]">
        <div className="text-sm font-semibold text-success">Pronto: os {script.objectives.length} objetivos</div>
        <p className="mt-1.5">{snapshot.notice.text}</p>
        <p className="mt-1.5">{script.finish()}</p>
        <Button className="mt-3 w-full" data-guided-target="end-guided" onClick={endGuided}>
          Encerrar
        </Button>
      </div>
    );
  }

  if (done && snapshot.notice) {
    return (
      <div className="rounded-lg border border-success/30 bg-success-soft p-3.5 text-[13px]">
        <div className="flex items-center gap-1.5 text-sm font-semibold text-success">
          <Check className="size-4" strokeWidth={3} />
          {done.title}
        </div>
        <p className="mt-1.5">{snapshot.notice.text}</p>
        <p className="mt-2.5 flex flex-wrap items-center gap-1 border-t border-success/20 pt-2.5 text-muted-foreground">
          A partida pausou aqui. Para seguir, aperte
          <span className="inline-flex size-5 items-center justify-center rounded bg-foreground text-primary-foreground">
            <Play className="size-3 fill-current stroke-none" />
          </span>
          no topo.
        </p>
      </div>
    );
  }

  if (snapshot.step === 0) return <p className="px-1 text-[13px] text-muted-foreground">{script.intro}</p>;
  return null;
}

/** Coluna fixa à direita com os objetivos do tutorial; aberta desde o início e recolhível. */
export function GuidePanel({ guided }: { guided: GuidedSession }) {
  const snapshot = useGuidedSnapshot();
  const { enabled, panelOpen } = useHighlightState();
  const { open: openHowToPlay } = useTutorial();
  if (!snapshot) return null;

  const { script, meta } = guided;
  const total = script.objectives.length;

  if (!panelOpen) {
    return (
      <aside
        aria-label="Objetivos da partida guiada"
        className="flex h-svh w-12 shrink-0 flex-col items-center gap-3 border-l border-border bg-card py-3"
      >
        <Button
          variant="ghost"
          size="icon"
          aria-label="Abrir os objetivos"
          data-guided-target="open-guide"
          onClick={() => setPanelOpen(true)}
        >
          <PanelRightOpen />
        </Button>
        <span className="font-mono text-xs text-muted-foreground">
          {snapshot.step}/{total}
        </span>
        <Button
          variant="ghost"
          size="icon"
          aria-label={toggleLabel(enabled)}
          title={toggleLabel(enabled)}
          onClick={() => setHighlightEnabled(!enabled)}
        >
          {enabled ? <EyeOff /> : <Eye />}
        </Button>
      </aside>
    );
  }

  return (
    <aside
      aria-label="Objetivos da partida guiada"
      className="flex h-svh w-85 shrink-0 flex-col border-l border-border bg-card"
    >
      {/* Cabeçalho */}
      <div className="flex items-center gap-2.5 px-4 pt-4 pb-3">
        <Target className="size-4.5 text-primary" />
        <h2 className="flex-1 text-[15px] font-bold">{meta.title}</h2>
        {!snapshot.finished && (
          <Button variant="ghost" size="sm" onClick={endGuided}>
            <LogOut />
            Sair
          </Button>
        )}
        <Button variant="ghost" size="icon-sm" aria-label="Recolher os objetivos" onClick={() => setPanelOpen(false)}>
          <PanelRightClose />
        </Button>
      </div>

      {/* Progresso */}
      <div className="flex items-center gap-3 px-4 pb-3">
        <div className="flex flex-1 gap-1">
          {script.objectives.map((objective, index) => (
            <span
              key={objective.id}
              className={cn("h-1.5 flex-1 rounded-full", index < snapshot.step ? "bg-success" : "bg-muted")}
            />
          ))}
        </div>
        <span className="font-mono text-xs text-muted-foreground">
          {snapshot.step} de {total}
        </span>
      </div>

      {/* Cartão do topo */}
      <div className="flex flex-col gap-1 px-3 pb-1">
        <TopCard guided={guided} snapshot={snapshot} />
        {snapshot.blocked && (
          <p role="status" className="rounded-lg bg-warning-soft p-3 text-[13px] text-warning">
            {snapshot.blocked}
          </p>
        )}
      </div>

      {/* Objetivos */}
      <div className="flex min-h-0 flex-1 flex-col gap-1 overflow-y-auto px-3 pb-3">
        {script.objectives.map((objective, index) => (
          <ObjectiveRow
            key={objective.id}
            objective={objective}
            snapshot={snapshot}
            state={index < snapshot.step ? "done" : index === snapshot.step ? "current" : "pending"}
            startFrame={previousFrame(script.objectives, index)}
            frames={script.frames}
          />
        ))}
      </div>

      {/* Rodapé */}
      <div className="flex items-center gap-2 border-t border-border bg-warning-soft px-4 py-2.5 text-xs text-warning">
        <Lock className="size-3.5 shrink-0" />
        <span className="flex-1">Partida guiada: não destrava conquistas</span>
        <Button variant="link" size="xs" onClick={() => openHowToPlay()}>
          Como jogar
        </Button>
      </div>
    </aside>
  );
}

/** Quadro em que o objetivo anterior a `index` fechou; zero quando não há um com quadro. */
function previousFrame(objectives: readonly GuidedObjective[], index: number) {
  const previous = objectives[index - 1]?.trigger;
  return previous && "frame" in previous ? previous.frame : 0;
}
