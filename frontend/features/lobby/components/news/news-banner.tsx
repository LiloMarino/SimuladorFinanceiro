import { Megaphone, X } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import type { ReleaseNotes } from "@/types";
import { releaseTitle } from "../../lib/news";
import { RichText } from "./rich-text";

export function NewsBanner({
  release,
  onOpen,
  onDismiss,
}: {
  release: ReleaseNotes;
  onOpen: () => void;
  onDismiss: () => void;
}) {
  return (
    <Card size="sm" variant="info-soft">
      <CardContent>
        <div className="grid grid-cols-[auto_1fr_auto_auto] items-center gap-3">
          <span className="grid size-11 place-items-center rounded-xl bg-primary text-primary-foreground">
            <Megaphone className="size-5" />
          </span>
          <div className="min-w-0">
            <b className="font-semibold">O que há de novo na {releaseTitle(release)}</b>
            <p className="line-clamp-2 text-[13px] text-secondary-foreground">
              <RichText text={release.summary.join(" ")} />
            </p>
          </div>
          <Button onClick={onOpen}>Ver novidades</Button>
          <Button variant="ghost" size="icon" aria-label="Fechar o aviso" onClick={onDismiss}>
            <X />
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
