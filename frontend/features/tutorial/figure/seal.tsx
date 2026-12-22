import type { ComponentProps, ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { Reveal } from "./reveal";

/** Selo: a frase curta que estoura na figura na hora do evento. */
export function Seal({
  show,
  variant,
  className,
  children,
}: {
  show: boolean;
  variant: ComponentProps<typeof Badge>["variant"];
  className?: string;
  children: ReactNode;
}) {
  return (
    <Reveal show={show} enter="pop" {...(className && { className })}>
      <Badge variant={variant} size="chip">
        {children}
      </Badge>
    </Reveal>
  );
}
