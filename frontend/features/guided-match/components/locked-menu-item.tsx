import type { LucideIcon } from "lucide-react";
import { Lock } from "lucide-react";
import { Balloon } from "@/shared/components/ui/balloon";
import { SidebarMenuBadge, SidebarMenuButton, SidebarMenuItem } from "@/shared/components/ui/sidebar";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/shared/components/ui/tooltip";

type LockedMenuItemProps = {
  label: string;
  icon: LucideIcon;
  /** Texto no lugar do cadeado e a dica que o acompanha, para o item que o tutorial desliga em vez de trancar. */
  off?: { badge: string; hint: string } | undefined;
};

/** Item do menu que o tutorial não abre: cadeado (ou o aviso de desligado) e o motivo na dica. */
export function LockedMenuItem({ label, icon: Icon, off }: LockedMenuItemProps) {
  return (
    <SidebarMenuItem>
      <Tooltip>
        <TooltipTrigger
          render={
            <SidebarMenuButton variant="locked" aria-disabled>
              <Icon />
              <span>{label}</span>
            </SidebarMenuButton>
          }
        />
        <TooltipContent side="right" variant="bare">
          <Balloon tone="inverse">{off?.hint ?? "Fora deste tutorial"}</Balloon>
        </TooltipContent>
      </Tooltip>
      <SidebarMenuBadge tone="plain">{off ? off.badge : <Lock className="size-3.5" />}</SidebarMenuBadge>
    </SidebarMenuItem>
  );
}
