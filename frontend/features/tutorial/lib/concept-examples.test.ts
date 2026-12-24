import { describe, expect, it } from "vitest";
import {
  RETURN_SOURCES_TIMELINE,
  MATCH_SCORE_TIMELINE,
  PORTFOLIO_TURNOVER_TIMELINE,
  SHARPE_SORTINO_TIMELINE,
  PORTFOLIO_RETURNS_TIMELINE,
  BANK_TIMELINE,
  BROKER_TIMELINE,
  CAPITAL_TIMELINE,
  CLT_TIMELINE,
  LIFE_RISKS_TIMELINE,
  PROFESSION_INCOME_TIMELINE,
  SECTOR_TIMELINE,
  FIRST_JOB_TIMELINE,
  LOCKED_DOLLAR_TIMELINE,
  PENSION_TIMELINE,
  BACKTEST_FUTURES_TIMELINE,
  RETURN_ON_CONTRIBUTIONS_TIMELINE,
  TURNOVER_IMPACT_TIMELINE,
  backtestFuturesExample,
  beatShare,
  contributionsExample,
  impactCostExample,
  RENTAL_TIMELINE,
  SERVICE_PRICE_TIMELINE,
  WELFARE_TIMELINE,
  firstJobExample,
  lockedDollarExample,
  pensionExample,
  rentalExample,
  servicePriceExample,
  welfareExample,
  bankEmployeeExample,
  brokerRoomExample,
  cltRegimeExample,
  companyCapitalExample,
  lifeCash,
  lifeRisksExample,
  professionIncomeExample,
  sectorCareerExample,
  CALL_MOVE,
  CUT_CLOSES,
  CUT_EXAMPLE,
  CUT_LOCKED,
  CUT_SHORT_CLOSES,
  CUT_TIMELINE,
  LEVERAGE_EXAMPLE,
  LEVERAGE_MARKS,
  LEVERAGE_PATH,
  LEVERAGE_TIMELINE,
  TRIO_AGAINST,
  TRIO_EXITS,
  TRIO_TIMELINE,
  leverageLadder,
  leverageState,
  leveragedMove,
  marginCallPrice,
  marginPosition,
  shortCallPrice,
  shortPosition,
  trioCosts,
  trioMoney,
  zeroDrop,
  gradeFor,
  LONG_PERIOD,
  ORDER_BOOK_EXAMPLE,
  ORDER_TIMELINE,
  orderTypesExample,
  pearson,
  ratingExample,
  RETURNS,
  SHORT_PERIOD,
  simpleAverage,
  COMPOUND_TIMELINE,
  compoundYear,
  growth,
  RISK_RETURNS,
  diversifiedResult,
  realReturn,
  moneyAfter,
  priceAfter,
  unitsAfter,
  cdbValue,
  DIVERSIFICATION_TIMELINE,
  DIVERSIFIED,
  DIVERSIFIED_PILES,
  fundFee,
  GOAL,
  GOAL_TIMELINE,
  goalPace,
  LIQUIDITY,
  LIQUIDITY_TIMELINE,
  lockedAdvantage,
  monthsToGoal,
  OPTIONS,
  OPTIONS_TIMELINE,
  optionValue,
  overdraftCost,
  overdraftMonthlyRate,
  shortLoanCost,
  lateFee,
  lateInterest,
  LATE_TIMELINE,
  LOAN_ANNUAL_RATE,
  LOAN_RATE,
  LOAN_RATE_TIMELINE,
  OVERDRAFT_EXTRA,
  payrollExample,
  PAYROLL_TIMELINE,
  priceSchedule,
  pilesTotal,
  REAL,
  REAL_TIMELINE,
  RISK_TIMELINE,
  markToMarketExample,
  approvalLoss,
  PREMIUM_APPROVAL_WEIGHTS,
  TREASURY_BASES,
  TREASURY_TIMELINE,
  treasuryPremium,
  DOLLAR_EXIT_VALUES,
  DOLLAR_TIMELINE,
  dollarAccountExample,
  dollarExit,
  dollarOutcome,
  ipcaAt,
  ipcaPlusRate,
  MARK_COVER,
  MARK_TIMELINE,
  MARK_TO_MARKET,
  markCoverLoss,
  markToMarketAt,
  selicAt,
  todayFixedRate,
  TREASURY_BONDS_TIMELINE,
  treasuryEquivalents,
  AVERAGE_LOTS,
  AVERAGE_SALE,
  AVERAGE_TIMELINE,
  averagePrice,
  barAt,
  DIVIDEND_EXAMPLE,
  DIVIDEND_PRICES,
  DIVIDEND_TIMELINE,
  exitPrice,
  FIB_BOTTOM,
  FIB_FAILURE,
  FIB_PULLBACK,
  FIB_RISE,
  FIB_TIMELINE,
  PATTERN_FALL,
  PATTERN_NEXT,
  PATTERN_RISE,
  PATTERN_TIMELINE,
  retracement,
  STOP_CANDLES,
  STOP_CHOICE_SESSIONS,
  STOP_CHOICE_TIMELINE,
  STOP_EXAMPLE,
  STOP_PATH,
  STOP_TIMELINE,
  STOP_TRIGGER_DAY,
  stopChoice,
  stopMarketSale,
  PAIR_PRICES,
  pairOutcome,
  pairVerdict,
  TARGET_ENDINGS,
  TARGET_TIMELINE,
  tradingDayLabels,
  controlQuotas,
  FUND_CONTROL_TIMELINE,
  FUND_FEES_TIMELINE,
  FUND_INCOME_TIMELINE,
  FUND_ISSUANCE_TIMELINE,
  FUND_PREMIUM_TIMELINE,
  fundControlExample,
  fundFeesExample,
  fundIncomeExample,
  fundIssuanceExample,
  fundPremiumExample,
  ECONOMY_TIMELINE,
  EXCHANGE_TIMELINE,
  MEASURES_TIMELINE,
  PUBLIC_DEBT_TIMELINE,
  REAL_RATE_TIMELINE,
  SELIC_TIMELINE,
  debtPocket,
  economyAt,
  economyStocks,
  exchangeAt,
  measuresExample,
  publicDebtExample,
  realRateExample,
  selicExample,
  pollsExample,
  seatOrder,
  voterAffinityShares,
  promisesExample,
  promisesTotals,
  votesPerSeat,
  congressExample,
  amendmentsExample,
  stateCompanyExample,
  sovereignExample,
  SEATS,
  PREPAY_TIMELINE,
  prepayExample,
  TAX_DAYS,
  TAX_TIMELINE,
} from "./concept-examples";
import { BACKTEST_RUN } from "./backtest-futures-runs";
import { findTopic } from "./topics";
import { stageClockAt } from "../stage/fake-fixed-income";

describe("alavancagem", () => {
  it("é a dívida sobre o dinheiro do jogador: 50%, 100% e, depois da queda, 125%", () => {
    expect(leverageState(15_000, 5_000)).toMatchObject({ own: 10_000, ratio: 0.5 });
    expect(leverageState(20_000, 10_000).ratio).toBe(1);
    expect(leverageState(18_000, 10_000)).toMatchObject({ own: 8_000, ratio: 1.25 });
  });

  it("com 100% de dívida, 10% na ação são 20% do jogador", () => {
    const { up, back, down } = LEVERAGE_MARKS;
    const { price } = LEVERAGE_EXAMPLE;

    expect(LEVERAGE_PATH[up] / price - 1).toBeCloseTo(0.1);
    expect(LEVERAGE_PATH[back]).toBe(price);
    expect(LEVERAGE_PATH[down] / price - 1).toBeCloseTo(-0.1);
    expect(leveragedMove(-0.1, 10_000)).toBeCloseTo(-0.2);
  });

  it("a queda que leva tudo é de 67%, 50% ou 33%", () => {
    expect(zeroDrop(5_000)).toBeCloseTo(0.667, 3);
    expect(zeroDrop(10_000)).toBe(0.5);
    expect(zeroDrop(20_000)).toBeCloseTo(0.333, 3);
  });
});

describe("corte de perdas forçado", () => {
  it("na margem, a parte cai de 50% a 28,6% e a chamada vem em R$ 28,57", () => {
    expect(marginPosition(40).share).toBeCloseTo(0.5);
    expect(marginPosition(31).share).toBeCloseTo(0.355, 3);
    expect(marginPosition(28).share).toBeCloseTo(0.286, 3);
    expect(marginCallPrice()).toBeCloseTo(28.57, 2);
    expect(marginPosition(marginCallPrice()).share).toBeCloseTo(0.3);
  });

  it("no descoberto, ficam R$ 6.000 presos e a chamada vem em R$ 46,15", () => {
    expect(CUT_LOCKED).toBe(6_000);
    expect(shortCallPrice()).toBeCloseTo(46.15, 2);
    expect(shortPosition(shortCallPrice()).share).toBeCloseTo(0.3);
  });

  it("a chamada vem com 28,6% de queda na margem e 15,4% de alta no descoberto", () => {
    expect(CALL_MOVE.margin).toBeCloseTo(0.286, 3);
    expect(CALL_MOVE.short).toBeCloseTo(0.154, 3);
  });

  it("sem agir, sobram R$ 700 na margem e R$ 1.280 no descoberto", () => {
    expect(marginPosition(CUT_EXAMPLE.sale).own).toBe(700);
    expect(shortPosition(CUT_EXAMPLE.rebuy).own).toBe(1_280);
  });

  it("só o último fechamento de cada lado cruza a chamada", () => {
    expect(CUT_CLOSES.findIndex((price) => price < marginCallPrice())).toBe(CUT_CLOSES.length - 1);
    expect(CUT_SHORT_CLOSES.findIndex((price) => price > shortCallPrice())).toBe(CUT_SHORT_CLOSES.length - 1);
  });
});

describe("empréstimo, margem ou descoberto", () => {
  it("sem agir, sobram R$ 6.400 no descoberto e R$ 3.800 na margem", () => {
    expect(trioMoney(TRIO_EXITS.short.against)).toBe(6_400);
    expect(trioMoney(TRIO_EXITS.margin.against)).toBe(3_800);
    expect(Math.min(...TRIO_AGAINST.map(trioMoney))).toBe(2_800);
    expect(trioMoney(TRIO_AGAINST.at(-1)!)).toBe(11_000);
  });

  it("cada chamada acontece no primeiro ponto que passa do limite dela", () => {
    expect(TRIO_AGAINST.findIndex((against) => against > CALL_MOVE.short * 100)).toBe(TRIO_EXITS.short.at);
    expect(TRIO_AGAINST.findIndex((against) => against > CALL_MOVE.margin * 100)).toBe(TRIO_EXITS.margin.at);
  });

  it("cobra R$ 898 de parcela, ou R$ 4,17 de juro, ou R$ 2,38 de aluguel por pregão", () => {
    const costs = trioCosts({ marginRate: 0.105, rentalRate: 0.03 });

    expect(Math.round(costs.installment)).toBe(898);
    expect(costs.interest).toBeCloseTo(4.17, 2);
    expect(costs.rent).toBeCloseTo(2.38, 2);
  });
});

describe("ganho e perda na operação alavancada", () => {
  const operation = { price: 38.12, size: 100 };

  it("na margem, a chamada vem a R$ 27,23 com −57%, e a queda de 50% leva tudo", () => {
    const { own, stops } = leverageLadder({ side: "margin", ...operation });
    const [favor, against, call, half, whole] = stops;

    expect(own).toBeCloseTo(1_906);
    expect([favor.result, favor.ofOwn]).toEqual([expect.closeTo(381.2), expect.closeTo(0.2)]);
    expect([against.result, against.ofOwn]).toEqual([expect.closeTo(-381.2), expect.closeTo(-0.2)]);
    expect(call.price).toBeCloseTo(27.23, 2);
    expect(call.ofOwn).toBeCloseTo(-0.571, 3);
    expect(half.ofOwn).toBeCloseTo(-1);
    expect(whole.price).toBeCloseTo(0);
    expect(whole.ofOwn).toBeCloseTo(-2);
  });

  it("no descoberto, a chamada vem a R$ 43,98 com −31%, e a ação em dobro leva o dobro", () => {
    const { stops } = leverageLadder({ side: "short", ...operation });
    const [favor, , call, , whole] = stops;

    expect(favor.price).toBeLessThan(operation.price);
    expect(favor.ofOwn).toBeCloseTo(0.2);
    expect(call.price).toBeCloseTo(43.98, 2);
    expect(call.ofOwn).toBeCloseTo(-0.308, 3);
    expect(whole.price).toBeCloseTo(76.24);
    expect(whole.ofOwn).toBeCloseTo(-2);
  });
});

describe("linhas do tempo das cenas alavancadas", () => {
  it.each([
    ["alavancagem", LEVERAGE_TIMELINE],
    ["corte de perdas", CUT_TIMELINE],
    ["três jeitos", TRIO_TIMELINE],
  ])("%s: um trecho por passo, em ordem e sem se sobrepor", (_, timeline) => {
    expect(timeline.map((beat) => beat.step)).toEqual([0, 1, 2, 3, 4, 5]);
    timeline.forEach((beat, index) => {
      expect(beat.until).toBeGreaterThan(beat.start);
      expect(beat.until).toBeLessThanOrEqual(timeline[index + 1]?.start ?? beat.until);
    });
  });
});

describe("médias móveis", () => {
  it("só existem com a janela completa", () => {
    const closes = [30, 27, 33, 24, 36];

    expect(simpleAverage(closes, SHORT_PERIOD)).toEqual([null, null, 30, 28, 31]);
    expect(simpleAverage(closes, LONG_PERIOD)).toEqual([null, null, null, null, 30]);
  });
});

describe("nota de risco", () => {
  it("soma 30 + 18 + 30 = 78, a nota A", () => {
    const example = ratingExample();

    expect(example.points).toEqual({ leverage: 30, volatility: 18, payments: 30 });
    expect(example.total).toBe(78);
    expect(gradeFor(example.total)).toBe("A");
  });

  it.each([
    [0, "D"],
    [29, "D"],
    [30, "CCC"],
    [69, "BBB"],
    [70, "A"],
    [90, "AAA"],
    [100, "AAA"],
  ])("%i pontos é a nota %s", (total, grade) => {
    expect(gradeFor(total)).toBe(grade);
  });
});

describe("correlação", () => {
  it("o exemplo dá perto de +1, perto de 0 e perto de −1", () => {
    expect(pearson(RETURNS.a, RETURNS.together)).toBeCloseTo(0.97, 2);
    expect(pearson(RETURNS.a, RETURNS.unrelated)).toBeCloseTo(0.01, 2);
    expect(pearson(RETURNS.a, RETURNS.opposite)).toBeCloseTo(-0.95, 2);
  });
});

describe("ordem a mercado e limitada", () => {
  it("a mercado leva a melhor venda e parte da seguinte: preço médio de R$ 12,36 e total de R$ 4.944", () => {
    const { market } = orderTypesExample();

    expect(market.fills).toEqual([
      { price: 12.35, size: 200 },
      { price: 12.37, size: 200 },
    ]);
    expect(market.average).toBeCloseTo(12.36, 4);
    expect(market.total).toBeCloseTo(4944, 4);
  });

  it("a limitada a R$ 12,30 custa R$ 24 a menos, se executar", () => {
    const { limitTotal, saving } = orderTypesExample();

    expect(limitTotal).toBeCloseTo(4920, 4);
    expect(saving).toBeCloseTo(24, 4);
  });

  it("a diferença do livro é de R$ 0,02, e a espera em vão na alta custa R$ 176", () => {
    const { spread, riseGain } = orderTypesExample();

    expect(spread).toBe(0.02);
    expect(riseGain).toBe(176);
  });

  it("a ordem limitada espera abaixo da melhor compra e a melhor venda está acima dela", () => {
    const { queues, limitPrice } = ORDER_BOOK_EXAMPLE;

    expect(limitPrice).toBeLessThan(queues.b1.price);
    expect(queues.s1.price).toBeGreaterThan(queues.b1.price);
  });

  it("a cena tem a abertura do livro e um trecho por passo seguinte", () => {
    expect(ORDER_TIMELINE.map((beat) => [beat.start, beat.step])).toEqual([
      [0, 0],
      [9.5, 1],
      [22.5, 2],
      [35.5, 3],
      [47.5, 4],
      [60.5, 5],
    ]);
  });
});

describe("texto dos passos", () => {
  it("cita os números calculados do exemplo", () => {
    for (const number of ["R$ 31,00", "35,5%", "R$ 700", "28,6%", "15,4%"]) {
      expect(findTopic("forced-loss-cut").steps.join(" ")).toContain(number);
    }
    expect(findTopic("risk-rating").steps.join(" ")).toContain("78 pontos");
    expect(findTopic("correlation").steps.join(" ")).toContain("+0,97");
    expect(findTopic("correlation").steps.join(" ")).toContain("−0,95");
    expect(findTopic("order-types").steps.join(" ")).toContain("R$ 12,36");
    for (const price of ["R$ 17,99", "R$ 16,69", "R$ 650", "R$ 331", "R$ 220"]) {
      expect(findTopic("stop-market-or-limit").steps.join(" ")).toContain(price);
    }
  });
});

describe("fundamentos de investir", () => {
  it("juros compostos: R$ 10.000 a 10% viram R$ 25.937 em 10 anos, com R$ 5.937 de juros sobre juros", () => {
    const end = compoundYear(10);
    expect(Math.round(end.total)).toBe(25_937);
    expect(end.simple).toBe(20_000);
    expect(Math.round(end.interestOnInterest)).toBe(5_937);
    expect(Math.round(compoundYear(2).interestOnInterest)).toBe(100);
  });

  it("juros compostos: a linha do tempo tem 4 passos, avança um ano por vez e termina no ano 10", () => {
    expect(new Set(COMPOUND_TIMELINE.map((beat) => beat.step))).toEqual(new Set([0, 1, 2, 3]));
    const years: number[] = COMPOUND_TIMELINE.map((beat) => beat.year);
    expect(years).toEqual([...years].sort((a, b) => a - b));
    years.forEach((year, index) => {
      if (index > 0) expect(year - (years[index - 1] ?? 0)).toBeLessThanOrEqual(1);
    });
    expect(years[0]).toBe(0);
    expect(years.at(-1)).toBe(10);
    expect(findTopic("compound-interest").steps.join(" ")).toContain("R$ 5.937");
  });

  it("risco e retorno: o B passa à frente, cai abaixo do A no terceiro ano e termina na frente", () => {
    const steady = growth(RISK_RETURNS.steady).map(Math.round);
    const bumpy = growth(RISK_RETURNS.bumpy).map(Math.round);
    expect([steady[2], bumpy[2]]).toEqual([12_100, 16_900]);
    expect([steady[3], bumpy[3]]).toEqual([13_310, 11_830]);
    expect([steady.at(-1), bumpy.at(-1)]).toEqual([16_105, 17_035]);
  });

  it("diversificação: R$ 6.000 numa ação só contra R$ 9.600 em cinco", () => {
    const { concentrated, spread, parts } = diversifiedResult();
    expect(concentrated).toBe(6_000);
    expect(Math.round(spread)).toBe(9_600);
    expect(parts.map(Math.round)).toEqual([1_200, 1_800, 2_100, 2_200, 2_300]);
  });

  it("retorno real: 5% com inflação de 6% é −0,94%, e 8% é +1,89%", () => {
    expect(realReturn(0.05, 0.06)).toBeCloseTo(-0.0094, 4);
    expect(realReturn(0.08, 0.06)).toBeCloseTo(0.0189, 4);
  });

  it("liquidez: em 2 anos o CDB de prazo chega a R$ 12.451 e o de liquidez diária a R$ 12.100, R$ 351 a mais", () => {
    expect(Math.round(cdbValue(LIQUIDITY.locked, LIQUIDITY.months))).toBe(12_451);
    expect(Math.round(cdbValue(LIQUIDITY.daily, LIQUIDITY.months))).toBe(12_100);
    expect(Math.round(lockedAdvantage())).toBe(351);
  });

  it("liquidez: o cheque especial custa 7,8% ao mês, R$ 235 no primeiro mês e R$ 487 em dois, mais que o ganho do prazo", () => {
    expect(overdraftMonthlyRate()).toBeCloseTo(0.0782, 4);
    expect(Math.round(overdraftCost(1))).toBe(235);
    expect(Math.round(overdraftCost(2))).toBe(487);
    expect(overdraftCost(2)).toBeGreaterThan(lockedAdvantage());
    expect(overdraftCost(1)).toBeLessThan(lockedAdvantage());
  });

  it("liquidez: o empréstimo de 6 meses custa R$ 124, menos que o ganho do prazo, e o cheque especial custa mais", () => {
    expect(Math.round(shortLoanCost())).toBe(124);
    expect(shortLoanCost()).toBeLessThan(lockedAdvantage());
    expect(overdraftCost(2)).toBeGreaterThan(lockedAdvantage());
  });

  it("liquidez: no 8º mês o diário tem R$ 10.656 antes da conta, e o texto cita os números do exemplo", () => {
    const { start, daily, locked, months, needMonth, need } = LIQUIDITY;
    expect(Math.round(cdbValue(daily, needMonth))).toBe(10_656);
    expect(Math.round(cdbValue(daily, needMonth) - need)).toBe(7_656);
    expect(Math.round(cdbValue(daily, months) - start)).toBe(2_100);
    expect(Math.round(cdbValue(locked, months) - start)).toBe(2_451);
    const text = findTopic("liquidity").steps.join(" ");
    for (const cited of ["R$ 10.000", "R$ 12.451", "R$ 12.100", "R$ 351", "R$ 3.000", "7,8%", "R$ 487", "R$ 124"]) {
      expect(text).toContain(cited);
    }
  });

  it("onde pôr o dinheiro: ações chegam a R$ 12.500 ou R$ 8.000, renda fixa a R$ 11.000, e a taxa do fundo tira R$ 224", () => {
    const { months } = OPTIONS;
    expect(optionValue.stockUp(months)).toBeCloseTo(12_500, 6);
    expect(optionValue.stockDown(months)).toBeCloseTo(8_000, 6);
    expect(optionValue.fixed(months)).toBeCloseTo(11_000, 6);
    expect(optionValue.treasuryPrice(months)).toBeCloseTo(11_000, 6);
    expect(Math.round(optionValue.fundNet(months))).toBe(10_976);
    expect(Math.round(fundFee())).toBe(224);
    expect(optionValue.treasuryPrice(OPTIONS.sellMonth)).toBeLessThan(optionValue.fixed(OPTIONS.sellMonth));
    for (let month = 0; month <= months; month++) {
      for (const value of Object.values(optionValue)) {
        expect(value(month)).toBeGreaterThan(OPTIONS.min);
        expect(value(month)).toBeLessThan(OPTIONS.max);
      }
    }
  });

  it("diversificação: as cinco pilhas somam R$ 10.000, perdem R$ 1.000, ganham R$ 600 e fecham em R$ 9.600", () => {
    const changes = DIVERSIFIED_PILES.map((pile) => pile.change);
    expect(changes).toEqual([-8, -2, 1, 2, 3]);
    expect(pilesTotal(0)).toBe(DIVERSIFIED.total);
    expect(pilesTotal(DIVERSIFIED_PILES.length)).toBe(9_600);
    expect(pilesTotal(1)).toBe(9_200);
  });

  it("previsão da meta: R$ 10.000 por mês levam 57 meses, R$ 12.000 uns 4 anos e R$ 8.000 uns 6", () => {
    expect(goalPace()).toBe(10_000);
    expect(monthsToGoal(goalPace())).toBe(57);
    expect(monthsToGoal(12_000)).toBe(47.5);
    expect(monthsToGoal(8_000)).toBe(71.25);
    expect(Math.round((GOAL.worth / GOAL.target) * 100)).toBe(62);
  });

  it("poder de compra: a compra de 100 vira 56 parado, 91 a 5% e 121 a 8% em 10 anos de inflação de 6%", () => {
    const places = [REAL.idle, REAL.low, REAL.high];
    expect(places.map((rate) => unitsAfter(rate, 0))).toEqual([100, 100, 100]);
    expect(places.map((rate) => unitsAfter(rate, REAL.years))).toEqual([56, 91, 121]);
    expect(places.map((rate) => Math.round(moneyAfter(rate, REAL.years)))).toEqual([10_000, 16_289, 21_589]);
    expect(Math.round(priceAfter(REAL.years))).toBe(17_908);
    expect(Math.round(priceAfter(REAL.years) / REAL.units)).toBe(179);
    expect(realReturn(REAL.idle, REAL.inflation)).toBeCloseTo(-0.0566, 4);

    const steps = findTopic("real-return").steps.join(" ");
    for (const cited of ["R$ 17.908", "**56**", "R$ 16.289", "**91**", "R$ 21.589", "**121**", "−5,66%"]) {
      expect(steps).toContain(cited);
    }
  });

  it.each([
    ["onde pôr o dinheiro", OPTIONS_TIMELINE, 4],
    ["risco e retorno", RISK_TIMELINE, 4],
    ["diversificação", DIVERSIFICATION_TIMELINE, 4],
    ["poder de compra", REAL_TIMELINE, 5],
    ["liquidez", LIQUIDITY_TIMELINE, 4],
    ["previsão da meta", GOAL_TIMELINE, 3],
  ])("%s: a linha do tempo passa por todos os %i passos e a cena final mostra o último", (_name, timeline, steps) => {
    expect(new Set(timeline.map((beat) => beat.step))).toEqual(
      new Set(Array.from({ length: steps }, (_, step) => step)),
    );
    expect(timeline.at(-1)?.step).toBe(steps - 1);
  });

  it("previsão da meta: as três retas aparecem uma depois da outra", () => {
    const first = (key: "l1" | "l2" | "l3") => GOAL_TIMELINE.findIndex((beat) => beat[key]);
    expect(first("l1")).toBeLessThan(first("l2"));
    expect(first("l2")).toBeLessThan(first("l3"));
    expect(GOAL_TIMELINE.at(-1)?.l3).toBe(true);
  });

  it("marcação a mercado: curva R$ 24.998,48, mercado R$ 23.879,32 e vencimento R$ 34.933,25 no mesmo prazo", () => {
    const { today, maturity, markdown, curve, market } = markToMarketExample();
    expect(today.curve.toFixed(2)).toBe("24998.48");
    expect(today.market.toFixed(2)).toBe("23879.32");
    expect(maturity.toFixed(2)).toBe("34933.25");
    expect(markdown.toFixed(2)).toBe("-1119.16");
    expect(market.at(-1)).toBeCloseTo(curve.at(-1) ?? 0, 6);
  });
});

describe("prêmio de risco do Tesouro", () => {
  it("não há prêmio até 50% do PIB e ele cresce cada vez mais rápido acima disso", () => {
    expect(treasuryPremium(40)).toBe(0);
    expect(treasuryPremium(50)).toBe(0);
    expect([60, 70, 80, 100].map((debt) => treasuryPremium(debt).toFixed(2))).toEqual(["0.44", "0.98", "1.64", "3.44"]);
    expect(treasuryPremium(80) - treasuryPremium(70)).toBeGreaterThan(treasuryPremium(70) - treasuryPremium(60));
  });

  it("um Prefixado de 11,80% paga 15,24% com 100% do PIB e 12,78% com 70%", () => {
    expect((TREASURY_BASES.prefixed + treasuryPremium(100)).toFixed(2)).toBe("15.24");
    expect((TREASURY_BASES.prefixed + treasuryPremium(70)).toFixed(2)).toBe("12.78");
    expect((TREASURY_BASES.ipca + treasuryPremium(100)).toFixed(2)).toBe("9.64");
    expect((TREASURY_BASES.selic + treasuryPremium(100)).toFixed(2)).toBe("3.54");
  });

  it("com 100% do PIB o prêmio tira 6,9 de investidores, 3,4 de aposentados e 1,7 dos outros dois grupos", () => {
    const losses = PREMIUM_APPROVAL_WEIGHTS.map(({ weight }) => approvalLoss(treasuryPremium(100), weight).toFixed(1));

    expect(losses).toEqual(["6.9", "3.4", "1.7", "1.7"]);
    expect(approvalLoss(10, 2)).toBe(12);
  });

  it("a linha do tempo sobe a 100%, desce a 70% no passo 3 e volta a 100% no passo 4", () => {
    const stepDebt = (step: number) => TREASURY_TIMELINE.filter((beat) => beat.step === step).map((beat) => beat.debt);

    expect(stepDebt(1).at(-1)).toBe(100);
    expect(stepDebt(2).at(-1)).toBe(70);
    expect(stepDebt(3)).toEqual([100]);
    expect(findTopic("treasury-risk").steps.join(" ")).toContain("**15,24%**");
    expect(findTopic("treasury-risk").steps.join(" ")).toContain("**+0,98**");
  });
});

describe("conta em dólar", () => {
  it("R$ 10.000 a R$ 5,00 viram US$ 2.000 e US$ 2.100 com o Fed a 5%, e o CDI a 13% paga R$ 11.300", () => {
    const { dollars, grown, base, cdiEnd } = dollarAccountExample();

    expect([dollars, grown, base]).toEqual([2000, 2100, 10_500]);
    expect(cdiEnd).toBeCloseTo(11_300, 6);
  });

  it("o dólar precisa subir 7,6% para empatar com o CDI, e 8,8% com o IOF do câmbio", () => {
    const { breakEven, breakEvenIof, exchangeLost, dollarsIof, grownIof, baseIof } = dollarAccountExample();

    expect((breakEven * 100).toFixed(1)).toBe("7.6");
    expect(exchangeLost).toBeCloseTo(110);
    expect(dollarsIof).toBeCloseTo(1978);
    expect(grownIof.toFixed(2)).toBe("2076.90");
    expect(baseIof.toFixed(2)).toBe("10384.50");
    expect((breakEvenIof * 100).toFixed(1)).toBe("8.8");
  });

  it("no empate a conta iguala o CDI; com o IOF o mesmo dólar deixa R$ 124 para trás", () => {
    const { base, baseIof, breakEven } = dollarAccountExample();

    expect(dollarOutcome(base, breakEven).diff).toBeCloseTo(0);
    expect(dollarOutcome(base, 0.15).diff.toFixed(2)).toBe("775.00");
    expect(dollarOutcome(base, -0.05).diff.toFixed(2)).toBe("-1325.00");
    expect(dollarOutcome(baseIof, breakEven).end.toFixed(0)).toBe("11176");
    expect(dollarOutcome(baseIof, breakEven).diff.toFixed(0)).toBe("-124");
  });

  it("o IR é 15% do ganho em reais e não há IR se o valor caiu", () => {
    const [up, down] = DOLLAR_EXIT_VALUES;

    expect(dollarExit(up)).toEqual({ gain: 1000, tax: 150, cash: 10_850 });
    expect(dollarExit(down)).toEqual({ gain: 0, tax: 0, cash: 9500 });
  });

  it("a linha do tempo anda um passo por vez e o cursor termina no empate", () => {
    const rises = DOLLAR_TIMELINE.filter((beat) => beat.chart).map((beat) => beat.rise);

    expect(rises).toContain(0.15);
    expect(rises).toContain(-0.05);
    expect(rises.at(-1)).toBeCloseTo(dollarAccountExample().breakEven);
    expect(DOLLAR_TIMELINE.at(-1)?.exit).toBe(7);
    expect(findTopic("dollar-account").steps.join(" ")).toContain("**7,6%**");
    expect(findTopic("dollar-account").steps.join(" ")).toContain("**8,8%**");
  });
});

describe("Selic, Prefixado e IPCA+", () => {
  it("a Selic e o IPCA sobem, caem e voltam ao de hoje", () => {
    expect([0, 4, 8, 12].map((month) => selicAt(month))).toEqual([11.25, 13, 10, 11.25]);
    expect([0, 4, 8, 12].map((month) => ipcaAt(month))).toEqual([4.6, 6.5, 3, 4.6]);
    expect(selicAt(2)).toBeGreaterThan(11.25);
    expect(selicAt(2)).toBeLessThan(13);
  });

  it("o Equivale hoje põe os três títulos na régua: Selic 11,35%, Prefixado 12,92% e IPCA+ 14,48%", () => {
    const { selic, fixed, ipca } = treasuryEquivalents();

    expect([selic, fixed, ipca].map((rate) => rate.toFixed(2))).toEqual(["11.35", "12.92", "14.48"]);
    expect(ipcaPlusRate(0)).toBeCloseTo(9.45);
  });

  it("a taxa de um Prefixado novo hoje é a base de 11,18% mais 2,34 pontos de prêmio: 13,52%", () => {
    expect(todayFixedRate().toFixed(2)).toBe("13.52");
  });

  it("cada título roda um ano de 12 meses e a comparação do passo 4 monta peça por peça", () => {
    const monthsOf = (lane: number) => TREASURY_BONDS_TIMELINE.map((beat) => beat.months[lane] ?? 0);

    expect(Math.max(...monthsOf(0))).toBe(12);
    expect(monthsOf(1).at(-1)).toBe(12);
    expect(monthsOf(2).at(-1)).toBe(12);
    expect(TREASURY_BONDS_TIMELINE.at(-1)).toMatchObject({ step: 3, compare: 4 });
    expect(TREASURY_BONDS_TIMELINE.filter((beat) => beat.step === 1).every((beat) => beat.months[0] === 12)).toBe(true);
  });
});

describe("marcação a mercado, cena animada", () => {
  it("nos anos inteiros a curva e o mercado batem com o exemplo", () => {
    const { curve, market } = markToMarketExample();

    expect(markToMarketAt(2).curve).toBeCloseTo(curve[2] ?? 0, 6);
    expect(markToMarketAt(2).market).toBeCloseTo(market[2] ?? 0, 6);
    expect(markToMarketAt(5).market).toBeCloseTo(markToMarketAt(5).curve, 6);
    expect(markToMarketAt(0).curve).toBe(20_000);
  });

  it("vender R$ 1.000 de Prefixado na cobertura perde R$ 46,87", () => {
    expect(markCoverLoss().toFixed(2)).toBe("46.87");
    expect(MARK_COVER.daily + MARK_COVER.selic + MARK_COVER.fixed).toBe(MARK_COVER.expense);
  });

  it("o hoje do gráfico anda dos 2 anos aos 5 no passo 5 e termina esperando o vencimento", () => {
    const years = MARK_TIMELINE.filter((beat) => beat.step === 4).map((beat) => beat.year);

    expect(years[0]).toBe(2);
    expect(years.at(-1)).toBe(5);
    expect(years).toEqual([...years].sort((a, b) => a - b));
    expect(MARK_TIMELINE.at(-1)).toMatchObject({ wait: true, markdown: true });
  });

  it("com a taxa a 13,52% o título perde R$ 1.119,16 e a 10% ganha R$ 1.247,39", () => {
    const high = markToMarketAt(2);
    const low = markToMarketAt(2, MARK_TO_MARKET.lowerRate);

    expect([high.curve, high.market, low.market].map((value) => value.toFixed(2))).toEqual([
      "24998.48",
      "23879.32",
      "26245.87",
    ]);
    expect([high.market - high.curve, low.market - low.curve].map((value) => value.toFixed(2))).toEqual([
      "-1119.16",
      "1247.39",
    ]);
  });
});

describe("cenas da renda variável", () => {
  it("o preço médio pesa as quantidades e a venda a R$ 25 lucra R$ 800", () => {
    const { size, average } = averagePrice(AVERAGE_LOTS);

    expect(average).toBe(23);
    expect((AVERAGE_SALE - average) * size).toBe(800);
    expect(AVERAGE_TIMELINE.at(-1)).toMatchObject({ step: 3, merge: 1, gain: 1 });
  });

  it("o gatilho só é tocado no pregão do disparo", () => {
    const lows = STOP_CANDLES.map(([, , low]) => low);
    const bar = barAt(STOP_PATH, 1);

    expect(lows.findIndex((low) => low <= STOP_EXAMPLE.trigger)).toBe(STOP_TRIGGER_DAY);
    expect([bar.open, bar.high, bar.low, bar.close]).toEqual([...STOP_CANDLES[STOP_TRIGGER_DAY]]);
    expect(barAt(STOP_PATH, 0.567).close).toBeCloseTo(STOP_EXAMPLE.trigger);
    expect(barAt(STOP_PATH, 0.8).close).toBeCloseTo(17.2);
    expect(STOP_CANDLES.at(-1)?.[3]).toBe(STOP_EXAMPLE.floor);
    expect(STOP_TIMELINE.at(-1)).toMatchObject({ step: 4, sold: true, saved: true });
  });

  it("pela regra da partida, o stop a mercado do exemplo vende a R$ 18,00", () => {
    expect(stopMarketSale(STOP_CANDLES[STOP_TRIGGER_DAY])).toBe(18);
  });

  it("o passo da venda limitada vem antes de os pregões andarem", () => {
    const why = STOP_TIMELINE.filter((beat) => beat.step === 1);

    expect(why.map((beat) => beat.why)).toEqual([1, 2, 3]);
    expect(why.every((beat) => beat.day === 1)).toBe(true);
  });

  it("stop a mercado ou limitada: as duas empatam no dia calmo", () => {
    expect(stopChoice(STOP_CHOICE_SESSIONS.calm)).toEqual({
      market: 17.99,
      limit: 17.99,
      marketResult: -201,
      limitResult: -201,
    });
  });

  it("na abertura em queda que segue, a limitada não vende e perde R$ 650", () => {
    expect(stopChoice(STOP_CHOICE_SESSIONS.falling)).toEqual({
      market: 16.69,
      limit: null,
      marketResult: -331,
      limitResult: -650,
    });
  });

  it("na abertura em queda que volta, a limitada vende a R$ 17,80 e perde R$ 220", () => {
    expect(stopChoice(STOP_CHOICE_SESSIONS.recovering)).toEqual({
      market: 16.69,
      limit: 17.8,
      marketResult: -331,
      limitResult: -220,
    });
    expect(new Set(STOP_CHOICE_TIMELINE.map((beat) => beat.step))).toEqual(new Set([0, 1, 2, 3, 4, 5]));
  });

  it("alvo e proteção saem do preço médio: R$ 22,00 e R$ 19,00", () => {
    expect(PAIR_PRICES).toEqual({ target: 22, protection: 19 });
    expect(exitPrice(0.1, 20.6)).toBeCloseTo(22.66);
    for (const ending of TARGET_ENDINGS) expect(ending.to.at(-1)).toBe(PAIR_PRICES[ending.exit]);
    expect(new Set(TARGET_TIMELINE.map((beat) => beat.step))).toEqual(new Set([0, 1, 2, 3, 4]));
  });

  it("os quatro finais comparam o par com carregar a ação", () => {
    const outcomes = TARGET_ENDINGS.map((ending) => pairOutcome(ending));

    expect(outcomes.map(({ withPair, without }) => [withPair, without])).toEqual([
      [-100, -300],
      [-100, 100],
      [200, 50],
      [200, 500],
    ]);
    // O valor em reais sai com o espaço que não quebra
    expect(outcomes.map((outcome) => pairVerdict(outcome).replaceAll("\u00a0", " "))).toEqual([
      "evitou perder mais R$ 200",
      "deixou de ganhar R$ 100",
      "garantiu R$ 150 a mais",
      "deixou de ganhar mais R$ 300",
    ]);
  });

  it("a correção para perto de 38,2%, e a que falha passa de 61,8%", () => {
    expect(FIB_PULLBACK[FIB_BOTTOM]).toBeCloseTo(retracement(0.382), 1);
    expect(Math.min(...FIB_PULLBACK)).toBe(FIB_PULLBACK[FIB_BOTTOM]);
    expect(FIB_FAILURE[0]).toBe(FIB_PULLBACK[FIB_BOTTOM]);
    expect(FIB_FAILURE.at(-1)).toBeLessThan(retracement(0.618));
    expect(FIB_RISE[0]).toBe(10);
    expect(FIB_RISE.at(-1)).toBe(20);
    expect(FIB_TIMELINE.at(-1)).toMatchObject({ step: 3, lines: 5, warned: true });
  });

  it("as velas do padrão têm máxima e mínima em volta da abertura e do fechamento", () => {
    for (const [open, high, low, close] of [...PATTERN_FALL, ...PATTERN_RISE, ...PATTERN_NEXT]) {
      expect(high).toBeGreaterThanOrEqual(Math.max(open, close));
      expect(low).toBeLessThanOrEqual(Math.min(open, close));
    }
    expect(PATTERN_RISE).toHaveLength(PATTERN_FALL.length);
    expect(PATTERN_TIMELINE.at(-1)).toMatchObject({ step: 4, score: true, named: true });
  });

  it("o mesmo provento rende mais sobre o preço menor", () => {
    const { perShare, price, average, drop } = DIVIDEND_EXAMPLE;

    expect(perShare / price).toBeCloseTo(0.047, 3);
    expect(perShare / average).toBeCloseTo(0.058, 3);
    expect(perShare / drop).toBeCloseTo(0.07);
    expect(DIVIDEND_PRICES.at(-1)).toBe(price);
    expect(DIVIDEND_TIMELINE.at(-1)).toMatchObject({ step: 3, month: 12, yoc: 1, reinvest: true });
  });

  it("os rótulos dos pregões pulam o fim de semana", () => {
    expect(tradingDayLabels("2026-03-06", 2)).toEqual(["sex, 06/03", "seg, 09/03"]);
  });
});

describe("crédito", () => {
  it("juro do empréstimo: 15%, parcela de R$ 2.402 em 24 vezes e R$ 1.368 em 48", () => {
    const { principal, term, longTerm } = LOAN_RATE;
    expect(LOAN_ANNUAL_RATE).toBeCloseTo(0.15, 10);

    const short = priceSchedule(principal, LOAN_ANNUAL_RATE, term);
    const long = priceSchedule(principal, LOAN_ANNUAL_RATE, longTerm);
    expect(Math.round(short.installment)).toBe(2402);
    expect(Math.round(short.interest[0] ?? 0)).toBe(586);
    expect(Math.round(short.amortization[0] ?? 0)).toBe(1816);
    expect(Math.round(short.interest.at(-1) ?? 0)).toBe(28);
    expect(Math.round(short.totalInterest)).toBe(7648);
    expect(Math.round(long.installment)).toBe(1368);
    expect(Math.round(long.totalInterest)).toBe(15653);
    expect(short.balance.at(-1)).toBeCloseTo(0, 6);
  });

  it("consignado: margem de R$ 2.100, parcela de R$ 936 e R$ 1.164 livres", () => {
    const { limit, installment, free, signedRate } = payrollExample();
    expect(limit).toBe(2100);
    expect(Math.round(installment)).toBe(936);
    expect(free).toBe(1164);
    expect(signedRate).toBeCloseTo(0.12, 10);
  });

  it("atraso: R$ 40, 60, 80 e 100 contra R$ 0, 164, 333 e 516 no cheque especial", () => {
    const days = [0, 30, 60, 90];
    expect(days.map((day) => lateFee() + lateInterest(day))).toEqual([40, 60, 80, 100]);
    expect(days.map((day) => Math.round(OVERDRAFT_EXTRA[day] ?? 0))).toEqual([0, 164, 333, 516]);
  });

  it.each([
    ["juro do empréstimo", LOAN_RATE_TIMELINE, 22, [0, 5, 14]],
    ["consignado", PAYROLL_TIMELINE, 25, [0, 4.5, 9, 16.5]],
    ["atraso", LATE_TIMELINE, 28, [0, 5, 12.5, 18.5]],
  ] as const)("%s: cada passo começa na hora do roteiro", (_name, timeline, duration, starts) => {
    expect(starts.map((_, step) => timeline.find((beat) => beat.step === step)?.start)).toEqual(starts);
    expect(timeline.at(-1)?.start).toBeLessThan(duration);
  });
});

describe("fundos e gestoras", () => {
  it("ágio: R$ 1.000 a mais, P/VP 1,10 e o ranking dentro da faixa de 30%", () => {
    const { fair, price, premium, priceToBook, ranking, floor, ceiling } = fundPremiumExample();
    expect([fair, price, premium, ranking]).toEqual([10_000, 11_000, 1_000, 10_600]);
    expect(priceToBook).toBeCloseTo(1.1, 10);
    expect([floor, ceiling]).toEqual([7_000, 13_000]);
  });

  it("taxas: R$ 120, nada e R$ 100, com a linha do CDI subindo da marca", () => {
    const fees = fundFeesExample();
    expect(fees.monthlyManagement).toBeCloseTo(12.5, 10);
    expect([fees.firstFee, fees.firstMark, fees.secondFee]).toEqual([120, 10_880, 0]);
    expect(Math.round(fees.secondLine)).toBe(11_315);
    expect(Math.round(fees.thirdLine)).toBe(11_768);
    expect(Math.round(fees.thirdFee)).toBe(100);
    expect(Math.round(fees.secondMark)).toBe(12_168);
    expect([fees.due, fees.paidNow, fees.owed, fees.left]).toEqual([100, 40, 60, 30]);
  });

  it("rendimento: lucro de R$ 100, R$ 95 pagos e 14% de retorno total", () => {
    const income = fundIncomeExample();
    expect([income.profit, income.payout, income.kept]).toEqual([100, 95, 5]);
    expect([income.beforePayment, income.afterPayment]).toEqual([10_100, 10_005]);
    expect([income.received, income.priceGain, income.totalGain]).toEqual([600, 800, 1_400]);
    expect([income.priceReturn, income.totalReturn]).toEqual([0.08, 0.14]);
  });

  it("controle: folga de 799 cotas, 48,3% depois da emissão e 2 cotas viram 1", () => {
    const { control, slack, diluted, missing, swapped, value } = fundControlExample();
    expect([control, slack, missing]).toEqual([5_001, 799, 201]);
    expect(controlQuotas(12_000)).toBe(6_001);
    expect(diluted).toBeCloseTo(0.483, 3);
    expect([swapped, value]).toEqual([50, 5_000]);
  });

  it("emissão: 664 cotas nascem, R$ 528 de comissão e 10,2% contra 8,8%", () => {
    const issuance = fundIssuanceExample();
    expect([issuance.right, issuance.market, issuance.born, issuance.unsold]).toEqual([80, 136, 664, 136]);
    expect([issuance.paid, issuance.commission, issuance.cashIn]).toEqual([66_400, 528, 65_872]);
    expect(issuance.shareBefore).toBe(0.1);
    expect(issuance.shareBuying).toBeCloseTo(0.102, 3);
    expect(issuance.shareSkipping).toBeCloseTo(0.088, 3);
  });

  it.each([
    ["emissão", FUND_ISSUANCE_TIMELINE, 26.5, [0, 5, 10.5, 16, 21]],
    ["ágio", FUND_PREMIUM_TIMELINE, 26, [0, 5, 9.5, 15, 20.5]],
    ["taxas", FUND_FEES_TIMELINE, 28.5, [0, 5, 10, 15.5, 23]],
    ["rendimento", FUND_INCOME_TIMELINE, 25.5, [0, 5.5, 9, 13.5, 20]],
    ["controle", FUND_CONTROL_TIMELINE, 25.5, [0, 4.5, 9.5, 14.5, 20]],
  ] as const)("%s: cada passo começa na hora do roteiro", (_name, timeline, duration, starts) => {
    expect(starts.map((_, step) => timeline.find((beat) => beat.step === step)?.start)).toEqual(starts);
    expect(timeline.every((beat, index) => beat.start >= (timeline[index - 1]?.start ?? 0))).toBe(true);
    expect(timeline.at(-1)?.start).toBeLessThan(duration);
  });
});

describe("governo e economia", () => {
  it("Selic: R$ 1.300 viram R$ 1.200, a bolsa sobe R$ 294 e as compras custam R$ 40 a mais", () => {
    const { fixedBefore, fixedAfter, stocks, credibility, purchases } = selicExample();
    expect([fixedBefore, fixedAfter, stocks, purchases]).toEqual([1300, 1200, 294, 40]);
    expect(credibility.at(-1)).toBe(68);
  });

  it("juro real: 6% hoje, 9,9% com a Selic a 13% e 2,1% a 7%, com o PIB 1,2 ponto para cada lado", () => {
    const { today, high, low } = realRateExample();
    const rounded = [today, high, low].map(({ ipca, real }) => [ipca.toFixed(1), real.toFixed(1)]);
    expect(rounded).toEqual([
      ["4.0", "6.0"],
      ["3.1", "9.9"],
      ["4.9", "2.1"],
    ]);
    expect(high.growth).toBeCloseTo(-1.2, 10);
    expect(low.growth).toBeCloseTo(1.2, 10);
  });

  it("ligações: o corte dá R$ 64 bi de PIB em 18 meses e R$ 654 bi de dívida em 48", () => {
    const half = economyAt(18);
    const end = economyAt(48);
    expect(Math.round(half.gdp * 74)).toBe(64);
    expect(Math.round(economyStocks(half))).toBe(155);
    expect(half.unemployment).toBeCloseTo(-0.36, 2);
    expect(half.inflation).toBeCloseTo(0.13, 2);
    expect(Math.round(end.debt * 74)).toBe(654);
    expect(end.premium).toBeCloseTo(0.7, 1);
    expect(Math.round(economyStocks(end))).toBe(-160);
  });

  it("dólar: o fone vai a R$ 564, recua a R$ 542 e as compras sobem R$ 58", () => {
    expect([0, 6, 9].map((month) => Math.round(exchangeAt(month).price))).toEqual([500, 564, 542]);
    const end = exchangeAt(21);
    expect([end.purchases, end.stocks, end.dollar].map(Math.round)).toEqual([58, -833, 833]);
  });

  it("conta do governo: faltam R$ 50 por R$ 100 de imposto e o prêmio tira R$ 765 do Prefixado", () => {
    const { spent, interest, premium, pocket } = publicDebtExample();
    expect([spent, interest.before, interest.after]).toEqual([103, 47, 62]);
    expect(interest.before + spent - 100).toBe(50);
    expect(premium.before).toBeCloseTo(1.6, 1);
    expect(premium.after).toBeCloseTo(3.4, 1);
    expect([10_000 - pocket.fixed, 10_000 - pocket.stocks].map(Math.round)).toEqual([765, 506]);
    expect([pocket.loanExtra, pocket.treasury].map(Math.round)).toEqual([179, 1344]);
    expect(debtPocket(premium.before).fixed).toBe(10_000);
  });

  it("medidas: as ações caem R$ 582, as compras sobem R$ 117 e o governo fecha com R$ 35 bi", () => {
    expect(measuresExample()).toEqual({ revenue: 35, stocks: -582, firstYear: 117 });
  });

  it.each([
    ["Selic e Copom", SELIC_TIMELINE, 27, [0, 6, 12.5, 19]],
    ["juro real", REAL_RATE_TIMELINE, 62, [0, 9.6, 24, 36, 54]],
    ["ligações da economia", ECONOMY_TIMELINE, 26, [0, 6.5, 12.5, 18]],
    ["dólar", EXCHANGE_TIMELINE, 26.5, [0, 5.5, 12, 18.5]],
    ["conta do governo", PUBLIC_DEBT_TIMELINE, 27, [0, 6, 12.5, 19]],
    ["medidas", MEASURES_TIMELINE, 27.5, [0, 6, 12, 19.5]],
  ] as const)("%s: cada passo começa na hora do roteiro", (_name, timeline, duration, starts) => {
    expect(starts.map((_, step) => timeline.find((beat) => beat.step === step)?.start)).toEqual(starts);
    expect(timeline.every((beat, index) => beat.start >= (timeline[index - 1]?.start ?? 0))).toBe(true);
    expect(timeline.at(-1)?.start).toBeLessThan(duration);
  });
});

describe("governo: eleição e estatais", () => {
  it("tira os indecisos e separa o empate das faixas que se cobrem", () => {
    const { valid, tie, second } = pollsExample();
    expect(valid.upr).toBeCloseTo(37.5);
    expect(tie.upr[0]).toBeLessThan(tie.fds[1]);
    expect(second).toEqual({ upr: 43, fds: 40, undecided: 17 });
  });

  it("entrega as 101 cadeiras pela maior fatia, sem quem fica abaixo da barreira", () => {
    const order = seatOrder();
    expect(order.slice(0, 7)).toEqual(["own", "mnv", "aci", "own", "mnv", "own", "aci"]);
    const won = (party: string) => order.filter((owner) => owner === party).length;
    expect([won("own"), won("mnv"), won("aci"), won("upr")]).toEqual([42, 32, 27, 0]);
    expect(order).toHaveLength(SEATS.chairs);
    expect(votesPerSeat()).toBeCloseTo(96 / 101);
  });

  it("reparte os 100 investidores pelo saldo", () => {
    const votes = (rejection: number, campaign: number) => voterAffinityShares(3, rejection, campaign).voters;
    expect(votes(0, 0)).toEqual({ own: 44, rival: 41, undecided: 15 });
    expect(votes(16, 0)).toEqual({ own: 33, rival: 49, undecided: 18 });
    expect(votes(16, 2)).toEqual({ own: 35, rival: 48, undecided: 17 });
    expect(votes(52, 2)).toEqual({ own: 0, rival: 73, undecided: 27 });
    expect(votes(16, 0).own - votes(0, 0).own).toBe(-11);
    expect(votes(16, 2).own - votes(16, 0).own).toBe(2);
  });

  it("soma capital e legado do mandato e cobra a promessa", () => {
    const result = promisesExample();
    expect(result.support).toBeCloseTo(5.46);
    expect([result.capital, result.impeached, result.salaries, result.legacy]).toEqual([3984, 2664, 36, 288_000]);
    expect(result.kept.rejection).toBe(0);
    expect(result.broken.next).toBeCloseTo(4.74);
    expect(promisesTotals(36)).toEqual({ capital: 3168, salaries: 36 });
    expect(promisesTotals(48, true)).toEqual({ capital: 2664, salaries: 0 });
  });

  it("separa as 100 votações em dentro da faixa, por um voto e rejeitadas", () => {
    const result = congressExample();
    expect([result.base, result.slack, result.expected, result.low]).toEqual([57, 6, 5, 52]);
    expect(result.passChance).toBeCloseTo(0.8055, 3);
    expect([result.inRange, result.narrow, result.failed, result.passed]).toEqual([66, 15, 19, 81]);
  });

  it("cobra a emenda por mês, sobe Energia e desconta a obra da meta", () => {
    const result = amendmentsExample();
    expect(result.monthly).toBeCloseTo(740e6, 0);
    expect(result.amendment).toBeCloseTo(108);
    expect(result.work).toBeCloseTo(90);
    expect(result.penalty).toBeCloseTo(1.8);
  });

  it("corta ações e dividendo quando o preço é segurado", () => {
    expect(stateCompanyExample(0).dividends.map(Math.round)).toEqual([200, 400, 640]);
    const held = stateCompanyExample(10);
    expect(held.stake).toBeCloseTo(8500);
    expect(held.inflation).toBeCloseTo(0.5);
    expect(held.treasury / 1e9).toBeCloseTo(1.734);
  });

  it("conta a dívida desde antes da fundação", () => {
    const result = sovereignExample();
    expect(result.debt.map((value) => Math.round(value * 10) / 10)).toEqual([0, 100, 44, 54, 53.6]);
    expect(result.boost).toBeCloseTo(0.075);
    expect(Math.round(result.premium * 100)).toBe(7);
  });
});

describe("trilha Profissão", () => {
  const rounded = (values: readonly number[]) => values.map((value) => Math.round(value));

  it("acompanha a renda do Servidor contra os preços, com e sem imposto e reajuste", () => {
    const raised = professionIncomeExample(1, 1);
    expect(rounded([raised.start, raised.cut, raised.inflationGain, raised.raiseGain])).toEqual([7600, -400, 304, 76]);
    expect(rounded([raised.second.income, raised.taxLoss, raised.second.net])).toEqual([7980, 399, 7581]);
    const last = raised.timeline[9]!;
    expect(rounded([last.income, last.price, raised.ahead])).toEqual([11790, 10817, 973]);
    const frozen = professionIncomeExample(0);
    expect(Math.round(frozen.second.income)).toBe(7904);
    expect(frozen.ahead).toBeCloseTo(0);
  });

  it("monta o caixa do ano com demissão, saúde e hora extra", () => {
    const example = lifeRisksExample();
    expect([example.saved, example.health, example.overtimeHealth, example.reserve]).toEqual([
      3000, 10_000, 20_000, 18_000,
    ]);
    expect(example.calm[11]).toBe(38_000);
    expect(lifeCash({ layoff: 1 })[3]).toBe(6000);
    expect(lifeCash({ layoff: 1, health: 1 })[11]).toBe(20_000);
    expect([example.worst[6], example.worst[11]]).toEqual([-3000, 22_000]);
    expect(example.odds.map((odd) => odd.inHundred)).toEqual([5, 8, 15]);
  });

  it("segue a carreira do Administrador com a experiência guardada", () => {
    const example = sectorCareerExample();
    expect(rounded([example.first, example.step, example.moveToBank, example.moveBack])).toEqual([
      6800, 100, 4000, 4400,
    ]);
    expect(rounded([example.career[14]!.income, example.career[31]!.income])).toEqual([7480, 8000]);
    expect(example.payback).toBe(17);
    expect(Math.round(example.studyLoss)).toBe(9600);
  });

  it("guarda o mesmo depósito no FGTS e no CDI e abre o fundo na demissão", () => {
    const example = cltRegimeExample();
    expect(rounded([example.monthlyDeposit, example.balance[12]!, example.balance[60]!])).toEqual([640, 7795, 41_635]);
    expect([example.atCdi, example.cdiGap]).toEqual([51_400, 9765]);
    expect(rounded([example.fund, example.fine, example.released])).toEqual([42_548, 17_019, 59_567]);
    expect([example.cashAfterBill, Math.round(example.cashAfterRelease)]).toEqual([-5000, 54_567]);
  });

  it("leva a Selic à renda do Bancário e ao CDB da casa", () => {
    const example = bankEmployeeExample();
    expect(rounded([example.income, example.highIncome, example.perPoint, example.gain])).toEqual([
      8800, 10_208, 352, 1408,
    ]);
    expect([example.treasuryLow, example.treasuryHigh, example.houseHigh].map((rate) => rate.toFixed(2))).toEqual([
      "10.36",
      "12.18",
      "13.18",
    ]);
    expect(rounded([example.treasury, example.house, example.extra])).toEqual([14_410, 14_799, 389]);
  });

  it("paga a comissão da sala até o valor da parte fixa", () => {
    const example = brokerRoomExample();
    expect(example.quiet).toEqual({ share: 2500, commission: 2500, cut: 0, total: 10_900 });
    expect(example.busy).toEqual({ share: 10_000, commission: 8400, cut: 1600, total: 16_800 });
    expect(Math.round(example.hitRate * 100)).toBe(64);
    expect(example.byChance).toBe(11);
  });

  it("divide o lucro da empresa e mostra o rendimento, a venda e a queda", () => {
    const example = companyCapitalExample();
    expect(rounded([example.paid, example.kept, example.capital, example.yielded])).toEqual([5040, 2160, 38_000, 342]);
    expect(rounded([example.sale, example.proceeds, example.discounted, example.left])).toEqual([
      9500, 7600, 1900, 28_500,
    ]);
    expect(rounded([example.lost, example.shrunk, example.cash.sold])).toEqual([342, 28_158, 12_982]);
  });

  it("troca clientes por preço no Autônomo e perde da inflação com o preço parado", () => {
    const example = servicePriceExample();
    expect(rounded([example.base, example.up, example.far, example.later])).toEqual([5100, 5232, 4190, 5312]);
    expect(rounded([example.gain, example.loss])).toEqual([132, 910]);
    expect([example.incomeGrowth.toFixed(2), example.priceGrowth.toFixed(2)]).toEqual(["0.04", "0.06"]);
  });

  it("trava o dólar do Exportador e mostra o que a trava completa e o que deixa", () => {
    const example = lockedDollarExample();
    expect(example.forward).toBeCloseTo(5.25);
    expect(rounded([example.exported, example.locked, example.completed, example.missed, example.net])).toEqual([
      6000, 6300, 4800, 4200, 600,
    ]);
  });

  it("soma os aluguéis do Locador e os muda no reajuste e no contrato novo", () => {
    const example = rentalExample();
    expect(rounded(example.houses.map((house) => house.rent))).toEqual([440, 660, 880]);
    expect(rounded([example.totalRent, example.salary, example.income, example.totalValue, example.newRent])).toEqual([
      1980, 7920, 9900, 396_000, 850,
    ]);
    expect(example.raisedGain).toBeCloseTo(158.4);
    expect(example.badVacancy).toBeCloseTo(0.07);
  });

  it("sobe a carreira do Recém-formado até o doutorado, com a falta de cada bolsa", () => {
    const example = firstJobExample();
    expect(rounded(example.ladder.map((rung) => rung.final))).toEqual([5200, 6400, 8800, 12_000]);
    expect(example.ladder.map((rung) => rung.entry)).toEqual([3400, 3940, 4555, expect.closeTo(6677.5)]);
    expect(example.ladder.map((rung) => [rung.enrolled, rung.done])).toEqual([
      [0, 0],
      [2, 3],
      [3, 5],
      [5, 9],
    ]);
    expect(rounded([example.homeBill, example.fullBill, example.tuition])).toEqual([1440, 2400, 400]);
    const [, , masters, doctorate] = example.ladder;
    expect(rounded([masters.stipend, masters.shortfall, masters.totalShortfall])).toEqual([1400, 1000, 24_000]);
    expect(rounded([doctorate.stipend, doctorate.shortfall, doctorate.totalShortfall])).toEqual([2000, 400, 19_200]);
  });

  it("enche a reserva e soma tudo o que entrou em cada carreira do Recém-formado", () => {
    const example = firstJobExample();
    expect(rounded([example.saved[36]!, example.saved[60]!, example.saved[108]!])).toEqual([75_210, 51_210, 32_010]);
    expect(rounded(example.totals.map((total) => total[180]!))).toEqual([827_100, 929_340, 1_010_768, 879_142]);
    expect(rounded(example.totals.map((total) => total[300]!))).toEqual([1_451_100, 1_697_340, 2_066_768, 2_302_509]);
    expect([example.mastersOvertakes, example.doctorateOvertakes]).toEqual([145, 227]);
  });

  it("monta o mês do Auxílio e o que o Pé-de-Meia guarda até abrir", () => {
    const example = welfareExample();
    expect(rounded([example.gig, example.benefit, example.income, example.bill])).toEqual([2000, 1800, 3800, 2040]);
    expect(rounded([example.deposit, example.saved, example.courseDeposit, example.courseSaved])).toEqual([
      352, 8448, 152, 1824,
    ]);
    expect(rounded([example.left, example.yieldLeft, example.yieldShare])).toEqual([1760, 2060, 412]);
    expect(rounded([example.depositCeiling, example.yieldDeposit])).toEqual([380, 380]);
    expect(Math.round(example.salaryLeft)).toBe(1600);
  });

  it("converte e resgata a previdência do Aposentado", () => {
    const example = pensionExample();
    expect(rounded([example.income, example.balance, example.balanceLeft])).toEqual([3800, 91_200, 31_200]);
    expect(example.extra).toBeCloseTo(392.1, 1);
    expect(rounded(example.years.map((year) => year.income))).toEqual([3800, 4850, 6190]);
    expect(rounded(example.years.map((year) => year.extra))).toEqual([392, 500, 639]);
    expect(rounded(example.years.map((year) => year.bill))).toEqual([3000, 3829, 4887]);
    expect(rounded([example.earlyNet, example.lateNet])).toEqual([13_000, 18_000]);
  });

  it.each([
    ["renda da profissão", PROFESSION_INCOME_TIMELINE, 23.5, [0, 6, 13, 18]],
    ["demissão e saúde", LIFE_RISKS_TIMELINE, 24.5, [0, 6, 12, 19]],
    ["experiência no setor", SECTOR_TIMELINE, 24.5, [0, 6, 13.5, 19]],
    ["regime CLT", CLT_TIMELINE, 27, [0, 6.5, 12.5, 20]],
    ["Bancário", BANK_TIMELINE, 24, [0, 6, 11.5, 17.5]],
    ["sala do Corretor", BROKER_TIMELINE, 24, [0, 6, 12, 18]],
    ["capital da empresa", CAPITAL_TIMELINE, 24, [0, 6, 12, 18]],
    ["preço do Autônomo", SERVICE_PRICE_TIMELINE, 24, [0, 6, 12, 18]],
    ["dólar travado", LOCKED_DOLLAR_TIMELINE, 24, [0, 6, 12, 18]],
    ["aluguel do Locador", RENTAL_TIMELINE, 17.5, [0, 4.5, 8.5, 12.5]],
    ["carreira do Recém-formado", FIRST_JOB_TIMELINE, 84, [0, 9.6, 18.4, 30, 43.4, 56.8]],
    ["Auxílio", WELFARE_TIMELINE, 26, [0, 5, 14, 19.5]],
    ["previdência", PENSION_TIMELINE, 18, [0, 4, 8.5, 13]],
    ["retorno sobre o aportado", RETURN_ON_CONTRIBUTIONS_TIMELINE, 20.5, [0, 6, 10.5, 15.5]],
    ["ler o backtest", BACKTEST_FUTURES_TIMELINE, 42, [0, 8, 14.5, 21]],
    ["retorno anual e acumulado", PORTFOLIO_RETURNS_TIMELINE, 64, [0, 22.4, 26.6, 34.6, 47.4]],
    ["Sharpe e Sortino", SHARPE_SORTINO_TIMELINE, 53, [0, 11, 21.4, 31.6, 40.6]],
    ["giro da carteira", PORTFOLIO_TURNOVER_TIMELINE, 73, [0, 18.8, 29.4, 40.4, 51.2, 65]],
    ["nota da partida", MATCH_SCORE_TIMELINE, 58, [0, 13, 22.2, 31, 38, 43]],
    ["origem do resultado", RETURN_SOURCES_TIMELINE, 36, [0, 4, 12.4, 16.6, 26]],
    ["custo de impacto", TURNOVER_IMPACT_TIMELINE, 22, [0, 5.2, 10.4, 16]],
  ] as const)("%s: cada passo começa na hora do roteiro", (_name, timeline, duration, starts) => {
    expect(starts.map((_, step) => timeline.find((beat) => beat.step === step)?.start)).toEqual(starts);
    expect(timeline.every((beat, index) => beat.start >= (timeline[index - 1]?.start ?? 0))).toBe(true);
    expect(timeline.at(-1)?.start).toBeLessThan(duration);
  });
});

describe("exemplos da trilha Análise", () => {
  it("divide o ganho por tudo o que saiu do bolso", () => {
    const example = contributionsExample();
    expect([example.pocket, example.worth, example.pocketAfter, example.saved]).toEqual([
      22_000, 24_200, 23_000, 1_000,
    ]);
    expect(example.rate).toBeCloseTo(0.1, 6);
    expect(example.rateAfter).toBeCloseTo(0.0957, 4);
  });

  it("conta os futuros do backtest a partir das rodadas", () => {
    const example = backtestFuturesExample();
    expect([example.wins, example.reference, beatShare(BACKTEST_RUN)]).toEqual([65, 64, 65]);
    expect([example.worst, example.tenth, example.median]).toEqual([53, 122, 219]);
    expect(Math.round(example.medianRatio * 100)).toBe(117);
    expect([example.cdiLow, example.cdiHigh]).toEqual([152, 247]);
    expect(example.repeats.map((pair) => pair.map(beatShare))).toEqual([
      [65, 50],
      [64, 62],
    ]);
  });

  it("encarece a compra seguinte e some em 20 pregões", () => {
    const example = impactCostExample();
    expect(example.average).toBeCloseTo(10.056, 3);
    expect(example.push).toBeCloseTo(0.01, 6);
    expect([example.next, example.plain, example.cost].map(Math.round)).toEqual([10_129, 10_029, 100]);
    expect(example.waits.map((wait) => wait.cost)).toEqual([100, 60, 30, 0]);
  });
});

describe("renda fixa e crédito, cenas animadas", () => {
  it("IR e IOF de R$ 5.000 no CDB: o que rende, o que cada imposto leva e o que fica", () => {
    const cents = (days: number) => {
      const { yieldAmount, iof, incomeTax, kept } = stageClockAt(days);
      return [yieldAmount, iof, incomeTax, kept].map((value) => value.toFixed(2));
    };

    expect(cents(TAX_DAYS.early)).toEqual(["15.15", "10.00", "1.16", "3.99"]);
    expect(TAX_DAYS.late.map(cents)).toEqual([
      ["122.51", "0.00", "27.56", "94.95"],
      ["378.63", "0.00", "75.73", "302.90"],
      ["785.93", "0.00", "137.54", "648.39"],
      ["1207.62", "0.00", "181.14", "1026.48"],
    ]);
    expect(cents(TAX_DAYS.year)).toEqual(["520.84", "0.00", "91.15", "429.69"]);
  });

  it("quitar antes: poupa R$ 2.080, que o dinheiro a 10% não paga e a 18% paga", () => {
    const { installment, left, owed, saved, low, high } = prepayExample();

    expect([installment, left, owed, saved]).toEqual([2402, 28_824, 26_744, 2080]);
    expect(low).toEqual({ yielded: 1376, gap: 704 });
    expect(high).toEqual({ yielded: 2507, gap: 427 });
  });

  it.each([
    ["imposto", TAX_TIMELINE, 76, [0, 9.6, 16, 29.6, 43, 61]],
    ["quitar", PREPAY_TIMELINE, 59, [0, 9, 21, 28, 35, 48.6]],
    ["marcação", MARK_TIMELINE, 36.5, [0, 5.5, 15.5, 22, 31]],
  ] as const)("%s: cada passo começa na hora do roteiro", (_name, timeline, duration, starts) => {
    expect(starts.map((_, step) => timeline.find((beat) => beat.step === step)?.start)).toEqual(starts);
    expect(timeline.every((beat, index) => beat.start >= (timeline[index - 1]?.start ?? 0))).toBe(true);
    expect(timeline.at(-1)?.start).toBeLessThan(duration);
  });
});
