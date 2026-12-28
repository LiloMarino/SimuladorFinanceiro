import { useState } from "react";
import { useWatch, type UseFormReturn } from "react-hook-form";
import { RefreshCw } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import {
  Sheet,
  SheetClose,
  SheetContent,
  SheetDescription,
  SheetFooter,
  SheetHeader,
  SheetTitle,
} from "@/shared/components/ui/sheet";
import { Tabs, TabsList, TabsTrigger } from "@/shared/components/ui/tabs";
import { normalizeNumberString } from "@/shared/lib/utils";
import { formatMoney } from "@/shared/lib/utils/format";
import { displayDecimal, toCentsString } from "@/shared/lib/utils/display";
import type { ExpansionKey } from "@/shared/lib/expansions";
import { LIFE_DEFAULTS, withdrawalRateToField } from "@/shared/lib/financial-independence";
import { DEFAULT_GOAL_MULTIPLE } from "@/shared/lib/goal";
import { hasIndependenceGoal } from "@/shared/lib/game-types";
import { PRICE_IMPACT_PRESETS, priceImpactModeOf, type PriceImpactMode } from "@/shared/lib/price-impact";
import type { AppliedPreset, GameType, SimulationSettingsData } from "@/types";
import type { CoverageCheck } from "../../lib/coverage";
import { isPositiveMoney, isWithdrawalRate, withdrawalRateFraction } from "../../lib/life-rules";
import { gameTypeWithoutExpansion } from "../../lib/expansion-game-type";
import { moveFirstElection, type ElectionMove } from "../../lib/government-rules";
import type { SimulationFormValues } from "../../lib/simulation-form";
import { AssistanceFields } from "../assistance-fields";
import { ExpansionFields } from "../expansion-fields";
import { PresetBar } from "../preset-bar";
import { BasicsFields } from "./basics-fields";
import { GameTypeFields } from "./game-type-fields";
import { GoalFields } from "./goal-fields";
import { GroupingFields } from "./grouping-fields";
import { HowToWinAlert } from "./how-to-win-alert";
import { IndependenceFields } from "./independence-fields";
import { LeverageFields } from "./leverage-fields";
import { MarketFields } from "./market-fields";
import { SaveStatus, type RulesSaveStatus } from "./save-status";
import { TakeoverFields } from "./takeover-fields";
import { VictoryFields } from "./victory-fields";

// Salário e despesa só aparecem com a expansão Vida e profissão, e a taxa de retirada só no viver de renda;
// um valor inutilizável num campo escondido volta ao padrão do servidor
const LIFE_FIELD_FALLBACKS = {
  monthlySalary: {
    usable: isPositiveMoney,
    fallback: formatMoney(toCentsString(LIFE_DEFAULTS.monthlySalary).replace(".", "")),
  },
  monthlyExpense: {
    usable: isPositiveMoney,
    fallback: formatMoney(toCentsString(LIFE_DEFAULTS.monthlyExpense).replace(".", "")),
  },
  withdrawalRate: {
    usable: (value: string) => isWithdrawalRate(withdrawalRateFraction(value)),
    fallback: withdrawalRateToField(LIFE_DEFAULTS.withdrawalRate),
  },
} as const;

type LifeField = keyof typeof LIFE_FIELD_FALLBACKS;

type RulesTab = "rules" | "expansions";

type RulesSheetProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  form: UseFormReturn<SimulationFormValues>;
  canEdit: boolean;
  hostNickname: string;
  coverageCheck: CoverageCheck;
  /** Ativo citado no exemplo do impacto; vazio quando a base não tem ação */
  exampleTicker: string | undefined;
  saveStatus: RulesSaveStatus;
  onRestoreDefaults?: () => void;
  /** O preset de onde vieram as regras da nova partida, com o que mudou desde que foi carregado */
  appliedPreset: AppliedPreset | null;
  /** As regras que o servidor gravou ao carregar um preset entram no formulário */
  onPresetLoaded: (settings: SimulationSettingsData) => void;
  /** Regras gravadas numa partida salva: valem como estão, ninguém edita */
  locked?: boolean;
};

/** Regras da partida num painel lateral, com o lobby atrás. Mudanças salvam sozinhas. */
export function RulesSheet({
  open,
  onOpenChange,
  form,
  canEdit,
  hostNickname,
  coverageCheck,
  exampleTicker,
  saveStatus,
  onRestoreDefaults,
  appliedPreset,
  onPresetLoaded,
  locked = false,
}: RulesSheetProps) {
  const [
    startDate,
    impactEnabled,
    impactK,
    impactT,
    grouping,
    gameType,
    startingCash,
    goalNetWorth,
    governmentEnabled,
    fundsEnabled,
    lifeEnabled,
    bankEnabled,
    companyEnabled,
    firstElection,
  ] = useWatch({
    control: form.control,
    name: [
      "startDate",
      "priceImpactEnabled",
      "priceImpactK",
      "priceImpactDecayDays",
      "playerGrouping",
      "gameType",
      "startingCash",
      "goalNetWorth",
      "governmentEnabled",
      "fundsEnabled",
      "lifeEnabled",
      "bankEnabled",
      "companyEnabled",
      "firstElection",
    ],
  });
  const [tab, setTab] = useState<RulesTab>("rules");
  // Personalizado fica aberto mesmo quando k e T coincidem com um preset
  const [customOpen, setCustomOpen] = useState(false);
  const derivedMode = priceImpactModeOf(impactEnabled, impactK, impactT);
  const impactMode: PriceImpactMode = customOpen && impactEnabled ? "CUSTOM" : derivedMode;
  const readOnly = !canEdit || locked;
  // A eleição que a mudança de período levou para dentro da partida; o aviso vale enquanto o campo guarda essa data
  const [electionMove, setElectionMove] = useState<ElectionMove | null>(null);
  const electionNotice =
    governmentEnabled && electionMove?.firstElection === firstElection ? electionMove.notice : null;
  const expansions: Record<ExpansionKey, boolean> = {
    government: governmentEnabled,
    funds: fundsEnabled,
    life: lifeEnabled,
    bank: bankEnabled,
    company: companyEnabled,
  };
  const enabledExpansions = Object.values(expansions).filter(Boolean).length;
  const startingCashAmount = Number(normalizeNumberString(startingCash));
  const goalAmount = Number(normalizeNumberString(goalNetWorth));

  const restoreUnusable = (fields: LifeField[]) => {
    for (const field of fields) {
      const { usable, fallback } = LIFE_FIELD_FALLBACKS[field];
      if (!usable(form.getValues(field))) form.setValue(field, fallback);
    }
  };

  // A meta segue no formulário em todos os tipos e o servidor a exige positiva:
  // sair da corrida com a meta vazia devolve o valor padrão, já que o campo some da tela.
  // O que foi digitado em cada tipo fica guardado; só o valor inutilizável de um campo escondido volta ao padrão
  const selectGameType = (value: GameType, onChange: (value: GameType) => void) => {
    onChange(value);
    if (value === "POLITICAL") form.setValue("playerGrouping", "INDIVIDUAL");
    if (value === "CLASSIC" && !(goalAmount > 0)) {
      form.setValue("goalNetWorth", formatMoney(String(Math.round(startingCashAmount * DEFAULT_GOAL_MULTIPLE * 100))), {
        shouldValidate: true,
      });
    }
    if (!hasIndependenceGoal(value)) restoreUnusable(["withdrawalRate"]);
    void form.trigger();
  };

  // Desligar a expansão devolve a Clássica ao tipo que depende dela, pelo mesmo caminho de uma escolha de tipo
  const selectGameTypeWithoutExpansion = (expansion: ExpansionKey) => {
    if (expansion === "life") restoreUnusable(["monthlySalary", "monthlyExpense"]);
    const next = gameTypeWithoutExpansion(gameType, expansion);
    if (next !== gameType) selectGameType(next, (value) => form.setValue("gameType", value));
  };

  // Com o governo ligado, a primeira eleição acompanha a janela na mesma mudança que a moveu
  const changePeriod = (start: string, end: string) => {
    const move = form.getValues("governmentEnabled")
      ? moveFirstElection({ start, end, firstElection: form.getValues("firstElection") })
      : null;
    setElectionMove(move);
    if (move)
      form.setValue("firstElection", move.firstElection, {
        shouldDirty: true,
        shouldTouch: true,
        shouldValidate: true,
      });
  };

  const selectImpactMode = (mode: PriceImpactMode) => {
    setCustomOpen(mode === "CUSTOM");
    form.setValue("priceImpactEnabled", mode !== "OFF", { shouldValidate: true });
    if (mode === "REALISTIC" || mode === "STRONG") {
      const preset = PRICE_IMPACT_PRESETS[mode];
      form.setValue("priceImpactK", displayDecimal(preset.k), { shouldValidate: true });
      form.setValue("priceImpactDecayDays", String(preset.decayDays), { shouldValidate: true });
    }
  };

  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent size="lg">
        <SheetHeader>
          <SheetTitle>Regras da partida</SheetTitle>
          <SheetDescription>
            {locked
              ? "São as regras gravadas na partida salva: não mudam."
              : canEdit
                ? "Mudanças salvam sozinhas e aparecem pra todos."
                : "Modo visualização."}
          </SheetDescription>
        </SheetHeader>

        {/* Preset */}
        <PresetBar
          form={form}
          canEdit={canEdit}
          locked={locked}
          applied={appliedPreset}
          onApplyLoaded={onPresetLoaded}
        />

        {/* Regras e expansões */}
        <div className="px-6">
          <Tabs value={tab} onValueChange={(value) => setTab(value as RulesTab)}>
            <TabsList variant="line">
              <TabsTrigger value="rules">Regras</TabsTrigger>
              <TabsTrigger value="expansions">
                Expansões
                <Badge variant={enabledExpansions > 0 ? "info" : "secondary"} size="tag">
                  {enabledExpansions === 0
                    ? "Nenhuma ligada"
                    : `${enabledExpansions} ${enabledExpansions === 1 ? "ligada" : "ligadas"}`}
                </Badge>
              </TabsTrigger>
            </TabsList>
          </Tabs>
        </div>

        {tab === "rules" && (
          <form className="flex flex-1 flex-col gap-7 overflow-y-auto px-6 py-5" onSubmit={(e) => e.preventDefault()}>
            {/* Básico */}
            <BasicsFields
              form={form}
              readOnly={readOnly}
              coverageCheck={coverageCheck}
              startDate={startDate}
              lifeEnabled={lifeEnabled}
              electionNotice={electionNotice}
              onPeriodChange={changePeriod}
            />

            {/* Modo de jogo */}
            <GroupingFields form={form} readOnly={readOnly} grouping={grouping} gameType={gameType} />

            {/* Tipo de partida */}
            <GameTypeFields
              form={form}
              readOnly={readOnly}
              expansions={expansions}
              grouping={grouping}
              onSelect={selectGameType}
            />

            {/* Meta */}
            {gameType === "GOAL_RACE" && (
              <GoalFields
                form={form}
                readOnly={readOnly}
                startingCashAmount={startingCashAmount}
                goalAmount={goalAmount}
              />
            )}

            {/* Aquisição hostil */}
            {gameType === "FUND_TAKEOVER" && <TakeoverFields form={form} readOnly={readOnly} />}

            {/* Viver de renda */}
            {hasIndependenceGoal(gameType) && <IndependenceFields form={form} readOnly={readOnly} />}

            {/* Vitória política */}
            {gameType === "POLITICAL" && (
              <HowToWinAlert expansion="government">
                O partido com mais capital político: 1 ponto por cadeira a cada mês fechado, a aprovação do governo para
                o partido do presidente e 100 pontos por promessa cumprida. A partida joga até a data final, e todos os
                filiados do partido vencedor vencem juntos.
              </HowToWinAlert>
            )}

            {/* Quem vence */}
            {gameType === "CLASSIC" && <VictoryFields form={form} readOnly={readOnly} grouping={grouping} />}

            {/* Assistências */}
            <AssistanceFields
              form={form}
              readOnly={readOnly}
              loading={saveStatus.restoring}
              rejected={saveStatus.rejectedAssistances}
              onRetry={saveStatus.retryAssistances}
              lockNote={
                locked
                  ? "Regras da partida salva não mudam"
                  : canEdit
                    ? null
                    : "Só o host ou um jogador promovido muda as regras"
              }
            />

            {/* Mercado */}
            <MarketFields
              form={form}
              readOnly={readOnly}
              mode={impactMode}
              enabled={impactEnabled}
              k={impactK}
              decayDays={impactT}
              exampleTicker={exampleTicker}
              onSelectMode={selectImpactMode}
            />

            {/* Alavancagem */}
            <LeverageFields form={form} readOnly={readOnly} />
          </form>
        )}

        {/* Expansões */}
        {tab === "expansions" && (
          <div className="flex-1 overflow-y-auto px-6 py-5">
            <ExpansionFields
              form={form}
              readOnly={readOnly}
              locked={locked}
              electionNotice={electionNotice}
              onExpansionOff={selectGameTypeWithoutExpansion}
            />
          </div>
        )}

        <SheetFooter>
          <SaveStatus
            canEdit={canEdit}
            locked={locked}
            hostNickname={hostNickname}
            invalidFields={Object.keys(form.formState.errors).length}
            {...saveStatus}
          />
          {canEdit && !locked && onRestoreDefaults && (
            <Button variant="outline" disabled={saveStatus.saving} onClick={onRestoreDefaults}>
              <RefreshCw />
              Restaurar padrões
            </Button>
          )}
          <SheetClose render={<Button variant="outline" />}>Fechar</SheetClose>
        </SheetFooter>
      </SheetContent>
    </Sheet>
  );
}
