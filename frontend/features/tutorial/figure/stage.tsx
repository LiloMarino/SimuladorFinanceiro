import type { ReactNode } from "react";
import { Heading } from "./frame";
import { useElementSize } from "./use-element-size";

/** Cena desenhada quadro a quadro: título, chip do tempo e o palco medido em pixels, com o rodapé abaixo dele. */
export function Stage({
  title,
  chip,
  footer,
  children,
}: {
  title: string;
  chip: ReactNode;
  footer?: ReactNode;
  children: (size: { width: number; height: number }) => ReactNode;
}) {
  const [setBox, size] = useElementSize<HTMLDivElement>();

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Heading>{title}</Heading>
        {chip}
      </div>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {size.width > 0 ? children(size) : null}
      </div>
      {footer}
    </div>
  );
}
