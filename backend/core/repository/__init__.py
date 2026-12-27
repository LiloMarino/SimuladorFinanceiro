from backend.core.repository.achievements import AchievementsRepository
from backend.core.repository.bank import BankRepository
from backend.core.repository.candle_challenge import CandleChallengeRepository
from backend.core.repository.chart_drawings import ChartDrawingsRepository
from backend.core.repository.company import CompanyRepository
from backend.core.repository.corporate_event import CorporateEventRepository
from backend.core.repository.credit import CreditRepository
from backend.core.repository.debenture import DebentureRepository
from backend.core.repository.economic import EconomicRepository
from backend.core.repository.event import EventRepository
from backend.core.repository.fixed_income import FixedIncomeRepository
from backend.core.repository.fund import FundRepository
from backend.core.repository.fund_comanager import FundComanagerRepository
from backend.core.repository.fund_directed_issuance import (
    FundDirectedIssuanceRepository,
)
from backend.core.repository.generated_future import GeneratedFutureRepository
from backend.core.repository.government import GovernmentRepository
from backend.core.repository.house_report import HouseReportRepository
from backend.core.repository.import_settings import ImportSettingsRepository
from backend.core.repository.last_simulation_settings import (
    LastSimulationSettingsRepository,
)
from backend.core.repository.monte_carlo import MonteCarloRepository
from backend.core.repository.news import NewsRepository
from backend.core.repository.player import PlayerRepository
from backend.core.repository.portfolio import PortfolioRepository
from backend.core.repository.preset import PresetRepository
from backend.core.repository.profession import ProfessionRepository
from backend.core.repository.real_estate import RealEstateRepository
from backend.core.repository.settings import SettingsRepository
from backend.core.repository.simulation import SimulationRepository
from backend.core.repository.snapshot import SnapshotRepository
from backend.core.repository.sovereign_fund import SovereignFundRepository
from backend.core.repository.state_company import StateCompanyRepository
from backend.core.repository.statement import StatementRepository
from backend.core.repository.statistics import StatisticsRepository
from backend.core.repository.stock import StockRepository
from backend.core.repository.strategy import StrategyRepository
from backend.core.repository.summaries import SummaryRepository
from backend.core.repository.user import UserRepository
from backend.core.repository.venture import VentureRepository

stock = StockRepository()
corporate_event = CorporateEventRepository()
economic = EconomicRepository()
user = UserRepository()
event = EventRepository()
snapshot = SnapshotRepository()
portfolio = PortfolioRepository()
fixed_income = FixedIncomeRepository()
credit = CreditRepository()
government = GovernmentRepository()
venture = VentureRepository()
bank = BankRepository()
debenture = DebentureRepository()
company = CompanyRepository()
fund = FundRepository()
fund_comanager = FundComanagerRepository()
fund_directed_issuance = FundDirectedIssuanceRepository()
statement = StatementRepository()
statistics = StatisticsRepository()
settings = SettingsRepository()
simulation = SimulationRepository()
player = PlayerRepository()
generated_future = GeneratedFutureRepository()
import_settings = ImportSettingsRepository()
last_simulation_settings = LastSimulationSettingsRepository()
preset = PresetRepository()
profession = ProfessionRepository()
achievements = AchievementsRepository()
chart_drawings = ChartDrawingsRepository()
strategy = StrategyRepository()
candle_challenge = CandleChallengeRepository()
summaries = SummaryRepository()
news = NewsRepository()
house_report = HouseReportRepository()
sovereign_fund = SovereignFundRepository()
state_company = StateCompanyRepository()
real_estate = RealEstateRepository()
monte_carlo = MonteCarloRepository()
