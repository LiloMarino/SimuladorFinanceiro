"""O espaço de busca dos presets e o recorte das sementes entre processos."""

from __future__ import annotations

import json
import zlib
from decimal import Decimal
from pathlib import Path
from typing import cast

import optuna
import pytest

from backend.core.dto.strategy import AssetTargetDTO, StrategyParamValue
from backend.core.enum import (
    AssetRule,
    BacktestPriceImpact,
    StrategyKey,
    StrategyParamKind,
    TargetKind,
)
from backend.features.strategy.base_strategy import (
    MAX_TARGETS_SUM,
    BaseStrategy,
    ParamSpec,
)
from backend.features.strategy.presets import presets_of
from backend.features.strategy.rebalance import TargetRebalance
from backend.features.strategy.registry import STRATEGIES
from scripts import optimize_presets
from scripts.optimize_presets import (
    MAX_REPEATED_IN_A_ROW,
    Attempt,
    SliceTask,
    ask_batch,
    best_of,
    optimize,
    params_key,
    parse_args,
    picks_of,
    play_slice,
    skip_without_rule,
    split_seeds,
    trial_json,
)
from scripts.preset_search import (
    OutsideSpaceError,
    draws_asset_rule,
    fit_to_space,
    sample_params,
    searchable,
)
from tests.test_backtest import events  # noqa: F401
from tests.test_monte_carlo import fresh_draft_marks  # noqa: F401
from tests.test_simulation_loader import started  # noqa: F401

optuna.logging.set_verbosity(optuna.logging.WARNING)

RSI = STRATEGIES[StrategyKey.RSI]
KNOWN_TICKERS = {"BOVA11", "PETR4", "VALE3"}
SAMPLES = 200
# Só estes campos dependem de outro parâmetro: a janela longa, a venda do IFR e o vencimento da renda fixa
CROSS_FIELDS = {"long_window", "sell_above", "term"}


def targets_of(params: dict[str, StrategyParamValue]) -> list[AssetTargetDTO]:
    return cast(list[AssetTargetDTO], params.get("targets", []))


def draw(strategy, seed: int, excluded=()):
    study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=seed))
    return sample_params(strategy, study.ask(), excluded=excluded)


def fixed(strategy, values: dict):
    return sample_params(strategy, optuna.trial.FixedTrial(values))


def test_the_search_covers_every_strategy_without_an_expansion():
    keys = {strategy.key for strategy in searchable()}

    assert StrategyKey.FUND_QUOTAS not in keys
    assert StrategyKey.STATE_COMPANIES not in keys
    assert keys == {s.key for s in STRATEGIES.values() if s.requires_expansion is None}


@pytest.mark.parametrize("strategy", searchable(), ids=lambda s: s.key.value)
def test_the_drawn_params_pass_the_validation(strategy):
    refused = 0
    for seed in range(SAMPLES):
        params = draw(strategy, seed)
        errors = strategy.validate(params, KNOWN_TICKERS)
        assert set(errors) <= CROSS_FIELDS, errors
        refused += bool(errors)

    # A recusa pela regra entre dois campos é rara, e a busca a troca por outro candidato
    assert refused < SAMPLES // 2


@pytest.mark.parametrize("strategy", searchable(), ids=lambda s: s.key.value)
def test_the_own_list_of_stocks_is_never_drawn(strategy):
    for seed in range(SAMPLES):
        params = draw(strategy, seed)
        assert params.get("asset_rule") != AssetRule.CUSTOM.value
        assert "tickers" not in params
        for target in targets_of(params):
            assert target.get("kind") is not TargetKind.STOCK
            assert target.get("rule") != AssetRule.CUSTOM.value


def test_the_param_released_by_another_is_only_drawn_when_the_other_is_on():
    strategy = STRATEGIES[StrategyKey.RSI]

    off = fixed(
        strategy,
        {
            "period": 14,
            "buy_below": 30,
            "sell_above": 70,
            "cash_pct": 50,
            "asset_rule": AssetRule.MOST_TRADED.value,
            "asset_count": 10,
            "leverage": False,
        },
    )

    # Sem `target_debt` nos valores o sorteio falharia se o sorteasse; o padrão entra só para a validação
    assert off["target_debt"] == 20
    assert off["leverage"] is False
    assert strategy.validate(off, KNOWN_TICKERS) == {}
    for seed in range(SAMPLES):
        trial = optuna.create_study(
            sampler=optuna.samplers.RandomSampler(seed=seed)
        ).ask()
        params = sample_params(strategy, trial)
        assert ("target_debt" in trial.params) == params["leverage"]


@pytest.mark.parametrize("strategy", searchable(), ids=lambda s: s.key.value)
def test_an_excluded_rule_is_never_drawn(strategy):
    excluded = {AssetRule.MOST_TRADED, AssetRule.TOP_RETURN}
    for seed in range(SAMPLES):
        params = draw(strategy, seed, excluded)
        assert params.get("asset_rule") not in {r.value for r in excluded}
        for target in targets_of(params):
            assert target.get("rule") not in {r.value for r in excluded}


def test_the_excluded_rule_leaves_the_others_in_the_draw_of_the_strategy_and_of_the_target():
    drawn_rules: set[object] = set()
    drawn_target_rules: set[object] = set()
    for seed in range(SAMPLES):
        drawn_rules.add(draw(RSI, seed, {AssetRule.MOST_TRADED}).get("asset_rule"))
        for target in targets_of(
            draw(
                STRATEGIES[StrategyKey.TARGET_REBALANCE], seed, {AssetRule.MOST_TRADED}
            )
        ):
            drawn_target_rules.add(target.get("rule"))

    others = {r.value for r in AssetRule} - {"custom", "most_traded"}
    assert drawn_rules == others
    assert drawn_target_rules - {None} == others


def test_the_strategies_without_an_asset_rule_are_the_ones_the_search_skips():
    keys = {s.key for s in searchable() if not draws_asset_rule(s)}

    assert StrategyKey.RSI not in keys
    assert StrategyKey.TARGET_REBALANCE not in keys
    assert keys
    for strategy in searchable():
        assert draws_asset_rule(strategy) == any(
            "asset_rule" in draw(strategy, seed)
            or any("rule" in t for t in targets_of(draw(strategy, seed)))
            for seed in range(SAMPLES)
        )


def rebalance_weights(**weights: int) -> dict:
    values = {
        f"weight_{kind.value}": 0 for kind in TargetKind if kind is not TargetKind.STOCK
    }
    values.update({f"weight_{name}": weight for name, weight in weights.items()})
    return {
        **values,
        "target_rule": AssetRule.MOST_TRADED.value,
        "target_count": 10,
        "max_deviation": 5,
        "max_imbalance": 8,
        "cash_threshold": 1000,
        "leverage": False,
    }


def test_the_rebalance_weights_sum_the_whole_portfolio_with_the_remainder_in_the_cdi():
    strategy = STRATEGIES[StrategyKey.TARGET_REBALANCE]

    params = fixed(
        strategy,
        rebalance_weights(
            treasury_prefixed=5, treasury_ipca=5, dollar_account=5, daily_cdi=0
        ),
    )
    shares = {t.get("kind"): t["target_pct"] for t in targets_of(params)}

    assert sum(shares.values()) == MAX_TARGETS_SUM
    assert shares == {
        TargetKind.TREASURY_PREFIXED: 33,
        TargetKind.TREASURY_IPCA: 33,
        TargetKind.DOLLAR_ACCOUNT: 33,
        TargetKind.DAILY_CDI: 1,
    }
    assert strategy.validate(params, KNOWN_TICKERS) == {}


def test_a_zero_weight_removes_the_target():
    strategy = STRATEGIES[StrategyKey.TARGET_REBALANCE]

    params = fixed(strategy, rebalance_weights(rule_stocks=50, daily_cdi=50))
    kinds = [t.get("kind") for t in targets_of(params)]

    assert kinds == [TargetKind.RULE_STOCKS, TargetKind.DAILY_CDI]
    assert [t["target_pct"] for t in targets_of(params)] == [50, 50]


def test_without_any_weight_the_targets_come_empty_and_the_validation_refuses_them():
    strategy = STRATEGIES[StrategyKey.TARGET_REBALANCE]

    params = fixed(strategy, rebalance_weights())

    assert targets_of(params) == []
    assert "targets" in strategy.validate(params, KNOWN_TICKERS)


def test_the_seeds_are_split_in_contiguous_slices_with_the_extra_ones_first():
    assert split_seeds(1, 30, 6) == [(1, 5), (6, 5), (11, 5), (16, 5), (21, 5), (26, 5)]
    assert split_seeds(1, 7, 3) == [(1, 3), (4, 2), (6, 2)]
    assert split_seeds(10, 2, 6) == [(10, 1), (11, 1)]


def test_the_temperature_of_the_slice_reaches_the_plan_of_the_futures(
    events,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    planned = []

    def stop(plan, _cancel):
        planned.append(plan.temperature)
        return []

    monkeypatch.setattr(optimize_presets.monte_carlo, "run", stop)

    for temperature in (0.5, 1.5):
        play_slice(
            SliceTask(
                strategy_key=StrategyKey.FIXED_INCOME.value,
                candidates=[{}],
                seed_start=1,
                future_count=1,
                years=1,
                impact=BacktestPriceImpact.OFF,
                cash=Decimal(10000),
                contribution=Decimal(500),
                temperature=temperature,
            )
        )

    assert planned == [0.5, 1.5]


def test_the_cdi_candidate_ends_equal_to_the_reference(events):  # noqa: F811
    results = play_slice(
        SliceTask(
            strategy_key=StrategyKey.FIXED_INCOME.value,
            candidates=[{}],
            seed_start=1,
            future_count=1,
            years=1,
            impact=BacktestPriceImpact.OFF,
            cash=Decimal(10000),
            contribution=Decimal(500),
            temperature=1.0,
        )
    )

    [result] = results.futures
    assert result.net_worths == [result.reference]


def test_a_ceiling_lowers_the_drawn_maximum_keeping_the_declared_scale():
    for seed in range(SAMPLES):
        study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=seed))
        trial = study.ask()
        params = sample_params(TargetRebalance, trial, {"cash_threshold": 100_000})
        assert 1 <= cast(int, params["cash_threshold"]) <= 100_000


def test_without_a_ceiling_the_declared_range_is_drawn():
    drawn = [
        cast(int, draw(TargetRebalance, seed)["cash_threshold"])
        for seed in range(SAMPLES)
    ]

    assert max(drawn) > 100_000


def test_a_ceiling_below_the_minimum_keeps_the_minimum():
    params = sample_params(
        TargetRebalance,
        optuna.trial.FixedTrial(
            {**rebalance_weights(daily_cdi=100), "cash_threshold": 1}
        ),
        {"cash_threshold": 0},
    )

    assert params["cash_threshold"] == 1


# ---------------------------------------------------------------- repetidos


class OneSwitch(BaseStrategy):
    """Uma estratégia de um único liga/desliga: o espaço de candidatos tem dois pontos."""

    params = (
        ParamSpec(
            key="on",
            label="Ligado",
            kind=StrategyParamKind.BOOLEAN,
            default=False,
            hint="Liga ou desliga.",
        ),
    )


def attempt(number: int, params: dict) -> Attempt:
    return Attempt(number, params, [Decimal("1.5")], 1.4, 1.5)


def test_a_candidate_already_evaluated_does_not_take_a_slot_of_the_batch():
    study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=1))
    evaluated = {params_key({"on": True}): attempt(0, {"on": True})}

    asked = ask_batch(study, OneSwitch, 1, set(), evaluated, {})

    assert [params for _, params in asked.batch] == [{"on": False}]
    assert all(r.params == {"on": True} for r in asked.repeats)
    assert not asked.exhausted


def test_the_search_is_exhausted_after_enough_repeated_candidates_in_a_row():
    study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=1))
    evaluated = {
        params_key({"on": flag}): attempt(index, {"on": flag})
        for index, flag in enumerate((False, True))
    }

    asked = ask_batch(study, OneSwitch, 5, set(), evaluated, {})

    assert asked.exhausted
    assert asked.batch == []
    assert len(asked.repeats) == MAX_REPEATED_IN_A_ROW


def test_a_twin_inside_the_same_batch_is_a_repeat_and_the_batch_fills_with_new_ones():
    study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=3))

    asked = ask_batch(study, OneSwitch, 2, set(), {}, {})

    assert sorted(cast(bool, params["on"]) for _, params in asked.batch) == [
        False,
        True,
    ]
    assert not asked.exhausted


def test_the_report_marks_the_repeated_attempt_with_the_one_it_copies():
    original = attempt(0, {"on": True})
    copy = Attempt(
        1,
        {"on": True},
        original.ratios,
        original.geometric_mean_ratio,
        original.median_ratio,
        0,
    )

    assert "repeated_of" not in trial_json(original, [1], {})
    assert trial_json(copy, [1], {})["repeated_of"] == 0


def test_the_best_attempt_is_the_one_with_the_highest_geometric_mean():
    steady = Attempt(0, {"on": False}, [Decimal(1)], 1.3, 1.1)
    lucky = Attempt(1, {"on": True}, [Decimal(1)], 1.0, 2.0)

    assert best_of([steady, lucky]) is steady
    entry = trial_json(steady, [1], {})
    assert entry["geometric_mean_ratio"] == 1.3
    assert entry["median_ratio"] == 1.1


# ---------------------------------------------------------------- ações do primeiro pregão

FIRST_LISTS = {"most_traded": ["AAA", "BBB", "CCC", "DDD"], "top_dividends": ["ZZZ"]}


def test_the_picks_cut_the_first_session_list_by_the_quantity_of_the_candidate():
    params = {"asset_rule": "most_traded", "asset_count": 3}

    assert picks_of(params, FIRST_LISTS) == [
        {"rule": "most_traded", "count": 3, "tickers": ["AAA", "BBB", "CCC"]}
    ]


def test_the_picks_of_the_rebalance_come_from_the_rule_stocks_target():
    targets = [
        {"kind": TargetKind.DAILY_CDI, "target_pct": 50},
        {
            "kind": TargetKind.RULE_STOCKS,
            "target_pct": 50,
            "rule": "top_dividends",
            "count": 5,
        },
    ]
    params = cast(dict[str, StrategyParamValue], {"targets": targets})

    assert picks_of(params, FIRST_LISTS) == [
        {"rule": "top_dividends", "count": 5, "tickers": ["ZZZ"]}
    ]


def test_the_own_list_and_the_strategies_without_a_rule_have_no_picks():
    assert picks_of({"asset_rule": "custom", "asset": "AAA"}, FIRST_LISTS) == []
    assert picks_of({}, FIRST_LISTS) == []


def test_the_first_lists_come_from_the_ranking_the_strategies_read(events):  # noqa: F811
    result = play_slice(
        SliceTask(
            strategy_key=StrategyKey.BUY_AND_HOLD.value,
            candidates=[
                {
                    "asset_rule": "most_traded",
                    "asset_count": 2,
                    "leverage": False,
                    "target_debt": 20,
                }
            ],
            seed_start=1,
            future_count=1,
            years=1,
            impact=BacktestPriceImpact.OFF,
            cash=Decimal(10000),
            contribution=Decimal(500),
            temperature=1.0,
        )
    )

    assert set(result.first_lists) == {"most_traded"}
    assert result.first_lists["most_traded"]


# ---------------------------------------------------------------- candidato no espaço de busca

REBALANCE = STRATEGIES[StrategyKey.TARGET_REBALANCE]
REBALANCE_BASE: dict[str, StrategyParamValue] = {
    "max_deviation": 2,
    "max_imbalance": 28,
    "cash_threshold": 8,
    "leverage": False,
    "target_debt": 20,
}


def rule_target(pct: int) -> AssetTargetDTO:
    return {
        "kind": TargetKind.RULE_STOCKS,
        "rule": "most_traded",
        "count": 3,
        "target_pct": pct,
    }


def kind_target(kind: TargetKind, pct: int) -> AssetTargetDTO:
    return {"kind": kind, "target_pct": pct}


def test_a_drawn_candidate_fits_the_space_and_returns_the_values_of_the_draw():
    params = draw(RSI, 5)

    values, sampled = fit_to_space(RSI, params)

    assert sampled == params
    assert fixed(RSI, values) == params


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"period": 9999}, "period"),
        ({"asset_rule": "custom"}, "asset_rule"),
        ({"retired_param": 3}, "retired_param"),
    ],
)
def test_a_candidate_outside_the_space_is_refused_saying_which_parameter(
    change, reason
):
    params = {**draw(RSI, 5), **change}

    with pytest.raises(OutsideSpaceError, match=reason):
        fit_to_space(RSI, params)


def test_a_candidate_with_an_excluded_rule_is_refused_saying_the_rule():
    params = {**draw(RSI, 5), "asset_rule": "most_traded"}

    with pytest.raises(OutsideSpaceError, match="most_traded"):
        fit_to_space(RSI, params, excluded={AssetRule.MOST_TRADED})
    values, _ = fit_to_space(RSI, params)
    assert values["asset_rule"] == "most_traded"


def test_a_target_with_an_excluded_rule_is_refused_saying_the_rule():
    params = {
        **REBALANCE_BASE,
        "targets": [rule_target(60), kind_target(TargetKind.DAILY_CDI, 40)],
    }

    with pytest.raises(OutsideSpaceError, match="target_rule = 'most_traded'"):
        fit_to_space(REBALANCE, params, excluded={AssetRule.MOST_TRADED})


def test_a_candidate_lacking_a_parameter_the_space_draws_is_refused():
    params = draw(RSI, 5)
    del params["period"]

    with pytest.raises(OutsideSpaceError, match="period"):
        fit_to_space(RSI, params)


def test_the_ceiling_of_the_search_limits_the_candidate_too():
    params = {**REBALANCE_BASE, "targets": [kind_target(TargetKind.DAILY_CDI, 100)]}
    params["cash_threshold"] = 5000

    with pytest.raises(OutsideSpaceError, match="cash_threshold"):
        fit_to_space(REBALANCE, params, {"cash_threshold": 1000})
    values, _ = fit_to_space(REBALANCE, params, {"cash_threshold": 5000})
    assert values["cash_threshold"] == 5000


def test_the_permanent_portfolio_fits_whatever_the_order_of_its_targets():
    permanent = next(
        p for p in presets_of(StrategyKey.TARGET_REBALANCE) if "permanent" in p.key
    )

    values, sampled = fit_to_space(REBALANCE, permanent.params)

    assert values["weight_rule_stocks"] == 25
    assert values["target_count"] == 10
    assert sorted(t["target_pct"] for t in targets_of(sampled)) == [25] * 4


def test_targets_that_the_weights_only_reach_with_a_bigger_sum_still_fit():
    targets = [
        rule_target(52),
        kind_target(TargetKind.DAILY_CDI, 7),
        kind_target(TargetKind.TREASURY_IPCA, 34),
        kind_target(TargetKind.DOLLAR_ACCOUNT, 7),
    ]

    values, sampled = fit_to_space(REBALANCE, {**REBALANCE_BASE, "targets": targets})

    assert all(cast(int, values[k]) % 5 == 0 for k in values if k.startswith("weight_"))
    assert {t.get("kind"): t["target_pct"] for t in targets_of(sampled)} == {
        t.get("kind"): t["target_pct"] for t in targets
    }


def test_targets_no_weights_of_the_space_reproduce_are_refused():
    targets = [rule_target(97), kind_target(TargetKind.DAILY_CDI, 3)]

    with pytest.raises(OutsideSpaceError, match="percentuais"):
        fit_to_space(REBALANCE, {**REBALANCE_BASE, "targets": targets})


def test_a_target_of_a_single_stock_is_outside_the_space():
    targets: list[AssetTargetDTO] = [{"ticker": "BOVA11", "target_pct": 60}]

    with pytest.raises(OutsideSpaceError, match="ticker"):
        fit_to_space(REBALANCE, {**REBALANCE_BASE, "targets": targets})


# ---------------------------------------------------------------- estudo salvo


class FakeRound:
    """A rodada da partida trocada por uma nota de cada candidato calculada dos parâmetros dele; guarda cada candidato jogado."""

    def __init__(self) -> None:
        self.played: list[str] = []
        self.interrupt_on_call: int | None = None
        self.calls = 0

    def __call__(self, pool, strategy, candidates, args):
        self.calls += 1
        if self.calls == self.interrupt_on_call:
            raise KeyboardInterrupt
        self.played += [params_key(params) for params in candidates]
        ratios = [
            [Decimal(zlib.crc32(params_key(params).encode()) % 1000) / 500]
            * args.futures
            for params in candidates
        ]
        return ratios, {"most_traded": ["AAA", "BBB"]}


@pytest.fixture
def fake_round(monkeypatch):
    fake = FakeRound()
    monkeypatch.setattr(optimize_presets, "evaluate", fake)
    return fake


def run_search(out_dir: Path, *options: str) -> dict:
    args = parse_args(["rsi", "--out-dir", str(out_dir), "--batch-size", "4", *options])
    optimize(None, RSI, args, KNOWN_TICKERS)  # pyright: ignore[reportArgumentType]
    return json.loads((out_dir / "rsi.json").read_text(encoding="utf-8"))


def test_a_second_run_plays_only_the_candidates_the_saved_study_lacks(
    tmp_path, fake_round
):
    run_search(tmp_path, "--trials", "4")
    report = run_search(tmp_path, "--trials", "8")

    assert len(fake_round.played) == 8
    assert len(set(fake_round.played)) == 8
    # O JSON regravado mostra o estudo inteiro, as duas execuções
    played = [t for t in report["trials"] if "repeated_of" not in t]
    assert [t["number"] for t in report["trials"]] == list(range(len(report["trials"])))
    assert len(played) == 8
    assert report["first_session_lists"] == {"most_traded": ["AAA", "BBB"]}


def test_a_run_with_the_total_already_reached_plays_nothing(tmp_path, fake_round):
    run_search(tmp_path, "--trials", "4")
    run_search(tmp_path, "--trials", "4")

    assert len(fake_round.played) == 4


@pytest.mark.parametrize(
    ("option", "value", "label"),
    [
        ("--futures", "3", "futuros"),
        ("--years", "3", "anos"),
        ("--seed-start", "5", "primeira semente"),
        ("--impact", "realistic", "impacto"),
        ("--cash", "20000", "caixa inicial"),
        ("--contribution", "999", "aporte mensal"),
        ("--batch-size", "3", "tamanho do lote"),
        ("--temperature", "0.5", "temperatura"),
    ],
)
def test_a_run_with_another_configuration_is_refused_saying_what_differs(
    tmp_path, fake_round, option, value, label
):
    run_search(tmp_path, "--trials", "4")

    with pytest.raises(SystemExit) as refused:
        run_search(tmp_path, "--trials", "8", option, value)

    assert label in str(refused.value)
    assert len(fake_round.played) == 4


def test_fresh_erases_the_saved_study_and_starts_over(tmp_path, fake_round):
    run_search(tmp_path, "--trials", "4")
    report = run_search(tmp_path, "--trials", "4", "--fresh")

    assert len(fake_round.played) == 8
    assert len(report["trials"]) == 4


def test_the_batch_open_when_a_run_stopped_leaves_the_budget_and_is_asked_again(
    tmp_path, fake_round
):
    fake_round.interrupt_on_call = 2
    with pytest.raises(KeyboardInterrupt):
        run_search(tmp_path, "--trials", "8")
    assert len(fake_round.played) == 4

    report = run_search(tmp_path, "--trials", "8")

    assert len(fake_round.played) == 8
    assert len(set(fake_round.played)) == 8
    assert len([t for t in report["trials"] if "repeated_of" not in t]) == 8


def test_a_study_saved_with_another_score_is_refused_pointing_to_the_recalibration(
    tmp_path, fake_round
):
    run_search(tmp_path, "--trials", "4")
    study = optuna.load_study(
        study_name="rsi", storage=f"sqlite:///{(tmp_path / 'studies.db').as_posix()}"
    )
    old = dict(study.user_attrs["config"])
    del old["objective"]
    study.set_user_attr("config", old)

    with pytest.raises(SystemExit) as refused:
        run_search(tmp_path, "--trials", "8")

    assert "nota" in str(refused.value)
    assert "--recalibrate" in str(refused.value)
    assert len(fake_round.played) == 4


def write_saved_best(out_dir: Path, params: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "rsi.json").write_text(
        json.dumps({"best": {"params": params}}), encoding="utf-8"
    )


def rsi_default() -> dict:
    return next(iter(presets_of(StrategyKey.RSI))).params


def test_the_recalibration_plays_first_the_catalog_presets_and_the_saved_best(
    tmp_path, fake_round
):
    saved_best = {**rsi_default(), "period": 17}
    write_saved_best(tmp_path, saved_best)

    catalog = [p.params for p in presets_of(StrategyKey.RSI)]
    queued = [*catalog, saved_best]

    report = run_search(tmp_path, "--trials", str(len(queued)), "--recalibrate")

    assert fake_round.played == [params_key(params) for params in queued]
    assert [t["params"] for t in report["trials"]] == queued


def test_the_recalibration_erases_the_saved_study_even_with_another_configuration(
    tmp_path, fake_round
):
    run_search(tmp_path, "--trials", "4", "--futures", "3")

    report = run_search(tmp_path, "--trials", "4", "--recalibrate")

    assert len(report["trials"]) == 4
    assert report["config"]["seeds"] == list(range(1, 31))


def test_the_recalibration_queues_a_candidate_repeated_between_the_sources_once(
    tmp_path, fake_round, capsys
):
    write_saved_best(tmp_path, rsi_default())

    run_search(tmp_path, "--trials", "4", "--recalibrate")

    assert fake_round.played.count(params_key(rsi_default())) == 1
    assert "repete" in capsys.readouterr().out


def test_the_recalibration_skips_the_saved_best_that_left_the_space_saying_why(
    tmp_path, fake_round, capsys
):
    write_saved_best(tmp_path, {**rsi_default(), "period": 9999, "retired_param": 1})

    run_search(tmp_path, "--trials", "4", "--recalibrate")

    out = capsys.readouterr().out
    assert "melhor do relatório salvo pulado" in out
    assert "period" in out
    assert fake_round.played[0] == params_key(rsi_default())
    assert len(fake_round.played) == 4


def test_the_recalibration_without_a_saved_report_queues_only_the_presets(
    tmp_path, fake_round
):
    run_search(tmp_path / "other", "--trials", "4")
    (tmp_path / "other" / "rsi.json").unlink()

    run_search(tmp_path / "other", "--trials", "4", "--recalibrate")

    assert fake_round.played[4] == params_key(rsi_default())


def test_the_candidates_queued_survive_an_interrupted_first_run(tmp_path, fake_round):
    write_saved_best(tmp_path, {**rsi_default(), "period": 17})
    fake_round.interrupt_on_call = 1
    with pytest.raises(KeyboardInterrupt):
        run_search(tmp_path, "--trials", "4", "--recalibrate")

    run_search(tmp_path, "--trials", "4")

    assert fake_round.played[0] == params_key(rsi_default())


def test_excluding_every_rule_is_an_argument_error(capsys):
    every = [rule.value for rule in AssetRule if rule is not AssetRule.CUSTOM]

    with pytest.raises(SystemExit):
        parse_args(["rsi", "--exclude-rules", *every])

    assert "regra" in capsys.readouterr().err


def test_an_unknown_rule_to_exclude_is_an_argument_error():
    with pytest.raises(SystemExit):
        parse_args(["rsi", "--exclude-rules", "custom"])


def test_a_run_with_excluded_rules_never_asks_for_them(tmp_path, fake_round):
    report = run_search(tmp_path, "--trials", "8", "--exclude-rules", "most_traded")

    assert report["config"]["exclude_rules"] == ["most_traded"]
    assert {t["params"]["asset_rule"] for t in report["trials"]} - {"most_traded"}
    assert all(t["params"]["asset_rule"] != "most_traded" for t in report["trials"])


def test_a_study_saved_with_other_excluded_rules_is_refused_saying_what_differs(
    tmp_path, fake_round
):
    run_search(tmp_path, "--trials", "4", "--exclude-rules", "most_traded")

    with pytest.raises(SystemExit) as refused:
        run_search(tmp_path, "--trials", "8")

    assert "regras excluídas" in str(refused.value)
    assert "most_traded" in str(refused.value)
    assert len(fake_round.played) == 4


def test_a_study_saved_before_the_excluded_rules_resumes_without_them(
    tmp_path, fake_round
):
    run_search(tmp_path, "--trials", "4")
    study = optuna.load_study(
        study_name="rsi", storage=f"sqlite:///{(tmp_path / 'studies.db').as_posix()}"
    )
    old = dict(study.user_attrs["config"])
    del old["exclude_rules"]
    study.set_user_attr("config", old)

    run_search(tmp_path, "--trials", "8")

    assert len(fake_round.played) == 8


def test_the_recalibration_skips_the_candidate_with_an_excluded_rule_saying_the_rule(
    tmp_path, fake_round, capsys
):
    assert rsi_default()["asset_rule"] == "most_traded"

    run_search(
        tmp_path, "--trials", "4", "--recalibrate", "--exclude-rules", "most_traded"
    )

    out = capsys.readouterr().out
    assert "pulado, fora do espaço de busca" in out
    assert "asset_rule = 'most_traded'" in out
    assert params_key(rsi_default()) not in fake_round.played


def test_the_strategies_without_an_asset_rule_leave_the_search_saying_why(capsys):
    without = next(s for s in searchable() if not draws_asset_rule(s))

    kept = skip_without_rule([RSI, without])

    assert kept == [RSI]
    assert without.key.value in capsys.readouterr().out
    with pytest.raises(SystemExit):
        skip_without_rule([without])
