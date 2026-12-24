import { Fragment } from "react";
import { termVariants } from "@/shared/components/ui/variants/termVariants";
import { useTutorial } from "@/shared/hooks/useTutorial";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";
import { cn } from "@/shared/lib/utils";
import { TOPIC_LINK } from "../lib/topic-link";

/** Texto de um tópico: `**trecho**` vira negrito, e a marca de `topicLink` abre o tópico citado. */
export function RichText({ text }: { text: string }) {
  const { select } = useTutorial();

  const linked = (part: string) => {
    const pieces = part.split(TOPIC_LINK);
    return pieces.map((piece, index) => {
      // A cada três pedaços: o texto, o id do tópico e o nome que o abre
      if (index % 3 === 1) return null;
      if (index % 3 === 0) return <Fragment key={index}>{piece}</Fragment>;
      return (
        <button
          key={index}
          type="button"
          className={cn(termVariants({ opens: "link" }), "pointer-events-auto")}
          onClick={() => select(pieces[index - 1] as TopicId)}
        >
          {piece}
        </button>
      );
    });
  };

  // O valor em reais fica na mesma linha do R$
  return text
    .replaceAll("R$ ", "R$\u00A0")
    .split("**")
    .map((part, index) =>
      index % 2 ? <b key={index}>{linked(part)}</b> : <Fragment key={index}>{linked(part)}</Fragment>,
    );
}
