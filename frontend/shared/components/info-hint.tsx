import { useContext, useState, type ReactNode } from "react";
import { Info, type LucideIcon } from "lucide-react";
import type { Popover as PopoverPrimitive } from "@base-ui/react/popover";
import { Popover, PopoverContent, PopoverTrigger } from "@/shared/components/ui/popover";
import { PageLabelContext } from "@/shared/context/page-label";
import { TutorialContext } from "@/shared/context/tutorial";
import type { TopicId } from "@/shared/lib/tutorial-topic-ids";
import { cn } from "@/shared/lib/utils";

interface InfoHintProps {
  children: ReactNode;
  label?: string;
  /** A dica aceita seleção e links: o ponteiro pode entrar nela sem fechá-la */
  interactive?: boolean;
  /** O ícone que abre a dica; sem ele, o "i" de informação */
  icon?: LucideIcon;
  /** O tópico do Como jogar que explica o assunto por inteiro: o clique no ícone abre a janela nele */
  topic?: TopicId | undefined;
}

/**
 * A dica abre ao passar o mouse e ao tocar; fora do ícone, ela fecha. Em linha com texto, o ícone fica no meio da linha.
 *
 * Sem `topic`, o clique no ícone só mantém a dica aberta: fechar é sair do ícone, tocar fora ou Esc.
 * Com `topic`, o clique (ou Enter e Espaço com o foco no ícone) fecha a dica e abre o Como jogar no tópico;
 * o ícone ganha a cor de destaque e o cursor de link, e a dica termina com a linha que avisa disso.
 */
export function InfoHint({
  children,
  label = "Como funciona",
  interactive = false,
  icon: Icon = Info,
  topic,
}: InfoHintProps) {
  const [open, setOpen] = useState(false);
  const tutorial = useContext(TutorialContext);
  const pageLabel = useContext(PageLabelContext)?.label;

  // Com tópico o clique abre o Como jogar, então o popover não é interativo: não há link dentro dele
  const hoverable = interactive && topic === undefined;

  // O clique nunca fecha a dica, e com tópico ele é do Como jogar: a dica abre pelo ponteiro, pelo foco e,
  // sem tópico, pelo clique e pelo toque; fecha ao sair do ícone, ao tocar fora e no Esc
  const onOpenChange: PopoverPrimitive.Root.Props["onOpenChange"] = (next, details) => {
    if (details.reason === "trigger-press" && (!next || topic !== undefined)) {
      details.cancel();
      return;
    }
    setOpen(next);
  };

  const openTopic = () => {
    if (topic === undefined) return;
    setOpen(false);
    tutorial?.open(topic, pageLabel);
  };

  return (
    <Popover open={open} onOpenChange={onOpenChange}>
      <PopoverTrigger
        type="button"
        aria-label={label}
        className={cn("align-middle", topic !== undefined && "cursor-pointer")}
        openOnHover
        delay={hoverable ? 100 : 0}
        closeDelay={hoverable ? 200 : 0}
        onClick={openTopic}
      >
        <Icon
          className={cn(
            "size-4",
            topic === undefined ? "text-muted-foreground" : "text-primary hover:text-primary-hover",
          )}
        />
      </PopoverTrigger>
      <PopoverContent side="top" className="w-auto max-w-[min(90vw,32rem)]">
        <div className="text-xs">{children}</div>
        {topic !== undefined && (
          <p className="mt-2 border-t pt-2 text-xs font-semibold text-primary">
            Clique no ⓘ para ver a explicação completa no Como jogar
          </p>
        )}
      </PopoverContent>
    </Popover>
  );
}
