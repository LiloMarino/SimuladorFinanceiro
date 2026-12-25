"""O nome que a linha de comando recebe e a receita que ele grava."""

from scripts.guided.recipes.election import Election
from scripts.guided.recipes.first_match import FirstMatch
from scripts.guided.recipes.fund import Fund
from scripts.guided.recipes.government import Government
from scripts.guided.recipes.loan import Loan
from scripts.guided.recorder import Recipe

RECIPES: dict[str, type[Recipe]] = {
    "first-match": FirstMatch,
    "loan": Loan,
    "election": Election,
    "government": Government,
    "fund": Fund,
}
