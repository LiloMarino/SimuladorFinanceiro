"""O título e as notas da release saem da seção da versão no CHANGELOG.md, com ou sem nome."""

from pathlib import Path

import pytest

from scripts import release

NAMED = """# Changelog

## 3.0.0 Governo & Política (25/10/2026)

Resumo da versão.

### Novidades

- Adicionada a eleição

## 2.3.0 (24/10/2026)

### Novidades

- Adicionado o preset
"""


@pytest.fixture
def changelog(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "CHANGELOG.md"
    monkeypatch.setattr(release, "CHANGELOG_PATH", path)
    return path


def at_version(monkeypatch: pytest.MonkeyPatch, version: release.Version) -> None:
    monkeypatch.setattr(release, "current_version", lambda: version)


def test_title_carries_the_name_of_the_version(
    changelog: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    changelog.write_text(NAMED, encoding="utf-8")
    at_version(monkeypatch, (3, 0, 0))

    assert release.title() == 0
    assert capsys.readouterr().out.strip() == "v3.0.0 Governo & Política"


def test_title_is_the_bare_number_without_a_name(
    changelog: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    changelog.write_text(NAMED, encoding="utf-8")
    at_version(monkeypatch, (2, 3, 0))

    assert release.title() == 0
    assert capsys.readouterr().out.strip() == "v2.3.0"


def test_notes_of_a_named_version_stop_at_the_next_section(
    changelog: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    changelog.write_text(NAMED, encoding="utf-8")
    at_version(monkeypatch, (3, 0, 0))

    assert release.notes() == 0
    notes = capsys.readouterr().out
    assert notes.startswith("Resumo da versão.")
    assert "Adicionada a eleição" in notes
    assert "Adicionado o preset" not in notes


def test_section_is_found_with_or_without_a_name(
    changelog: Path,
) -> None:
    changelog.write_text(NAMED, encoding="utf-8")

    assert release.has_changelog_section((3, 0, 0))
    assert release.has_changelog_section((2, 3, 0))
    assert not release.has_changelog_section((3, 1, 0))


def test_missing_section_is_reported(
    changelog: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    changelog.write_text(NAMED, encoding="utf-8")
    at_version(monkeypatch, (9, 9, 9))

    assert release.title() == 1
    assert release.notes() == 1


DOCS_WARNING = "a documentação da 5.1 não está congelada"


@pytest.fixture
def docs_versions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "versions.json"
    monkeypatch.setattr(release, "DOCS_VERSIONS_PATH", path)
    return path


@pytest.mark.parametrize(
    ("content", "warns"),
    [('["5.1", "5.0"]', False), ('["5.0"]', True), (None, True)],
)
@pytest.mark.parametrize(
    ("bumped", "exit_code"), [((5, 1, 2), 0), ((5, 1, 3), 1)], ids=["ok", "behind"]
)
def test_check_warns_about_docs_without_changing_the_exit_code(
    docs_versions: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    content: str | None,
    warns: bool,
    bumped: release.Version,
    exit_code: int,
) -> None:
    if content is not None:
        docs_versions.write_text(content, encoding="utf-8")
    at_version(monkeypatch, (5, 1, 2))
    monkeypatch.setattr(release, "bumped_version", lambda: bumped)

    assert release.check() == exit_code
    assert (DOCS_WARNING in capsys.readouterr().err) is warns


@pytest.mark.parametrize(
    ("content", "warns"),
    [('["5.1"]', False), ('["5.0"]', True), (None, True)],
)
def test_prepare_warns_about_docs_without_changing_the_exit_code(
    changelog: Path,
    docs_versions: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    content: str | None,
    warns: bool,
) -> None:
    if content is not None:
        docs_versions.write_text(content, encoding="utf-8")
    # Versão já gravada e com seção no changelog: o preparo só lê o repositório
    changelog.write_text("## 5.1.0 (22/12/2026)\n", encoding="utf-8")
    at_version(monkeypatch, (5, 1, 0))
    monkeypatch.setattr(release, "bumped_version", lambda: (5, 1, 0))
    monkeypatch.setattr(release, "last_tag_version", lambda: (5, 0, 0))
    monkeypatch.setattr(release, "run", lambda *command: "")

    assert release.prepare(None) == 0
    assert (DOCS_WARNING in capsys.readouterr().err) is warns


def test_prepending_keeps_one_header_and_a_blank_line_between_sections(
    changelog: Path,
) -> None:
    changelog.write_text(
        "# Changelog\n\nIntro\n\n## 3.0.0 Nome (25/10/2026)\n\n- Novo\n"
        "# Changelog\n\nIntro\n\n## 2.3.0 (24/10/2026)\n\n- Antigo\n",
        encoding="utf-8",
    )

    release.keep_single_header()

    assert changelog.read_text(encoding="utf-8") == (
        "# Changelog\n\nIntro\n\n## 3.0.0 Nome (25/10/2026)\n\n- Novo\n\n"
        "## 2.3.0 (24/10/2026)\n\n- Antigo\n"
    )
