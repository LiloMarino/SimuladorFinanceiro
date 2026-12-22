"""
Cotações fixas da demonstração, baixadas do yfinance uma vez e versionadas em `data/`.

A gravação importa estes CSVs em vez de buscar na rede, para sair igual toda vez.
Refazer o download (`pnpm demo fetch-data`) muda o que aparece
nos vídeos e nas imagens.
"""

import csv
from datetime import date
from pathlib import Path

import pandas as pd

from backend.core.enum import Currency
from backend.features.import_data.bcb_sgs import fetch_sgs
from backend.features.import_data.currency import to_brl
from backend.features.import_data.importer_service import from_yfinance
from backend.features.import_data.indicators import PTAX_SGS

DATA_DIR = Path(__file__).parent / "data"
# Setor e segmento da classificação da B3: a importação por CSV chega sem eles
STOCKS = {
    "PETR4": ("Petróleo, Gás e Biocombustíveis", "Exploração, Refino e Distribuição"),
    "VALE3": ("Materiais Básicos", "Minerais Metálicos"),
    "ITUB4": ("Financeiro", "Bancos"),
    "WEGE3": ("Bens Industriais", "Motores, Compressores e Outros"),
    "BBAS3": ("Financeiro", "Bancos"),
}
# O ETF do Ibovespa, que a estratégia Comprar e segurar compra por padrão
ETFS = ("BOVA11",)
# Cripto é cotada em dólar, e a importação por CSV lê o preço já em real
CRYPTOS = ("BTC-USD",)
START, END = "2021-01-01", "2026-01-01"


def brazilian_decimal(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def write_csv(ticker: str, frame: pd.DataFrame) -> Path:
    """Grava no formato que a importação por CSV lê (`importer_service.from_csv`)."""
    path = DATA_DIR / f"{ticker}.csv"
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, quoting=csv.QUOTE_ALL)
        writer.writerow(["Data", "Último", "Abertura", "Máxima", "Mínima", "Vol."])
        newest_first = frame.sort_index(ascending=False)
        prices = [newest_first[c].tolist() for c in ("Close", "Open", "High", "Low")]
        for day, *quote, volume in zip(
            newest_first.index, *prices, newest_first["Volume"].tolist(), strict=True
        ):
            writer.writerow(
                [
                    day.strftime("%d.%m.%Y"),
                    *(brazilian_decimal(value) for value in quote),
                    str(int(volume)),
                ]
            )
    return path


def fetch_data() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    for ticker in (*STOCKS, *ETFS):
        print(f"{ticker}: {write_csv(ticker, from_yfinance(ticker, START, END))}")
    start, end = date.fromisoformat(START), date.fromisoformat(END)
    # A PTAX vem direto do Banco Central, sem passar pela base
    ptax = pd.Series(
        {
            pd.Timestamp(day): float(value)
            for day, value in fetch_sgs(PTAX_SGS, start, end)
        }
    )
    for ticker in CRYPTOS:
        frame = to_brl(from_yfinance(ticker, START, END), Currency.USD, ptax)
        print(f"{ticker}: {write_csv(ticker, frame)}")
