import { cn } from "@/shared/lib/utils";
import { RadioGroupItem } from "./radio-group";

type PresetOptionProps = {
  value: string;
  name: string;
  selected: boolean;
  /** A nota à direita, em destaque: "Nota 17,6" */
  score?: string;
  /** A faixa da nota, logo abaixo dela: "entre 14,5 e 20,1" */
  range?: string;
  /** Explicação sob o nome, para a opção que não tem nota */
  description?: string;
  /** `custom`: a opção que vale quando nenhuma das prontas bate, com borda tracejada */
  variant?: "default" | "custom";
};

/** Uma configuração pronta como cartão de rádio: o nome à esquerda e a nota à direita. Vai dentro de um `RadioGroup`. */
function PresetOption({ value, name, selected, score, range, description, variant = "default" }: PresetOptionProps) {
  return (
    <label
      data-slot="preset-option"
      className={cn(
        "grid cursor-pointer grid-cols-[auto_1fr_auto] items-center gap-x-2.5 rounded-lg border px-3 py-2 text-[13px]",
        variant === "custom" && "border-dashed",
        selected ? "border-primary bg-info-soft ring-1 ring-primary" : "border-input hover:bg-muted",
      )}
    >
      <RadioGroupItem value={value} className="row-span-2" />
      <span className={cn("min-w-0", selected ? "font-semibold" : "font-medium")}>{name}</span>
      {score && <span className="text-right font-mono text-[13px] font-bold tabular-nums">{score}</span>}
      {description && <span className="col-start-2 text-xs text-muted-foreground">{description}</span>}
      {range && (
        <span className="col-start-3 text-right font-mono text-xs text-muted-foreground tabular-nums">{range}</span>
      )}
    </label>
  );
}

export { PresetOption };
