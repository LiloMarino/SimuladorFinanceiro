interface ImpactData {
  label: string;
  /** Tamanho da perda, na mesma unidade de `max`. */
  value: number;
  text: string;
}

/** Uma barra de perda por grupo, vermelha e crescendo da esquerda, com o número à direita. */
export function Impacts({ items, max }: { items: readonly ImpactData[]; max: number }) {
  return (
    <div className="grid gap-1">
      {items.map((item) => (
        <div
          key={item.label}
          className="grid grid-cols-[5.5rem_minmax(0,1fr)_2.5rem] items-center gap-1.5 text-xs text-secondary-foreground"
        >
          <span>{item.label}</span>
          <span className="flex h-2 overflow-hidden rounded-full bg-muted">
            <span
              className="bg-destructive/85 transition-[width] duration-700 ease-out motion-reduce:transition-none"
              style={{ width: `${(item.value / max) * 100}%` }}
            />
          </span>
          <b
            className={
              item.value < 0.05
                ? "text-right font-mono font-semibold"
                : "text-right font-mono font-semibold text-destructive"
            }
          >
            {item.text}
          </b>
        </div>
      ))}
    </div>
  );
}
