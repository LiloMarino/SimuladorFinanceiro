import type { components, operations } from "@/types/openapi";

// Stock
export type MarketQuote = components["schemas"]["MarketQuoteDTO"];
export type OrderAction = components["schemas"]["OrderAction"];
export type OrderType = components["schemas"]["OrderType"];
export type TriggerDirection = components["schemas"]["TriggerDirection"];
export type OrderPreview = components["schemas"]["OrderPreviewDTO"];
export type LeveragePreview = components["schemas"]["LeveragePreviewDTO"];
export type OrderPreviewRequest = components["schemas"]["OrderPreviewRequest-Input"];
export type SubmitOrderRequest = components["schemas"]["SubmitOrderRequest"];
export type SubmitOrderResponse = components["schemas"]["SubmitOrderResponse"];
export type Trade = components["schemas"]["TradeDTO"];
export type StockCandle = components["schemas"]["StockPriceHistoryDTO"];
export type StockDetails = Omit<components["schemas"]["StockDetailsDTO"], "id">;

// Banco
export type BankRoom = components["schemas"]["BankRoomDTO"];
export type BankPanel = components["schemas"]["BankPanelDTO"];
export type BankPlan = components["schemas"]["BankPlanDTO"];
export type BankProduct = components["schemas"]["BankProduct"];
export type BankCreditLine = components["schemas"]["BankCreditLine"];
export type BankHistory = components["schemas"]["BankHistoryDTO"];
export type BankCapturePreview = components["schemas"]["BankCapturePreviewDTO"];
export type BankFoundRequest = components["schemas"]["BankFoundRequest"];
export type BankContributionRequest = components["schemas"]["BankContributionRequest"];
export type BankContributionResponse = components["schemas"]["BankContributionResponse"];
export type BankCaptureRequest = components["schemas"]["BankCaptureRequest"];
export type BankCreditRequest = components["schemas"]["BankCreditRequest"];
export type BankPayoutRequest = components["schemas"]["BankPayoutRequest"];
export type BankPauseRequest = components["schemas"]["BankPauseRequest"];
export type BankShares = components["schemas"]["BankSharesDTO"];
export type BankOfferPreview = components["schemas"]["BankOfferPreviewDTO"];
export type BankIssuancePreview = components["schemas"]["BankIssuancePreviewDTO"];
export type BankBuybackPreview = components["schemas"]["BankBuybackPreviewDTO"];

// Empresas
export type CompanyRoom = components["schemas"]["CompanyRoomDTO"];
export type CompanySummary = components["schemas"]["CompanySummaryDTO"];
export type CompanySectorInfo = components["schemas"]["CompanySectorDTO"];
export type CompanySector = components["schemas"]["CompanySector"];
export type CompanySalesLimit = components["schemas"]["CompanySalesLimit"];
export type CompanyRanking = components["schemas"]["CompanyRankingDTO"];
export type CompanySectorRanking = components["schemas"]["CompanySectorRankingDTO"];
export type CompanyPanel = components["schemas"]["CompanyPanelDTO"];
export type CompanyPlan = components["schemas"]["CompanyPlanDTO"];
export type CompanyFactory = components["schemas"]["CompanyFactoryDTO"];
export type CompanyMonth = components["schemas"]["CompanyMonthDTO"];
export type CompanyHistory = components["schemas"]["CompanyHistoryDTO"];
export type CompanyPlanPreview = components["schemas"]["CompanyPlanPreviewDTO"];
export type CompanyPlanRequest = components["schemas"]["CompanyPlanRequest"];
export type CompanyFoundRequest = components["schemas"]["CompanyFoundRequest"];
export type CompanyContributionRequest = components["schemas"]["CompanyContributionRequest"];
export type CompanyContributionResponse = components["schemas"]["CompanyContributionResponse"];
export type CompanyContracts = components["schemas"]["CompanyContractsDTO"];
export type CompanyParty = components["schemas"]["CompanyPartyDTO"];
export type SupplyContract = components["schemas"]["SupplyContractDTO"];
export type SupplyContractStatus = components["schemas"]["SupplyContractStatus"];
export type SupplyContractRequest = components["schemas"]["SupplyContractRequest"];
export type CompanyShares = components["schemas"]["CompanySharesDTO"];
export type CompanyOfferPreview = components["schemas"]["CompanyOfferPreviewDTO"];
export type CompanyIssuancePreview = components["schemas"]["CompanyIssuancePreviewDTO"];
export type CompanyBuybackPreview = components["schemas"]["CompanyBuybackPreviewDTO"];
export type CompanyDebt = components["schemas"]["CompanyDebtDTO"];
export type CompanyDebtMaturity = components["schemas"]["CompanyDebtMaturityDTO"];
export type CompanyDebtPreview = components["schemas"]["CompanyDebtPreviewDTO"];
export type CompanyDebentureRequest = components["schemas"]["CompanyDebentureRequest"];
export type DebentureMarket = components["schemas"]["DebentureMarketDTO"];
export type DebentureClaim = components["schemas"]["DebentureClaimDTO"];

// Gestoras
export type FundAccount = components["schemas"]["FundAccountDTO"];
export type FundIdentity = components["schemas"]["FundIdentityDTO-Output"];
export type FundPreparationKind = components["schemas"]["FundPreparationKind"];
export type FundPreparationRequest = components["schemas"]["FundPreparationRequest"];
export type BankIdentity = components["schemas"]["BankIdentityDTO-Output"];
export type CompanyIdentity = components["schemas"]["CompanyIdentityDTO-Output"];
export type VenturePreparationRequest = components["schemas"]["VenturePreparationRequest"];
export type VentureKind = components["schemas"]["VentureKind"];
export type FundSummary = components["schemas"]["FundSummaryDTO"];
export type FundRoomItem = components["schemas"]["FundRoomItemDTO"];
export type FundDetails = components["schemas"]["FundDetailsDTO"];
export type ClosedFund = components["schemas"]["ClosedFundDTO"];
export type ClosedFundSummary = components["schemas"]["ClosedFundSummaryDTO"];
export type FundPage = FundDetails | ClosedFund;
export type VentureOffers = components["schemas"]["VentureOffersDTO"];
export type VentureOffersSummary = components["schemas"]["VentureOffersSummaryDTO"];
export type MyVentures = components["schemas"]["MyVenturesDTO"];
export type FundTickerCheck = components["schemas"]["FundTickerCheckDTO"];
export type FundFoundRequest = components["schemas"]["FundFoundRequest"];
export type FundContributionRequest = components["schemas"]["FundContributionRequest"];
export type FundContributionResponse = components["schemas"]["FundContributionResponse"];
export type FundOfferRequest = components["schemas"]["FundOfferRequest"];
export type FundFeesRequest = components["schemas"]["FundFeesRequest"];
export type FundDistributionRequest = components["schemas"]["FundDistributionRequest"];
export type FundIssuanceRequest = components["schemas"]["FundIssuanceRequest"];
export type FundIssuanceSubscriptionRequest = components["schemas"]["FundIssuanceSubscriptionRequest"];
export type FundIssuancePreview = components["schemas"]["FundIssuancePreviewDTO"];
export type FundIssuanceEstimate = components["schemas"]["FundIssuanceEstimateDTO"];
export type FundIssuanceSubscriptionPreview = components["schemas"]["FundIssuanceSubscriptionPreviewDTO"];
export type FundBuybackRequest = components["schemas"]["FundBuybackRequest"];
export type FundAssemblyConveneRequest = components["schemas"]["FundAssemblyConveneRequest"];
export type FundAssemblyVoteRequest = components["schemas"]["FundAssemblyVoteRequest"];
export type FundAssemblyFeeProposalRequest = components["schemas"]["FundAssemblyFeeProposalRequest"];
export type FundAssemblyAgenda = components["schemas"]["FundAssemblyAgenda"];
export type FundComanagerInviteRequest = components["schemas"]["FundComanagerInviteRequest"];
export type FundComanagerShareRequest = components["schemas"]["FundComanagerShareRequest"];
export type FundBuybackPreview = components["schemas"]["FundBuybackPreviewDTO"];
export type FundMonthlyReport = components["schemas"]["FundMonthlyReportDTO"];
export type FundYear = components["schemas"]["FundYearDTO"];
export type FundReturns = components["schemas"]["FundReturnsDTO"];
export type FundDirectedIssuanceRequest = components["schemas"]["FundDirectedIssuanceRequest"];
export type FundDirectedIssuancePreview = components["schemas"]["FundDirectedIssuancePreviewDTO"];
export type FundMergeProposalRequest = components["schemas"]["FundMergeProposalRequest"];
export type FundMergePreview = components["schemas"]["FundMergePreviewDTO"];
export type FundRiskType = components["schemas"]["FundRiskType"];
export type FundRiskTypeRequest = components["schemas"]["FundRiskTypeRequest"];
export type FundLeverage = components["schemas"]["FundLeverageDTO"];
export type FundLeverageRules = components["schemas"]["FundLeverageRulesDTO"];

// Portfolio
export type Position = components["schemas"]["PositionDTO"];
export type PositionLendingRequest = components["schemas"]["PositionLendingRequestDTO"];
export type PortfolioHistoryPoint = components["schemas"]["PortfolioHistoryPointDTO"];
export type FixedIncomePosition = components["schemas"]["FixedIncomePositionDTO"];
export type PortfolioState = components["schemas"]["PortfolioDTO"];
export type HeldTickers = components["schemas"]["HeldTickersDTO"];
export type PortfolioDividends = components["schemas"]["PortfolioDividendsDTO"];
export type DividendBucket = PortfolioDividends["monthly"][number];
export type AssetCorporateEvents = components["schemas"]["AssetCorporateEventsDTO"];
export type AssetCorporateEvent = AssetCorporateEvents["events"][number];

// Fixed Income
export type RateIndex = components["schemas"]["RateIndexType"];
export type FixedIncomeOffer = components["schemas"]["FixedIncomeOfferDTO"];
export type FixedIncomeListing = components["schemas"]["FixedIncomeListingDTO"];
export type FixedIncomeQuote = components["schemas"]["FixedIncomeQuoteDTO"];
export type FixedIncomeRedemption = components["schemas"]["FixedIncomeRedemptionDTO"];
export type BuyFixedIncomeRequest = components["schemas"]["BuyFixedIncomeRequest"];
export type FixedIncomeRedemptionQuote = components["schemas"]["FixedIncomeRedemptionQuoteDTO"];
export type RedeemFixedIncomeRequest = components["schemas"]["RedeemFixedIncomeRequest"];

// Treasury
export type TreasuryCatalog = components["schemas"]["TreasuryCatalogDTO"];
export type TreasuryTitle = TreasuryCatalog["titles"][number];
export type TreasuryThermometer = NonNullable<TreasuryCatalog["thermometer"]>;
export type TreasuryHistoryPoint = components["schemas"]["TreasuryHistoryPointDTO"];
export type TreasuryPosition = components["schemas"]["TreasuryPositionDTO"];
export type TreasurySaleQuote = components["schemas"]["TreasurySaleQuoteDTO"];
export type DebentureOffer = components["schemas"]["DebentureOfferDTO"];
export type DebentureHolding = components["schemas"]["DebentureHoldingDTO"];
export type DebentureQuote = components["schemas"]["DebentureQuoteDTO"];
export type DebentureSalePreview = components["schemas"]["DebentureSalePreviewDTO"];
export type DebentureAmountRequest = components["schemas"]["DebentureAmountRequest"];
export type DebentureSaleRequest = components["schemas"]["DebentureSaleRequest"];
export type StockGrade = components["schemas"]["StockGradeDTO"];
export type SellTreasuryRequest = components["schemas"]["SellTreasuryRequest"];
export type TreasuryCover = components["schemas"]["TreasuryCoverDTO"];

// Economic
export type EconomicIndicators = components["schemas"]["EconomicIndicatorsDTO"];
export type EconomyPanel = components["schemas"]["EconomyPanelDTO"];
export type EconomyEffect = NonNullable<EconomyPanel["effects"]>[number];
export type EconomyLinkEffect = NonNullable<EconomyPanel["links"]>[number];

// Data center
export type SeriesCoverage = components["schemas"]["SeriesCoverageDTO"];
export type AssetClass = components["schemas"]["AssetClass"];
export type AssetOrigin = components["schemas"]["AssetOrigin"];
export type Sector = components["schemas"]["SectorDTO"];
export type StockSegment = components["schemas"]["StockSegmentDTO"];
export type StockSuggestion = components["schemas"]["StockSuggestionDTO"];
export type StateOwnedStock = components["schemas"]["StateOwnedStockDTO"];
export type StateOwnedStockRequest = components["schemas"]["StateOwnedStockRequest"];
export type TickerSuggestion = components["schemas"]["TickerSuggestionDTO"];
export type ImportResult = components["schemas"]["ImportResultDTO"];
export type BatchImportItem = components["schemas"]["BatchImportItemDTO"];
export type ImportBatchRequest = components["schemas"]["ImportYFinanceBatchRequest"];
export type ImportSettings = components["schemas"]["ImportSettingsDTO-Output"];
export type PriceCorrectionResult = components["schemas"]["PriceCorrectionResultDTO"];
export type ReplacedGenerated = components["schemas"]["ReplacedGeneratedDTO"];

// Futuro gerado
export type FutureParams = components["schemas"]["FutureParamsDTO"];
export type GeneratedFuture = components["schemas"]["GeneratedFutureDTO"];
export type FuturePreview = components["schemas"]["FuturePreviewDTO"];
export type FuturePreviewRequest = components["schemas"]["FuturePreviewRequest"];

// User
export type User = components["schemas"]["UserDTO"];
export type Session = components["schemas"]["SessionDTO"];
export type UserRegisterRequest = components["schemas"]["UserRegisterRequest"];
export type UserClaimRequest = components["schemas"]["UserClaimRequest"];

// Statistics
export type SeriesPoint = components["schemas"]["SeriesPointDTO"];
export type OverviewReport = components["schemas"]["OverviewReportDTO"];
export type StatisticsNextUpdate = components["schemas"]["StatisticsNextUpdateDTO"];
export type Highlights = components["schemas"]["HighlightsDTO"];
// Toda linha de jogador de qualquer aba traz quem é e em que simulação
type Score = NonNullable<OverviewReport["players"][number]["score"]>;
export type ScoreAxis = Score["axes"][number]["axis"];
export type ScoreMetric = Score["axes"][number]["metrics"][number]["metric"];
export type PlayerRef = Pick<
  OverviewReport["players"][number],
  "player_nickname" | "color" | "simulation_id" | "simulation_name" | "team" | "is_bot"
>;
export type ReturnsReport = components["schemas"]["ReturnsReportDTO"];
export type RiskReport = components["schemas"]["RiskReportDTO"];
export type ScoreHistoryReport = components["schemas"]["ScoreHistoryReportDTO"];
export type CompositionReport = components["schemas"]["CompositionReportDTO"];
export type OperationsReport = components["schemas"]["OperationsReportDTO"];
export type Player = OverviewReport["players"][number];
export type Team = OverviewReport["teams"][number];
export type ReturnsPlayer = ReturnsReport["players"][number];
export type ReturnSources = ReturnsPlayer["return_sources"];
export type RiskPlayer = RiskReport["players"][number];
export type CompositionPlayer = CompositionReport["players"][number];
export type OperationsPlayer = OperationsReport["players"][number];

// Correlation
export type CorrelationAssets = components["schemas"]["CorrelationAssetsDTO"];
export type CorrelationMatrix = components["schemas"]["CorrelationMatrixDTO"];
export type CorrelationCell = CorrelationMatrix["rows"][number][number];
type CorrelationQuery = operations["get_correlation_api_correlation_get"]["parameters"]["query"];
export type CorrelationWindow = NonNullable<CorrelationQuery["window"]>;

// Orders
export type Order = components["schemas"]["OrderDTO"];

// Configurações do jogador: notificações e o que ele deixou ligado no gráfico das ações
export type UserSettings = components["schemas"]["SettingsResponse"];

// Notificações: o registro de tipos (seções, manchetes e avisos) e a escolha do jogador
export type NotificationSettings = UserSettings["notifications"];
export type NotificationCatalog = components["schemas"]["NotificationCatalogResponse"];
export type NewsTypeInfo = NotificationCatalog["news"][number];
export type NewsSection = components["schemas"]["NewsSection"];
export type NewsType = components["schemas"]["NewsType"];
export type NewsLevel = components["schemas"]["NewsLevel"];
export type NewsPosition = components["schemas"]["NewsPosition"];
export type ToastType = components["schemas"]["ToastType"];

// Jornal da partida
export type News = components["schemas"]["NewsDTO"];

// Pendências da partida: o que pede ação do jogador até a condição acabar
export type Pending = components["schemas"]["PendingDTO"];
export type PendingType = components["schemas"]["PendingType"];

// Indicadores técnicos
export type IndicatorSettings = components["schemas"]["IndicatorSettingsDTO-Output"];
export type IndicatorParams = components["schemas"]["IndicatorParamsDTO-Output"];
export type IndicatorKey = IndicatorSettings["visible"][number];
export type MovingAverage = IndicatorParams["averages"][number];
export type IndicatorsRequest = components["schemas"]["IndicatorsRequestDTO-Input"];
export type TechnicalIndicators = components["schemas"]["TechnicalIndicatorsDTO"];
export type TechnicalSummary = TechnicalIndicators["summary"];
export type TechnicalReading = TechnicalSummary["readings"][number];
export type IndicatorPoint = components["schemas"]["IndicatorPointDTO"];

// Desenhos do gráfico em tela cheia e série do Ibovespa
export type ChartDrawings = components["schemas"]["ChartDrawingsDTO-Output"];
export type ChartDrawing = ChartDrawings["drawings"][number];
export type DrawingKind = ChartDrawing["kind"];
export type IbovespaPoint = components["schemas"]["IbovespaPointDTO"];

// Padrões de vela
export type CandlePatterns = components["schemas"]["CandlePatternsDTO"];
export type CandlePattern = CandlePatterns["patterns"][number];
export type CandlePatternCode = CandlePattern["code"];
export type PatternStats = components["schemas"]["PatternStatsDTO"];

// Desafio da vela do lobby
export type CandleChallengeView = components["schemas"]["CandleChallengeViewDTO"];
export type CandleChallengeState = CandleChallengeView["state"];
export type ChallengeDirection = components["schemas"]["AnswerChallengeRequest"]["direction"];
export type ChallengePlayer = CandleChallengeState["players"][number];
export type ChallengeMark = NonNullable<ChallengePlayer["marks"][number]>;
export type ChallengeBar = components["schemas"]["CandleBarDTO"];
export type ChallengeReveal = NonNullable<CandleChallengeState["reveal"]>;

// Pastas do app no computador do host (config.toml e logs)
export type AppFolders = components["schemas"]["AppFoldersResponse"];
export type AppFolderTarget = keyof AppFolders;

// Modo debug: definido no boot do servidor, só leitura
export type DebugMode = components["schemas"]["SettingsResponse"]["debug"];

// Console do modo debug
export type DebugCommands = components["schemas"]["DebugCommandsDTO"];
export type DebugCommand = DebugCommands["commands"][number];
export type DebugChoice = NonNullable<DebugCommand["arguments"][number]["choices"]>[number];
export type DebugCommandResult = components["schemas"]["DebugCommandResultDTO"];

// Painel de desempenho
export type MetricsData = components["schemas"]["MetricsResponse"];
export type MetricItem = components["schemas"]["MetricItem"];
export type TrafficItem = components["schemas"]["TrafficItem"];
export type EngineProfileStatus = components["schemas"]["EngineProfileStatus"];
export type EngineProfileSaved = components["schemas"]["EngineProfileSaved"];
export type RouteProfilesData = components["schemas"]["RouteProfilesResponse"];

// Simulation
export type SimulationState = Partial<components["schemas"]["SimulationStateResponse"]>;
export type SimulationData = components["schemas"]["SimulationDTO"];
export type CreateSimulationRequest = components["schemas"]["CreateSimulationRequest"];
export type SimulationSettingsData = components["schemas"]["SimulationSettingsDTO"];
// A chave de um tipo de imprevisto
export type LifeEventKey = SimulationSettingsData["life_events"][number]["key"];
// O efeito de um tipo de imprevisto no caixa
export type LifeEventEffect = SimulationSettingsData["life_events"][number]["effect"];
// A família de um tipo de imprevisto (despesas, renda e emprego, eventos bons) e o nível de frequência dela
export type LifeEventFamily = SimulationSettingsData["life_events"][number]["family"];
export type LifeFrequency = SimulationSettingsData["life_frequencies"]["expenses"];
export type SetSpeedResponse = components["schemas"]["SetSpeedResponse"];
export type UpdateSettingsRequest = components["schemas"]["UpdateSettingsRequest"];
export type SimulationSettings = components["schemas"]["SimulationSettingsResponse"];
// Jogador da sala com a cor (chave da paleta) que o servidor deu a ele
export type RoomPlayer = components["schemas"]["PlayerNickname"];
export type Role = components["schemas"]["Role"];
export type Permission = components["schemas"]["Permission"];
// Bots: a estratégia que o jogador-robô joga, como a sala e o ranking o mostram
export type RoomBotRequest = components["schemas"]["RoomBotRequest"];
export type RoomBotsRequest = components["schemas"]["RoomBotsRequest"];
export type BotReport = components["schemas"]["BotReportDTO"];
export type BotParam = BotReport["params"][number];
// O que o jogador está fazendo na sala (a tela em que está, ou fora da aba do jogo)
export type PlayerActivity = components["schemas"]["PlayerActivity"];
export type SimulationInfo = components["schemas"]["SimulationStatusResponse"];
export type SimulationListItem = components["schemas"]["SavedSimulationDTO"];
export type Changelog = components["schemas"]["ChangelogResponse"];
export type ReleaseNotes = components["schemas"]["ReleaseNotesDTO"];
// Presets de partida
export type Preset = components["schemas"]["PresetDTO"];
export type AppliedPreset = components["schemas"]["AppliedPresetDTO"];
export type PresetLoadResponse = components["schemas"]["PresetLoadResponse"];
export type PresetRuleGroup = components["schemas"]["PresetRuleGroup"];
export type SavePresetRequest = components["schemas"]["SavePresetRequest"];
export type PriceImpactPreview = components["schemas"]["PriceImpactPreviewDTO"];
export type VictoryCriterion = components["schemas"]["VictoryCriterion"];
export type GameType = components["schemas"]["GameType"];
export type ComputerDifficulty = components["schemas"]["ComputerDifficulty"];
export type TunnelStatus = components["schemas"]["TunnelStatusDTO"];
export type GoalProgress = components["schemas"]["GoalProgressDTO"];
export type GoalRunner = GoalProgress["players"][number];
export type PlayerGrouping = components["schemas"]["PlayerGrouping"];
export type TeamNaming = components["schemas"]["TeamNaming"];
// Vida e profissão: salário igual para todos ou uma profissão por jogador
export type SalaryMode = components["schemas"]["SalaryMode"];
export type Profession = components["schemas"]["Profession"];
export type JoinMatchRequest = components["schemas"]["JoinMatchRequest"];
// O caixa com que o Herdeiro entra na sala
export type HeirCapital = components["schemas"]["HeirCapitalDTO"];
export type IncomeLoss = components["schemas"]["IncomeLoss"];

// Governo & Política
export type ElectionPanel = components["schemas"]["ElectionPanelDTO"];
export type ElectionPhase = components["schemas"]["ElectionPhase"];
export type ElectionParty = ElectionPanel["parties"][number];
export type Region = components["schemas"]["Region"];
export type PoliticalCapital = components["schemas"]["PoliticalCapitalDTO"];
export type ElectionRound = components["schemas"]["RoundResultDTO"];
export type PartyCandidate = components["schemas"]["PartyCandidateDTO"];
export type FoundPartyRequest = components["schemas"]["FoundPartyRequest"];
export type VoterGroup = components["schemas"]["VoterGroup"];
export type VoterValue = components["schemas"]["VoterValue"];
export type VoterGroupInfo = ElectionPanel["groups"][number];
export type ElectionPoll = ElectionPanel["polls"][number];
export type ElectorateRow = ElectionPanel["electorate"][number];
export type ElectionMap = components["schemas"]["MapPanelDTO"];
export type MapPlace = ElectionMap["places"][number];
export type MapParty = ElectionMap["parties"][number];
export type ElectionTimeline = components["schemas"]["MapTimelineDTO"];
export type TimelinePoint = ElectionTimeline["points"][number];
export type TimelineYear = ElectionTimeline["years"][number];
export type TimelineMilestone = ElectionTimeline["milestones"][number];
export type JoinPartyRequest = components["schemas"]["JoinPartyRequest"];
export type ContributionRequest = components["schemas"]["ContributionRequest"];
export type GuidanceRequest = components["schemas"]["GuidanceRequest"];
export type GuidanceRuleRequest = components["schemas"]["GuidanceRuleRequest"];
export type ExpelRequest = components["schemas"]["ExpelRequest"];
export type TicketRequest = components["schemas"]["TicketRequest"];
export type ViceAnswerRequest = components["schemas"]["ViceAnswerRequest"];
export type ViceInviteRequest = components["schemas"]["ViceInviteRequest"];
export type PreparationViceAnswer = components["schemas"]["PreparationViceAnswerRequest"];
export type FundComanagerPreparationRequest = components["schemas"]["FundComanagerPreparationRequest"];
export type FundComanagerAnswer = components["schemas"]["FundComanagerAnswerRequest"];
export type PartyIdentity = components["schemas"]["PartyIdentityDTO"];
export type Preparations = components["schemas"]["PreparationsDTO"];
export type PlayerPreparation = components["schemas"]["PlayerPreparationDTO"];
export type PreparationRequest = components["schemas"]["PreparationRequest"];
export type MyPreparation = components["schemas"]["MyPreparationDTO"];
export type PreparationFederationOffer = components["schemas"]["FederationOfferRequest"];
export type PreparationFederationAnswer = components["schemas"]["FederationAnswerRequest"];
export type PartyContribution = components["schemas"]["PartyContributionDTO-Output"];
export type DonationRequest = components["schemas"]["DonationRequest"];
export type RunoffRace = NonNullable<ElectionPanel["runoff_race"]>;
export type RunoffTransfer = RunoffRace["transfers"][number];
export type EndorsementRequest = components["schemas"]["EndorsementRequest"];
export type RunoffContributionRequest = components["schemas"]["RunoffContributionRequest"];
export type GovernmentPanel = components["schemas"]["GovernmentPanelDTO"];
export type GovernmentStatus = components["schemas"]["GovernmentStatusDTO"];
export type GovernmentMeasure = components["schemas"]["MeasureDTO"];
export type GovernmentNotice = components["schemas"]["GovernmentUpdateEventDTO"];
export type MeasureKind = components["schemas"]["MeasureKind"];
export type ProposeMeasureRequest = components["schemas"]["ProposeMeasureRequest"];
export type MeasurePreview = components["schemas"]["MeasurePreviewDTO"];
export type GovernmentApproval = NonNullable<GovernmentPanel["approval"]>;
export type Presidency = NonNullable<GovernmentPanel["presidency"]>;
export type CongressBase = components["schemas"]["CongressBaseDTO"];
export type Federation = components["schemas"]["FederationDTO"];
export type FederationProposal = components["schemas"]["FederationProposalDTO"];
export type FederationPreview = components["schemas"]["FederationPreviewDTO"];
export type FederationRejection = components["schemas"]["FederationRejectionDTO"];
export type ProposeFederationRequest = components["schemas"]["ProposeFederationRequest"];
export type AnswerFederationRequest = components["schemas"]["AnswerFederationRequest"];
export type PreviewFederationRequest = components["schemas"]["PreviewFederationRequest"];
export type BaseDeal = components["schemas"]["DealDTO"];
export type BaseBloc = components["schemas"]["BaseBlocDTO"];
export type DealPreview = components["schemas"]["DealPreviewDTO"];
export type ProposeDealRequest = components["schemas"]["ProposeDealRequest"];
export type Ministry = components["schemas"]["Ministry"];
export type AnswerDealRequest = components["schemas"]["AnswerDealRequest"];
export type Budget = components["schemas"]["BudgetDTO"];
export type BudgetMonth = components["schemas"]["BudgetMonthDTO"];
export type BudgetEffect = components["schemas"]["BudgetEffectDTO"];
export type SpendingRow = GovernmentPanel["spending"]["rows"][number];
export type GovernmentMonetary = NonNullable<GovernmentPanel["monetary"]>;
export type SelicRequest = components["schemas"]["SelicRequest"];
export type InflationEffect = NonNullable<MeasurePreview["inflation"]>;
export type GroupReaction = MeasurePreview["reactions"][number];
export type EffectPhase = components["schemas"]["EffectPhase"];
export type InitialAccount = components["schemas"]["InitialAccount"];
export type SelicControl = components["schemas"]["SelicControl"];
export type GovernmentIntensity = components["schemas"]["GovernmentIntensity"];
export type InitialAccountPreview = components["schemas"]["InitialAccountDTO"];
export type StateCompaniesPanel = components["schemas"]["StateCompaniesPanelDTO"];
export type StateRules = StateCompaniesPanel["rules"];
export type StateCompany = StateCompaniesPanel["companies"][number];
export type StateOffer = StateCompaniesPanel["offers"][number];
export type StateMovement = StateCompaniesPanel["movements"][number];
export type StateOrderRequest = components["schemas"]["StateOrderRequest"];
export type StateOrderPreview = components["schemas"]["StateOrderPreviewDTO"];
export type StateFoundingPreview = components["schemas"]["StateFoundingPreviewDTO"];
export type SovereignFundPanel = components["schemas"]["SovereignFundPanelDTO"];
export type SovereignPosition = SovereignFundPanel["positions"][number];
export type SovereignContributionPreview = components["schemas"]["SovereignContributionPreviewDTO"];
export type FoundStateCompanyRequest = components["schemas"]["FoundStateCompanyRequest"];
export type StateReservationRequest = components["schemas"]["StateReservationRequest"];
export type StateLever = components["schemas"]["StateLever"];
export type StateControl = components["schemas"]["StateControl"];
export type StateCompanySize = components["schemas"]["StateCompanySize"];
export type StateCompanyDetail = components["schemas"]["StateCompanyDetailDTO"];
export type StateCompanyYear = components["schemas"]["StateCompanyYearDTO"];
export type StateCompanyMonth = StateCompanyYear["months"][number];
export type StatePricePoint = components["schemas"]["StatePricePointDTO"];
export type StateCompanyHolders = NonNullable<StateCompanyDetail["holders"]>;
export type DividendPolicy = components["schemas"]["DividendPolicy"];
export type CampaignPanel = components["schemas"]["CampaignPanelDTO"];
export type CampaignActionKind = components["schemas"]["CampaignActionKind"];
export type CampaignAction = CampaignPanel["actions"][number];
export type CampaignTarget = CampaignAction["targets"][number];
export type CampaignBand = CampaignTarget["bands"][number];
export type CampaignEntry = CampaignPanel["recent"][number];
export type CampaignEntryKind = components["schemas"]["CampaignEntryKind"];
export type CampaignHistory = components["schemas"]["CampaignHistoryDTO"];
export type CampaignRoll = components["schemas"]["CampaignRollDTO"];
export type CampaignActionRequest = components["schemas"]["CampaignActionRequest"];
export type DiceBand = components["schemas"]["DiceBand"];
export type PromisesPanel = components["schemas"]["PromisesPanelDTO"];
export type PromisesPreview = components["schemas"]["PromisesPreviewDTO"];
export type PromisesRequest = components["schemas"]["PromisesRequest"];
export type PromiseRequest = components["schemas"]["PromiseRequest"];
export type PromiseState = components["schemas"]["PromiseState"];
export type CampaignPromise = components["schemas"]["PromiseDTO"];
export type PromiseBalance = components["schemas"]["BalanceDTO"];
export type TermPromises = components["schemas"]["TermPromisesDTO"];

// Vida e profissão
export type LifeStatus = components["schemas"]["LifeStatusDTO"];
export type ProfessionPage = components["schemas"]["ProfessionPageDTO"];
export type IncomeSeries = ProfessionPage["series"][number];
export type ProfessionMechanic = ProfessionPage["mechanic"];
export type HousePick = components["schemas"]["HousePickDTO"];
export type OvertimeRequest = components["schemas"]["OvertimeRequest"];
export type ExchangeLockRequest = components["schemas"]["ExchangeLockRequest"];
export type ExportMixRequest = components["schemas"]["ExportMixRequest"];
export type ReinvestShareRequest = components["schemas"]["ReinvestShareRequest"];
export type CapitalSaleRequest = components["schemas"]["CapitalSaleRequest"];
export type PensionAmountRequest = components["schemas"]["PensionAmountRequest"];
export type FreelancerPriceRequest = components["schemas"]["FreelancerPriceRequest"];
export type MechanicStatus = components["schemas"]["MechanicStatus"];
export type EnrollStepRequest = components["schemas"]["EnrollStepRequest"];
export type BuyPropertyRequest = components["schemas"]["BuyPropertyRequest"];
export type SellPropertyRequest = components["schemas"]["SellPropertyRequest"];
export type SwitchSectorRequest = components["schemas"]["SwitchSectorRequest"];
export type LifeHistoryPage = components["schemas"]["LifeHistoryPageDTO"];
export type LifeHistoryRow = LifeHistoryPage["items"][number];
export type LifeHistoryCategory = components["schemas"]["LifeHistoryCategory"];
export type LifeHistorySort = components["schemas"]["LifeHistorySort"];
export type LifeHistoryKind = LifeHistoryRow["kind"];

// Extrato de caixa
export type StatementPage = components["schemas"]["StatementPageDTO"];
export type StatementRow = StatementPage["items"][number];
export type StatementSummary = components["schemas"]["StatementSummaryDTO"];
export type StatementFacets = components["schemas"]["StatementFacetsDTO"];
export type StatementDirection = components["schemas"]["StatementDirection"];
export type CashflowEventType = components["schemas"]["CashflowEventType"];

// Conquistas
export type Achievement = components["schemas"]["AchievementDTO"];
export type AchievementCode = components["schemas"]["AchievementCode"];
export type AchievementCategory = components["schemas"]["AchievementCategory"];
export type AchievementIconName = components["schemas"]["AchievementIcon"];

// Crédito
export type CreditOverview = components["schemas"]["CreditOverviewDTO"];
export type CreditGrade = components["schemas"]["CreditGrade"];
export type CreditLoan = CreditOverview["loans"][number];
export type CreditRating = CreditOverview["rating"];
export type CreditLadderTier = CreditRating["ladder"][number];
export type CreditSuggestion = CreditOverview["suggestions"][number];
export type LoanQuote = components["schemas"]["LoanQuoteDTO"];
export type PayrollQuote = components["schemas"]["PayrollQuoteDTO"];
export type PayrollLoan = CreditOverview["payroll_loans"][number];
export type PrepaymentPreview = components["schemas"]["PrepaymentPreviewDTO"];
export type PrepaymentMode = components["schemas"]["PrepaymentMode"];
export type ContractLoanRequest = components["schemas"]["ContractLoanRequestDTO"];
export type PrepayLoanRequest = components["schemas"]["PrepayLoanRequestDTO"];

// Backtest
export type BacktestConfigRequest = components["schemas"]["BacktestConfigDTO-Input"];
export type BacktestParticipant = components["schemas"]["BacktestParticipantDTO-Output"];
export type BacktestPriceImpact = components["schemas"]["BacktestPriceImpact"];
export type BacktestSetup = components["schemas"]["BacktestSetupDTO"];
export type BacktestCoverage = components["schemas"]["BacktestCoverageDTO"];
export type BacktestStatus = components["schemas"]["BacktestStatusDTO"];
export type BacktestProgress = NonNullable<BacktestStatus["progress"]>;
export type BacktestProgressEvent = components["schemas"]["BacktestProgressEventDTO"];
export type BacktestPoint = components["schemas"]["BacktestPointDTO"];
export type BacktestFailure = components["schemas"]["BacktestFailureDTO"];
export type BacktestResult = components["schemas"]["BacktestResultDTO"];
export type BacktestStopped = components["schemas"]["BacktestStoppedDTO"];

// Muitos futuros
export type MonteCarloConfigRequest = components["schemas"]["MonteCarloConfigDTO-Input"];
export type MonteCarloSetup = components["schemas"]["MonteCarloSetupDTO"];
export type MonteCarloStatus = components["schemas"]["MonteCarloStatusDTO"];
export type MonteCarloProgress = components["schemas"]["MonteCarloProgressDTO"];
export type MonteCarloRun = components["schemas"]["MonteCarloRunDTO"];
export type MonteCarloSummary = MonteCarloRun["summary"][number];

// Estratégias
export type StrategyInfo = components["schemas"]["StrategyInfoDTO"];
export type StrategyParam = StrategyInfo["params"][number];
export type StrategyPreset = StrategyInfo["presets"][number];
export type StrategyPresetLevel = StrategyPreset["level"];
export type StrategyParamValue = components["schemas"]["StrategyParamValue"];
export type AssetTarget = components["schemas"]["AssetTargetDTO"];
export type BotTicker = components["schemas"]["BotTickerDTO"];
export type StrategyGroup = components["schemas"]["StrategyGroup"];
export type StrategyAction = components["schemas"]["StrategyAction"];
export type StrategyOrderStatus = components["schemas"]["StrategyOrderStatus"];
export type MyStrategy = components["schemas"]["MyStrategyDTO"];
export type StrategyPanel = NonNullable<MyStrategy["panel"]>;
export type StrategyError = NonNullable<MyStrategy["error"]>;
export type SetStrategyRequest = components["schemas"]["SetStrategyRequestDTO"];
export type SavedStrategyParams =
  operations["get_strategy_params_api_settings_strategy_params_get"]["responses"]["200"]["content"]["application/json"];
export type StrategySignal = components["schemas"]["SignalDTO"];
export type StrategyViewKind = components["schemas"]["StrategyView"];
export type StrategyViewData = components["schemas"]["StrategyViewDTO"];
export type StrategyRanking = NonNullable<StrategyViewData["ranking"]>;
export type StrategyAllocation = NonNullable<StrategyViewData["allocation"]>;
export type StrategyThermometer = NonNullable<StrategyViewData["thermometer"]>;
export type StrategyLogPage = components["schemas"]["StrategyLogPageDTO"];
export type StrategyLogRow = StrategyLogPage["items"][number];
export type StrategyLogKind = components["schemas"]["StrategyLogKind"];
export type StrategyLogFilter = "all" | "orders" | "modes";

// Retrospectivas do ano
export type Summary = components["schemas"]["SummaryDTO"];
export type YearReview = components["schemas"]["YearReviewDTO"];

// Opções e contratos futuros
export type OptionKind = components["schemas"]["OptionKind"];
export type FutureContract = components["schemas"]["FutureContract"];
export type OptionSeriesPage = components["schemas"]["OptionSeriesPageDTO"];
export type OptionPreview = components["schemas"]["OptionPreviewDTO"];
export type OptionOrderRequest = components["schemas"]["OptionOrderDTO-Input"];
export type FutureContractsPage = components["schemas"]["FutureContractsPageDTO"];
export type FutureContractPreview = components["schemas"]["FutureContractPreviewDTO"];
export type FutureContractOrderRequest = components["schemas"]["FutureContractOrderDTO-Input"];
export type DerivativePositions = components["schemas"]["DerivativePositionsDTO"];
export type ClosedDerivative = components["schemas"]["ClosedDerivativeDTO"];
export type DerivativeCall = components["schemas"]["DerivativeCallDTO"];
