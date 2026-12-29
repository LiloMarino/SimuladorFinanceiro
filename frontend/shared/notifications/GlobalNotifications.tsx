import { useLocation, useNavigate } from "react-router-dom";
import { Users } from "lucide-react";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { useAuth } from "@/shared/hooks/useAuth";
import { useSimulationSettings } from "@/shared/hooks/queries/useSimulationSettings";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { useNotificationPreferences } from "@/shared/hooks/useNotificationPreferences";
import { queryKeys } from "../lib/queryKeys";
import { displayMoney, displayPercent, displayQuantity } from "../lib/utils/display";
import type { AchievementsLocationState } from "../lib/achievements";
import { AchievementToast } from "./achievement-toast";
import { ACHIEVEMENT_TOASTER_ID } from "./achievement-toaster";

const ACHIEVEMENT_TOAST_MS = 10_000;
const FOUNDING_SKIPPED_TOAST_MS = 30_000;

// As telas que têm o quadro dos convites, onde a falha do link já aparece
const INVITE_SCREENS = ["/lobby", "/settings"];

/** Avisos do que acontece longe da tela atual, com atalho para ver. */
export function GlobalNotifications() {
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const queryClient = useQueryClient();
  const { isToastOn } = useNotificationPreferences();
  const { session, logout } = useAuth();
  // Montado também no login: a sala só se lê com a sessão aberta
  const { data: settings } = useSimulationSettings({ enabled: session?.authenticated ?? false });

  useRealtime(
    "order_executed",
    (event) => {
      // Cada execução é um aviso; o Toaster os empilha com o mais novo na frente
      toast.success(`${event.action === "buy" ? "Compra" : "Venda"} executada`, {
        description: `${displayQuantity(event.quantity)} ${event.ticker} a ${displayMoney(event.price)}`,
        action: { label: "Ver", onClick: () => void navigate(`/variable-income/${event.ticker}`) },
      });
    },
    isToastOn("ORDER_EXECUTED"),
  );

  useRealtime(
    "order_partial_executed",
    (event) => {
      const missing = event.action === "sell" ? "comprador" : "vendedor";
      toast.warning(`${event.action === "buy" ? "Compra" : "Venda"} executada em parte`, {
        description: `${displayQuantity(event.quantity)} ${event.ticker} executadas, ${displayQuantity(event.remaining)} seguem abertas · faltou ${missing}`,
        action: { label: "Ver ordem", onClick: () => void navigate(`/variable-income/${event.ticker}`) },
      });
    },
    isToastOn("ORDER_PARTIAL"),
  );

  // O motor cancelou o resto da ordem: o motivo vem do servidor
  useRealtime("order_canceled", (event) => {
    toast.warning(`${event.action === "buy" ? "Compra" : "Venda"} cancelada`, {
      description: `${displayQuantity(event.quantity)} ${event.ticker} · ${event.reason}`,
      action: { label: "Ver", onClick: () => void navigate(`/variable-income/${event.ticker}`) },
    });
  });

  // A entrada executou, mas o alvo e a proteção anexados não foram armados
  useRealtime("attached_exit_dropped", (event) => {
    toast.warning("Alvo e proteção não armados", {
      description: `${displayQuantity(event.quantity)} ${event.ticker} · ${event.reason}`,
      action: { label: "Ver", onClick: () => void navigate(`/variable-income/${event.ticker}`) },
    });
  });

  useRealtime(
    "player_join",
    ({ nickname }) => {
      toast.info(`${nickname} entrou na sala`, { icon: <Users className="size-4 text-toast-info" /> });
    },
    isToastOn("PLAYER_PRESENCE"),
  );

  useRealtime(
    "player_exit",
    ({ nickname }) => {
      toast.info(`${nickname} saiu da sala`);
    },
    isToastOn("PLAYER_PRESENCE"),
  );

  // O host mudou o papel deste jogador; as telas destravam ou travam na mesma hora
  useRealtime("role_update", ({ role }) => {
    if (role === "MODERATOR") {
      toast.success("O host promoveu você", {
        description: "Agora você edita as regras, inicia a partida, cuida da sala e importa dados.",
      });
    } else {
      toast.info("Sua promoção acabou", { description: "As regras e o início da partida voltaram para o host." });
    }
  });

  // Tiraram este jogador da sala: o aviso conta o motivo e a sessão encerra, como no botão Sair
  useRealtime("player_removed", () => {
    toast.warning("Tiraram você da sala", { description: "Entre de novo com o seu apelido para voltar." });
    void logout();
  });

  // Quem está fora da rede perdeu o acesso: o host gera outro link em Configurações
  useRealtime(
    "tunnel_status_update",
    ({ internet_state, error }) => {
      if (internet_state !== "failed" || INVITE_SCREENS.includes(pathname)) return;
      toast.warning("O link pela internet falhou", {
        description: error,
        action: { label: "Gerar outro", onClick: () => void navigate("/settings") },
      });
    },
    settings?.permissions.includes("OPEN_TUNNEL") ?? false,
  );

  // O negócio preparado no lobby que ficou de fora: a partida começa sem ele, com o motivo
  useRealtime("founding_skipped", ({ venture, name, reason }) => {
    toast.warning(`“${name}” não foi ${venture === "bank" ? "fundado" : "fundada"}`, {
      description: reason,
      duration: FOUNDING_SKIPPED_TOAST_MS,
    });
  });

  // Conquista nova: o aviso no topo da janela (o sonner pausa a contagem com o mouse em cima) e a lista renovada
  useRealtime("achievement_unlocked", ({ achievements }) => {
    void queryClient.invalidateQueries({ queryKey: queryKeys.achievements() });
    toast.custom(
      (id) => (
        <AchievementToast
          achievements={achievements}
          onClose={() => toast.dismiss(id)}
          onSee={() => {
            toast.dismiss(id);
            const state: AchievementsLocationState = { highlightCodes: achievements.map((a) => a.code) };
            void navigate("/achievements", { state });
          }}
        />
      ),
      { toasterId: ACHIEVEMENT_TOASTER_ID, duration: ACHIEVEMENT_TOAST_MS },
    );
  });

  // Convite, resposta, saída ou remoção na co-gestão: o aviso chega só a quem a mudança atinge
  useRealtime("comanager_update", (event) => {
    const open = { label: "Ver", onClick: () => void navigate(`/funds/${event.fund_id}`) };
    const share = event.share === null ? "" : ` com ${displayPercent(event.share, 0)} das taxas`;

    switch (event.kind) {
      case "invited":
        if (isToastOn("COMANAGER_INVITED")) {
          toast.info(`${event.nickname} convidou você para co-gerir a ${event.ticker}`, {
            description: `Você opera a carteira da gestora${share}. O convite vale por 7 dias.`,
            action: { label: "Responder", onClick: open.onClick },
          });
        }
        break;
      case "accepted":
        if (isToastOn("COMANAGER_ANSWER")) {
          toast.success(`${event.nickname} aceitou co-gerir a ${event.ticker}`, { action: open });
        }
        break;
      case "declined":
        if (isToastOn("COMANAGER_ANSWER")) {
          toast.warning(`${event.nickname} recusou co-gerir a ${event.ticker}`);
        }
        break;
      case "left":
        if (isToastOn("COMANAGER_ANSWER")) {
          toast.warning(`${event.nickname} deixou a co-gestão da ${event.ticker}`, { action: open });
        }
        break;
      case "removed":
        toast.warning(`${event.nickname} tirou você da co-gestão da ${event.ticker}`, {
          description: "O acesso à carteira da gestora acabou.",
        });
        break;
      case "directed_offered":
        if (isToastOn("COMANAGER_INVITED")) {
          toast.info(`${event.nickname} oferece cotas novas da ${event.ticker} a você`, {
            description: "A oferta vale por 7 dias.",
            action: { label: "Responder", onClick: open.onClick },
          });
        }
        break;
      case "directed_accepted":
        if (isToastOn("COMANAGER_ANSWER")) {
          toast.success(`${event.nickname} aceitou as cotas novas da ${event.ticker}`, { action: open });
        }
        break;
      case "directed_declined":
        if (isToastOn("COMANAGER_ANSWER")) {
          toast.warning(`${event.nickname} recusou as cotas novas da ${event.ticker}`);
        }
        break;
      case "directed_cancelled":
        if (isToastOn("COMANAGER_ANSWER")) {
          toast.warning(`${event.nickname} cancelou a oferta de cotas novas da ${event.ticker}`);
        }
        break;
    }
  });

  return null;
}
