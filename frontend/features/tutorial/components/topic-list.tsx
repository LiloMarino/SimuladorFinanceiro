import { useState } from "react";
import { BookOpen, Check, Library } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { useTutorial } from "@/shared/hooks/useTutorial";
import { useOpenPatternCatalog } from "../hooks/useOpenPatternCatalog";
import { groups, groupTopics, topicList, type RegisteredTopic } from "../lib/topics";
import { isSeen, unseenTopics } from "../lib/tutorial-progress";

/** Lista de tópicos da janela, por área e trilha; o ponto azul marca o que ainda não foi aberto. */
export function TopicList() {
  const { state, topicId, select } = useTutorial();
  const openCatalog = useOpenPatternCatalog();
  const [collapsed, setCollapsed] = useState<string[]>([]);

  const toggle = (key: string) =>
    setCollapsed((current) => (current.includes(key) ? current.filter((item) => item !== key) : [...current, key]));

  const row = (topic: RegisteredTopic) => {
    const current = topic.id === topicId;
    return (
      <button
        key={topic.id}
        type="button"
        title={topic.title}
        aria-current={current ? "page" : undefined}
        className={cn(
          "flex h-10 w-full items-center gap-2.5 rounded-lg px-2.5 text-left text-sm hover:bg-muted",
          current && "bg-info-soft font-semibold text-info hover:bg-info-soft",
        )}
        onClick={() => select(topic.id)}
      >
        {topic.kind === "concept" && <BookOpen className="size-3.25 shrink-0 text-faint-foreground" />}
        <span className="min-w-0 truncate">{topic.title}</span>
        {!current && (
          <span className="ml-auto">
            {isSeen(state, topic) ? (
              <Check className="size-3.5 text-success" aria-label="Visto" />
            ) : (
              <span className="block size-2 rounded-full bg-primary" role="img" aria-label="Para ver" />
            )}
          </span>
        )}
      </button>
    );
  };

  return (
    <nav aria-label="Tópicos" className="flex w-70 shrink-0 flex-col gap-0.5 overflow-y-auto border-r px-3 pt-2 pb-4">
      {groupTopics(topicList).map(({ key, topics, tracks }) => {
        const { label, icon: Icon } = groups[key];
        const open = !collapsed.includes(key);
        const unseen = unseenTopics(state, topics).length;
        return (
          <div key={key} className="grid grid-cols-1 gap-0.5">
            <button
              type="button"
              aria-expanded={open}
              className="flex h-10 items-center gap-2 rounded-lg px-2.5 text-sm font-semibold hover:bg-muted"
              onClick={() => toggle(key)}
            >
              <Icon className="size-3.5 text-muted-foreground" />
              <span className="min-w-0 truncate">{label}</span>
              <span className="ml-auto">
                {unseen > 0 ? (
                  <Badge variant="info" size="sm" numeric>
                    {unseen}
                  </Badge>
                ) : (
                  <Check className="size-3.5 text-success" aria-label="Tudo visto" />
                )}
              </span>
            </button>
            {/* Trilhas da área */}
            {open && (
              <div className="ml-4 grid grid-cols-1 gap-0.5 border-l pl-1.5">
                {tracks.map((track) => (
                  <div
                    key={track.id}
                    role="group"
                    aria-label={tracks.length > 1 ? track.label : undefined}
                    className="grid grid-cols-1 gap-0.5"
                  >
                    {tracks.length > 1 && (
                      <h3 className="px-2.5 pt-2 pb-0.5 text-xs font-medium text-muted-foreground">{track.label}</h3>
                    )}
                    {track.topics.map(row)}
                    {"patternCatalog" in track && (
                      <button
                        type="button"
                        className="flex h-10 w-full items-center gap-2.5 rounded-lg px-2.5 text-left text-sm hover:bg-muted"
                        onClick={openCatalog}
                      >
                        <Library className="size-3.25 shrink-0 text-faint-foreground" />
                        <span className="min-w-0 truncate">Catálogo de padrões</span>
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        );
      })}
    </nav>
  );
}
