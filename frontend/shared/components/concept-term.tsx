import { useContext, useState, type ReactNode } from "react";
import { BookOpen, ExternalLink } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { HoverCard, HoverCardContent, HoverCardTrigger } from "@/shared/components/ui/hover-card";
import { PageLabelContext } from "@/shared/context/page-label";
import { TutorialContext } from "@/shared/context/tutorial";
import type { Concept } from "@/shared/lib/concepts";
import { docsUrl } from "@/shared/lib/docs-url";
import type { MetricInfo } from "@/shared/lib/metric-info";

type ConceptTermProps<Game> = {
  concept: Concept<Game>;
  /** O trecho da partida que o cartão lê, já resolvido pela tela */
  game: Game;
  /** A métrica daquele lugar da tela: o cartão mostra o exemplo e a leitura dela */
  metric?: MetricInfo | undefined;
  /** As palavras sublinhadas, como a frase da tela as escreve */
  children: ReactNode;
};

/** O nome de um conceito no meio do texto: o cartão diz o que é, como está na partida e onde ler mais. */
export function ConceptTerm<Game>({ concept, game, metric, children }: ConceptTermProps<Game>) {
  const [open, setOpen] = useState(false);
  const tutorial = useContext(TutorialContext);
  const pageLabel = useContext(PageLabelContext)?.label;

  const openTopic = () => {
    setOpen(false);
    tutorial?.open(concept.topic, pageLabel);
  };

  return (
    <HoverCard open={open} onOpenChange={setOpen}>
      {/* oxlint-disable-next-line jsx-a11y/control-has-associated-label */}
      <HoverCardTrigger term="inline" delay={150} render={<button type="button" />}>
        {children}
      </HoverCardTrigger>
      <HoverCardContent compact>
        <b className="text-[15px]">{concept.name}</b>
        <span className="text-[13px] leading-normal">{concept.summary}</span>
        {metric && (
          <span className="grid gap-1 text-xs leading-normal">
            <b>Como ler</b>
            <span>{metric.example}</span>
            <span>{metric.reading}</span>
          </span>
        )}
        <span className="rounded-lg bg-subtle px-3 py-2 text-xs leading-normal text-muted-foreground">
          <b className="block text-foreground">Na partida agora</b>
          {concept.now(game)}
        </span>
        <div className="flex flex-wrap items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            nativeButton={false}
            // O texto do link vem dos filhos do Button
            // oxlint-disable-next-line jsx-a11y/control-has-associated-label
            render={<a href={docsUrl(concept.docs)} target="_blank" rel="noreferrer" />}
          >
            <ExternalLink />
            Saiba mais
          </Button>
          <Button variant="outline" size="sm" onClick={openTopic}>
            <BookOpen />
            Como jogar
          </Button>
        </div>
      </HoverCardContent>
    </HoverCard>
  );
}
