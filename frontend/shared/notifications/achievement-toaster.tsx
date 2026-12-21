import { Toaster } from "@/shared/components/ui/sonner";

export const ACHIEVEMENT_TOASTER_ID = "achievements";

// A pilha começa logo abaixo da barra do topo: 64 px da barra mais 16 px de respiro
const TOP_OFFSET = "80px";

/** Pilha própria dos avisos de conquista: centro da janela, abaixo da barra do topo. */
export function AchievementToaster() {
  return (
    <Toaster
      id={ACHIEVEMENT_TOASTER_ID}
      position="top-center"
      offset={TOP_OFFSET}
      mobileOffset={TOP_OFFSET}
      style={{ "--width": "440px" } as React.CSSProperties}
      toastOptions={{ className: "achievement-toast" }}
    />
  );
}
