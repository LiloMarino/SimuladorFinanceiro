import { useEffect, useState } from "react";
import {
  AlignJustify,
  Equal,
  Magnet,
  Minus,
  PanelLeftClose,
  PanelLeftOpen,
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
import { Separator } from "@/shared/components/ui/separator";
import { Toggle } from "@/shared/components/ui/toggle";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/shared/components/ui/tooltip";
import { cn } from "@/shared/lib/utils";
import type { ToolKind } from "../../lib/chart-drawing";
import { isTypingEvent } from "../../lib/chart-drawing-editor";
import { MAGNET_KEY, TOOL_GROUPS, toolOfKey } from "../../lib/chart-drawing-tools";

const TOOL_ICONS: Record<ToolKind, LucideIcon> = {
  trend: TrendingUp,
  horizontal: Minus,
  channel: Equal,
  rectangle: Square,
  fibonacci: AlignJustify,
  text: Type,
  ruler: Ruler,
};

const CAPTION = "text-xs font-semibold tracking-wide text-muted-foreground uppercase";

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

type TipProps = { label: string; shortcut?: string | undefined; hint?: string | undefined };

function ShortcutTip({ label, shortcut, hint }: TipProps) {
  return (
    <TooltipContent side="right">
      {label}
      {shortcut && <Kbd inverse>{shortcut}</Kbd>}
      {hint && <span className="block opacity-80">{hint}</span>}
    </TooltipContent>
  );
}

/** A coluna das ferramentas de desenho, com ícone, nome e tecla; recolhida, fica só nos ícones. */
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
  const [collapsed, setCollapsed] = useState(false);

  // Cada tecla arma a ferramenta dela; a tecla da ferramenta armada a desarma
  useEffect(() => {
    if (confirmingClear) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.ctrlKey || event.metaKey || event.altKey || isTypingEvent(event)) return;
      if (event.key.toUpperCase() === MAGNET_KEY) return onMagnetChange(!magnet);
      const entry = toolOfKey(event.key);
      if (!entry) return;
      if (tool === entry.kind) onCancel();
      else onPick(entry.kind);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [confirmingClear, tool, magnet, onPick, onCancel, onMagnetChange]);

  const CollapseIcon = collapsed ? PanelLeftOpen : PanelLeftClose;
  const collapseLabel = collapsed ? "Mostrar os nomes das ferramentas" : "Recolher as ferramentas";

  return (
    <div className={cn("flex shrink-0 flex-col gap-0.5 overflow-hidden border-r p-2", collapsed ? "w-14" : "w-44")}>
      {/* Recolher */}
      <div className={cn("flex h-6 items-center", collapsed ? "justify-center" : "justify-between pl-1")}>
        {!collapsed && <span className={CAPTION}>{TOOL_GROUPS[0]?.title}</span>}
        <Tooltip>
          <TooltipTrigger
            render={
              <Button
                variant="ghost"
                size="icon-xs"
                aria-label={collapseLabel}
                aria-expanded={!collapsed}
                onClick={() => setCollapsed(!collapsed)}
              />
            }
          >
            <CollapseIcon />
          </TooltipTrigger>
          <ShortcutTip label={collapseLabel} />
        </Tooltip>
      </div>

      {/* Ferramentas, em grupos */}
      <ToggleGroup
        variant="list"
        size="list"
        orientation="vertical"
        aria-label="Ferramentas de desenho"
        value={tool ? [tool] : []}
        onValueChange={(values) => {
          if (values[0]) onPick(values[0] as ToolKind);
          else onCancel();
        }}
      >
        {TOOL_GROUPS.map((group, index) => (
          <div key={group.title} className="grid gap-0.5">
            {/* O primeiro título divide a linha com o botão de recolher */}
            {index > 0 &&
              (collapsed ? (
                <Separator className="mx-1 my-1.5" />
              ) : (
                <span className={cn(CAPTION, "px-1 pt-2")}>{group.title}</span>
              ))}
            {group.tools.map(({ kind, label, key, hint }) => {
              const Icon = TOOL_ICONS[kind];
              return (
                <Tooltip key={kind}>
                  <TooltipTrigger render={<ToggleGroupItem value={kind} aria-label={label} />}>
                    <Icon />
                    {!collapsed && (
                      <>
                        <span className="min-w-0 truncate">{label}</span>
                        <Kbd>{key}</Kbd>
                      </>
                    )}
                  </TooltipTrigger>
                  <ShortcutTip label={label} shortcut={key} hint={hint} />
                </Tooltip>
              );
            })}
          </div>
        ))}
      </ToggleGroup>

      <Separator className="mx-1 my-1.5" />

      {/* Ímã */}
      <Tooltip>
        <TooltipTrigger
          render={
            <Toggle
              variant="list"
              size="list"
              aria-label="Ímã nas velas"
              pressed={magnet}
              onPressedChange={onMagnetChange}
            />
          }
        >
          <Magnet />
          {!collapsed && (
            <>
              <span className="min-w-0 truncate">Ímã nas velas</span>
              <Kbd>{MAGNET_KEY}</Kbd>
            </>
          )}
        </TooltipTrigger>
        <ShortcutTip label="Ímã nas velas" shortcut={MAGNET_KEY} hint="Gruda o ponto no valor da vela mais próximo" />
      </Tooltip>

      {/* Apagar todos */}
      <Separator className="mx-1 mt-auto mb-1.5" />
      <Tooltip>
        <TooltipTrigger
          render={
            <Button
              variant="ghost-destructive"
              size="list"
              aria-label="Apagar todos os desenhos"
              disabled={count === 0}
              onClick={() => setConfirmingClear(true)}
            />
          }
        >
          <Trash2 />
          {!collapsed && <span className="min-w-0 truncate">Apagar todos</span>}
        </TooltipTrigger>
        <ShortcutTip label="Apagar todos os desenhos" />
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
