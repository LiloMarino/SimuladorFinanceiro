import { Part } from "./frame";

interface RateData {
  name: string;
  /** A taxa inteira, como o título a escreve. */
  total: string;
  /** Parte base e parte do prêmio, na mesma unidade de `max`. */
  base: number;
  premium: number;
  baseLabel: string;
  premiumLabel: string;
}

/** A taxa de cada título em barra: o cinza é a base e o âmbar é o prêmio de risco, como na tela do Tesouro. */
export function Rates({ rates, max, lit }: { rates: readonly RateData[]; max: number; lit?: boolean | undefined }) {
  return (
    <Part lit={lit} className="grid gap-1.5">
      {rates.map((rate) => (
        <div key={rate.name} className="grid gap-1.5 rounded-lg border bg-card px-2.5 py-2">
          <div className="flex items-baseline gap-1.5 text-[13px]">
            <b className="font-semibold">{rate.name}</b>
            <b className="ml-auto font-mono text-sm font-semibold">{rate.total}</b>
          </div>
          <span aria-hidden className="flex h-2 overflow-hidden rounded-full bg-muted">
            <span
              className="bg-risk-base transition-[width] duration-700 ease-out motion-reduce:transition-none"
              style={{ width: `${(rate.base / max) * 100}%` }}
            />
            <span
              className="bg-risk-premium transition-[width] duration-700 ease-out motion-reduce:transition-none"
              style={{ width: `${(rate.premium / max) * 100}%` }}
            />
          </span>
          <span className="font-mono text-xs text-secondary-foreground">
            {rate.baseLabel} <b className="font-semibold text-warning">{rate.premiumLabel}</b>
          </span>
        </div>
      ))}
    </Part>
  );
}
