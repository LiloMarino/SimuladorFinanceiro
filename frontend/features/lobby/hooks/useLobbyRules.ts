import { useSimulationList } from "@/shared/hooks/queries/useSimulationList";
import { hasProfessions } from "@/shared/lib/game-types";
import type { SimulationSettings } from "@/types";
import { usesTeamPicker } from "../lib/teams-check";

/** As regras que valem para a sala: as da partida salva selecionada ou, sem seleção, as da nova partida. */
export function useLobbyRules(settings: SimulationSettings) {
  const { data: savedSimulations } = useSimulationList();
  const selected = savedSimulations?.find((s) => s.id === settings.selected_simulation_id);
  const rules = selected ?? settings.simulation;
  const professions = hasProfessions(rules);
  return {
    grouping: rules.player_grouping,
    teamPicker: usesTeamPicker(rules.player_grouping, rules.game_type),
    naming: rules.team_naming,
    professions,
    // As regras que decidem quais profissões a sala oferece
    professionRules: {
      inflation_adjusted: rules.inflation_adjusted,
      government_enabled: rules.government_enabled,
      funds_enabled: rules.funds_enabled,
      start_date: rules.start_date,
    },
  };
}
