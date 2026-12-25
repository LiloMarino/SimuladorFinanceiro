import useActivePage from "@/layouts/useActivePage";
import usePageLabel from "@/shared/hooks/usePageLabel";
import Sidebar from "@/layouts/partial/sidebar";
import Topbar from "@/layouts/partial/topbar";
import type { NavItem } from "@/types";
import { Outlet } from "react-router-dom";
import { SidebarInset, SidebarProvider } from "@/shared/components/ui/sidebar";
import { EdgeTab } from "@/features/tutorial/components/edge-tab";
import { NewsPresenterProvider } from "@/features/news/context/NewsPresenterProvider";
import { NewsOverlay } from "@/features/news/components/news-overlay";
import { PausedResultEdition } from "@/features/government/components/result-edition/paused-result-edition";
import { GuidePanel } from "@/features/guided-match/components/guide-panel";
import { GuidedHighlightLayer } from "@/features/guided-match/components/guided-highlight-layer";
import { useGuidedSession } from "@/features/guided-match/lib/guided-session";
import { useHighlightState } from "@/features/guided-match/lib/guided-highlight";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { ResumeSpeedProvider } from "@/shared/context/resume-speed";
import { cn } from "@/shared/lib/utils";

interface LayoutProps {
  navItems: NavItem[];
}

export default function MainLayout({ navItems }: LayoutProps) {
  const activePage = useActivePage();
  const { label: pageLabel } = usePageLabel();
  const { simulation } = useSimulation();
  const guided = useGuidedSession();
  const { panelOpen } = useHighlightState();

  return (
    <NewsPresenterProvider>
      <ResumeSpeedProvider>
        <SidebarProvider
          className="h-svh overflow-hidden"
          style={{ "--sidebar-width": "14.5rem" } as React.CSSProperties}
        >
          <Sidebar navItems={navItems} activePage={activePage} />
          {/* Conteúdo da página */}
          <SidebarInset
            className={cn(
              "overflow-auto",
              guided && "scroll-pt-(--topbar-height)",
              guided && panelOpen && "scrollbar-thin",
            )}
          >
            <Topbar pageLabel={pageLabel} />
            <main className="mx-auto flex w-full max-w-[1320px] flex-col gap-5 px-7 pt-6 pb-10">
              <Outlet />
            </main>
          </SidebarInset>
          {guided && <GuidePanel guided={guided} />}
          {guided && <GuidedHighlightLayer />}
          <EdgeTab />
          <NewsOverlay />
          {simulation?.simulation?.government_enabled && <PausedResultEdition />}
        </SidebarProvider>
      </ResumeSpeedProvider>
    </NewsPresenterProvider>
  );
}
