import { cn } from "@/shared/lib/utils";

type SkeletonProps = React.ComponentProps<"div"> & { circle?: boolean; inline?: boolean };

/** `circle`: o lugar de um ícone ou avatar. `inline`: o lugar de um trecho dentro de uma frase, um `span`. */
function Skeleton({ className, circle = false, inline = false, ...props }: SkeletonProps) {
  const Tag: React.ElementType = inline ? "span" : "div";
  return (
    <Tag
      data-slot="skeleton"
      className={cn(
        "animate-pulse bg-muted",
        circle ? "rounded-full" : "rounded-md",
        inline && "inline-block align-middle",
        className,
      )}
      {...props}
    />
  );
}

export { Skeleton };
