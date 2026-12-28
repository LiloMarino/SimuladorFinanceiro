import type { ReactNode } from "react";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { GroupingBadge } from "@/shared/components/grouping-badge";
import { Badge } from "@/shared/components/ui/badge";
import { summarizeAssistances } from "@/shared/lib/assistance";
import { EXPANSIONS, type ExpansionKey } from "@/shared/lib/expansions";
import { displayRatePercent, unexpectedLabel } from "@/shared/lib/financial-independence";
import { GAME_TYPES, hasIndependenceGoal } from "@/shared/lib/game-types";
import { PRICE_IMPACT_MODE_LABELS, priceImpactModeOf } from "@/shared/lib/price-impact";
import { normalizeNumberString } from "@/shared/lib/utils";
import { isIsoDate } from "@/shared/lib/utils/date-field";
import { displayDate, displayMoneyCompact, displayMoneyWhole, parseLocalDate } from "@/shared/lib/utils/display";
import { VICTORY_CRITERIA } from "@/shared/lib/victory-criteria";
import type { SimulationSettings } from "@/types";
import { COMPUTER_DIFFICULTIES, GOVERNMENT_INTENSITIES } from "../../lib/government-rules";
import { calculatedGoal, withdrawalRateFraction } from "../../lib/life-rules";
import type { SimulationFormValues } from "../../lib/simulation-form";

export type SummaryRow = { label: string; value: ReactNode };

/** As linhas do que só existe no tipo escolhido: o critério ou a meta. */
function typeRows(rules: SimulationFormValues): SummaryRow[] {
  if (hasIndependenceGoal(rules.gameType)) {
    const goal = calculatedGoal(rules.monthlyExpense, rules.withdrawalRate);
    return [
      {
        label: "Meta",
        value: (
          <span>
            <span className="font-mono">{goal === null ? "—" : displayMoneyCompact(goal)}</span> ·{" "}
            {displayRatePercent(withdrawalRateFraction(rules.withdrawalRate))} ao ano
          </span>
        ),
      },
    ];
  }

  if (rules.gameType === "CLASSIC") {
    return [
      { label: "Vitória por", value: <Badge variant="info">{VICTORY_CRITERIA[rules.victoryCriterion].label}</Badge> },
    ];
  }

  if (rules.gameType === "POLITICAL") {
    return [{ label: "Vitória por", value: <Badge variant="info">Partido com mais capital político</Badge> }];
  }

  if (rules.gameType === "FUND_TAKEOVER") {
    const standing = rules.playerGrouping === "TEAMS" ? "Última equipe de pé" : "Último jogador de pé";
    return [{ label: "Vitória por", value: <Badge variant="info">{standing}</Badge> }];
  }

  // A meta com o múltiplo do saldo inicial quando ele é redondo: "R$ 1.000.000,00 · 10× o saldo"
  const startingCash = Number(normalizeNumberString(rules.startingCash));
  const multiple = startingCash > 0 ? Number(normalizeNumberString(rules.goalNetWorth)) / startingCash : NaN;
  const goalSummary = Number.isInteger(multiple) ? `${rules.goalNetWorth} · ${multiple}× o saldo` : rules.goalNetWorth;
  return [{ label: "Meta", value: <span className="font-mono">{goalSummary}</span> }];
}

/** As linhas da expansão Vida e profissão; vazio com ela desligada. */
function lifeRows(rules: SimulationFormValues): SummaryRow[] {
  if (!rules.lifeEnabled) return [];
  const activeLifeEvents = rules.lifeEvents.filter((event) => event.enabled).length;
  return [
    {
      label: "Salário · despesa",
      value: (
        <span className="font-mono">
          {displayMoneyWhole(Number(normalizeNumberString(rules.monthlySalary)))} ·{" "}
          {displayMoneyWhole(Number(normalizeNumberString(rules.monthlyExpense)))}
        </span>
      ),
    },
    {
      label: "Imprevistos",
      value: `${unexpectedLabel(rules.unexpectedPerYear)} · ${rules.unexpectedPerYear} por ano · ${activeLifeEvents} de ${rules.lifeEvents.length} tipos`,
    },
    {
      label: "Inflação",
      value: rules.inflationAdjusted ? "Corrigido pelo IPCA" : "Reais fixos",
    },
  ];
}

/** As regras da partida em linhas de rótulo e valor; o preset entra quando as regras são as da nova partida. */
export function summaryRows(rules: SimulationFormValues, preset: SimulationSettings["applied_preset"]): SummaryRow[] {
  const impactMode = priceImpactModeOf(rules.priceImpactEnabled, rules.priceImpactK, rules.priceImpactDecayDays);
  const assistances = summarizeAssistances([
    rules.showEquivalentRate,
    rules.showMaturityProjection,
    rules.showChartHints,
  ]);
  const enabled: Record<ExpansionKey, boolean> = {
    government: rules.governmentEnabled,
    funds: rules.fundsEnabled,
    life: rules.lifeEnabled,
    bank: rules.bankEnabled,
    company: rules.companyEnabled,
  };
  const expansionsOn = (Object.keys(EXPANSIONS) as ExpansionKey[]).filter((key) => enabled[key]);

  return [
    ...(preset
      ? [
          {
            label: "Preset",
            value: (
              <span className="flex items-center justify-end gap-1.5">
                <Badge variant="info" className="min-w-0">
                  <span className="truncate">{preset.name}</span>
                </Badge>
                {preset.changed.length > 0 && <Badge variant="warning">Modificado</Badge>}
              </span>
            ),
          },
        ]
      : []),
    { label: "Nome", value: rules.name },
    {
      label: "Período",
      value: (
        <span className="font-mono">
          {isIsoDate(rules.startDate) ? displayDate(parseLocalDate(rules.startDate)) : "—"} →{" "}
          {isIsoDate(rules.endDate) ? displayDate(parseLocalDate(rules.endDate)) : "—"}
        </span>
      ),
    },
    { label: "Saldo inicial", value: <span className="font-mono">{rules.startingCash}</span> },
    ...(rules.lifeEnabled
      ? []
      : [{ label: "Aporte mensal", value: <span className="font-mono">{rules.monthlyContribution}</span> }]),
    { label: "Modo", value: <GroupingBadge grouping={rules.playerGrouping} /> },
    { label: "Tipo de partida", value: <Badge variant="info">{GAME_TYPES[rules.gameType]?.label}</Badge> },
    ...typeRows(rules),
    ...lifeRows(rules),
    {
      label: "Expansões",
      value:
        expansionsOn.length > 0 ? (
          <span className="flex flex-wrap gap-1.5">
            {expansionsOn.map((key) => (
              <Badge key={key} variant="outline">
                <ExpansionEmblem expansion={key} size="xs" />
                {EXPANSIONS[key].label}
              </Badge>
            ))}
          </span>
        ) : (
          <span className="text-muted-foreground">—</span>
        ),
    },
    ...(rules.governmentEnabled && isIsoDate(rules.firstElection)
      ? [
          {
            label: "Primeira eleição",
            value: (
              <span>
                <span className="font-mono">{displayDate(parseLocalDate(rules.firstElection))}</span> · computador{" "}
                {COMPUTER_DIFFICULTIES.find((d) => d.value === rules.computerDifficulty)?.label.toLowerCase()}
              </span>
            ),
          },
        ]
      : []),
    ...(rules.governmentEnabled
      ? [
          {
            label: "Intensidade do governo",
            value: (
              <Badge variant={rules.governmentIntensity === "REAL" ? "secondary" : "warning"}>
                {GOVERNMENT_INTENSITIES[rules.governmentIntensity].label}{" "}
                {GOVERNMENT_INTENSITIES[rules.governmentIntensity].factor}
              </Badge>
            ),
          },
        ]
      : []),
    ...(rules.bankEnabled && rules.botBanks > 0
      ? [{ label: "Bancos de bot", value: <span className="font-mono">até {rules.botBanks}</span> }]
      : []),
    ...(rules.companyEnabled && rules.botCompanies > 0
      ? [{ label: "Empresas de bot", value: <span className="font-mono">até {rules.botCompanies}</span> }]
      : []),
    ...(rules.gameType === "FUND_TAKEOVER"
      ? [
          {
            label: "Aquisição hostil",
            value: (
              <span>
                carência de <span className="font-mono">{rules.fundGraceMonths}</span> meses · mercado com ao menos{" "}
                <span className="font-mono">{rules.fundMinMarketShare}%</span>
              </span>
            ),
          },
        ]
      : []),
    {
      label: "Impacto de preço",
      value: (
        <span className="flex items-center gap-2">
          <Badge variant={impactMode === "OFF" ? "secondary" : "info"}>{PRICE_IMPACT_MODE_LABELS[impactMode]}</Badge>
          {impactMode !== "OFF" && (
            <span className="font-mono text-xs text-muted-foreground">
              k {rules.priceImpactK} · T {rules.priceImpactDecayDays}
            </span>
          )}
        </span>
      ),
    },
    ...(rules.rumorsEnabled ? [{ label: "Rumores", value: <Badge variant="info">Ligados</Badge> }] : []),
    {
      label: "Assistências",
      value: (
        <Badge
          variant={assistances.mode === "NORMAL" ? "secondary" : assistances.mode === "EXPERT" ? "inverse" : "info"}
        >
          {assistances.mode === "NORMAL" && "Normal"}
          {assistances.mode === "EXPERT" && "Especialista"}
          {assistances.mode === "CUSTOM" && `Personalizado · ${assistances.shown} de ${assistances.total} ligadas`}
        </Badge>
      ),
    },
  ];
}
