import re
from datetime import date
from functools import cache

from backend.core.dto.changelog import ChangeGroupDTO, ReleaseNotesDTO
from backend.core.utils import resource_path

# O título de cada versão, no mesmo formato que o `scripts/release.py` procura
HEADING = re.compile(
    r"^## (?P<number>\d+\.\d+\.\d+)(?: (?P<name>.+?))? \((?P<day>\d{2})/(?P<month>\d{2})/(?P<year>\d{4})\)$",
    re.MULTILINE,
)
# Os parágrafos padrão que o `cliff.toml` escreve
KEPT_NOTICE = "Suas partidas salvas e o `config.toml` continuam valendo."
BREAKING_NOTICE = "**Atenção, esta versão quebra a compatibilidade:**"
BREAKING_GROUP = "Quebras"
# Ponto, espaço e maiúscula: os números de versão, como 4.x e 5.0, ficam inteiros
SENTENCE_BREAK = re.compile(r"(?<=\.) (?=[A-ZÀ-ÖØ-Þ])")


@cache
def get_changelog() -> list[ReleaseNotesDTO]:
    """As versões do `CHANGELOG.md`, que vai junto no executável, da mais nova para a mais antiga."""
    path = resource_path("CHANGELOG.md")
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    headings = list(HEADING.finditer(text))
    ends = [heading.start() for heading in headings[1:]] + [len(text)]
    return [
        _parse_release(heading, text[heading.end() : end])
        for heading, end in zip(headings, ends, strict=False)
    ]


def _parse_release(heading: re.Match[str], body: str) -> ReleaseNotesDTO:
    preamble, *sections = re.split(r"^### ", body, flags=re.MULTILINE)
    summary, notices = _parse_preamble(preamble)
    groups = [_parse_group(section) for section in sections]
    groups.sort(key=lambda group: group.title == BREAKING_GROUP)
    # O parágrafo padrão de quebra só vira o texto do aviso quando é o único
    specific = [line for line in notices if not line.startswith(BREAKING_NOTICE)]
    return ReleaseNotesDTO(
        version=heading["number"],
        name=heading["name"] or "",
        released_on=date(
            int(heading["year"]), int(heading["month"]), int(heading["day"])
        ),
        summary=summary,
        notice=" ".join(specific or notices),
        breaking=any(line.startswith("**Atenção") for line in notices)
        or any(group.title == BREAKING_GROUP for group in groups),
        groups=groups,
    )


def _parse_preamble(preamble: str) -> tuple[list[str], list[str]]:
    """
    O que abre a seção, em resumo e avisos. O resumo é o primeiro parágrafo, uma frase
    por item, mais as listas; os demais parágrafos são avisos de compatibilidade.
    """
    summary: list[str] = []
    notices: list[str] = []
    blocks = [block.strip() for block in re.split(r"\n\s*\n", preamble)]
    for position, block in enumerate(filter(None, blocks)):
        if block.startswith("- "):
            summary += _list_items(block)
        elif position == 0 and not block.startswith((KEPT_NOTICE, BREAKING_NOTICE)):
            summary += SENTENCE_BREAK.split(_unwrap(block))
        else:
            notices.append(_unwrap(block))
    return summary, notices


def _parse_group(section: str) -> ChangeGroupDTO:
    title, _, body = section.partition("\n")
    return ChangeGroupDTO(title=title.strip(), items=_list_items(body))


def _list_items(block: str) -> list[str]:
    items = re.split(r"^- ", block, flags=re.MULTILINE)
    return [_unwrap(item) for item in items if item.strip()]


def _unwrap(text: str) -> str:
    return " ".join(text.split())
