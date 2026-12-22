import { Card, CardContent } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";

const SECTIONS_SHOWN = 2;
const ROWS_PER_SECTION = 4;

/** As seções da lista no formato final, enquanto a resposta não chega. */
export function AchievementsListSkeleton() {
  return (
    <div aria-hidden="true" className="grid gap-4">
      {Array.from({ length: SECTIONS_SHOWN }, (_, section) => (
        <Card key={section} size="flush">
          <div className="flex items-center gap-2.5 px-5 py-3.5">
            <Skeleton className="h-3.5 w-36" />
          </div>
          <ul>
            {Array.from({ length: ROWS_PER_SECTION }, (_, row) => (
              <li
                key={row}
                className="grid grid-cols-[44px_minmax(0,1fr)_200px] items-center gap-4 border-t border-muted px-5 py-3"
              >
                <Skeleton circle className="size-11" />
                <div className="grid gap-1.5">
                  <Skeleton className="h-3 w-[40%]" />
                  <Skeleton className="h-2.5 w-[70%]" />
                </div>
                <div className="grid gap-1.5 justify-items-end">
                  <Skeleton className="h-2.5 w-[55%]" />
                  <Skeleton className="h-1 w-full" />
                </div>
              </li>
            ))}
          </ul>
        </Card>
      ))}
    </div>
  );
}

/** O painel lateral enquanto a resposta não chega: o resumo e o bloco de perto de desbloquear. */
export function AchievementsPanelSkeleton() {
  return (
    <div aria-hidden="true" className="grid content-start gap-4">
      <Card>
        <CardContent>
          <div className="grid gap-3">
            <Skeleton className="h-7 w-20" />
            <Skeleton className="h-2.5 w-40" />
            <Skeleton className="h-1.5 w-full" />
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardContent>
          <div className="grid gap-3">
            <Skeleton className="h-3.5 w-36" />
            {Array.from({ length: 3 }, (_, i) => (
              <div key={i} className="flex items-center gap-2.5">
                <Skeleton circle className="size-7.5" />
                <div className="grid flex-1 gap-1.5">
                  <Skeleton className="h-3 w-[60%]" />
                  <Skeleton className="h-1 w-full" />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
