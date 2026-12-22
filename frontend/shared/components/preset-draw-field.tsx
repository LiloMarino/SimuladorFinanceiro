import { useRef } from "react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { PresetLevelDot } from "@/shared/components/preset-level-badge";
import { PresetScoreHint } from "@/shared/components/preset-score-hint";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { RangeSlider, type RangeBarDrag, type RangeSegment } from "@/shared/components/ui/slider";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { cn } from "@/shared/lib/utils";
import {
  allEntries,
  emptyLevelHint,
  LEVEL_COLOR,
  LEVEL_LABEL,
  LEVEL_RANGE,
  LEVELS,
  presetLevels,
  presetPool,
  roundScore,
  SCORE_CUTS,
  SCORE_MAX,
  scoreText,
  type PresetDraw,
} from "@/shared/lib/strategy-presets";
import type { StrategyInfo, StrategyPresetLevel } from "@/types";

/** A trilha da nota: um trecho por nível, claro fora da faixa escolhida e cheio dentro dela. */
const SEGMENTS: readonly RangeSegment[] = LEVELS.map((level) => ({
  from: LEVEL_RANGE[level].from,
  to: LEVEL_RANGE[level].to,
  className: LEVEL_COLOR[level].soft,
  activeClassName: LEVEL_COLOR[level].solid,
}));

/** A menor mudança da nota na trilha: uma casa decimal, como a nota aparece. */
const SCORE_STEP = 0.1;

/** O tamanho de cada ponto e o passo da pilha de pontos, em px. */
const DOT_SIZE = 7;
const DOT_STEP = 8;

const percent = (score: number) => `${(score / SCORE_MAX) * 100}%`;
const clamp = (value: number, low: number, high: number) => Math.min(Math.max(value, low), high);

type Dot = { key: string; label: string; score: number; level: StrategyPresetLevel; height: number };

/** Um ponto por configuração, na nota dela; notas a meio ponto uma da outra dividem a coluna e sobem empilhadas. */
function stackDots(strategies: StrategyInfo[]): Dot[] {
  const stacked = new Map<number, number>();
  return allEntries(strategies).map(({ strategy, preset }) => {
    const score = roundScore(preset.score);
    const column = Math.round(score * 2);
    const height = stacked.get(column) ?? 0;
    stacked.set(column, height + 1);
    return {
      key: `${strategy.key}/${preset.key}`,
      label: `${strategy.name} · ${preset.name}, ${scoreText(preset)}`,
      score,
      level: preset.level,
      height,
    };
  });
}

/** Os pontos sobre a trilha: na cor do nível dentro da faixa e cinza fora. */
function ScoreDots({ dots, min, max }: { dots: Dot[]; min: number; max: number }) {
  return (
    <div aria-hidden className="absolute right-0 bottom-full left-0">
      {dots.map(({ key, label, score, level, height }) => (
        <i
          key={key}
          title={label}
          className={cn(
            "absolute -ml-[3.5px] rounded-full",
            score >= min && score <= max ? LEVEL_COLOR[level].solid : "bg-faint-foreground/50",
          )}
          style={{ left: percent(score), bottom: 8 + height * DOT_STEP, width: DOT_SIZE, height: DOT_SIZE }}
        />
      ))}
    </div>
  );
}

type PresetDrawFieldProps = {
  draw: PresetDraw;
  /** As estratégias de onde o sorteio escolhe; os níveis sem configuração aparecem desabilitados */
  strategies: StrategyInfo[];
  /** Por que não há com o que sortear, numa frase; nulo quando há */
  problem: string | null;
  onChange: (draw: PresetDraw) => void;
};

/** Como o sorteio do lote escolhe os bots: pelo nível ou pela faixa de nota, com a conta de quantos cabem. */
export function PresetDrawField({ draw, strategies, problem, onChange }: PresetDrawFieldProps) {
  const poolSize = presetPool(strategies, draw).length;
  const dots = stackDots(strategies);
  const dotRows = Math.max(0, ...dots.map((dot) => dot.height + 1));
  const availableLevels = presetLevels(strategies);
  const setScore = (key: "min" | "max", value: number) => onChange({ ...draw, [key]: value });

  // A faixa na trilha: dentro da escala e em ordem, mesmo com o campo digitado pela metade
  const low = Number.isFinite(draw.min) ? clamp(draw.min, 0, SCORE_MAX) : 0;
  const high = Number.isFinite(draw.max) ? clamp(draw.max, 0, SCORE_MAX) : SCORE_MAX;
  const range: [number, number] = [Math.min(low, high), Math.max(low, high)];

  // A faixa de quando o arrasto da barra começou: cada passo move as duas pontas juntas a partir dela
  const dragOrigin = useRef<[number, number]>(range);
  const dragBar = ({ steps, phase }: RangeBarDrag) => {
    if (phase === "start") dragOrigin.current = range;
    const [from, to] = dragOrigin.current;
    const shift = clamp(steps * SCORE_STEP, -from, SCORE_MAX - to);
    onChange({ ...draw, min: roundScore(from + shift), max: roundScore(to + shift) });
  };

  return (
    <Field>
      <FieldLabel>
        Sortear <PresetScoreHint />
      </FieldLabel>
      <ToggleGroup
        variant="segmented"
        fill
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
          fill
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
            <DisabledHint
              key={level}
              reason={availableLevels.has(level) ? null : emptyLevelHint(level)}
              className="min-w-0 grow basis-0"
            >
              <ToggleGroupItem
                value={level}
                disabled={!availableLevels.has(level)}
                leading={<PresetLevelDot level={availableLevels.has(level) ? level : null} />}
              >
                {LEVEL_LABEL[level]}
              </ToggleGroupItem>
            </DisabledHint>
          ))}
        </ToggleGroup>
      ) : (
        <div className="grid gap-2">
          {/* Faixa de nota */}
          <div className="px-2.5" style={{ paddingTop: 8 + dotRows * DOT_STEP + 4 }}>
            <RangeSlider
              variant="highlight"
              segments={SEGMENTS}
              min={0}
              max={SCORE_MAX}
              step={SCORE_STEP}
              value={range}
              thumbLabels={["Nota mínima", "Nota máxima"]}
              getThumbValueText={(value) => `Nota ${value.toFixed(1).replace(".", ",")}`}
              onValueChange={([from, to]) => onChange({ ...draw, min: roundScore(from), max: roundScore(to) })}
              onBarDrag={dragBar}
            >
              <ScoreDots dots={dots} min={range[0]} max={range[1]} />
            </RangeSlider>
            <div aria-hidden className="relative mt-2 h-3 font-mono text-xs text-muted-foreground">
              {SCORE_CUTS.map((cut) => (
                <span key={cut} className="absolute -translate-x-1/2" style={{ left: percent(cut) }}>
                  {cut}
                </span>
              ))}
            </div>
            <div aria-hidden className="relative h-3.5 text-xs font-semibold">
              {LEVELS.map((level) => (
                <span
                  key={level}
                  className={cn("absolute -translate-x-1/2 whitespace-nowrap", LEVEL_COLOR[level].text)}
                  style={{ left: percent((LEVEL_RANGE[level].from + LEVEL_RANGE[level].to) / 2) }}
                >
                  {LEVEL_LABEL[level]}
                </span>
              ))}
            </div>
          </div>

          {/* Nota digitada */}
          <div className="flex items-center gap-2 text-[13px]">
            <label htmlFor="bot-draw-min" className="text-muted-foreground">
              Nota de
            </label>
            <Input
              id="bot-draw-min"
              type="number"
              numeric
              min={0}
              max={SCORE_MAX}
              step={SCORE_STEP}
              className="w-20"
              aria-invalid={problem !== null}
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
              min={0}
              max={SCORE_MAX}
              step={SCORE_STEP}
              className="w-20"
              aria-invalid={problem !== null}
              value={Number.isNaN(draw.max) ? "" : draw.max}
              onChange={(event) => setScore("max", event.target.valueAsNumber)}
            />
          </div>
        </div>
      )}

      {problem ? (
        <FieldError>{problem}</FieldError>
      ) : (
        <FieldDescription>
          {poolSize} {poolSize === 1 ? "configuração" : "configurações"}{" "}
          {draw.by === "score" ? "nessa faixa" : "nesse nível"}: cada bot sorteia uma delas.
        </FieldDescription>
      )}
    </Field>
  );
}
