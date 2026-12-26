import { useNavigate } from "react-router-dom";
import {
  BookOpen,
  CalendarDays,
  FlaskConical,
  GitCompareArrows,
  GraduationCap,
  Grid3x3,
  List,
  type LucideIcon,
  Megaphone,
} from "lucide-react";
import { openTutorialsList } from "@/shared/lib/tutorials-list";
import { Badge } from "@/shared/components/ui/badge";
import { isOutdatedStock } from "@/shared/lib/series-coverage";
import { useSeriesCoverage } from "@/shared/hooks/queries/useSeriesCoverage";
import { useCan } from "@/shared/hooks/useCan";
import { useBacktestStatus } from "@/shared/hooks/queries/useBacktestStatus";
import { usePatternCatalog } from "@/shared/hooks/usePatternCatalog";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { useSimulationList } from "@/shared/hooks/queries/useSimulationList";
import { useChangelog } from "../hooks/queries/useChangelog";

type Tool = {
  icon: LucideIcon;
  title: string;
  description: string;
  onClick: () => void;
  badge?: { text: string; variant: "secondary" | "warning" | "info" } | undefined;
  /** Por que a ferramenta está bloqueada agora; sem isso ela abre normalmente */
  lockedBecause?: string | undefined;
};

/** Ferramentas de fora da partida, com contadores do que pede atenção. */
export function OfflineTools({ onOpenSaved, onOpenNews }: { onOpenSaved: () => void; onOpenNews: () => void }) {
  const navigate = useNavigate();
  const canBacktest = useCan("BACKTEST");
  const canImport = useCan("IMPORT_DATA");
  const catalog = usePatternCatalog();
  const { simulation } = useSimulation();
  const { data: backtest } = useBacktestStatus();
  const { data: saved } = useSimulationList();
  const { data: coverage } = useSeriesCoverage();
  const { data: changelog } = useChangelog();

  const savedCount = saved?.length ?? 0;
  const outdatedCount = (coverage ?? []).filter(isOutdatedStock).length;
  const backtestRunning = !!backtest?.progress;

  const tools: Tool[] = [
    {
      icon: List,
      title: "Simulações salvas",
      description: "Continue uma partida ou veja o resultado",
      onClick: onOpenSaved,
      badge: savedCount
        ? { text: `${savedCount} ${savedCount === 1 ? "salva" : "salvas"}`, variant: "secondary" }
        : undefined,
    },
    {
      icon: GraduationCap,
      title: "Tutoriais",
      description: "Aprenda jogando, um objetivo por vez",
      onClick: openTutorialsList,
    },
    {
      icon: FlaskConical,
      title: "Testar estratégias",
      description: "Rode estratégias em anos de mercado",
      onClick: () => void navigate("/backtest/new"),
      badge: { text: "Backtest", variant: "info" },
      lockedBecause: !canBacktest
        ? "Só o host roda backtest"
        : simulation?.active
          ? "Há uma partida em andamento"
          : undefined,
    },
    {
      icon: GitCompareArrows,
      title: "Comparar simulações",
      description: "Ponha partidas lado a lado",
      onClick: () => void navigate("/compare-simulations"),
    },
    {
      icon: BookOpen,
      title: "Padrões de vela",
      description: "O desenho de cada padrão e o que sugere",
      onClick: () => catalog.open(),
    },
    {
      icon: Grid3x3,
      title: "Correlação entre ativos",
      description: "Veja quais ações andam juntas",
      onClick: () => void navigate("/correlation"),
    },
    {
      icon: CalendarDays,
      title: "Central de dados",
      description: canImport ? "Importe ações e atualize indicadores" : "Veja as ações e os indicadores da base",
      onClick: () => void navigate("/import-assets"),
      badge: outdatedCount
        ? { text: `${outdatedCount} ${outdatedCount === 1 ? "desatualizada" : "desatualizadas"}`, variant: "warning" }
        : undefined,
      lockedBecause: backtestRunning ? "Disponível quando o backtest terminar" : undefined,
    },
    {
      icon: Megaphone,
      title: "Novidades",
      description: "O que mudou em cada versão",
      onClick: onOpenNews,
      badge: changelog ? { text: changelog.installed_version, variant: "info" } : undefined,
    },
  ];

  return (
    <section className="grid gap-2.5">
      <span className="text-xs font-semibold tracking-[.06em] text-faint-foreground uppercase">Fora da partida</span>
      <div className="grid auto-rows-fr grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {tools.map(({ icon: Icon, title, description, onClick, badge, lockedBecause }) => (
          <button
            key={title}
            type="button"
            onClick={onClick}
            disabled={!!lockedBecause}
            title={lockedBecause}
            className="flex items-center gap-3 rounded-xl border border-border bg-card px-4 py-3.5 text-left transition-colors hover:bg-subtle disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:bg-card"
          >
            <span className="flex size-[34px] shrink-0 items-center justify-center rounded-lg bg-info-soft text-primary">
              <Icon className="size-4" />
            </span>
            <span className="grid min-w-0 flex-1 gap-0.5">
              <span className="flex items-center justify-between gap-2">
                <b className="font-semibold">{title}</b>
                {badge && (
                  <Badge variant={badge.variant} size="sm">
                    {badge.text}
                  </Badge>
                )}
              </span>
              <span className="text-xs text-muted-foreground">{lockedBecause ?? description}</span>
            </span>
          </button>
        ))}
      </div>
    </section>
  );
}
