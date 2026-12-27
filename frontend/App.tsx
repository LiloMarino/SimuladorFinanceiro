import { TutorialsDialog } from "@/features/guided-match/components/tutorials-dialog";
import { TutorialDialog } from "@/features/tutorial/components/tutorial-dialog";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { QueryClientProvider } from "@tanstack/react-query";
import MainLayout from "@/layouts/main-layout";
import { PlainLayout } from "@/layouts/plain-layout";
import {
  TrendingUp,
  Coins,
  Wallet,
  Bot,
  Trophy,
  Settings,
  Grid3x3,
  Gauge,
  Flag,
  Medal,
  Banknote,
  BriefcaseBusiness,
  ChartPie,
  IdCardLanyard,
  CalendarClock,
  Landmark,
  Map as MapIcon,
  Gavel,
  GraduationCap,
  LineChart,
  Megaphone,
  Newspaper,
  ReceiptText,
  Vault,
  Factory,
} from "lucide-react";
import { TooltipProvider } from "@/shared/components/ui/tooltip";
import type { NavItem } from "@/types";
import VariableIncomePage from "@/features/variable-income/pages/variable-income";
import VariableIncomeDetailPage from "@/features/variable-income/pages/variable-income-details";
import EconomyPage from "./features/economy/pages/economy";
import ElectionPage from "./features/government/pages/election";
import GovernmentPage from "./features/government/pages/government";
import MapPage from "./features/government/pages/map";
import BankDetailsPage from "./features/banks/pages/bank-details";
import BankFoundPage from "./features/banks/pages/bank-found";
import BanksPage from "./features/banks/pages/banks";
import CompaniesPage from "./features/companies/pages/companies";
import CompanyDetailsPage from "./features/companies/pages/company-details";
import CompanyFoundPage from "./features/companies/pages/company-found";
import FundDetailsPage from "./features/funds/pages/fund-details";
import FundFoundPage from "./features/funds/pages/fund-found";
import FundOffersPage from "./features/funds/pages/fund-offers";
import FundsPage from "./features/funds/pages/funds";
import PortfolioPage from "./features/portfolio/pages/portfolio";
import StatementPage from "./features/statement/pages/statement";
import SettingsPage from "./features/settings/pages/settings";
import FixedIncomePage from "./features/fixed-income/pages/fixed-income";
import FixedIncomeDetailPage from "./features/fixed-income/pages/fixed-income-details";
import TreasuryPage from "./features/treasury/pages/treasury";
import FuturesPage from "./features/futures/pages/futures";
import StrategiesPage from "./features/strategies/pages/strategies";
import PerformancePage from "./features/performance/pages/performance";
import { JoinMatchPage } from "./features/join/pages/join-match";
import { LobbyPage } from "./features/lobby/pages/lobby";
import BacktestNewPage from "./features/backtest/pages/backtest-new";
import BacktestRunningPage from "./features/backtest/pages/backtest-running";
import FuturesRunningPage from "./features/backtest/pages/futures-running";
import FuturesRunsPage from "./features/backtest/pages/futures-runs";
import ImportAssetsPage from "./features/import-assets/pages/import-assets";
import { RealtimeProvider } from "@/shared/context/realtime";
import { PageLabelProvider } from "@/shared/context/page-label";
import GoalPage from "./features/goal/pages/goal";
import LifePage from "./features/goal/pages/life";
import ProfessionPage from "./features/profession/pages/profession";
import CreditPage from "./features/credit/pages/credit";
import StatisticsPage from "./features/statistics/pages/statistics";
import CompareSimulationsPage from "./features/statistics/pages/compare-simulations";
import MatchResultPage from "./features/statistics/pages/match-result";
import AchievementsPage from "./features/achievements/pages/achievements";
import CorrelationPage from "./features/correlation/pages/correlation";
import { LoginPage } from "./features/auth/pages/login";
import { AuthProvider } from "./shared/context/auth";
import { ErrorPage } from "./pages/error";
import { NotificationSettingsProvider } from "@/shared/context/notifications-settings";
import { AchievementToaster, AppToaster, ConnectionNotifications, GlobalNotifications } from "./shared/notifications";
import { SummaryNotifications } from "./features/statistics/components/summary-notifications";
import JournalPage from "./features/news/pages/journal";
import { GovernmentNotifications } from "./features/government/components/government-notifications";
import { SimulationProvider } from "./shared/context/simulation";
import { TutorialProvider } from "./features/tutorial/context/TutorialProvider";
import { PatternCatalogProvider } from "@/features/pattern-catalog/context/PatternCatalogProvider";
import { GuardLayout } from "./layouts/guard-layout";
import { SimulationModeLayout } from "./layouts/simulation-mode-layout";
import { queryClient } from "@/shared/lib/queryClient";
import { DebugTools } from "@/shared/components/debug-tools";
import { DebugConsole } from "@/features/debug-console/components/debug-console";
import { TreasuryIcon } from "@/shared/components/icons/treasury-icon";

const navItems: NavItem[] = [
  { key: "variable-income", label: "Renda variável", endpoint: "/variable-income", icon: TrendingUp, group: "Mercado" },
  { key: "fixed-income", label: "Renda fixa", endpoint: "/fixed-income", icon: Coins, group: "Mercado" },
  { key: "treasury", label: "Tesouro", endpoint: "/treasury", icon: TreasuryIcon, group: "Mercado" },
  {
    key: "futures",
    label: "Futuros",
    endpoint: "/futures",
    icon: CalendarClock,
    group: "Mercado",
    derivativesOnly: true,
  },
  { key: "economy", label: "Economia", endpoint: "/economy", icon: LineChart, group: "Mercado" },
  { key: "journal", label: "Jornal", endpoint: "/journal", icon: Newspaper, group: "Mercado" },
  { key: "portfolio", label: "Carteira", endpoint: "/portfolio", icon: Wallet, group: "Você" },
  { key: "statement", label: "Extrato", endpoint: "/statement", icon: ReceiptText, group: "Você" },
  { key: "goal", label: "Meta", endpoint: "/goal", icon: Flag, group: "Você", goalOnly: true },
  { key: "credit", label: "Crédito", endpoint: "/credit", icon: Banknote, group: "Você", creditAlert: true },
  { key: "statistics", label: "Estatísticas", endpoint: "/statistics", icon: Trophy, group: "Você" },
  {
    key: "achievements",
    label: "Conquistas",
    endpoint: "/achievements",
    icon: Medal,
    group: "Você",
    achievementTally: true,
  },
  {
    key: "election",
    label: "Eleição",
    endpoint: "/election",
    icon: Landmark,
    group: "Governo & Política",
    expansion: "government",
    pendingTypes: ["VICE_INVITE", "CAMPAIGN_OPEN", "FEDERATION_PROPOSAL"],
  },
  {
    key: "map",
    label: "Mapa",
    endpoint: "/map",
    icon: MapIcon,
    group: "Governo & Política",
    expansion: "government",
  },
  {
    key: "government",
    label: "Governo",
    endpoint: "/government",
    icon: Gavel,
    group: "Governo & Política",
    expansion: "government",
    pendingTypes: ["IMPEACHMENT_RISK", "UNGUIDED_VOTE", "DEAL_PROPOSAL", "DEAL_DEMAND", "SELIC_MEETING"],
  },
  {
    key: "funds",
    label: "Gestoras",
    endpoint: "/funds",
    icon: ChartPie,
    group: "Gestoras",
    expansion: "funds",
  },
  {
    key: "offers",
    label: "Ofertas públicas",
    endpoint: "/offers",
    icon: Megaphone,
    group: "Gestoras",
    expansion: "funds",
    offersCount: true,
  },
  { key: "banks", label: "Bancos", endpoint: "/banks", icon: Vault, group: "Banco", expansion: "bank" },
  {
    key: "companies",
    label: "Empresas",
    endpoint: "/companies",
    icon: Factory,
    group: "Empresas",
    expansion: "company",
    pendingTypes: ["SUPPLY_CONTRACT_PROPOSAL"],
  },
  {
    key: "life",
    label: "Vida financeira",
    endpoint: "/life",
    icon: IdCardLanyard,
    group: "Vida e profissão",
    expansion: "life",
    outsideIndependence: true,
  },
  {
    key: "profession",
    label: "Profissão",
    endpoint: "/profession",
    icon: BriefcaseBusiness,
    group: "Vida e profissão",
    professionsOnly: true,
  },
  { key: "correlation", label: "Correlação", endpoint: "/correlation", icon: Grid3x3, group: "Ferramentas" },
  { key: "tutorial", label: "Como jogar", endpoint: "", icon: GraduationCap, group: "Ferramentas", tutorial: true },
  {
    key: "strategies",
    label: "Estratégias",
    endpoint: "/strategies",
    icon: Bot,
    group: "Ferramentas",
    strategyStatus: true,
    pendingTypes: ["STRATEGY_ERROR"],
  },
  {
    key: "performance",
    label: "Desempenho",
    endpoint: "/performance",
    icon: Gauge,
    group: "Ferramentas",
    badge: "Debug",
    badgeTone: "warning",
    debugOnly: true,
  },
  { key: "settings", label: "Configurações", endpoint: "/settings", icon: Settings, group: "Ferramentas" },
];

const routeLabels = navItems.reduce<Record<string, string>>((acc, item) => {
  if (!item.tutorial) acc[item.endpoint] = item.label;
  return acc;
}, {});

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      {/* A troca de rota é urgente: o fim da partida leva ao resultado antes do status inativo chegar ao guard */}
      <BrowserRouter useTransitions={false}>
        <AuthProvider>
          <RealtimeProvider>
            <NotificationSettingsProvider>
              {/* Listeners globais de notificações */}
              <GlobalNotifications />
              <ConnectionNotifications />
              <GovernmentNotifications />
              <SummaryNotifications />
              <DebugTools />
              <DebugConsole />
              <PageLabelProvider routeLabels={routeLabels}>
                <SimulationProvider>
                  <TutorialProvider>
                    <PatternCatalogProvider>
                      <TooltipProvider>
                        <Routes>
                          <Route element={<GuardLayout />}>
                            <Route path="/login" element={<LoginPage />} />
                            <Route path="/lobby" element={<LobbyPage />} />
                            <Route path="/join" element={<JoinMatchPage />} />
                            <Route element={<PlainLayout />}>
                              <Route path="/backtest/new" element={<BacktestNewPage />} />
                              <Route path="/backtest/running" element={<BacktestRunningPage />} />
                              <Route path="/backtest/futures" element={<FuturesRunsPage />} />
                              <Route path="/backtest/futures/running" element={<FuturesRunningPage />} />
                              <Route path="/import-assets" element={<ImportAssetsPage />} />
                              <Route path="/compare-simulations" element={<CompareSimulationsPage />} />
                              <Route path="/match-result/:simulationId" element={<MatchResultPage />} />
                            </Route>
                            <Route element={<MainLayout navItems={navItems} />}>
                              <Route path="/" element={<PortfolioPage />} />
                              <Route path="/variable-income" element={<VariableIncomePage />} />
                              <Route path="/variable-income/:ticker" element={<VariableIncomeDetailPage />} />
                              <Route path="/fixed-income" element={<FixedIncomePage />} />
                              <Route path="/fixed-income/:id" element={<FixedIncomeDetailPage />} />
                              <Route path="/treasury" element={<TreasuryPage />} />
                              <Route path="/futures" element={<FuturesPage />} />
                              <Route path="/portfolio" element={<PortfolioPage />} />
                              <Route path="/statement" element={<StatementPage />} />
                              <Route path="/strategies" element={<StrategiesPage />} />
                              <Route path="/performance" element={<PerformancePage />} />
                              <Route path="/settings" element={<SettingsPage />} />
                              <Route path="/goal" element={<GoalPage />} />
                              <Route path="/life" element={<LifePage />} />
                              <Route path="/profession" element={<ProfessionPage />} />
                              <Route path="/credit" element={<CreditPage />} />
                              <Route path="/statistics" element={<StatisticsPage />} />
                              <Route path="/economy" element={<EconomyPage />} />
                              <Route path="/journal" element={<JournalPage />} />
                              <Route path="/election" element={<ElectionPage />} />
                              <Route path="/map" element={<MapPage />} />
                              <Route path="/government" element={<GovernmentPage />} />
                              <Route path="/banks" element={<BanksPage />} />
                              <Route path="/banks/new" element={<BankFoundPage />} />
                              <Route path="/banks/:bankId" element={<BankDetailsPage />} />
                              <Route path="/companies" element={<CompaniesPage />} />
                              <Route path="/companies/new" element={<CompanyFoundPage />} />
                              <Route path="/companies/:companyId" element={<CompanyDetailsPage />} />
                              <Route path="/funds" element={<FundsPage />} />
                              <Route path="/funds/new" element={<FundFoundPage />} />
                              <Route path="/funds/:fundId" element={<FundDetailsPage />} />
                              <Route path="/offers" element={<FundOffersPage />} />
                            </Route>
                            <Route element={<SimulationModeLayout navItems={navItems} />}>
                              <Route path="/correlation" element={<CorrelationPage />} />
                              <Route path="/achievements" element={<AchievementsPage />} />
                            </Route>
                          </Route>
                          {/* 404 */}
                          <Route path="*" element={<ErrorPage />} />
                        </Routes>
                        <AppToaster />
                        <AchievementToaster />
                        <TutorialDialog />
                        <TutorialsDialog />
                      </TooltipProvider>
                    </PatternCatalogProvider>
                  </TutorialProvider>
                </SimulationProvider>
              </PageLabelProvider>
            </NotificationSettingsProvider>
          </RealtimeProvider>
        </AuthProvider>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
