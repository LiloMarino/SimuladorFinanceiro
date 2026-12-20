import { createElement, lazy, memo, Suspense, useState, type ComponentType, type LazyExoticComponent } from "react";
import { TriangleAlert } from "lucide-react";
import { Alert, AlertAction, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { posterBeat, type IllustrationProps, type Topic } from "../lib/topics";
import { IllustrationBoundary } from "./illustration-boundary";

type Illustration = LazyExoticComponent<ComponentType<IllustrationProps>>;

// Uma ilustração lazy por tópico e tentativa: "Tentar de novo" pede um import novo
const illustrations = new Map<string, Illustration>();

function illustrationFor(topic: Topic, attempt: number) {
  const key = `${topic.id}:${attempt}`;
  let illustration = illustrations.get(key);
  if (!illustration) {
    illustration = lazy(topic.loadIllustration);
    illustrations.set(key, illustration);
  }
  return illustration;
}

interface TopicIllustrationProps {
  topic: Topic;
  beat: number;
  /** Volta da animação: a cena é montada de novo quando muda. */
  run: number;
}

/** Quadro da ilustração: a cena carrega à parte e, se falhar, a imagem parada fica no lugar. */
export const TopicIllustration = memo(function TopicIllustration({ topic, beat, run }: TopicIllustrationProps) {
  const [attempt, setAttempt] = useState(0);

  return (
    <div className="relative h-full overflow-hidden rounded-xl border bg-background">
      <IllustrationBoundary
        key={attempt}
        fallback={<StillFrame topic={topic} attempt={attempt} onRetry={() => setAttempt(attempt + 1)} />}
      >
        <Suspense fallback={topic.kind === "howto" ? <StageSkeleton /> : <FigureSkeleton />}>
          <IllustrationSlot key={run} topic={topic} attempt={attempt} beat={beat} step={topic.beats[beat]?.step ?? 0} />
        </Suspense>
      </IllustrationBoundary>
    </div>
  );
});

/** A imagem do trecho-pôster, esmaecida, com o aviso e a nova tentativa. */
function StillFrame({ topic, attempt, onRetry }: { topic: Topic; attempt: number; onRetry: () => void }) {
  const poster = posterBeat(topic);
  const step = topic.beats[poster]?.step ?? 0;

  return (
    <>
      {/* Imagem parada */}
      <div className="absolute inset-0 opacity-55 saturate-50">
        <IllustrationBoundary fallback={null}>
          <Suspense fallback={null}>
            <IllustrationSlot topic={topic} attempt={attempt} beat={poster} step={step} still />
          </Suspense>
        </IllustrationBoundary>
      </div>

      {/* Aviso */}
      <Alert variant="warning" className="absolute inset-x-3 top-3 z-40 w-auto">
        <TriangleAlert />
        <AlertTitle>A animação não carregou</AlertTitle>
        <AlertDescription>
          {topic.kind === "howto"
            ? `Os passos continuam ao lado; esta é a imagem parada do passo ${step + 1}.`
            : "Os passos continuam ao lado; esta é a imagem do fim da animação."}
        </AlertDescription>
        <AlertAction>
          <Button variant="outline" size="sm" onClick={onRetry}>
            Tentar de novo
          </Button>
        </AlertAction>
      </Alert>
    </>
  );
}

/** A ilustração lazy da tentativa em curso, com as props da cena. */
function IllustrationSlot({ topic, attempt, ...scene }: IllustrationProps & { topic: Topic; attempt: number }) {
  return createElement(illustrationFor(topic, attempt), scene);
}

/** Esqueleto no formato da peça: o caminho no topo e a boleta logo abaixo. */
function StageSkeleton() {
  return (
    <div
      className="absolute inset-0 grid content-center justify-items-center gap-4 px-4"
      aria-busy="true"
      aria-label="Carregando a animação"
    >
      <Skeleton className="h-4.5 w-48 justify-self-start" />
      <div className="grid w-105 max-w-full gap-3 rounded-xl border bg-card p-4">
        <Skeleton className="h-5 w-[40%]" />
        <Skeleton className="h-9" />
        <Skeleton className="h-9" />
        <Skeleton className="h-4.5 w-[70%]" />
        <Skeleton className="h-10" />
      </div>
    </div>
  );
}

// Alturas (em %) das colunas do esqueleto
const SKELETON_COLUMNS = [30, 45, 38, 62, 55, 78, 70, 92];

/** Esqueleto no formato da figura: o título, as colunas crescendo e a legenda. */
function FigureSkeleton() {
  return (
    <div className="absolute inset-0 flex flex-col gap-4 px-6 py-5" aria-busy="true" aria-label="Carregando a animação">
      <Skeleton className="h-4.5 w-56" />
      <div className="flex min-h-0 flex-1 items-end gap-3 border-b border-l pl-3">
        {SKELETON_COLUMNS.map((height, index) => (
          <Skeleton key={index} className="flex-1" style={{ height: `${height}%` }} />
        ))}
      </div>
      <Skeleton className="h-4 w-[60%]" />
    </div>
  );
}
