"""Leitura do CSV do Investing.com: os números no formato brasileiro e a linha que recusa o arquivo."""

from __future__ import annotations

from io import BytesIO

import pytest
from fastapi import UploadFile

from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.features.import_data.importer_service import from_csv

HEADER = '"Data","Último","Abertura","Máxima","Mínima","Vol."'
GOOD = '"20.02.2026","25,00","24,88","25,48","24,86","30,94K"'


def read(*lines: str):
    content = "\n".join([HEADER, *lines]).encode()
    return from_csv(UploadFile(BytesIO(content), filename="ativo.csv"))


def test_the_brazilian_numbers_are_read_with_thousands_and_volume_suffix():
    df = read(GOOD, '"19.02.2026","1.234,56","1.200,00","1.300,10","1.199,99","1,5B"')

    first = df.loc["2026-02-20"]
    assert (first["Close"], first["Open"], first["Volume"]) == (25.0, 24.88, 30940.0)
    second = df.loc["2026-02-19"]
    assert (second["Close"], second["High"]) == (1234.56, 1300.1)
    assert second["Volume"] == 1.5e9


def test_a_price_with_a_decimal_point_keeps_its_value():
    df = read('"20.02.2026","25.10","24.88","25.48","24.86","1000"')

    assert df["Close"].tolist() == [25.1]


@pytest.mark.parametrize("volume", ["", "-"])
def test_a_day_without_volume_counts_as_zero(volume: str):
    df = read(f'"20.02.2026","25,00","24,88","25,48","24,86","{volume}"')

    assert df["Volume"].tolist() == [0.0]


@pytest.mark.parametrize(
    ("line", "problem"),
    [
        ('"2026-02-19","25,00","24,88","25,48","24,86","1K"', "data"),
        ('"","25,00","24,88","25,48","24,86","1K"', "data"),
        ('"19.02.2026","","24,88","25,48","24,86","1K"', "Último"),
        ('"19.02.2026","25,00","0,00","25,48","24,86","1K"', "Abertura"),
        ('"19.02.2026","25,00","24,88","abc","24,86","1K"', "Máxima"),
        ('"19.02.2026","25,00","24,88","25,48","24,86","muito"', "volume"),
    ],
)
def test_a_line_that_cannot_be_read_refuses_the_file(line: str, problem: str):
    with pytest.raises(UnprocessableEntityError) as refused:
        read(GOOD, "", line)

    assert "Linha 4" in str(refused.value.detail)
    assert problem in str(refused.value.detail)


@pytest.mark.parametrize(
    ("content", "problem"),
    [
        (b"Date,Price,Open,High,Low,Vol.\n01/02/2024,10,10,10,10,1K\n", "Último"),
        (f"{HEADER}\n{GOOD}".encode("latin-1"), "UTF-8"),
        (f"{HEADER}\n{GOOD}".replace('","', '";"').encode(), "vírgula"),
        (f"{HEADER}\n{GOOD},1,2".encode(), "vírgula"),
        (b"", "vírgula"),
    ],
    ids=["colunas", "codificacao", "separador", "colunas_a_mais", "vazio"],
)
def test_a_file_out_of_the_format_is_refused_saying_what_it_needs(
    content: bytes, problem: str
):
    with pytest.raises(UnprocessableEntityError) as refused:
        from_csv(UploadFile(BytesIO(content), filename="ativo.csv"))

    assert problem in str(refused.value.detail)
