import type { ReactNode } from "react";
import { RichText } from "../components/rich-text";
import { settle } from "./scene-math";
import { useElementSize } from "./use-element-size";

/** A frase de cada trecho da cena e o instante em que ela entra. */
export type NarrationLines = readonly (readonly [number, string])[];

/**
 * A cena dirigida pelo relógio: uma fala curta de cada vez, escolhida pelo instante `t`, e o desenho embaixo, que
 * recebe o tamanho medido. `label` é o texto acessível do desenho, e `above` são as peças de HTML entre a fala e ele.
 */
export function Narrated({
  t,
  lines,
  label,
  above,
  children,
}: {
  t: number;
  lines: NarrationLines;
  label: string;
  above?: ReactNode;
  children: (size: { width: number; height: number }) => ReactNode;
}) {
  const [setBox, size] = useElementSize<HTMLDivElement>();
  const [since, line] = lines.filter(([at]) => t >= at).at(-1) ?? lines[0]!;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5 short:gap-2">
      <p
        className="min-h-[42px] shrink-0 text-[15px] leading-[21px] font-semibold text-balance short:min-h-[38px] short:text-sm short:leading-[19px]"
        style={{ opacity: since === 0 ? 1 : settle(t, since, 0.3) }}
      >
        <RichText text={line} />
      </p>
      {above}
      <div ref={setBox} className="relative min-h-0 flex-1">
        {size.width > 0 ? (
          <svg className="absolute inset-0 size-full overflow-visible" role="img" aria-label={label}>
            {children(size)}
          </svg>
        ) : null}
      </div>
    </div>
  );
}
