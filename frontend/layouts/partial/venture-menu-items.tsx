import { NavLink } from "react-router-dom";
import { LockedMenuItem } from "@/features/guided-match/components/locked-menu-item";
import { PendingDot } from "@/features/pending/components/pending-dot";
import { menuDotSeverity } from "@/features/pending/lib/pending";
import { SidebarMenuButton, SidebarMenuItem } from "@/shared/components/ui/sidebar";
import { EXPANSIONS } from "@/shared/lib/expansions";
import { VENTURE_KIND, venturePath } from "@/shared/lib/venture-kinds";
import type { MyVentures, Pending } from "@/types";

type VentureMenuItemsProps = {
  ventures: MyVentures["ventures"];
  /** A chave que a página aberta acende, de `activeMenuPage` */
  activePage: string;
  pending: Pending[] | undefined;
  /** Na partida guiada, as telas que o roteiro deixa abrir */
  guidedScreens: readonly string[] | undefined;
};

/** Uma linha do menu por negócio que o jogador comanda. */
export function VentureMenuItems({ ventures, activePage, pending, guidedScreens }: VentureMenuItemsProps) {
  return ventures.map((venture) => {
    const { expansion, path } = VENTURE_KIND[venture.kind];
    const Icon = EXPANSIONS[expansion].icon;
    const endpoint = venturePath(venture.kind, venture.id);
    const key = `${venture.kind}:${venture.id}`;

    if (guidedScreens && !guidedScreens.includes(path.slice(1))) {
      return <LockedMenuItem key={key} label={venture.name} icon={Icon} />;
    }

    const dot = menuDotSeverity(pending, endpoint);
    return (
      <SidebarMenuItem key={key}>
        <SidebarMenuButton
          isActive={`/${activePage}` === endpoint}
          title={venture.name}
          data-guided-target={`menu:${key}`}
          render={<NavLink to={endpoint} />}
        >
          <Icon />
          <span className="min-w-0 flex-1 truncate">{venture.name}</span>
          {venture.role === "comanager" && <span className="text-xs text-sidebar-muted">Co-gestor</span>}
          {dot && <PendingDot severity={dot} label="Pendência pedindo atenção" />}
        </SidebarMenuButton>
      </SidebarMenuItem>
    );
  });
}
