import { useEffect, useRef, useState } from "react";
import type { KeyboardEvent } from "react";
import { Input } from "@/shared/components/ui/input";
import { Kbd } from "@/shared/components/ui/kbd";
import { ScrollArea } from "@/shared/components/ui/scroll-area";
import { useDebugMode } from "@/shared/hooks/queries/useDebugMode";
import { useSimulationSettings } from "@/shared/hooks/queries/useSimulationSettings";
import { cn } from "@/shared/lib/utils";
import { useRunDebugCommand } from "../hooks/mutations/useRunDebugCommand";
import { useDebugCommands } from "../hooks/queries/useDebugCommands";
import { applyCompletion, completionOf } from "../lib/completion";
import { stepHistory } from "../lib/history";
import { currentSignature } from "../lib/signature";
import { ghostOf, listedOptions, moveHighlight } from "../lib/suggestions";
import { isToggleKey } from "../lib/toggle-key";

type LogKind = "input" | "result" | "error";

interface LogLine {
  readonly id: number;
  readonly kind: LogKind;
  readonly text: string;
}

const WELCOME =
  "Console do modo debug. help lista os comandos; Tab aceita a sugestão; as setas escolhem na lista ou voltam nos comandos enviados.";

/** Console de comandos do modo debug: só existe para o host com o servidor em modo debug. */
export function DebugConsole() {
  const debug = useDebugMode();
  return debug ? <HostConsole /> : null;
}

function HostConsole() {
  const { data: settings } = useSimulationSettings();
  return settings?.is_host ? <ConsolePanel /> : null;
}

function ConsolePanel() {
  const [open, setOpen] = useState(false);
  const [line, setLine] = useState("");
  const [log, setLog] = useState<readonly LogLine[]>([{ id: 0, kind: "result", text: WELCOME }]);
  const [sent, setSent] = useState<readonly string[]>([]);
  const [cursor, setCursor] = useState(0);
  const [highlight, setHighlight] = useState(0);
  const [listClosed, setListClosed] = useState(false);
  const nextId = useRef(1);
  const end = useRef<HTMLDivElement>(null);

  const { data: catalog } = useDebugCommands(open);
  const run = useRunDebugCommand();
  const commands = catalog?.commands ?? [];
  const completion = completionOf(line, commands);
  // Linha vazia deixa as setas no histórico; a sugestão começa na primeira letra
  const listed = line.trim() === "" ? [] : listedOptions(completion.options);
  // A lista aparece enquanto há o que sugerir e volta a cada mudança do texto
  const listOpen = listed.length > 0 && !listClosed;
  const highlighted = listed[highlight];
  const ghost = ghostOf(completion.token, highlighted);
  const signature = currentSignature(line, commands);

  // A tecla do console abre e fecha de qualquer tela, inclusive com o foco no campo do console; só este handler a trata.
  // Outro campo recebendo texto fica com a tecla
  useEffect(() => {
    function onKeyDown(event: globalThis.KeyboardEvent) {
      if (!isToggleKey(event) || event.ctrlKey || event.metaKey || event.altKey) return;
      const target = event.target;
      const typing =
        target instanceof HTMLElement &&
        (target.isContentEditable || target.matches("input, textarea, select")) &&
        target.dataset.slot !== "debug-console-input";
      if (typing) return;
      event.preventDefault();
      setOpen((current) => !current);
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  // O log rola até a última linha
  useEffect(() => {
    end.current?.scrollIntoView({ block: "end" });
  }, [log, open]);

  // Toda mudança do texto recomeça a escolha na primeira sugestão e reabre a lista
  function edit(next: string) {
    setLine(next);
    setHighlight(0);
    setListClosed(false);
  }

  function append(kind: LogKind, text: string) {
    const entry = { id: nextId.current++, kind, text };
    setLog((current) => [...current, entry]);
  }

  function submit() {
    const command = line.trim();
    if (!command) return;
    append("input", `> ${command}`);
    const history = sent.at(-1) === command ? sent : [...sent, command];
    setSent(history);
    setCursor(history.length);
    edit("");
    run.mutate(command, {
      onSuccess: (result) => append("result", result.message),
      onError: (error) => append("error", error.message),
    });
  }

  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === "Escape") {
      event.preventDefault();
      if (listOpen) setListClosed(true);
      else setOpen(false);
      return;
    }
    if (event.key === "Enter") {
      event.preventDefault();
      submit();
    } else if (event.key === "Tab") {
      event.preventDefault();
      if (highlighted) edit(applyCompletion(line, completion, highlight));
    } else if (event.key === "ArrowRight") {
      const input = event.currentTarget;
      const atEnd = input.selectionStart === line.length && input.selectionEnd === line.length;
      if (atEnd && highlighted) {
        event.preventDefault();
        edit(applyCompletion(line, completion, highlight));
      }
    } else if (event.key === "ArrowUp" || event.key === "ArrowDown") {
      event.preventDefault();
      const direction = event.key === "ArrowUp" ? "up" : "down";
      if (listOpen) {
        setHighlight(moveHighlight(highlight, listed.length, direction));
        return;
      }
      const step = stepHistory(sent, cursor, direction);
      setCursor(step.cursor);
      edit(step.line);
      // A linha do histórico chega com a lista fechada, e as setas seguem no histórico até o texto mudar
      setListClosed(true);
    }
  }

  if (!open) return null;

  return (
    <section
      aria-label="Console do modo debug"
      className="fixed inset-x-0 bottom-0 z-50 flex h-72 flex-col border-t bg-card shadow-lg"
    >
      {/* Saída dos comandos */}
      <ScrollArea className="min-h-0 flex-1">
        <div className="grid gap-0.5 px-4 py-3 font-mono text-[13px] whitespace-pre-wrap">
          {log.map((entry) => (
            <p
              key={entry.id}
              className={cn(
                entry.kind === "input" && "text-muted-foreground",
                entry.kind === "error" && "text-destructive",
              )}
            >
              {entry.text}
            </p>
          ))}
          <div ref={end} />
        </div>
      </ScrollArea>

      {/* Linha de comando */}
      <div className="relative flex items-center gap-3 border-t px-4 py-2">
        {/* Lista e assinatura, flutuando acima do campo */}
        <div className="absolute inset-x-0 bottom-full flex flex-col">
          {listOpen && (
            <ul aria-label="Sugestões" className="border-t bg-popover py-1 shadow-md">
              {listed.map((option, index) => (
                <li
                  key={option.value}
                  className={cn(
                    "flex items-baseline gap-3 px-4 py-0.5 text-[13px]",
                    index === highlight && "bg-accent text-accent-foreground",
                  )}
                >
                  <span className="font-mono">{option.value}</span>
                  {option.signature && <span className="font-mono text-muted-foreground">{option.signature}</span>}
                  {option.label && <span className="ml-auto truncate text-muted-foreground">{option.label}</span>}
                </li>
              ))}
            </ul>
          )}
          {signature.length > 0 && (
            <p className="flex gap-1.5 border-t bg-card px-4 py-1 font-mono text-xs text-muted-foreground">
              {signature.map((part) => (
                <span key={part.text} className={cn(part.active && "font-semibold text-foreground")}>
                  {part.text}
                </span>
              ))}
            </p>
          )}
        </div>

        <div className="relative min-w-0 flex-1">
          <Input
            autoFocus
            numeric
            fieldSize="sm"
            data-slot="debug-console-input"
            aria-label="Comando"
            placeholder={ghost ? undefined : "Digite um comando"}
            autoComplete="off"
            spellCheck={false}
            value={line}
            onChange={(event) => {
              edit(event.target.value);
              setCursor(sent.length);
            }}
            onKeyDown={onKeyDown}
          />
          {/* Texto fantasma: o que falta da sugestão em destaque */}
          {ghost && (
            <div
              aria-hidden
              className="pointer-events-none absolute inset-0 flex items-center overflow-hidden border border-transparent px-3 font-mono text-sm whitespace-pre tabular-nums"
            >
              <span className="invisible">{line}</span>
              <span className="text-muted-foreground/60">{ghost}</span>
            </div>
          )}
        </div>
        <span className="flex shrink-0 items-center gap-1.5 text-xs text-muted-foreground">
          <Kbd className="ml-0">Tab</Kbd> aceita <Kbd className="ml-0">Esc</Kbd> fecha
        </span>
      </div>
    </section>
  );
}
