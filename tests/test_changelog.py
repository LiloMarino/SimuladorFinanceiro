import re
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core import changelog
from backend.core.changelog import get_changelog
from backend.core.dto.changelog import ReleaseNotesDTO
from backend.core.utils import PROJECT_ROOT
from backend.routes import version as version_routes
from scripts.release import heading_pattern, parse_version


@pytest.fixture(autouse=True)
def fresh_cache() -> Generator[None]:
    get_changelog.cache_clear()
    yield
    get_changelog.cache_clear()


def release(number: str) -> ReleaseNotesDTO:
    return next(item for item in get_changelog() if item.version == number)


def texts(item: ReleaseNotesDTO) -> list[str]:
    grouped = [text for group in item.groups for text in group.items]
    return [*item.summary, item.notice, *grouped]


def test_every_section_of_the_real_file_is_read():
    raw = (PROJECT_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## .+$", raw, flags=re.MULTILINE)

    releases = get_changelog()

    assert len(releases) == len(headings)
    # O leitor e o script de release concordam sobre o título de cada seção
    for heading, item in zip(headings, releases, strict=True):
        match = re.match(heading_pattern(parse_version(item.version)), heading)
        assert match is not None, heading
        assert (match["name"] or "") == item.name


def test_real_file_delivers_clean_texts():
    for item in get_changelog():
        assert item.released_on.year >= 2026
        assert item.notice
        assert item.groups and all(group.items for group in item.groups)
        for text in texts(item):
            assert text.strip() == text and text
            assert "##" not in text
            # O negrito chega em par, para a tela destacar o trecho
            assert "**" not in re.sub(r"\*\*[^*]+\*\*", "", text), text


def test_breaking_release_keeps_the_specific_notice_and_lists_breaks_last():
    item = release("5.0.0")

    assert item.breaking
    assert item.name == "Futuros e estratégias"
    assert item.notice.startswith("As partidas salvas e os ativos importados da 4.x")
    assert item.notice.endswith("O `config.toml` continua valendo.")
    assert item.groups[-1].title == "Quebras"
    assert len(item.summary) > 1
    assert not release("5.1.0").breaking


def test_default_breaking_paragraph_is_the_notice_when_it_is_the_only_one():
    item = release("4.0.0")

    assert item.breaking
    assert item.notice.startswith("**Atenção, esta versão quebra a compatibilidade:**")


def test_release_without_name_and_summary():
    item = release("2.3.0")

    assert item.name == ""
    assert item.summary == []
    assert item.released_on.isoformat() == "2026-10-24"
    assert not item.breaking


def test_bulleted_summary_and_first_major_keep_their_content():
    assert release("3.0.0").summary[0].startswith("A expansão Governo & Política")
    first = release("2.0.0")

    assert first.summary[0].startswith("**Acesso antecipado.** A primeira versão")
    assert first.summary[-1].startswith("**Postgres embarcado**")
    assert first.breaking
    assert first.notice.endswith("nas partidas salvas sozinhas.")


def test_missing_file_gives_an_empty_list(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(changelog, "resource_path", lambda name: tmp_path / name)

    assert get_changelog() == []


def test_route_answers_when_the_installed_version_has_no_section(monkeypatch):
    monkeypatch.setattr(version_routes, "get_version", lambda: "99.0.0")
    app = FastAPI()
    app.include_router(version_routes.version_router)

    response = TestClient(app).get("/api/version/changelog")

    assert response.status_code == 200
    body = response.json()
    assert body["installed_version"] == "99.0.0"
    assert all(item["version"] != "99.0.0" for item in body["releases"])
    assert body["releases"][0]["released_on"].count("-") == 2
