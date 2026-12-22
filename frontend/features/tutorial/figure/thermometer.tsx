import { cn } from "@/shared/lib/utils";

interface Rung {
  /** Nível do termômetro em que a barra acende. */
  at: number;
  /** Comprimento da barra, de 0 a 1 do espaço da régua. */
  size: number;
  label: string;
}

interface ThermometerThreshold {
  at: number;
  /** Leitura acima da linha, na zona em que há prêmio. */
  above: string;
  /** Leitura abaixo da linha. */
  below: string;
}

// Folga sob o tubo para o mercúrio emendar no bulbo
const JOIN = "0.75rem";

/**
 * Termômetro de 0 a `max` com uma régua de barras ao lado: o mercúrio vai a `level` em `seconds`, e cada
 * barra acende quando ele passa pelo degrau dela. Do topo do mercúrio, um traço leva até o fim da barra de `reading`.
 */
export function Thermometer({
  max,
  level,
  from,
  seconds,
  ticks,
  format,
  threshold,
  rungs,
  reading,
}: {
  max: number;
  level: number;
  /** Nível de onde o mercúrio parte neste trecho. */
  from: number;
  seconds: number;
  ticks: readonly number[];
  format: (value: number) => string;
  threshold: ThermometerThreshold;
  rungs: readonly Rung[];
  /** Comprimento da barra em que o traço do mercúrio termina, de 0 a 1. */
  reading: number;
}) {
  const bottom = (value: number) => `${(value / max) * 100}%`;
  const move = { transitionDuration: `${seconds}s` };
  // O degrau acende (ou apaga) quando o mercúrio passa por ele
  const delay = (at: number) => {
    const span = Math.abs(level - from);
    return `${span === 0 ? 0 : (Math.min(Math.abs(at - from), span) / span) * seconds}s`;
  };

  return (
    <div className="relative min-h-0 flex-1 pb-10">
      <div className="relative size-full">
        {/* Escala */}
        {ticks.map((tick) => (
          <span
            key={tick}
            className="absolute left-0 w-12 translate-y-1/2 pr-1 text-right font-mono text-xs text-muted-foreground"
            style={{ bottom: bottom(tick) }}
          >
            {format(tick)}
          </span>
        ))}

        {/* Tubo e mercúrio */}
        <div className="absolute inset-y-0 left-14 w-5.5">
          <div className="absolute -inset-y-1.5 inset-x-0 rounded-full border bg-card" />
          <div
            className="absolute inset-x-1 rounded-t-full bg-foreground transition-[height] ease-in-out motion-reduce:transition-none"
            style={{ bottom: `-${JOIN}`, height: `calc(${bottom(level)} + ${JOIN})`, ...move }}
          />
        </div>

        {/* Nível de agora, sobre a escala */}
        <span
          className="absolute left-0 z-10 w-12 translate-y-1/2 rounded bg-foreground px-1 py-0.5 text-right font-mono text-xs font-semibold text-background transition-[bottom] ease-in-out motion-reduce:transition-none"
          style={{ bottom: bottom(level), ...move }}
        >
          {format(level)}
        </span>

        {/* Campo do prêmio */}
        <div className="absolute inset-y-0 right-0 left-[calc(3.5rem+1.375rem+0.75rem)]">
          <div
            className="absolute inset-x-0 top-0 rounded bg-risk-premium/8"
            style={{ bottom: bottom(threshold.at) }}
          />
          <div
            className="absolute inset-x-0 border-t-2 border-dashed border-risk-premium"
            style={{ bottom: bottom(threshold.at) }}
          />
          <span
            className="absolute left-2 pb-1 text-xs font-semibold text-warning"
            style={{ bottom: bottom(threshold.at) }}
          >
            {threshold.above}
          </span>
          <span
            className="absolute left-2 -translate-y-1/2 text-xs font-medium text-muted-foreground"
            style={{ bottom: bottom(threshold.at / 2) }}
          >
            {threshold.below}
          </span>

          {/* Régua do prêmio */}
          <div className="absolute inset-y-0 right-16 left-2">
            {rungs.map((rung) => {
              const lit = level >= rung.at - 0.05;
              const fade = "transition-opacity duration-300 motion-reduce:transition-none";
              const style = { transitionDelay: delay(rung.at) };
              return (
                <div
                  key={rung.at}
                  className="absolute inset-x-0 flex translate-y-1/2 items-center"
                  style={{ bottom: bottom(rung.at) }}
                >
                  <span
                    className={cn("h-3 rounded-[3px] bg-risk-premium", fade, lit ? "opacity-90" : "opacity-20")}
                    style={{ width: `${rung.size * 100}%`, ...style }}
                  />
                  <span
                    className={cn(
                      "ml-1.5 shrink-0 font-mono text-xs font-semibold text-warning",
                      fade,
                      !lit && "opacity-0",
                    )}
                    style={style}
                  >
                    {rung.label}
                  </span>
                </div>
              );
            })}

            {/* Traço do topo do mercúrio até o prêmio de agora */}
            <span
              aria-hidden
              className="absolute h-px translate-y-1/2 bg-foreground transition-[bottom,width] ease-in-out motion-reduce:transition-none"
              style={{
                left: "-1.25rem",
                bottom: bottom(level),
                width: `calc(1.25rem + ${reading * 100}%)`,
                ...move,
              }}
            />
            <span
              aria-hidden
              className={cn(
                "absolute size-3 -translate-x-1/2 translate-y-1/2 rounded-full border-[2.5px] border-risk-premium bg-card transition-[bottom,left,opacity] ease-in-out motion-reduce:transition-none",
                reading === 0 && "opacity-0",
              )}
              style={{ bottom: bottom(level), left: `${reading * 100}%`, ...move }}
            />
          </div>
        </div>
      </div>

      {/* Bulbo */}
      <span className="absolute bottom-0 left-14 grid size-9 -translate-x-[0.4375rem] place-items-center rounded-full bg-foreground text-xs font-semibold text-background">
        PIB
      </span>
    </div>
  );
}
