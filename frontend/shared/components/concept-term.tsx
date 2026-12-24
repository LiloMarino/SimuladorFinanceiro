import { useContext, useState, type ReactNode } from "react";
import { BookOpen, ExternalLink } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { HoverCard, HoverCardContent, HoverCardTrigger } from "@/shared/components/ui/hover-card";
import { PageLabelContext } from "@/shared/context/page-label";
import { TutorialContext } from "@/shared/context/tutorial";
import type { Concept, Explanation } from "@/shared/lib/concepts";
import { docsUrl } from "@/shared/lib/docs-url";
import type { MetricInfo } from "@/shared/lib/metric-info";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";

type ConceptTermProps<Game> = {
  /** A métrica daquele lugar da tela: o cartão mostra o exemplo e a leitura dela */
  metric?: MetricInfo | undefined;
  /** As palavras sublinhadas, como a frase da tela as escreve */
  children: ReactNode;
} & (
  | {
      concept: Concept<Game>;
      /** O trecho da partida que o cartão lê, já resolvido pela tela */
      game: Game;
    }
  // O termo sem leitura da partida: a tela que o cita pode estar fora de uma
  | { concept: Explanation & { now?: never }; game?: never }
);

/** O nome de um termo no meio do texto: o cartão diz o que é e, quando há, como está na partida e onde ler mais. */
export function ConceptTerm<Game>({ concept, game, metric, children }: ConceptTermProps<Game>) {
  const [open, setOpen] = useState(false);
  const tutorial = useContext(TutorialContext);
  const pageLabel = useContext(PageLabelContext)?.label;

  const now = concept.now && game !== undefined ? concept.now(game) : undefined;
  const openTopic = (id: TopicId) => {
    setOpen(false);
    tutorial?.open(id, pageLabel);
  };

  return (
    <HoverCard open={open} onOpenChange={setOpen}>
      {/* oxlint-disable-next-line jsx-a11y/control-has-associated-label */}
      <HoverCardTrigger term="inline" delay={150} render={<button type="button" />}>
        {children}
      </HoverCardTrigger>
      <HoverCardContent compact>
        <ConceptCard concept={concept} now={now} metric={metric} onOpenTopic={openTopic} />
      </HoverCardContent>
    </HoverCard>
  );
}

type ConceptCardProps = {
  concept: Explanation;
  /** O conceito aplicado à partida de hoje, já escrito */
  now?: string | undefined;
  metric?: MetricInfo | undefined;
  onOpenTopic: (topic: TopicId) => void;
};

/** O que vai dentro do cartão: cada bloco aparece quando o termo o tem. */
export function ConceptCard({ concept, now, metric, onOpenTopic }: ConceptCardProps) {
  const { name, summary, docs, topic } = concept;

  return (
    <>
      <b className="text-[15px]">{name}</b>
      <span className="text-[13px] leading-normal">{summary}</span>
      {metric && (
        <span className="grid gap-1 text-xs leading-normal">
          <b>Como ler</b>
          <span>{metric.example}</span>
          <span>{metric.reading}</span>
        </span>
      )}
      {now !== undefined && (
        <span className="rounded-lg bg-subtle px-3 py-2 text-xs leading-normal text-muted-foreground">
          <b className="block text-foreground">Na partida agora</b>
          {now}
        </span>
      )}
      {(docs || topic) && (
        <div className="flex flex-wrap items-center gap-2">
          {docs && (
            <Button
              variant="outline"
              size="sm"
              nativeButton={false}
              // O texto do link vem dos filhos do Button
              // oxlint-disable-next-line jsx-a11y/control-has-associated-label
              render={<a href={docsUrl(docs)} target="_blank" rel="noreferrer" />}
            >
              <ExternalLink />
              Saiba mais
            </Button>
          )}
          {topic && (
            <Button variant="outline" size="sm" onClick={() => onOpenTopic(topic)}>
              <BookOpen />
              Como jogar
            </Button>
          )}
        </div>
      )}
    </>
  );
}
