"""
Roteiro curto usado só pelos testes do motor da partida guiada: contratar um empréstimo e
deixar dois meses passarem na passagem rápida. Lê apenas o que o teste confere.
"""

from datetime import date
from typing import Any

from scripts.guided.recorder import (
    GUIDED_MATCH,
    NewMatch,
    Read,
    Recipe,
    Recorder,
    read,
)

LOAN_AMOUNT = "2000"
TERM_MONTHS = 12
ARRIVAL = date(2019, 3, 1)


class Loan(Recipe):
    output = GUIDED_MATCH / "lib" / "fixtures" / "loan.frames.ts"
    origin = NewMatch(
        {
            "game_type": "CLASSIC",
            "start_date": "2019-01-01",
            "end_date": "2019-12-31",
            "starting_cash": "10000",
            "monthly_salary": "0",
            "monthly_expense": "0",
            "unexpected_per_year": 0,
            "monthly_contribution": "0",
        }
    )

    def reads(self, recorder: Recorder) -> list[Read]:
        return [read("/api/portfolio"), read("/api/credit")]

    def run(self, recorder: Recorder) -> None:
        recorder.snapshot("inicio")
        recorder.act(
            "emprestimo",
            "post",
            "/api/credit/loans",
            {"amount": LOAN_AMOUNT, "term_months": TERM_MONTHS},
        )
        recorder.fast_forward(ARRIVAL)

    def exports(self, recorder: Recorder) -> dict[str, Any]:
        return {
            "amount": LOAN_AMOUNT,
            "termMonths": TERM_MONTHS,
            "frameOf": {
                "loan": recorder.index_of("emprestimo"),
                "arrival": len(recorder.frames) - 1,
            },
        }
