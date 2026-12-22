import { cn } from "@/shared/lib/utils";

export interface Person {
  /** Classe de preenchimento (e de contorno) do boneco. */
  className: string;
  /** Cor do partido, quando ela vem da paleta. */
  color?: string;
}

const CELL_WIDTH = 20;
const CELL_HEIGHT = 20;

/** Uma multidão contada em grade, um boneco por pessoa; `rows` guarda o lugar das linhas que ainda vêm. */
export function People({
  people,
  columns = 10,
  rows,
  className,
}: {
  people: readonly Person[];
  columns?: number;
  rows?: number;
  className?: string;
}) {
  const lines = rows ?? Math.ceil(people.length / columns);

  return (
    <svg
      aria-hidden
      viewBox={`0 0 ${columns * CELL_WIDTH} ${lines * CELL_HEIGHT}`}
      preserveAspectRatio="xMidYMin meet"
      className={cn("size-full min-h-0", className)}
    >
      {people.map((person, index) => (
        <path
          key={index}
          transform={`translate(${(index % columns) * CELL_WIDTH} ${Math.floor(index / columns) * CELL_HEIGHT})`}
          d="M10 2.2a4 4 0 1 1 0 8a4 4 0 1 1 0-8M2.8 18.5c0-4.4 3.2-7 7.2-7s7.2 2.6 7.2 7z"
          style={{ fill: person.color }}
          className={cn("transition-[fill,opacity] duration-500 motion-reduce:transition-none", person.className)}
        />
      ))}
    </svg>
  );
}
