from datetime import date

from pydantic import Field

from backend.core.dto.base import BaseDTO


class ChangeGroupDTO(BaseDTO):
    title: str = Field(description="Título do grupo, como Novidades ou Correções")
    items: list[str] = Field(description="Uma mudança por item")


class ReleaseNotesDTO(BaseDTO):
    version: str = Field(description="Número da versão (SemVer)")
    name: str = Field(description="Nome da versão; vazio quando ela não tem")
    released_on: date = Field(description="Data de lançamento")
    summary: list[str] = Field(description="Resumo da versão, uma frase por item")
    notice: str = Field(
        description="Aviso sobre o que continua valendo para quem atualiza"
    )
    breaking: bool = Field(description="Se a versão quebra a compatibilidade")
    groups: list[ChangeGroupDTO] = Field(
        description="Mudanças por grupo, com as quebras por último"
    )
