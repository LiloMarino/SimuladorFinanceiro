import { createElement, lazy, memo, Suspense, useState, type ComponentType, type LazyExoticComponent } from "react";
import { TriangleAlert } from "lucide-react";
import { Alert, AlertAction, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { cn } from "@/shared/lib/utils";
import type { IllustrationProps, Topic } from "../lib/topics";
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
    <div
      className={cn(
        "relative overflow-hidden rounded-xl border bg-background",
        topic.kind === "howto" ? "h-full" : "h-60",
      )}
    >
      <IllustrationBoundary
        key={attempt}
        fallback={<StillFrame topic={topic} attempt={attempt} onRetry={() => setAttempt(attempt + 1)} />}
      >
        <Suspense fallback={<IllustrationSkeleton />}>
          <IllustrationSlot key={run} topic={topic} attempt={attempt} beat={beat} />
        </Suspense>
      </IllustrationBoundary>
    </div>
  );
});

/** A imagem do trecho-pôster, esmaecida, com o aviso e a nova tentativa. */
function StillFrame({ topic, attempt, onRetry }: { topic: Topic; attempt: number; onRetry: () => void }) {
  const poster = topic.kind === "howto" ? topic.poster : 0;
  const step = topic.kind === "howto" ? (topic.beats[poster]?.step ?? 0) : 0;

  return (
    <>
      {/* Imagem parada */}
      <div className="absolute inset-0 opacity-55 saturate-50">
        <IllustrationBoundary fallback={null}>
          <Suspense fallback={null}>
            <IllustrationSlot topic={topic} attempt={attempt} beat={poster} still />
          </Suspense>
        </IllustrationBoundary>
      </div>

      {/* Aviso */}
      <Alert variant="warning" className="absolute inset-x-3 top-3 z-40 w-auto">
        <TriangleAlert />
        <AlertTitle>A animação não carregou</AlertTitle>
        <AlertDescription>Os passos continuam ao lado; esta é a imagem parada do passo {step + 1}.</AlertDescription>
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
function IllustrationSkeleton() {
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
