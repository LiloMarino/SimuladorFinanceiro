import { useEffect, useState } from "react";
import {
  AlignJustify,
  Equal,
  Magnet,
  Minus,
  Ruler,
  Square,
  Trash2,
  TrendingUp,
  Type,
  type LucideIcon,
} from "lucide-react";
import {
  AlertDialog,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/shared/components/ui/alert-dialog";
import { Button } from "@/shared/components/ui/button";
import { Kbd } from "@/shared/components/ui/kbd";
import { Toggle } from "@/shared/components/ui/toggle";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/shared/components/ui/tooltip";
import type { ToolKind } from "../../lib/chart-drawing";
import { isTypingEvent } from "../../lib/chart-drawing-editor";

type ToolEntry = { kind: ToolKind; label: string; key: string; icon: LucideIcon };

const TOOLS: ToolEntry[] = [
  { kind: "trend", label: "Linha de tendência", key: "T", icon: TrendingUp },
  { kind: "horizontal", label: "Linha horizontal", key: "H", icon: Minus },
  { kind: "channel", label: "Canal", key: "C", icon: Equal },
  { kind: "rectangle", label: "Retângulo", key: "R", icon: Square },
  { kind: "fibonacci", label: "Fibonacci", key: "F", icon: AlignJustify },
  { kind: "text", label: "Texto", key: "A", icon: Type },
  { kind: "ruler", label: "Régua (mede a variação e os pregões)", key: "M", icon: Ruler },
];

const MAGNET_KEY = "I";

type DrawingToolbarProps = {
  ticker: string;
  /** A ferramenta armada; `null` quando nenhuma está */
  tool: ToolKind | null;
  onPick: (tool: ToolKind) => void;
  onCancel: () => void;
  magnet: boolean;
  onMagnetChange: (magnet: boolean) => void;
  /** Quantos desenhos o ativo tem nesta partida */
  count: number;
  onClear: () => void;
};

function ShortcutTip({ label, shortcut }: { label: string; shortcut: string }) {
  return (
    <TooltipContent side="right">
      {label}
      <Kbd inverse>{shortcut}</Kbd>
    </TooltipContent>
  );
}

/** A barra lateral das ferramentas de desenho, com um atalho de teclado por ferramenta. */
export function DrawingToolbar({
  ticker,
  tool,
  onPick,
  onCancel,
  magnet,
  onMagnetChange,
  count,
  onClear,
}: DrawingToolbarProps) {
  const [confirmingClear, setConfirmingClear] = useState(false);

  // Cada tecla arma a ferramenta dela; a tecla da ferramenta armada a desarma
  useEffect(() => {
    if (confirmingClear) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.ctrlKey || event.metaKey || event.altKey || isTypingEvent(event)) return;
      const key = event.key.toUpperCase();
      if (key === MAGNET_KEY) return onMagnetChange(!magnet);
      const entry = TOOLS.find((item) => item.key === key);
      if (!entry) return;
      if (tool === entry.kind) onCancel();
      else onPick(entry.kind);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [confirmingClear, tool, magnet, onPick, onCancel, onMagnetChange]);

  return (
    <div className="flex flex-col items-center gap-2">
      {/* Ferramentas */}
      <ToggleGroup
        variant="segmented"
        orientation="vertical"
        aria-label="Ferramentas de desenho"
        value={tool ? [tool] : []}
        onValueChange={(values) => {
          const next = TOOLS.find((item) => item.kind === values[0]);
          if (next) onPick(next.kind);
          else onCancel();
        }}
      >
        {TOOLS.map(({ kind, label, key, icon: Icon }) => (
          <Tooltip key={kind}>
            <TooltipTrigger render={<ToggleGroupItem value={kind} aria-label={label} />}>
              <Icon />
            </TooltipTrigger>
            <ShortcutTip label={label} shortcut={key} />
          </Tooltip>
        ))}
      </ToggleGroup>

      {/* Ímã e apagar tudo */}
      <Tooltip>
        <TooltipTrigger
          render={
            <Toggle variant="outline" aria-label="Ímã nas velas" pressed={magnet} onPressedChange={onMagnetChange} />
          }
        >
          <Magnet />
        </TooltipTrigger>
        <ShortcutTip label="Ímã: gruda o ponto no valor da vela mais próximo" shortcut={MAGNET_KEY} />
      </Tooltip>
      <Tooltip>
        <TooltipTrigger
          render={
            <Button
              variant="ghost"
              size="icon-sm"
              aria-label="Apagar todos os desenhos"
              disabled={count === 0}
              onClick={() => setConfirmingClear(true)}
            />
          }
        >
          <Trash2 />
        </TooltipTrigger>
        <TooltipContent side="right">Apagar todos os desenhos</TooltipContent>
      </Tooltip>

      <AlertDialog open={confirmingClear} onOpenChange={setConfirmingClear}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Apagar todos os desenhos de {ticker}?</AlertDialogTitle>
            <AlertDialogDescription>
              {count === 1 ? "O desenho deste ativo sai" : `Os ${count} desenhos deste ativo saem`} do gráfico nesta
              partida.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Manter</AlertDialogCancel>
            <Button
              variant="destructive"
              onClick={() => {
                onClear();
                setConfirmingClear(false);
              }}
            >
              Apagar tudo
            </Button>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
