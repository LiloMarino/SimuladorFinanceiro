import { useRef, type ReactNode } from "react";
import { Pause, Play, XIcon } from "lucide-react";
import { NewsMasthead } from "@/shared/components/news-masthead";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogTitle,
} from "@/shared/components/ui/dialog";
import { displayShortDate } from "@/shared/lib/utils/display";

/** A notícia que a edição conta. */
export type EditionNews = { date: string; headline: string; dek: string | null; body: ReactNode };

type EditionDialogProps = {
  /** Nula mantém o diálogo fechado */
  news: EditionNews | null;
  onClose: () => void;
  /** A partida já voltou a correr */
  running: boolean;
  currentDate: string | undefined;
  onContinue: () => void;
};

/** A edição extra do jornal: cabeçalho, manchete, o corpo da notícia e o que fazer com a partida. */
export function EditionDialog({ news, onClose, running, currentDate, onContinue }: EditionDialogProps) {
  const popupRef = useRef<HTMLDivElement>(null);

  return (
    <Dialog open={news !== null} onOpenChange={(open) => !open && onClose()}>
      {/* O foco começa no próprio diálogo: ao abrir, o Enter não aciona nada */}
      <DialogContent ref={popupRef} initialFocus={popupRef} size="wide" variant="paper" flush showCloseButton={false}>
        {news && (
          <>
            <NewsMasthead date={news.date} size="wide">
              <Badge variant="breaking" size="tag">
                EDIÇÃO EXTRA
              </Badge>
              <span className="ml-auto font-mono text-xs text-muted-foreground">{displayShortDate(news.date)}</span>
              <DialogClose render={<Button variant="ghost" size="icon-sm" />}>
                <XIcon />
                <span className="sr-only">Fechar</span>
              </DialogClose>
            </NewsMasthead>

            <DialogBody flush>
              {/* Manchete */}
              <div className="px-7 py-3.5 short:py-2.5">
                <DialogTitle headline>{news.headline}</DialogTitle>
                {news.dek && (
                  <DialogDescription lede className="mt-[7px]">
                    {news.dek}
                  </DialogDescription>
                )}
              </div>
              {news.body}
            </DialogBody>

            <DialogFooter variant="band">
              {running ? (
                <>
                  <span className="mr-auto flex items-center gap-2 text-[13px] text-success">
                    <Play className="size-3.5 shrink-0" />A partida voltou a correr. O resultado fica aqui até você
                    fechar.
                  </span>
                  <Button onClick={onClose}>Fechar</Button>
                </>
              ) : (
                <>
                  <span className="mr-auto flex items-center gap-2 text-[13px] text-secondary-foreground">
                    <Pause className="size-3.5 shrink-0" />
                    <span>
                      Partida pausada
                      {currentDate && (
                        <>
                          {" "}
                          em <span className="font-mono">{displayShortDate(currentDate)}</span>
                        </>
                      )}
                    </span>
                  </span>
                  <Button variant="outline" onClick={onClose}>
                    Fechar
                  </Button>
                  <Button onClick={onContinue}>
                    <Play />
                    Continuar a partida
                  </Button>
                </>
              )}
            </DialogFooter>
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}
