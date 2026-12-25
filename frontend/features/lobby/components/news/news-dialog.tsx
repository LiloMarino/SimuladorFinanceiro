import { ChevronRight, RotateCw } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/shared/components/ui/collapsible";
import { Dialog, DialogBody, DialogContent, DialogHeader, DialogTitle } from "@/shared/components/ui/dialog";
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { cn } from "@/shared/lib/utils";
import { displayIsoDate } from "@/shared/lib/utils/display";
import type { Changelog } from "@/types";
import { useChangelog } from "../../hooks/queries/useChangelog";
import { installedRelease, releaseTitle } from "../../lib/news";
import { ReleaseDetails } from "./release-details";

const SKELETON_WIDTHS = ["w-2/5", "w-9/10", "w-5/6", "w-3/5", "w-full", "w-full"];

export function NewsDialog({ open, onOpenChange }: { open: boolean; onOpenChange: (open: boolean) => void }) {
  const { data, isError, refetch } = useChangelog();

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex h-[min(51.25rem,calc(100dvh-2rem))] flex-col sm:max-w-190">
        <DialogHeader variant="divided">
          <DialogTitle>Novidades</DialogTitle>
        </DialogHeader>

        {data ? (
          <DialogBody>
            <ReleaseHistory changelog={data} />
          </DialogBody>
        ) : isError ? (
          <Empty>
            <EmptyHeader>
              <EmptyTitle>Não deu para carregar as novidades</EmptyTitle>
              <EmptyDescription>O jogo continua funcionando normalmente.</EmptyDescription>
            </EmptyHeader>
            <EmptyContent>
              <Button variant="outline" onClick={() => void refetch()}>
                <RotateCw />
                Tentar de novo
              </Button>
            </EmptyContent>
          </Empty>
        ) : (
          <div className="grid content-start gap-3.5" aria-busy="true">
            {SKELETON_WIDTHS.map((width, index) => (
              <Skeleton key={index} className={cn("h-4.5", width)} />
            ))}
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}

/** A versão instalada aberta em destaque e as demais em linhas que abrem. */
function ReleaseHistory({ changelog }: { changelog: Changelog }) {
  const installed = installedRelease(changelog);
  const others = changelog.releases.filter((release) => release !== installed);

  return (
    <>
      {/* Versão instalada */}
      {installed && (
        <section className="grid gap-3.5 pt-2">
          <div>
            <h3 className="text-xl leading-snug font-bold text-balance">
              O que há de novo na {releaseTitle(installed)}
            </h3>
            <p className="text-[13px] text-muted-foreground">{displayIsoDate(installed.released_on)}</p>
          </div>
          <div className="text-[15px]">
            <ReleaseDetails release={installed} />
          </div>
        </section>
      )}

      {/* Listagem de versões */}
      <section className="pt-2">
        <h4 className="pb-1.5 text-[15px] font-bold">{installed ? "Versões anteriores" : "Versões"}</h4>
        <div className="divide-y border-t">
          {others.map((release) => (
            <Collapsible key={release.version}>
              <CollapsibleTrigger variant="row">
                <ChevronRight />
                {releaseTitle(release)}
                <span className="ml-auto text-[13px] font-normal text-muted-foreground">
                  {displayIsoDate(release.released_on)}
                </span>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <div className="pb-4 pl-6">
                  <ReleaseDetails release={release} />
                </div>
              </CollapsibleContent>
            </Collapsible>
          ))}
        </div>
      </section>
    </>
  );
}
