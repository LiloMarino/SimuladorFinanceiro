import * as React from "react";
import { cn } from "@/shared/lib/utils";

function Card({
  className,
  size = "default",
  variant = "default",
  ...props
}: React.ComponentProps<"div"> & {
  size?: "default" | "sm" | "lg" | "flush";
  variant?:
    | "default"
    | "destructive"
    | "destructive-soft"
    | "success-soft"
    | "warning"
    | "paper"
    | "info"
    | "info-soft"
    | "fund"
    | "government"
    | "pane";
}) {
  return (
    <div
      data-slot="card"
      data-size={size}
      data-variant={variant}
      className={cn(
        "group/card flex flex-col gap-(--card-spacing) overflow-clip rounded-xl bg-card py-(--card-spacing) text-sm text-card-foreground border border-border [--card-spacing:--spacing(5)] has-data-[slot=card-footer]:pb-0 has-[>img:first-child]:pt-0 data-[size=flush]:[--card-spacing:0] data-[size=sm]:[--card-spacing:--spacing(3)] data-[size=lg]:[--card-spacing:--spacing(7)] data-[variant=info]:border-info-border data-[variant=info]:bg-linear-to-r data-[variant=info]:from-info-soft data-[variant=info]:to-card data-[variant=info]:to-45% data-[variant=info-soft]:border-info-border data-[variant=info-soft]:bg-info-soft data-[variant=pane]:min-h-0 data-[variant=pane]:flex-1 data-[variant=pane]:rounded-none data-[variant=pane]:border-0 data-[variant=paper]:border-paper-border data-[variant=paper]:bg-paper data-[variant=destructive]:border-destructive/30 data-[variant=destructive-soft]:border-destructive/30 data-[variant=destructive-soft]:bg-destructive-soft data-[variant=success-soft]:border-success/30 data-[variant=success-soft]:bg-success-soft data-[variant=fund]:border-2 data-[variant=fund]:border-fund data-[variant=government]:border-2 data-[variant=government]:border-expansion-government data-[variant=warning]:border-warning/30 data-[variant=warning]:bg-warning-soft/40 data-[size=lg]:shadow-[0_12px_32px_rgba(15,23,41,.08)] data-[size=sm]:has-data-[slot=card-footer]:pb-0 *:[img:first-child]:rounded-t-xl *:[img:last-child]:rounded-b-xl",
        className,
      )}
      {...props}
    />
  );
}

function CardHeader({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="card-header"
      className={cn(
        "group/card-header @container/card-header grid auto-rows-min items-start gap-1 rounded-t-xl px-(--card-spacing) has-data-[slot=card-action]:grid-cols-[1fr_auto] has-data-[slot=card-description]:grid-rows-[auto_auto] [.border-b]:pb-(--card-spacing) group-data-[variant=pane]/card:border-b group-data-[variant=pane]/card:pb-(--card-spacing)",
        className,
      )}
      {...props}
    />
  );
}

function CardTitle({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="card-title"
      className={cn(
        "text-[15px] leading-snug font-semibold group-data-[size=sm]/card:text-sm group-data-[size=lg]/card:text-[22px] group-data-[size=lg]/card:font-bold group-data-[variant=destructive]/card:text-destructive",
        className,
      )}
      {...props}
    />
  );
}

function CardDescription({ className, ...props }: React.ComponentProps<"div">) {
  return <div data-slot="card-description" className={cn("text-sm text-muted-foreground", className)} {...props} />;
}

function CardAction({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="card-action"
      className={cn("col-start-2 row-span-2 row-start-1 self-start justify-self-end", className)}
      {...props}
    />
  );
}

function CardContent({ className, ...props }: React.ComponentProps<"div">) {
  return <div data-slot="card-content" className={cn("px-(--card-spacing)", className)} {...props} />;
}

function CardFooter({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="card-footer"
      className={cn(
        "flex items-center rounded-b-xl border-t bg-muted/50 p-(--card-spacing) group-data-[variant=pane]/card:rounded-none group-data-[variant=pane]/card:bg-transparent",
        className,
      )}
      {...props}
    />
  );
}

export { Card, CardHeader, CardFooter, CardTitle, CardAction, CardDescription, CardContent };
