import { ArrowLeft, ArrowRight, BookOpen, GraduationCap, LayoutGrid, Scale, X } from "lucide-react";
import type { CandlePatternCode } from "@/types";
import { PatternDrawing } from "@/shared/components/candle-patterns/pattern-drawing";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Dialog, DialogClose, DialogContent, DialogDescription, DialogTitle } from "@/shared/components/ui/dialog";
import { InfoHint } from "@/shared/components/info-hint";
import {
  PATTERN_INFO,
  RELIABILITY_HINT,
  RELIABILITY_LABEL,
  SIDE_LABEL,
  type PatternSide,
} from "@/shared/lib/candle-patterns";
import { candleCount, cardNumber, CATALOG_ORDER, CATALOG_SECTIONS, neighbors, sectionPatterns } from "../lib/catalog";

const SIDE_BADGE = { up: "success", down: "destructive", neutral: "secondary" } as const satisfies Record<
  PatternSide,
  string
>;

interface PatternCatalogDialogProps {
  open: boolean;
  /** O padrão aberto; `null` mostra a grade de cartas. */
  code: CandlePatternCode | null;
  onOpenChange: (open: boolean) => void;
  onSelect: (code: CandlePatternCode | null) => void;
  /** Abre o tópico "Como ler um padrão de vela" do Como jogar. */
  onLearn: () => void;
}

/** O catálogo dos padrões de vela: a grade de cartas e a página de cada padrão, com a vela se formando. */
export function PatternCatalogDialog({ open, code, onOpenChange, onSelect, onLearn }: PatternCatalogDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent
        flush
        showCloseButton={false}
        className="flex max-h-[calc(100dvh-5rem)] w-245 max-w-[calc(100vw-7.5rem)] flex-col overflow-hidden sm:max-w-245"
      >
        {/* Cabeçalho */}
        <div className="flex items-center gap-3 border-b px-5 py-4">
          <span className="inline-flex size-9 shrink-0 items-center justify-center rounded-lg bg-primary text-primary-foreground">
            <BookOpen className="size-4.5" />
          </span>
          <div className="grid">
            <DialogTitle>Catálogo de padrões de vela</DialogTitle>
            <DialogDescription>
              {code === null
                ? `Os ${CATALOG_ORDER.length} padrões que o gráfico reconhece`
                : `Nº ${cardNumber(code)} de ${CATALOG_ORDER.length}`}
            </DialogDescription>
          </div>
          <div className="ml-auto flex items-center gap-2">
            <Button variant="ghost" size="sm" onClick={onLearn}>
              <GraduationCap />
              Como ler um padrão de vela
            </Button>
            <DialogClose render={<Button variant="ghost" size="icon-sm" aria-label="Fechar" />}>
              <X />
            </DialogClose>
          </div>
        </div>

        {code === null ? (
          <CatalogGrid onSelect={onSelect} />
        ) : (
          <PatternPage key={code} code={code} onSelect={onSelect} />
        )}
      </DialogContent>
    </Dialog>
  );
}

/** As cartas por seção: os de alta, os de baixa na mesma ordem dos seus pares e os de indecisão. */
function CatalogGrid({ onSelect }: { onSelect: (code: CandlePatternCode) => void }) {
  return (
    <div className="grid min-h-0 gap-5 overflow-y-auto px-6 py-5">
      {CATALOG_SECTIONS.map((section) => (
        <section key={section.side} className="grid gap-2.5">
          <h3 className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">{section.title}</h3>
          <ul className="grid grid-cols-5 gap-3">
            {sectionPatterns(section.side).map((code) => (
              <li key={code}>
                <PatternCard code={code} onSelect={onSelect} />
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}

function PatternCard({ code, onSelect }: { code: CandlePatternCode; onSelect: (code: CandlePatternCode) => void }) {
  const info = PATTERN_INFO[code];
  return (
    <button
      type="button"
      onClick={() => onSelect(code)}
      className="group grid h-full w-full content-start justify-items-center gap-2 rounded-xl border bg-card px-3 pt-2.5 pb-3 text-center transition-colors hover:border-primary hover:bg-subtle focus-visible:outline-2 focus-visible:outline-ring"
    >
      <span className="justify-self-start font-mono text-xs text-muted-foreground">Nº {cardNumber(code)}</span>
      <PatternDrawing code={code} />
      <span className="text-[13px] font-semibold leading-tight">{info.name}</span>
      <span className="flex flex-wrap items-center justify-center gap-1.5">
        <Badge variant={SIDE_BADGE[info.side]} size="sm">
          {SIDE_LABEL[info.side].card}
        </Badge>
        <span className="text-xs text-muted-foreground">{candleCount(code)}</span>
      </span>
      <span className="text-xs text-muted-foreground">confiabilidade {RELIABILITY_LABEL[info.reliability]}</span>
    </button>
  );
}

/** A página de um padrão: o desenho grande, a regra do jogo, o que costuma sugerir e o aviso de que não é garantia. */
function PatternPage({
  code,
  onSelect,
}: {
  code: CandlePatternCode;
  onSelect: (code: CandlePatternCode | null) => void;
}) {
  const info = PATTERN_INFO[code];
  const { previous, next } = neighbors(code);

  return (
    <>
      <div className="grid min-h-0 grid-cols-[auto_minmax(0,1fr)] gap-7 overflow-y-auto px-7 py-6">
        {/* Desenho */}
        <div className="grid content-start justify-items-center gap-2">
          <PatternDrawing code={code} scale={3.5} />
          <span className="text-xs text-muted-foreground">{candleCount(code)}</span>
        </div>

        {/* Texto */}
        <div className="grid content-start gap-4">
          <div className="grid gap-1.5">
            <span className="font-mono text-xs text-muted-foreground">Nº {cardNumber(code)}</span>
            <div className="flex flex-wrap items-center gap-2.5">
              <h3 className="text-[22px] font-bold">{info.name}</h3>
              <Badge variant={SIDE_BADGE[info.side]}>{SIDE_LABEL[info.side].card}</Badge>
              <Badge variant="outline">Confiabilidade nos livros: {RELIABILITY_LABEL[info.reliability]}</Badge>
              <InfoHint label="O que é a confiabilidade">
                {RELIABILITY_HINT} O acerto de verdade em cada ação aparece no card do padrão, no gráfico.
              </InfoHint>
            </div>
          </div>
          <div className="grid gap-1">
            <h4 className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
              Como o jogo reconhece
            </h4>
            <p className="text-sm">{info.rule}</p>
          </div>
          <div className="grid gap-1">
            <h4 className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
              {info.side === "neutral" ? "O que mostra" : "O que costuma sugerir"}
            </h4>
            <p className="text-sm">{info.summary}</p>
          </div>
          <Alert variant="info">
            <Scale />
            <AlertTitle>Padrão não é garantia</AlertTitle>
            <AlertDescription>
              {info.side === "neutral"
                ? "Este padrão não aposta em lado: ele só mostra que compradores e vendedores empataram no pregão."
                : "O jogo confere o preço 5 pregões depois do padrão. No gráfico, o card de cada padrão mostra quantas vezes ele acertou no histórico da ação."}
            </AlertDescription>
          </Alert>
        </div>
      </div>

      {/* Rodapé */}
      <div className="flex items-center justify-between gap-2 border-t bg-subtle px-7 py-3.5">
        <Button variant="ghost" size="sm" onClick={() => onSelect(null)}>
          <LayoutGrid />
          Voltar às cartas
        </Button>
        <div className="flex items-center gap-2">
          {previous && (
            <Button variant="ghost" size="sm" onClick={() => onSelect(previous)}>
              <ArrowLeft />
              {PATTERN_INFO[previous].name}
            </Button>
          )}
          {next && (
            <Button size="sm" onClick={() => onSelect(next)}>
              Próximo: {PATTERN_INFO[next].name}
              <ArrowRight />
            </Button>
          )}
        </div>
      </div>
    </>
  );
}
