import * as React from "react";
import { Dialog as DialogPrimitive } from "@base-ui/react/dialog";
import { cn } from "@/shared/lib/utils";

import { Button } from "@/shared/components/ui/button";
import { ScrollArea } from "@/shared/components/ui/scroll-area";
import { XIcon } from "lucide-react";

function Dialog({ ...props }: DialogPrimitive.Root.Props) {
  return <DialogPrimitive.Root data-slot="dialog" {...props} />;
}

function DialogTrigger({ ...props }: DialogPrimitive.Trigger.Props) {
  return <DialogPrimitive.Trigger data-slot="dialog-trigger" {...props} />;
}

function DialogPortal({ ...props }: DialogPrimitive.Portal.Props) {
  return <DialogPrimitive.Portal data-slot="dialog-portal" {...props} />;
}

function DialogClose({ ...props }: DialogPrimitive.Close.Props) {
  return <DialogPrimitive.Close data-slot="dialog-close" {...props} />;
}

function DialogOverlay({ className, ...props }: DialogPrimitive.Backdrop.Props) {
  return (
    <DialogPrimitive.Backdrop
      data-slot="dialog-overlay"
      className={cn(
        "fixed inset-0 isolate z-50 bg-overlay duration-100 data-open:animate-in data-open:fade-in-0 data-closed:animate-out data-closed:fade-out-0",
        className,
      )}
      {...props}
    />
  );
}

function DialogContent({
  className,
  children,
  showCloseButton = true,
  flush = false,
  size = "default",
  variant = "default",
  container,
  ...props
}: DialogPrimitive.Popup.Props & {
  showCloseButton?: boolean;
  /** Onde o diálogo é montado; sem ele, o corpo da página */
  container?: DialogPrimitive.Portal.Props["container"];
  /** `wide`: coluna de 1040 px com altura limitada à janela, para o corpo rolar. `fullscreen`: a janela inteira. */
  size?: "default" | "wide" | "fullscreen";
  /** `paper`: o papel do jornal. */
  variant?: "default" | "paper";
  /** Sem espaçamento próprio: o conteúdo desenha as próprias faixas até a borda. */
  flush?: boolean;
}) {
  return (
    <DialogPortal container={container}>
      <DialogOverlay />
      <DialogPrimitive.Popup
        data-slot="dialog-content"
        data-variant={variant}
        className={cn(
          "group/dialog fixed z-50 grid w-full gap-4 bg-popover p-6 text-sm text-popover-foreground ring-1 ring-foreground/10 duration-100 outline-none data-open:animate-in data-open:fade-in-0 data-open:zoom-in-95 data-closed:animate-out data-closed:fade-out-0 data-closed:zoom-out-95 data-[variant=paper]:bg-paper data-[variant=paper]:ring-paper-border",
          size === "fullscreen"
            ? "inset-0 h-svh max-w-none rounded-none"
            : "top-1/2 left-1/2 max-w-[calc(100%-2rem)] -translate-x-1/2 -translate-y-1/2 rounded-xl",
          size === "default" && "sm:max-w-115",
          size === "wide" && "flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-260",
          flush && "gap-0 p-0",
          className,
        )}
        {...props}
      >
        {children}
        {showCloseButton && (
          <DialogPrimitive.Close
            data-slot="dialog-close"
            render={<Button variant="ghost" className="absolute top-2 right-2" size="icon-sm" />}
          >
            <XIcon />
            <span className="sr-only">Close</span>
          </DialogPrimitive.Close>
        )}
      </DialogPrimitive.Popup>
    </DialogPortal>
  );
}

/** `divided`: cabeçalho de ponta a ponta do diálogo, com divisória embaixo. */
function DialogHeader({
  className,
  variant = "default",
  ...props
}: React.ComponentProps<"div"> & { variant?: "default" | "divided" }) {
  return (
    <div
      data-slot="dialog-header"
      data-variant={variant}
      className={cn(
        "flex flex-col gap-2 data-[variant=divided]:-mx-6 data-[variant=divided]:-mt-6 data-[variant=divided]:border-b data-[variant=divided]:px-6 data-[variant=divided]:py-5",
        className,
      )}
      {...props}
    />
  );
}

/**
 * Corpo que rola sozinho entre o cabeçalho e o rodapé, que ficam no lugar. O
 * diálogo tem só altura máxima, então o espaço do corpo vem do encolhimento
 * flex: o diálogo e cada pai até aqui são colunas flex com `min-h-0`.
 */
function DialogBody({
  className,
  children,
  flush = false,
  ...props
}: React.ComponentProps<typeof ScrollArea> & {
  /** Num diálogo `flush`: o conteúdo desenha as próprias faixas até a borda. */
  flush?: boolean;
}) {
  return (
    <ScrollArea
      data-slot="dialog-body"
      className={cn("flex min-h-0 flex-1 flex-col", !flush && "-mx-6", className)}
      viewportClassName="min-h-0 flex-1"
      {...props}
    >
      {flush ? children : <div className="grid gap-4 px-6 py-1">{children}</div>}
    </ScrollArea>
  );
}

/**
 * `divided`: rodapé de ponta a ponta do diálogo, sobre fundo suave e com divisória em cima. `divided-end` é o mesmo
 * rodapé com os botões juntos à direita, e `band` é o rodapé de um diálogo `flush`; no diálogo de papel, o fundo e a
 * divisória do `band` são os do papel.
 */
function DialogFooter({
  className,
  showCloseButton = false,
  variant = "default",
  children,
  ...props
}: React.ComponentProps<"div"> & {
  showCloseButton?: boolean;
  variant?: "default" | "divided" | "divided-end" | "band";
}) {
  return (
    <div
      data-slot="dialog-footer"
      data-variant={variant}
      className={cn(
        "flex flex-col-reverse gap-2 sm:flex-row sm:justify-end data-[variant^=divided]:-mx-6 data-[variant^=divided]:-mb-6 data-[variant^=divided]:rounded-b-xl data-[variant^=divided]:border-t data-[variant^=divided]:bg-subtle data-[variant^=divided]:px-6 data-[variant^=divided]:py-3.5 sm:data-[variant^=divided]:items-center sm:data-[variant=divided]:justify-between data-[variant=band]:rounded-b-xl data-[variant=band]:border-t data-[variant=band]:bg-subtle data-[variant=band]:px-7 data-[variant=band]:py-3 sm:data-[variant=band]:items-center group-data-[variant=paper]/dialog:data-[variant=band]:border-paper-border group-data-[variant=paper]/dialog:data-[variant=band]:bg-paper-border/25",
        className,
      )}
      {...props}
    >
      {children}
      {showCloseButton && <DialogPrimitive.Close render={<Button variant="outline" />}>Close</DialogPrimitive.Close>}
    </div>
  );
}

/** `headline`: o título é uma manchete de jornal, em serifa. */
function DialogTitle({
  className,
  large = false,
  headline = false,
  ...props
}: DialogPrimitive.Title.Props & { large?: boolean; headline?: boolean }) {
  return (
    <DialogPrimitive.Title
      data-slot="dialog-title"
      className={cn(
        headline
          ? "font-serif text-[28px] leading-[1.18] font-semibold text-pretty lining-nums"
          : ["leading-tight font-bold", large ? "text-xl" : "text-lg"],
        className,
      )}
      {...props}
    />
  );
}

/** `lede`: a linha de apoio de uma manchete. */
function DialogDescription({
  className,
  lede = false,
  ...props
}: DialogPrimitive.Description.Props & { lede?: boolean }) {
  return (
    <DialogPrimitive.Description
      data-slot="dialog-description"
      className={cn(
        lede ? "text-[15px] text-secondary-foreground" : "text-sm text-muted-foreground",
        "*:[a]:underline *:[a]:underline-offset-3 *:[a]:hover:text-foreground",
        className,
      )}
      {...props}
    />
  );
}

export {
  Dialog,
  DialogBody,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogOverlay,
  DialogPortal,
  DialogTitle,
  DialogTrigger,
};
