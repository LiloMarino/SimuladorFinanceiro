from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from backend.core.dto.base import BaseDTO
from backend.core.dto.fund import FundLeverageDTO
from backend.core.enum import LeveragedSide, OrderAction


class OrderPreviewRequest(BaseModel):
    action: OrderAction
    # Exatamente um tamanho: a quantidade, o valor da compra a mercado, ou o limite inteiro
    quantity: Decimal | None = Field(default=None, ge=0, decimal_places=8)
    amount: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    max_size: bool | None = None
    limit_price: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    # A boleta pede a prévia da ordem com venda a descoberto ou compra com margem
    leveraged: bool = False

    @model_validator(mode="after")
    def exactly_one_size(self):
        sizes = (
            (self.quantity is not None)
            + (self.amount is not None)
            + bool(self.max_size)
        )
        if sizes != 1:
            raise ValueError(
                "Informe exatamente um tamanho: a quantidade, o valor ou o máximo"
            )
        if self.amount is not None and (
            self.action != OrderAction.BUY or self.limit_price is not None
        ):
            raise ValueError("O valor só vale na compra a mercado")
        return self


# O que limita o Máx da compra do Fundo Soberano: o caixa ou o teto de fatia
type SovereignMaxLimit = Literal["cash", "ceiling"]


# Por que a venda não acrescenta imposto ao mês
type TaxFreeCause = Literal[
    "no_profit", "exempt_sector", "exempt_sales", "loss", "day_trade_loss"
]


class TaxPartDTO(BaseDTO):
    """Uma parte do lucro do mês que a venda põe na conta do imposto, com a alíquota dela."""

    rate: Decimal
    profit: Decimal


class SovereignOrderPreviewDTO(BaseDTO):
    """O que a compra pelo Fundo Soberano muda na fatia da empresa ou da gestora, para a boleta do fundo."""

    # O nome da empresa ou da gestora dona do ativo
    issuer: str
    is_fund: bool
    # Fatia do fundo no ativo antes e depois da ordem, contando as ordens abertas de compra;
    # nula quando o número de papéis em circulação é desconhecido
    stake_before: Decimal | None
    stake_after: Decimal | None
    ceiling: Decimal
    # Quantos papéis ainda cabem sob o teto, antes desta ordem
    room: Decimal | None
    # Qual dos dois limites define o Máx da compra: o caixa ou o teto
    max_limit: SovereignMaxLimit
    # Cota de gestora cujo gestor é do partido que governa ou da base: a compra vira favorecimento
    allied: bool
    # Por que o fundo não compra este ativo; nulo quando pode
    refusal: str | None


class LeveragePreviewDTO(BaseDTO):
    """A operação alavancada que a ordem abre: o que o jogador põe, o que toma emprestado e o preço da chamada."""

    side: LeveragedSide
    # Quantidade vendida a descoberto, ou comprada com margem
    quantity: Decimal
    value: Decimal
    # A parte do jogador: em caixa e em renda fixa que fica bloqueada
    own_cash: Decimal
    own_fi: Decimal
    # O empréstimo de dinheiro (só na margem)
    loan: Decimal
    # Aluguel (venda a descoberto) ou juro (margem) de um mês de pregões
    monthly_cost: Decimal
    # O fechamento que dispara a chamada de margem
    call_price: Decimal | None
    # O provento por ação dos últimos 12 meses do ativo; a venda a descoberto o paga ao dono das ações
    trailing_per_share: Decimal
    # Por que a ordem não cabe na garantia; nulo quando cabe
    refusal: str | None
    # O que a operação traz além do pedido: a compra com margem encerra o empréstimo das ações; nulo sem aviso
    note: str | None = None


class OrderPreviewDTO(BaseDTO):
    """O que uma ordem faria se executasse agora, para a boleta mostrar antes do envio."""

    # Preço estimado: o limite, ou o melhor preço do outro lado do book; sem nenhum, o último fechamento
    price: Decimal | None
    # A quantidade pedida; na compra por valor, a que o valor paga ao preço estimado
    quantity: Decimal
    total: Decimal
    cash_before: Decimal
    cash_after: Decimal
    # Compra: o que o caixa paga ao preço estimado; venda: o que está livre de ordens abertas e de empréstimo
    max_quantity: Decimal
    # Quantas ações o caixa e a renda fixa bloqueável sustentam vendidas a descoberto; nulo no ativo que não admite
    max_short_quantity: Decimal | None
    held: Decimal
    reserved: Decimal
    # As ações emprestadas, que só voltam a ser livres depois de pedir a devolução
    lent: Decimal
    # A posição no ativo depois da ordem, e a fração do patrimônio (ativos da conta que opera: ações,
    # renda fixa e caixa) que ela passa a ocupar, ao preço de mercado de hoje
    held_after: Decimal
    networth_share_after: Decimal
    # Só na venda: lucro sobre o preço médio e o IR que a venda acrescenta ao mês
    profit: Decimal | None
    tax: Decimal | None
    # A alíquota vezes o lucro de cada parte soma o `tax`; vazia sem imposto a mais ou sem divisão em lucros positivos
    tax_parts: list[TaxPartDTO]
    # Só na venda com `tax` zero; nulo também quando nenhuma das causas explica
    tax_free_cause: TaxFreeCause | None
    # Vendas do mês na classe do ativo (ações ou cripto) sem e com esta venda; nulas na classe sem isenção
    month_sales_before: Decimal | None
    month_sales_after: Decimal | None
    # O teto de vendas da isenção: nulo na classe sem isenção, zero quando o governo acabou com ela
    exemption_limit: Decimal | None
    tax_due_date: date | None
    # Só quando a conta que opera é o Fundo Soberano e a ordem é de compra
    sovereign: SovereignOrderPreviewDTO | None = None
    # Só quando a ordem abre venda a descoberto ou compra com margem
    leverage: LeveragePreviewDTO | None = None
    # Nas contas de gestora, o limite de alavancagem dela e o quanto já está em uso
    fund_leverage: FundLeverageDTO | None = None


class TradeDTO(BaseDTO):
    """Uma execução de compra ou venda na sala, lida dos eventos."""

    event_date: date
    player_nickname: str
    # Chave da paleta do jogador nesta partida
    player_color: str
    action: str
    quantity: Decimal
    price: Decimal
