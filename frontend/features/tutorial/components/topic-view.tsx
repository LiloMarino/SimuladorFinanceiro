import { useState } from "react";
import { Lightbulb } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { usePlayer } from "../hooks/usePlayer";
import type { ConceptTopic, HowToTopic, Topic } from "../lib/topics";
import { RichText, StepList } from "./step-list";
import { TopicIllustration } from "./topic-illustration";

export function TopicView({ topic }: { topic: Topic }) {
  return topic.kind === "howto" ? <HowToView topic={topic} /> : <ConceptView topic={topic} />;
}

function HowToView({ topic }: { topic: HowToTopic }) {
  const [hovered, setHovered] = useState(false);
  const [focused, setFocused] = useState(false);
  // Com o ponteiro ou o foco sobre o palco, a animação espera no trecho em que está
  const player = usePlayer(topic, hovered || focused);

  return (
    <div className="grid h-full grid-cols-[minmax(0,1.5fr)_minmax(0,1fr)] grid-rows-[minmax(0,1fr)] gap-7 px-7 py-6">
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
      <div className="flex min-h-0 flex-col gap-4 overflow-y-auto">
        <div className="grid gap-1.5">
          <div className="flex items-center gap-2.5">
            <h2 className="text-[22px] font-bold">{topic.title}</h2>
            <Badge variant="secondary">{topic.minutes} min</Badge>
          </div>
          <p className="text-muted-foreground">{topic.intro}</p>
        </div>

        {/* Passos e reprodutor */}
        <StepList topic={topic} player={player} />

        {/* Dica */}
        <Alert variant="info" className="mt-auto">
          <Lightbulb />
          <AlertTitle>Dica</AlertTitle>
          <AlertDescription>{topic.tip}</AlertDescription>
        </Alert>
      </div>
    </div>
  );
}

function ConceptView({ topic }: { topic: ConceptTopic }) {
  return (
    <div className="grid max-w-2xl content-start gap-3.5 px-7 py-6">
      <div className="grid gap-1">
        <span className="text-xs font-semibold tracking-wider text-faint-foreground uppercase">
          Conceitos · {topic.minutes} min
        </span>
        <h2 className="text-[19px] font-bold">{topic.title}</h2>
      </div>

      {/* Ilustração com os números do exemplo */}
      <TopicIllustration topic={topic} beat={0} run={0} />

      <p className="text-[13px]">
        <RichText text={topic.body} />
      </p>

      <Alert variant="muted">
        <AlertTitle>{topic.callout.title}</AlertTitle>
        <AlertDescription>{topic.callout.text}</AlertDescription>
      </Alert>
    </div>
  );
}
