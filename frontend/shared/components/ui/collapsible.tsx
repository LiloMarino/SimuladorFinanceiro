import { Collapsible as CollapsiblePrimitive } from "@base-ui/react/collapsible";
import { type VariantProps } from "class-variance-authority";
import { collapsibleTriggerVariants } from "./variants/collapsibleVariants";
import { cn } from "@/shared/lib/utils";

function Collapsible({ ...props }: CollapsiblePrimitive.Root.Props) {
  return <CollapsiblePrimitive.Root data-slot="collapsible" {...props} />;
}

function CollapsibleTrigger({
  className,
  variant,
  ...props
}: CollapsiblePrimitive.Trigger.Props & VariantProps<typeof collapsibleTriggerVariants>) {
  return (
    <CollapsiblePrimitive.Trigger
      data-slot="collapsible-trigger"
      className={cn(collapsibleTriggerVariants({ variant }), className)}
      {...props}
    />
  );
}

function CollapsibleContent({ className, ...props }: CollapsiblePrimitive.Panel.Props) {
  return (
    <CollapsiblePrimitive.Panel data-slot="collapsible-content" className={cn("grid gap-4", className)} {...props} />
  );
}

export { Collapsible, CollapsibleTrigger, CollapsibleContent };
