import { ChevronRight, Info, TriangleAlert } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/shared/components/ui/collapsible";
import type { ReleaseNotes } from "@/types";
import { itemCountLabel } from "../../lib/news";
import { RichText } from "./rich-text";

/** Resumo, aviso de compatibilidade e os grupos de mudanças de uma versão. */
export function ReleaseDetails({ release }: { release: ReleaseNotes }) {
  const NoticeIcon = release.breaking ? TriangleAlert : Info;

  return (
    <div className="grid gap-3.5">
      {/* Resumo */}
      {release.summary.length > 0 && (
        <ul className="grid max-w-[74ch] list-disc gap-1.5 pl-4.5 leading-relaxed marker:text-faint-foreground">
          {release.summary.map((sentence, index) => (
            <li key={index}>
              <RichText text={sentence} />
            </li>
          ))}
        </ul>
      )}

      {/* Aviso de compatibilidade */}
      {release.notice && (
        <Alert variant={release.breaking ? "warning" : "success"} tone="strong">
          <NoticeIcon />
          <AlertDescription>
            <RichText text={release.notice} />
          </AlertDescription>
        </Alert>
      )}

      {/* Grupos de mudanças */}
      <div className="divide-y border-y text-sm">
        {release.groups.map((group) => (
          <Collapsible key={group.title}>
            <CollapsibleTrigger variant="row">
              <ChevronRight />
              {group.title}
              <span className="text-[13px] font-medium text-muted-foreground">
                {itemCountLabel(group.items.length)}
              </span>
            </CollapsibleTrigger>
            <CollapsibleContent>
              <ul className="pl-6">
                {group.items.map((item, index) => (
                  <li key={index} className="border-b border-muted py-2.5 leading-relaxed last:border-0">
                    <RichText text={item} />
                  </li>
                ))}
              </ul>
            </CollapsibleContent>
          </Collapsible>
        ))}
      </div>
    </div>
  );
}
