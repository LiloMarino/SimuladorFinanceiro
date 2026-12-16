import { PresetScoreHint } from "@/shared/components/preset-score-hint";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { LEVEL_LABEL, LEVELS, type PresetDraw } from "@/shared/lib/strategy-presets";

type PresetDrawFieldProps = {
  draw: PresetDraw;
  /** Quantos bots o sorteio escolhido deixa entrar */
  poolSize: number;
  /** Por que não há com o que sortear, numa frase; nulo quando há */
  problem: string | null;
  onChange: (draw: PresetDraw) => void;
};

/** Como o sorteio do lote escolhe os bots: pelo nível ou pela faixa de nota, com a conta de quantos cabem. */
export function PresetDrawField({ draw, poolSize, problem, onChange }: PresetDrawFieldProps) {
  const setScore = (key: "min" | "max", value: number) => onChange({ ...draw, [key]: value });

  return (
    <Field>
      <FieldLabel>
        Sortear <PresetScoreHint />
      </FieldLabel>
      <ToggleGroup
        variant="segmented"
        aria-label="Como sortear os bots"
        value={[draw.by]}
        onValueChange={(values) => {
          const by = values[0];
          if (by === "level" || by === "score") onChange({ ...draw, by });
        }}
      >
        <ToggleGroupItem value="level">Pelo nível</ToggleGroupItem>
        <ToggleGroupItem value="score">Pela nota</ToggleGroupItem>
      </ToggleGroup>

      {draw.by === "level" ? (
        <ToggleGroup
          variant="segmented"
          aria-label="Nível dos bots"
          value={[draw.level]}
          onValueChange={(values) => {
            const next = values[0];
            if (next === "all") onChange({ ...draw, level: "all" });
            const level = LEVELS.find((item) => item === next);
            if (level) onChange({ ...draw, level });
          }}
        >
          <ToggleGroupItem value="all">Todos</ToggleGroupItem>
          {LEVELS.map((level) => (
            <ToggleGroupItem key={level} value={level}>
              {LEVEL_LABEL[level]}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      ) : (
        <div className="flex items-center gap-2 text-[13px]">
          <label htmlFor="bot-draw-min" className="text-muted-foreground">
            Nota de
          </label>
          <Input
            id="bot-draw-min"
            type="number"
            numeric
            className="w-20"
            value={Number.isNaN(draw.min) ? "" : draw.min}
            onChange={(event) => setScore("min", event.target.valueAsNumber)}
          />
          <label htmlFor="bot-draw-max" className="text-muted-foreground">
            a
          </label>
          <Input
            id="bot-draw-max"
            type="number"
            numeric
            className="w-20"
            value={Number.isNaN(draw.max) ? "" : draw.max}
            onChange={(event) => setScore("max", event.target.valueAsNumber)}
          />
        </div>
      )}

      {problem ? (
        <FieldError>{problem}</FieldError>
      ) : (
        <FieldDescription>
          {poolSize} {poolSize === 1 ? "bot possível" : "bots possíveis"}
        </FieldDescription>
      )}
    </Field>
  );
}
