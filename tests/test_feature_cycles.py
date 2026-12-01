"""As features só se importam numa direção: quem orquestra importa quem é orquestrado."""

import ast
from collections import defaultdict
from pathlib import Path

FEATURES_DIR = Path(__file__).resolve().parents[1] / "backend" / "features"
PREFIX = "backend.features"

type Edges = dict[tuple[str, str], set[str]]


def _is_type_checking(test: ast.expr) -> bool:
    """`TYPE_CHECKING` ou `typing.TYPE_CHECKING` como condição do `if`."""
    if isinstance(test, ast.Name):
        return test.id == "TYPE_CHECKING"
    return isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING"


def _feature_of_module(module: str) -> str | None:
    """A feature de um módulo `backend.features.<feature>...`; nenhuma fora dessa árvore."""
    parts = module.split(".")
    if module.startswith(PREFIX + ".") and len(parts) > 2:
        return parts[2]
    return None


def _imported_features(node: ast.Import | ast.ImportFrom) -> set[str]:
    if isinstance(node, ast.Import):
        found = {_feature_of_module(alias.name) for alias in node.names}
    elif node.module == PREFIX:
        found = {alias.name for alias in node.names}
    else:
        found = {_feature_of_module(node.module or "")}
    return {name for name in found if name}


def _runtime_imports(tree: ast.AST) -> set[str]:
    """As features importadas no nível do módulo e dentro de funções, sem o bloco `if TYPE_CHECKING:`."""
    features: set[str] = set()

    def visit(node: ast.AST) -> None:
        if isinstance(node, ast.Import | ast.ImportFrom):
            features.update(_imported_features(node))
            return
        if isinstance(node, ast.If) and _is_type_checking(node.test):
            for child in node.orelse:
                visit(child)
            return
        for child in ast.iter_child_nodes(node):
            visit(child)

    visit(tree)
    return features


def _import_edges() -> Edges:
    """Para cada par (feature, feature importada), os arquivos da primeira que importam a segunda."""
    edges: Edges = defaultdict(set)
    for path in sorted(FEATURES_DIR.rglob("*.py")):
        relative = path.relative_to(FEATURES_DIR)
        source = relative.parts[0].removesuffix(".py")
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for target in _runtime_imports(tree):
            if target != source:
                edges[source, target].add(relative.as_posix())
    return edges


def _cycles(edges: Edges) -> list[str]:
    lines = []
    for first, second in sorted(edges):
        if first < second and (second, first) in edges:
            lines.append(
                f"{first} <-> {second}\n"
                f"  {first} importa {second} em: {', '.join(sorted(edges[first, second]))}\n"
                f"  {second} importa {first} em: {', '.join(sorted(edges[second, first]))}"
            )
    return lines


def test_features_do_not_import_each_other_in_both_directions() -> None:
    cycles = _cycles(_import_edges())

    assert not cycles, (
        "Pares de features que se importam nos dois sentidos fora de TYPE_CHECKING:\n"
        + "\n".join(cycles)
    )


def test_the_check_ignores_imports_under_type_checking() -> None:
    tree = ast.parse(
        "from typing import TYPE_CHECKING\n"
        "if TYPE_CHECKING:\n"
        "    from backend.features.funds.fund_book import Fund\n"
        "def run():\n"
        "    from backend.features.credit.price import ZERO\n"
    )

    assert _runtime_imports(tree) == {"credit"}


def test_the_check_reports_the_pair_and_the_files() -> None:
    edges: Edges = {
        ("a", "b"): {"a/x.py"},
        ("b", "a"): {"b/y.py"},
        ("a", "c"): {"a/z.py"},
    }

    [report] = _cycles(edges)

    assert "a <-> b" in report
    assert "a/x.py" in report
    assert "b/y.py" in report
