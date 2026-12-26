import { useEffect } from "react";
import { toast } from "sonner";
import { useAuth } from "@/shared/hooks/useAuth";
import { useSimulationSettings } from "@/shared/hooks/queries/useSimulationSettings";
import { useRealtimeContext } from "@/shared/hooks/useRealtimeContext";

const TOAST_ID = "connection-lost";
// Oscilação de rede volta sozinha antes disso
const GRACE_MS = 5_000;

/** Aviso de que a sala parou de responder: fica na tela até a conexão voltar. */
export function ConnectionNotifications() {
  const { connected } = useRealtimeContext();
  const { session } = useAuth();
  const authenticated = session?.authenticated ?? false;
  // Montado também no login: a sala só se lê com a sessão aberta
  const { data: settings } = useSimulationSettings({ enabled: authenticated });
  const isHost = settings?.permissions.includes("OPEN_TUNNEL") ?? false;
  const isLost = !connected && authenticated;

  useEffect(() => {
    if (!isLost) return;
    const timer = setTimeout(() => {
      toast.warning("Sem conexão com a sala", {
        id: TOAST_ID,
        duration: Infinity,
        description: isHost
          ? "Tentando voltar… Se demorar, confira se o jogo continua aberto neste computador."
          : "Tentando voltar… Se demorar, peça um link novo ao host.",
      });
    }, GRACE_MS);
    return () => {
      clearTimeout(timer);
      toast.dismiss(TOAST_ID);
    };
  }, [isLost, isHost]);

  return null;
}
