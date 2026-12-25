from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.core.changelog import get_changelog
from backend.core.dto.changelog import ReleaseNotesDTO
from backend.core.version import get_version
from backend.routes.tags import ApiTag

version_router = APIRouter(prefix="/api/version", tags=[ApiTag.VERSION])


class VersionResponse(BaseModel):
    version: str


class ChangelogResponse(BaseModel):
    installed_version: str = Field(description="Versão do app em execução (SemVer)")
    releases: list[ReleaseNotesDTO] = Field(
        description="Versões do changelog, da mais nova para a mais antiga"
    )


@version_router.get(
    "",
    response_model=VersionResponse,
    summary="Obter a versão do app",
    description="Retorna a versão do Simulador Financeiro em execução (SemVer).",
)
def get_app_version():
    return VersionResponse(version=get_version())


@version_router.get(
    "/changelog",
    response_model=ChangelogResponse,
    summary="Obter as novidades de cada versão",
    description=(
        "Retorna a versão em execução e as seções do CHANGELOG.md já estruturadas. "
        "Sem o arquivo, a lista vem vazia."
    ),
)
def get_app_changelog():
    return ChangelogResponse(installed_version=get_version(), releases=get_changelog())
