import { useState } from "react";
import { BookOpen, Lightbulb } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { usePlayer } from "../hooks/usePlayer";
import { docsUrl } from "@/shared/lib/docs-url";
import type { Topic } from "../lib/topics";
import { PatternCatalogButton } from "./pattern-catalog-button";
import { RichText } from "./rich-text";
import { StepList } from "./step-list";
import { TopicIllustration } from "./topic-illustration";
import { TopicVerdict } from "./topic-verdict";

/** Palco ao lado do texto e dos passos: o passo a passo e o conceito rodam no mesmo reprodutor. */
export function TopicView({ topic }: { topic: Topic }) {
  const [hovered, setHovered] = useState(false);
  const [focused, setFocused] = useState(false);
  // Com o ponteiro ou o foco sobre o palco, a animação espera no trecho em que está
  const player = usePlayer(topic, hovered || focused);

  return (
    <div className="grid h-full grid-cols-[minmax(0,1.5fr)_minmax(0,1fr)] grid-rows-[minmax(0,1fr)] gap-7 px-7 py-6 short:py-4">
      {/* Palco */}
      <div
        className="min-h-0"
        onPointerEnter={() => setHovered(true)}
        onPointerLeave={() => setHovered(false)}
        onFocus={() => setFocused(true)}
        onBlur={(event) => setFocused(event.currentTarget.contains(event.relatedTarget))}
      >
        <TopicIllustration topic={topic} beat={player.beat} run={player.run} />
      </div>

      {/* Texto */}
      <div className="-mx-1 flex min-h-0 flex-col gap-4 overflow-y-auto px-1 short:gap-2">
        <div className="grid gap-1.5 short:gap-1">
          <div className="flex items-center gap-2.5">
            <h2 className="text-[22px] font-bold short:text-xl">{topic.title}</h2>
            <Badge variant="secondary">{topic.minutes} min</Badge>
          </div>
          <p className="text-muted-foreground short:text-[13px] short:leading-[1.45]">
            <RichText text={topic.intro} />
          </p>
        </div>

        {/* Passos e reprodutor */}
        <StepList topic={topic} player={player} />

        {/* Rodapé do tópico */}
        {topic.kind === "howto" ? (
          <Alert variant="info" className="mt-auto">
            <Lightbulb />
            <AlertTitle>Dica</AlertTitle>
            <AlertDescription>{topic.tip}</AlertDescription>
          </Alert>
        ) : (
          topic.verdict && <TopicVerdict verdict={topic.verdict} />
        )}
        {topic.patternCatalog && <PatternCatalogButton />}
        {topic.docs !== undefined && (
          <a
            href={docsUrl(topic.docs)}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 self-start text-[13px] font-semibold text-primary hover:text-primary-hover"
          >
            <BookOpen className="size-3.5" />
            Saiba mais na documentação
          </a>
        )}
      </div>
    </div>
  );
}
