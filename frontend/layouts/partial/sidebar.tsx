import { NavLink } from "react-router-dom";
import { Calculator } from "lucide-react";
import type { NavItem, Role } from "@/types";
import { activeMenuPage } from "./active-menu-page";
import { isNavItemVisible } from "./nav-visibility";
import { VentureMenuItems } from "./venture-menu-items";
import { Badge } from "@/shared/components/ui/badge";
import { summarizeAssistances } from "@/shared/lib/assistance";
import {
  Sidebar as SidebarRoot,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuBadge,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/shared/components/ui/sidebar";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { BrandMark } from "@/shared/components/brand-mark";
import { useAuth } from "@/shared/hooks/useAuth";
import { useDebugMode } from "@/shared/hooks/queries/useDebugMode";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { useRoomPlayers } from "@/shared/hooks/queries/useRoomPlayers";
import { useMyStrategy } from "@/shared/hooks/queries/useMyStrategy";
import { useAchievementTally } from "@/shared/hooks/queries/useAchievementTally";
import { useVentureOffersSummary } from "@/shared/hooks/queries/useVentureOffersSummary";
import { useMyVentures } from "@/shared/hooks/queries/useMyVentures";
import { enabledVentureKinds } from "@/shared/lib/venture-kinds";
import { useGoalProgress } from "@/shared/hooks/queries/useGoalProgress";
import { displayGoalPercent, ownStanding } from "@/shared/lib/goal";
import { useSimulationSettings } from "@/shared/hooks/queries/useSimulationSettings";
import { useCan } from "@/shared/hooks/useCan";
import { TutorialMenuItem } from "@/features/tutorial/components/menu-item";
import { PendingMenuItem } from "@/features/pending/components/pending-menu-item";
import { PendingDot } from "@/features/pending/components/pending-dot";
import { usePending } from "@/shared/hooks/queries/usePending";
import { menuDotSeverity } from "@/features/pending/lib/pending";
import { LockedMenuItem } from "@/features/guided-match/components/locked-menu-item";
import { useGuidedSession } from "@/features/guided-match/lib/guided-session";

interface SidebarProps {
  navItems: NavItem[];
  activePage: string;
}

const ROLE_LABELS: Record<Role, string> = { HOST: "Host", MODERATOR: "Promovido", PLAYER: "Jogador" };

const NAV_GROUPS: NavItem["group"][] = [
  "Mercado",
  "Meus negócios",
  "Você",
  "Governo & Política",
  "Vida e profissão",
  "Ferramentas",
];

export default function Sidebar({ navItems, activePage }: SidebarProps) {
  const { user } = useAuth();
  const { simulation } = useSimulation();
  const { data: players } = useRoomPlayers();
  const { data: settings } = useSimulationSettings();
  const { data: goal } = useGoalProgress();
  const tally = useAchievementTally();
  const { data: myStrategy } = useMyStrategy();
  const { data: pending } = usePending();
  const hasVentures = enabledVentureKinds(simulation?.simulation).length > 0;
  const { data: offers } = useVentureOffersSummary({ enabled: hasVentures });
  const { data: mine } = useMyVentures({ enabled: hasVentures });

  const guided = useGuidedSession();
  const debug = useDebugMode();
  const canDebug = useCan("DEBUG");

  // As ferramentas de diagnóstico medem o servidor do host: só ele as vê
  const showDebugTools = debug && canDebug;
  const nickname = user?.nickname ?? "";
  const role = ROLE_LABELS[settings?.role ?? "PLAYER"];
  const playerCount = players?.length ?? 0;
  const match = simulation?.simulation;
  const ventures = hasVentures ? (mine?.ventures ?? []) : [];
  const canFound = !!mine?.founding.some((option) => option.status !== "owned");
  const isVisible = (item: NavItem) =>
    isNavItemVisible(item, match, showDebugTools) && (!item.foundingOnly || canFound);
  const openPage = activeMenuPage(activePage, ventures);
  const hasContent = (group: NavItem["group"]) =>
    (group === "Meus negócios" && ventures.length > 0) ||
    navItems.some((item) => item.group === group && isVisible(item));
  const isExpert =
    !!match &&
    summarizeAssistances([match.show_equivalent_rate, match.show_maturity_projection, match.show_chart_hints]).mode ===
      "EXPERT";
  const ownGoal = goal && match ? ownStanding(goal, match.player_grouping, nickname) : undefined;

  return (
    <SidebarRoot collapsible="none" className="h-svh">
      {/* Marca e partida */}
      <SidebarHeader>
        <BrandMark size="sm" />
        <div className="grid min-w-0">
          <span className="text-[15px] font-bold text-sidebar-accent-foreground">FinSim</span>
          <span className="truncate text-xs text-sidebar-muted">{simulation?.simulation?.name}</span>
          {isExpert && (
            <Badge variant="sidebar" size="tag" className="mt-1">
              <Calculator />
              Especialista
            </Badge>
          )}
        </div>
      </SidebarHeader>

      {/* Navegação por grupo */}
      <SidebarContent>
        {/* Pendências da partida */}
        <SidebarGroup>
          <SidebarMenu>
            <PendingMenuItem items={pending} />
          </SidebarMenu>
        </SidebarGroup>
        {NAV_GROUPS.filter(hasContent).map((group) => (
          <SidebarGroup key={group}>
            <SidebarGroupLabel>{group}</SidebarGroupLabel>
            <SidebarMenu>
              {group === "Meus negócios" && (
                <VentureMenuItems
                  ventures={ventures}
                  activePage={openPage}
                  pending={pending}
                  guidedScreens={guided?.script.screens}
                />
              )}
              {navItems
                .filter((item) => item.group === group && isVisible(item))
                .map((item) => {
                  const dot = item.tutorial ? undefined : menuDotSeverity(pending, item.endpoint);
                  if (guided && !item.tutorial && !guided.script.screens.includes(item.key)) {
                    return (
                      <LockedMenuItem
                        key={item.key}
                        label={item.label}
                        icon={item.icon}
                        off={
                          item.achievementTally
                            ? { badge: "Desligadas", hint: "Partida guiada: não destrava conquistas" }
                            : undefined
                        }
                      />
                    );
                  }
                  return item.tutorial ? (
                    <TutorialMenuItem key={item.key} label={item.label} icon={item.icon} />
                  ) : (
                    <SidebarMenuItem key={item.key}>
                      <SidebarMenuButton
                        // "ventures" é o começo da chave de Fundar negócio: a sala acende só na própria página
                        isActive={
                          openPage === item.key || (item.key !== "ventures" && openPage.startsWith(`${item.key}/`))
                        }
                        data-guided-target={`menu:${item.key}`}
                        render={<NavLink to={item.endpoint} />}
                      >
                        <item.icon />
                        <span>{item.label}</span>
                      </SidebarMenuButton>
                      {item.badge && <SidebarMenuBadge tone={item.badgeTone}>{item.badge}</SidebarMenuBadge>}
                      {item.goalOnly && ownGoal && (
                        <SidebarMenuBadge>{displayGoalPercent(ownGoal.fraction)}</SidebarMenuBadge>
                      )}
                      {dot && !item.strategyStatus && (
                        <SidebarMenuBadge>
                          <PendingDot severity={dot} label="Pendência pedindo atenção" />
                        </SidebarMenuBadge>
                      )}
                      {item.strategyStatus && myStrategy && (
                        <SidebarMenuBadge tone="plain">
                          {myStrategy.active ? (
                            <span className="inline-flex items-center gap-1.5 text-toast-success">
                              <span className="size-2 rounded-full bg-toast-success" />
                              Ligada
                            </span>
                          ) : dot ? (
                            <span className="inline-flex items-center gap-1.5 text-toast-warning">
                              Desligada
                              <PendingDot severity={dot} label="A estratégia deu erro" />
                            </span>
                          ) : (
                            <span className="text-sidebar-muted">Desligada</span>
                          )}
                        </SidebarMenuBadge>
                      )}
                      {item.offersCount && offers && offers.count > 0 && (
                        <SidebarMenuBadge>{offers.count}</SidebarMenuBadge>
                      )}
                      {item.achievementTally && tally && (
                        <SidebarMenuBadge>
                          <span className="inline-flex items-center gap-1.5">
                            {tally.hasNew && activePage !== item.key && (
                              <span aria-label="Conquista nova" className="size-1.5 rounded-full bg-toast-warning" />
                            )}
                            {tally.unlocked}/{tally.total}
                          </span>
                        </SidebarMenuBadge>
                      )}
                    </SidebarMenuItem>
                  );
                })}
            </SidebarMenu>
          </SidebarGroup>
        ))}
      </SidebarContent>

      {/* Jogador */}
      <SidebarFooter>
        <PlayerAvatar nickname={nickname} color={players?.find((p) => p.nickname === nickname)?.color} />
        <div className="grid min-w-0">
          <span className="truncate font-semibold text-sidebar-accent-foreground">{nickname}</span>
          <span className="text-xs text-sidebar-muted">
            {role} · {playerCount} {playerCount === 1 ? "jogador" : "jogadores"}
          </span>
        </div>
      </SidebarFooter>
    </SidebarRoot>
  );
}
