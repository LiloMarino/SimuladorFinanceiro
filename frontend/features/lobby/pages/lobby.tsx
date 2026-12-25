import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { ErrorState } from "@/shared/components/error-state";
import { CandleChallenge } from "@/features/lobby/candle-challenge/components/candle-challenge";
import { useAuth } from "@/shared/hooks/useAuth";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useSimulationSettings } from "@/shared/hooks/queries/useSimulationSettings";
import { LoadingPage } from "@/pages/loading";
import type { SimulationSettings } from "@/types";
import { BacktestBanner } from "../components/backtest-banner";
import { LobbyHeader } from "../components/lobby-header";
import { LobbyMatch } from "../components/lobby-match";
import { useLobbyNews } from "../hooks/useLobbyNews";
import { useLobbyRules } from "../hooks/useLobbyRules";
import { LobbyPlayersList } from "../components/lobby-player-list";
import { NewsBanner } from "../components/news/news-banner";
import { NewsDialog } from "../components/news/news-dialog";
import { OfflineTools } from "../components/offline-tools";
import { SavedSimulationsDialog } from "../components/saved-simulations-dialog";

export function LobbyPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { logout } = useAuth();
  const { data: settings, isLoading, error, refetch } = useSimulationSettings();

  useRealtime("simulation_started", (simulation) => {
    if (simulation.active) {
      void navigate("/", { replace: true });
    }
  });

  // A partida selecionada pelo host muda as cores e as equipes da sala e quem está travado
  useRealtime("simulation_selected", () => {
    void queryClient.invalidateQueries({ queryKey: queryKeys.simulationSettings() });
    void queryClient.invalidateQueries({ queryKey: queryKeys.simulationPlayers() });
  });

  if (isLoading) {
    return <LoadingPage variant="fullscreen" />;
  }

  if (!settings) {
    return (
      <section className="flex min-h-svh items-center justify-center p-6">
        <Card className="w-full max-w-105">
          <CardContent>
            <ErrorState
              title="Não deu pra entrar na sala"
              description="O servidor do host não respondeu. Confira se ele está ligado e na mesma rede."
              error={error}
              onRetry={() => void refetch()}
            >
              <Button variant="outline" onClick={() => void logout()}>
                Sair
              </Button>
            </ErrorState>
          </CardContent>
        </Card>
      </section>
    );
  }

  return <LobbyContent settings={settings} />;
}

function LobbyContent({ settings }: { settings: SimulationSettings }) {
  const [savedOpen, setSavedOpen] = useState(false);
  const { grouping, teamPicker, naming, professions, professionRules } = useLobbyRules(settings);
  const news = useLobbyNews();

  return (
    <div className="mx-auto flex max-w-280 flex-col gap-5 px-7 py-10">
      <LobbyHeader
        isHost={settings.is_host}
        hostNickname={settings.host_nickname}
        rules={settings.simulation}
        selectedSimulationId={settings.selected_simulation_id}
        professions={professions}
        savedPlayers={settings.selected_players}
      />

      {news.banner && (
        <NewsBanner release={news.banner} onOpen={() => news.onOpenChange(true)} onDismiss={news.dismiss} />
      )}

      <BacktestBanner />

      <CandleChallenge />

      <div className="grid items-start gap-5 lg:grid-cols-[1.25fr_1fr]">
        <LobbyPlayersList
          isHost={settings.is_host}
          hostNickname={settings.host_nickname}
          savedPlayers={settings.selected_players}
          selectedSimulationId={settings.selected_simulation_id}
          grouping={grouping}
          teamPicker={teamPicker}
          naming={naming}
          professions={professions}
          professionRules={professionRules}
          governmentEnabled={settings.simulation.government_enabled}
        />
        <LobbyMatch
          simulationData={settings.simulation}
          appliedPreset={settings.applied_preset}
          isHost={settings.is_host}
          hostNickname={settings.host_nickname}
          selectedSimulationId={settings.selected_simulation_id}
          savedPlayers={settings.selected_players}
          onOpenSaved={() => setSavedOpen(true)}
        />
      </div>

      <OfflineTools
        onOpenSaved={() => setSavedOpen(true)}
        onOpenNews={() => news.onOpenChange(true)}
        isHost={settings.is_host}
      />

      <NewsDialog open={news.open} onOpenChange={news.onOpenChange} />

      <SavedSimulationsDialog
        open={savedOpen}
        onOpenChange={setSavedOpen}
        isHost={settings.is_host}
        selectedSimulationId={settings.selected_simulation_id}
      />
    </div>
  );
}
