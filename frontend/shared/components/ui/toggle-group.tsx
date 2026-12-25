import * as React from "react";
import { Toggle as TogglePrimitive } from "@base-ui/react/toggle";
import { ToggleGroup as ToggleGroupPrimitive } from "@base-ui/react/toggle-group";
import { type VariantProps } from "class-variance-authority";
import { cn } from "@/shared/lib/utils";

import { toggleVariants } from "./variants/toggleVariants";

const ToggleGroupContext = React.createContext<
  VariantProps<typeof toggleVariants> & {
    spacing?: number;
    orientation?: "horizontal" | "vertical";
  }
>({
  size: "default",
  variant: "default",
  spacing: 2,
  orientation: "horizontal",
});

function ToggleGroup({
  className,
  variant,
  size,
  spacing = variant === "segmented" || variant === "list" ? 0.5 : variant === "mode" ? 1 : 2,
  orientation = "horizontal",
  fill = false,
  children,
  ...props
}: ToggleGroupPrimitive.Props &
  VariantProps<typeof toggleVariants> & {
    spacing?: number;
    orientation?: "horizontal" | "vertical";
    /** Ocupa a largura toda e reparte por igual entre os itens */
    fill?: boolean;
  }) {
  return (
    <ToggleGroupPrimitive
      data-slot="toggle-group"
      data-variant={variant}
      data-size={size}
      data-spacing={spacing}
      data-orientation={orientation}
      data-fill={fill || undefined}
      orientation={orientation}
      style={{ "--gap": spacing } as React.CSSProperties}
      className={cn(
        "group/toggle-group flex w-fit flex-row items-center gap-[--spacing(var(--gap))] rounded-lg data-[size=sm]:rounded-[min(var(--radius-md),10px)] data-fill:w-full data-vertical:flex-col data-vertical:items-stretch data-[variant=segmented]:bg-muted data-[variant=segmented]:p-[3px] data-[variant=card]:items-stretch data-[variant=mode]:rounded-xl data-[variant=mode]:bg-muted data-[variant=mode]:p-1",
        className,
      )}
      {...props}
    >
      <ToggleGroupContext.Provider value={{ variant, size, spacing, orientation }}>
        {children}
      </ToggleGroupContext.Provider>
    </ToggleGroupPrimitive>
  );
}

function ToggleGroupItem({
  className,
  children,
  variant = "default",
  size = "default",
  tone,
  leading,
  count,
  ...props
}: TogglePrimitive.Props &
  VariantProps<typeof toggleVariants> & {
    /** Marca antes do rótulo (um ponto de cor, por exemplo) */
    leading?: React.ReactNode;
    /** Quantidade ao lado do rótulo */
    count?: number;
  }) {
  const context = React.useContext(ToggleGroupContext);

  return (
    <TogglePrimitive
      data-slot="toggle-group-item"
      data-variant={context.variant || variant}
      data-size={context.size || size}
      data-spacing={context.spacing}
      className={cn(
        "shrink-0 group-data-fill/toggle-group:grow group-data-fill/toggle-group:basis-0 group-data-[spacing=0]/toggle-group:rounded-none group-data-[spacing=0]/toggle-group:px-2 focus:z-10 focus-visible:z-10 group-data-[spacing=0]/toggle-group:has-data-[icon=inline-end]:pr-1.5 group-data-[spacing=0]/toggle-group:has-data-[icon=inline-start]:pl-1.5 group-data-horizontal/toggle-group:data-[spacing=0]:first:rounded-l-lg group-data-vertical/toggle-group:data-[spacing=0]:first:rounded-t-lg group-data-horizontal/toggle-group:data-[spacing=0]:last:rounded-r-lg group-data-vertical/toggle-group:data-[spacing=0]:last:rounded-b-lg group-data-horizontal/toggle-group:data-[spacing=0]:data-[variant=outline]:border-l-0 group-data-vertical/toggle-group:data-[spacing=0]:data-[variant=outline]:border-t-0 group-data-horizontal/toggle-group:data-[spacing=0]:data-[variant=outline]:first:border-l group-data-vertical/toggle-group:data-[spacing=0]:data-[variant=outline]:first:border-t",
        toggleVariants({
          variant: context.variant || variant,
          size: context.size || size,
          tone,
        }),
        className,
      )}
      {...props}
    >
      {leading}
      {children}
      {count !== undefined && <ToggleGroupItemCount>{count}</ToggleGroupItemCount>}
    </TogglePrimitive>
  );
}

/** Quantidade do item, em mono com algarismos alinhados; no item da lista (`list`) fica na ponta da linha. */
function ToggleGroupItemCount({ className, ...props }: React.ComponentProps<"span">) {
  return (
    <span
      data-slot="toggle-group-item-count"
      className={cn(
        "font-mono text-xs font-normal text-muted-foreground tabular-nums group-data-[variant=list]/toggle-group:ml-auto",
        className,
      )}
      {...props}
    />
  );
}

export { ToggleGroup, ToggleGroupItem, ToggleGroupItemCount };
