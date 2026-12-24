import { AlertCircle, BookOpen, ChartCandlestick } from "lucide-react";
import { Alert, AlertAction, AlertDescription } from "@/shared/components/ui/alert";
import { InfoHint } from "@/shared/components/info-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Label } from "@/shared/components/ui/label";
import { Separator } from "@/shared/components/ui/separator";
import { Switch } from "@/shared/components/ui/switch";
import { usePatternCatalog } from "@/shared/hooks/usePatternCatalog";
import { displayDayMonth } from "@/shared/lib/utils/display";
import type { CandlePatternCode } from "@/types";
import { PATTERN_INFO } from "@/shared/lib/candle-patterns";

interface PatternSwitchProps {
  checked: boolean;
  onCheckedChange: (checked: boolean) => void;
  indecision: boolean;
  onIndecisionChange: (indecision: boolean) => void;
}

/** A dica das velas de indecisão: quais são e por que nascem desligadas. */
export function IndecisionHint() {
  return (
    <InfoHint label="O que são velas de indecisão" topic="reading-candles">
      O doji e o pião: o pregão terminou perto de onde abriu, sem sugerir alta nem baixa. São tão comuns (cerca de 1 em
      cada 6 pregões) que enchem o gráfico.
    </InfoHint>
  );
}

/** O livrinho ao lado de "Padrões de vela": abre o catálogo em um clique. */
export function PatternCatalogIconButton() {
  const catalog = usePatternCatalog();
  return (
    <Button
      variant="ghost"
      size="icon-sm"
      onClick={() => catalog.open()}
      aria-label="Abrir o catálogo de padrões de vela"
      title="Catálogo de padrões de vela"
    >
      <BookOpen />
    </Button>
  );
}

/** Os interruptores dos padrões no topo do gráfico; o das velas de indecisão aparece com a camada ligada. */
export function PatternSwitch({ checked, onCheckedChange, indecision, onIndecisionChange }: PatternSwitchProps) {
  return (
    <div className="inline-flex h-8 items-center gap-2 whitespace-nowrap rounded-lg border border-input bg-card px-2.5 text-[13px] font-medium">
      <Label htmlFor="candle-patterns-switch">Padrões de vela</Label>
      <Switch id="candle-patterns-switch" size="sm" checked={checked} onCheckedChange={onCheckedChange} />
      <InfoHint label="O que são padrões de vela" topic="reading-candles">
        Formas de vela que costumam anteceder uma alta ou uma baixa. São dicas do histórico, não promessas.
      </InfoHint>
      {checked && (
        <>
          <Separator orientation="vertical" className="my-1.5" />
          <Label htmlFor="indecision-patterns-switch">Velas de indecisão</Label>
          <Switch id="indecision-patterns-switch" size="sm" checked={indecision} onCheckedChange={onIndecisionChange} />
          <IndecisionHint />
        </>
      )}
    </div>
  );
}

export type PatternNoticeProps =
  | { kind: "line"; count: number; todayCode: CandlePatternCode | null; onSeeCandles: () => void }
  | {
      kind: "empty";
      from: string | null;
      to: string;
      suggestion: { label: string; count: number } | null;
      onSuggest: () => void;
    }
  | { kind: "error"; onRetry: () => void };

/** O texto do aviso e o botão que ele oferece; o chip e a faixa dizem o mesmo, a faixa com "neste período". */
function noticeContent(props: Exclude<PatternNoticeProps, { kind: "error" }>, period: string) {
  const text =
    props.kind === "line" ? (
      <>
        <b className="font-mono">{props.count}</b>{" "}
        {props.count === 1 ? `padrão de vela ${period}` : `padrões de vela ${period}`}
        {props.todayCode && `, entre eles ${PATTERN_INFO[props.todayCode].name.toLowerCase()} hoje`}
      </>
    ) : (
      <>
        Nenhum padrão de vela entre {props.from === null ? "o início" : displayDayMonth(props.from)} e{" "}
        {displayDayMonth(props.to)}.
        {props.suggestion && (
          <>
            {" "}
            Em {props.suggestion.label} há <b className="font-mono">{props.suggestion.count}</b>.
          </>
        )}
      </>
    );
  const action =
    props.kind === "line"
      ? { label: "Ver em velas", onClick: props.onSeeCandles }
      : props.suggestion
        ? { label: `Ver ${props.suggestion.label}`, onClick: props.onSuggest }
        : null;
  return { text, action };
}

/** O alerta de que os padrões não carregaram, com a nova tentativa. */
export function PatternError({ onRetry }: { onRetry: () => void }) {
  return (
    <Alert variant="warning">
      <AlertCircle />
      <AlertDescription>Não deu para carregar os padrões de vela.</AlertDescription>
      <AlertAction>
        <Button variant="outline" size="sm" onClick={onRetry}>
          Tentar de novo
        </Button>
      </AlertAction>
    </Alert>
  );
}

/** Os avisos de padrões acima do gráfico: no gráfico de linha, sem padrão no período e erro. */
export function PatternNotice(props: PatternNoticeProps) {
  if (props.kind === "error") return <PatternError onRetry={props.onRetry} />;

  const { text, action } = noticeContent(props, "neste período");
  return (
    <Alert variant="info">
      <ChartCandlestick />
      <AlertDescription>
        <div className="flex flex-wrap items-center gap-3">
          <span className="flex-1 text-foreground">{text}</span>
          {action && (
            <Button variant="outline" size="sm" onClick={action.onClick}>
              {action.label}
            </Button>
          )}
        </div>
      </AlertDescription>
    </Alert>
  );
}

/** O aviso de padrões como chip no canto do gráfico: a frase e o botão em linha. */
export function PatternChip(props: Exclude<PatternNoticeProps, { kind: "error" }>) {
  const { text, action } = noticeContent(props, "no período");
  return (
    <Badge variant="info" size="chip">
      <ChartCandlestick />
      <span>{text}</span>
      {action && (
        <>
          <span aria-hidden>·</span>
          <Button variant="link" size="xs" onClick={action.onClick}>
            {action.label}
          </Button>
        </>
      )}
    </Badge>
  );
}
