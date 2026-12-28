"use client";

import * as React from "react";
import { cn } from "@/shared/lib/utils";

type TableDensity = "default" | "compact" | "dense";

const TableDensityContext = React.createContext<TableDensity>("default");

/** O espaço de cada lado da célula: `compact` tem 12 px (10 px abaixo de 1400 px de janela) e a primeira coluna fica em 16 px. */
const sidePaddingOf = (density: TableDensity) =>
  density === "default" ? "px-4" : "px-3 max-[1399px]:px-2.5 first:pl-4";

/**
 * `density`: `compact` aperta o espaço lateral das células de `TableHead` e `TableCell` para caber mais colunas;
 * `dense` soma a isso o corpo em 13 px, para colunas de valores longos num card estreito.
 * `scrollable`: sem ele a tabela fica na largura do pai, sem barra de rolagem horizontal; o que passa da borda é cortado.
 */
function Table({
  className,
  density = "default",
  scrollable = true,
  ...props
}: React.ComponentProps<"table"> & { density?: TableDensity | undefined; scrollable?: boolean | undefined }) {
  return (
    <TableDensityContext.Provider value={density}>
      <div
        data-slot="table-container"
        className={cn("relative w-full", scrollable ? "overflow-x-auto" : "overflow-x-clip")}
      >
        <table
          data-slot="table"
          className={cn("w-full caption-bottom", density === "dense" ? "text-[13px]" : "text-sm", className)}
          {...props}
        />
      </div>
    </TableDensityContext.Provider>
  );
}

function TableHeader({ className, ...props }: React.ComponentProps<"thead">) {
  return (
    <thead data-slot="table-header" className={cn("[&_tr]:border-b [&_tr]:border-border", className)} {...props} />
  );
}

function TableBody({ className, ...props }: React.ComponentProps<"tbody">) {
  return <tbody data-slot="table-body" className={cn("[&_tr:last-child]:border-0", className)} {...props} />;
}

function TableFooter({ className, ...props }: React.ComponentProps<"tfoot">) {
  return (
    <tfoot
      data-slot="table-footer"
      className={cn("border-t bg-muted/50 font-medium [&>tr]:last:border-b-0", className)}
      {...props}
    />
  );
}

/**
 * `group`: linha de título de um grupo de linhas; `warning`: linha que pede atenção;
 * `editing`: linha aberta para edição logo abaixo de outra; `current`: a linha de quem está vendo;
 * `subtle`: fundo leve para linhas que não são de jogador; `highlight`: linha para onde um aviso levou ou a escolhida;
 * `info`: faixa de explicação no meio da tabela (acompanha `TableCell` `info`).
 * `head-group`: primeira linha de um cabeçalho de duas linhas, sem a divisória de baixo: as duas linhas leem como um bloco só.
 * `onActivate`: a linha inteira é clicável e também abre com Enter pelo teclado.
 */
function TableRow({
  className,
  variant = "default",
  onActivate,
  ...props
}: React.ComponentProps<"tr"> & {
  variant?:
    | "default"
    | "group"
    | "warning"
    | "editing"
    | "current"
    | "subtle"
    | "team"
    | "member"
    | "highlight"
    | "info"
    | "head-group"
    | undefined;
  onActivate?: () => void;
}) {
  return (
    <tr
      data-slot="table-row"
      data-variant={variant}
      data-activatable={onActivate ? "" : undefined}
      tabIndex={onActivate ? 0 : undefined}
      onClick={onActivate}
      onKeyDown={
        onActivate
          ? (event) => {
              if (event.target === event.currentTarget && event.key === "Enter") onActivate();
            }
          : undefined
      }
      className={cn(
        "border-b border-muted transition-colors outline-none hover:bg-subtle has-aria-expanded:bg-muted/50 focus-visible:bg-subtle focus-visible:ring-2 focus-visible:ring-ring/50 focus-visible:ring-inset data-activatable:cursor-pointer data-[state=selected]:bg-muted data-[variant=current]:bg-info-soft/40 data-[variant=current]:font-semibold data-[variant=editing]:bg-info-soft/50 data-[variant=group]:bg-subtle data-[variant=highlight]:bg-info-soft/40 data-[variant=highlight]:hover:bg-info-soft/60 data-[variant=subtle]:bg-subtle data-[variant=head-group]:border-b-0 data-[variant=info]:bg-info-soft data-[variant=info]:hover:bg-info-soft data-[variant=team]:bg-[color-mix(in_srgb,var(--team)_6%,transparent)] data-[variant=team]:shadow-[inset_3px_0_0_var(--team)] data-[variant=member]:shadow-[inset_3px_0_0_color-mix(in_srgb,var(--team)_35%,transparent)] data-[variant=warning]:bg-warning-soft/40 data-[variant=editing]:hover:bg-info-soft/50 data-[variant=warning]:hover:bg-warning-soft/60",
        className,
      )}
      {...props}
    />
  );
}

/**
 * `numeric`: coluna de valores, alinhada à direita.
 * `wrap`: o cabeçalho quebra em duas linhas em vez de alargar a coluna.
 * `top`: o rótulo fica no topo da célula, para o cabeçalho de duas linhas em que todos começam na mesma altura.
 * `trailing`: coluna final só com o ícone de abrir, estreita e sem espaço à esquerda.
 */
function TableHead({
  className,
  numeric = false,
  wrap = false,
  top = false,
  trailing = false,
  variant = "default",
  ...props
}: React.ComponentProps<"th"> & {
  numeric?: boolean | undefined;
  wrap?: boolean | undefined;
  top?: boolean | undefined;
  trailing?: boolean | undefined;
  variant?: "default" | "compact" | "matrix" | "hint" | "tinted" | undefined;
}) {
  const sidePadding = sidePaddingOf(React.useContext(TableDensityContext));
  return (
    <th
      data-slot="table-head"
      data-numeric={numeric ? "" : undefined}
      className={cn(
        "text-left font-medium data-numeric:text-right [&:has([role=checkbox])]:pr-0",
        top ? "py-2 align-top" : "align-middle",
        wrap ? "whitespace-normal" : "whitespace-nowrap",
        variant === "default" && ["h-10 bg-subtle text-xs text-muted-foreground", sidePadding],
        variant === "compact" && "h-auto bg-transparent px-0 pb-1 text-xs text-faint-foreground data-numeric:pl-2",
        variant === "matrix" && "h-auto bg-transparent px-1 pb-1.5 font-mono text-xs text-muted-foreground",
        variant === "hint" && "h-auto bg-transparent px-1.5 py-0.5 text-xs text-inherit",
        variant === "tinted" && ["h-10 bg-warning-soft/40 text-xs text-muted-foreground", sidePadding],
        trailing && "w-9 pl-0 max-[1399px]:pl-0",
        className,
      )}
      {...props}
    />
  );
}

/**
 * `numeric`: valor alinhado à direita, em mono com algarismos alinhados.
 * `variant`: `group` é o título de um grupo de linhas; `note` é o texto de apoio, em tom discreto;
 * `info` é o texto da faixa de explicação (linha `info`).
 * `tone`: cor do valor, para o que está esperando (`warning`), isento ou ganho (`success`) e perda (`destructive`).
 * `tinted`: coluna com fundo em laranja suave, para destacar uma coluna inteira (acompanha `TableHead` `tinted`).
 * `wrap`: o texto quebra em duas linhas em vez de alargar a coluna.
 * `trailing`: coluna final só com o ícone de abrir, estreita e sem espaço à esquerda (acompanha `TableHead` `trailing`).
 */
function TableCell({
  className,
  numeric = false,
  wrap = false,
  trailing = false,
  variant = "default",
  tone,
  tinted = false,
  ...props
}: React.ComponentProps<"td"> & {
  numeric?: boolean | undefined;
  wrap?: boolean | undefined;
  trailing?: boolean | undefined;
  variant?: "default" | "group" | "note" | "info" | undefined;
  tone?: "warning" | "success" | "destructive" | "muted" | undefined;
  tinted?: boolean | undefined;
}) {
  const sidePadding = sidePaddingOf(React.useContext(TableDensityContext));
  return (
    <td
      data-slot="table-cell"
      data-numeric={numeric ? "" : undefined}
      className={cn(
        "py-3 align-middle data-numeric:text-right data-numeric:font-mono data-numeric:tabular-nums [&:has([role=checkbox])]:pr-0",
        wrap ? "whitespace-normal" : "whitespace-nowrap",
        sidePadding,
        variant === "group" && "py-2 text-xs font-semibold",
        variant === "note" && "text-xs text-muted-foreground",
        variant === "info" && "text-[13px] text-info",
        tone === "warning" && "text-warning",
        tone === "success" && "text-success",
        tone === "destructive" && "text-destructive",
        tone === "muted" && "text-muted-foreground",
        tinted && "bg-warning-soft/40",
        trailing && "w-9 pl-0 max-[1399px]:pl-0",
        className,
      )}
      {...props}
    />
  );
}

/** Vazio, erro ou sem resultado: o cabeçalho das colunas fica e a mensagem ocupa uma linha inteira. */
function TableEmptyRow({ colSpan, className, ...props }: React.ComponentProps<"td"> & { colSpan: number }) {
  return (
    <TableRow className="hover:bg-transparent">
      <td
        data-slot="table-empty-row"
        colSpan={colSpan}
        className={cn("px-4 py-12 text-center align-middle", className)}
        {...props}
      />
    </TableRow>
  );
}

function TableCaption({ className, ...props }: React.ComponentProps<"caption">) {
  return (
    <caption data-slot="table-caption" className={cn("mt-4 text-sm text-muted-foreground", className)} {...props} />
  );
}

export { Table, TableHeader, TableBody, TableFooter, TableHead, TableRow, TableCell, TableEmptyRow, TableCaption };
