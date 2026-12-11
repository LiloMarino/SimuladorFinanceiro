from datetime import date
from decimal import Decimal

from pydantic import Field, SerializeAsAny

from backend.core.administrator import (
    SECTORS,
    STUDY_INCOME_FACTOR,
    SWITCH_INCOME_FACTOR,
    experience_factor,
)
from backend.core.clt import (
    OVERTIME_HEALTH_MULTIPLE,
    OVERTIME_INCOME_RATE,
)
from backend.core.dates import add_months
from backend.core.dto.base import BaseDTO
from backend.core.enum import (
    AcademicStep,
    LockedAssetKind,
    Profession,
    ProfessionAction,
)
from backend.core.graduate import (
    HOME_DISCOUNT,
    has_stipend,
    line_multiple,
    lives_with_parents,
    next_step,
    stipend_of,
    tuition_of,
)
from backend.core.locked_assets import LOCKED_EXITS
from backend.core.welfare import COURSE_INCOME_FACTOR


class LockedAssetDTO(BaseDTO):
    """Um patrimônio da profissão que fica fora do caixa, com a regra de saída dele."""

    kind: LockedAssetKind
    value: Decimal
    # A fração do patrimônio que este saldo é; o motor preenche ao montar a carteira
    networth_pct: Decimal = Decimal(0)
    exit_rule: str
    # Desde quando o saldo está travado; só o tipo cuja saída conta o tempo preenche
    since: date | None = None
    # Uma frase a mais sobre o patrimônio, quando o tipo tem o que dizer além da regra de saída
    note: str | None = None


class MechanicState(BaseDTO):
    """
    O estado da mecânica de uma profissão para um jogador numa partida. O tipo base é o
    da profissão sem mecânica: não guarda nada e não mexe na renda. Cada mecânica
    herda dele, dá valor inicial a todos os campos e sobrescreve `income_factor`.
    """

    @property
    def income_factor(self) -> Decimal:
        """O quanto o estado multiplica a renda exposta do mês (o benefício fica fora); 1 deixa a renda da profissão como está."""
        return Decimal(1)

    @property
    def health_factor(self) -> Decimal:
        """Quantas vezes o estado multiplica o imprevisto de saúde; 1 deixa o valor da profissão como está."""
        return Decimal(1)

    @property
    def locked_assets(self) -> list[LockedAssetDTO]:
        """Os patrimônios travados do jogador, cada um com a regra de saída; vazio sem conta travada."""
        return []

    @property
    def locked_value(self) -> Decimal:
        """O saldo das contas travadas do jogador, que entra no patrimônio: a soma dos patrimônios travados."""
        return sum((asset.value for asset in self.locked_assets), Decimal(0))


class CltState(MechanicState):
    """O estado do CLT: a conta do FGTS e a hora extra, ligada ou não."""

    fgts_balance: Decimal = Decimal(0)
    overtime: bool = False
    # Verdadeiro quando a recessão desligou a hora extra e o PIB de 12 meses ainda não voltou a zero
    overtime_waiting: bool = False

    @property
    def income_factor(self) -> Decimal:
        return 1 + OVERTIME_INCOME_RATE if self.overtime else Decimal(1)

    @property
    def health_factor(self) -> Decimal:
        return OVERTIME_HEALTH_MULTIPLE if self.overtime else Decimal(1)

    @property
    def locked_assets(self) -> list[LockedAssetDTO]:
        return [
            LockedAssetDTO(
                kind=LockedAssetKind.FGTS,
                value=self.fgts_balance,
                exit_rule=LOCKED_EXITS[LockedAssetKind.FGTS].rule,
            )
        ]


class ExchangeLock(BaseDTO):
    """A trava de câmbio do Exportador: o dólar combinado para uma fração da receita exportada e o que ela já rendeu."""

    # A fração da receita exportada que a trava cobre (0.5 = metade)
    share: Decimal
    months: int
    locked_dollar: Decimal
    contracted_on: date
    # Quantos pagamentos já usaram a trava e quanto ela rendeu a mais (ou a menos) neles
    paid_months: int = 0
    gain: Decimal = Decimal(0)

    @property
    def expires_on(self) -> date:
        return add_months(self.contracted_on, self.months)


class ExporterState(MechanicState):
    """O estado do Exportador: a fração exportada da receita, a última mudança do mix e a trava de câmbio."""

    export_share: Decimal = Decimal(1)
    mix_changed_on: date | None = None
    lock: ExchangeLock | None = None


class FreelancerState(MechanicState):
    """O estado do Autônomo: o preço por atendimento e o dia do último ajuste."""

    # Nulo é o preço inicial da partida: a referência do mercado na data de início
    price: Decimal | None = None
    price_set_on: date | None = None


class EntrepreneurState(MechanicState):
    """O estado do Empreendedor: a fração do lucro reinvestida, o capital da empresa e o que a política do bot lembra."""

    reinvest_share: Decimal = Decimal(0)
    capital: Decimal = Decimal(0)
    # O capital antes de cada um dos últimos pagamentos, do mais antigo ao mais recente
    capital_history: list[Decimal] = Field(default_factory=list)
    # Verdadeiro depois que a política vendeu na recessão em curso; um trimestre sem queda do PIB zera
    recession_sold: bool = False

    @property
    def locked_assets(self) -> list[LockedAssetDTO]:
        return [
            LockedAssetDTO(
                kind=LockedAssetKind.COMPANY_CAPITAL,
                value=self.capital,
                exit_rule=LOCKED_EXITS[LockedAssetKind.COMPANY_CAPITAL].rule,
            )
        ]


class PensionConversion(BaseDTO):
    """Uma parcela convertida em renda vitalícia: o dia, o valor que saiu do saldo, o juro real do dia e a renda mensal que ela rende."""

    converted_on: date
    amount: Decimal
    real_rate: Decimal
    # A renda do mês em reais do dia da conversão; a sala com correção a sobe pelo IPCA
    income: Decimal


class RetireeState(MechanicState):
    """O estado do Aposentado: o saldo da previdência, desde quando está no plano e as parcelas convertidas em renda."""

    # Nulo é o saldo que a partida ainda não abriu: a primeira leitura o fixa em 24 rendas do mês
    balance: Decimal | None = None
    # O dia em que o saldo abriu; o tempo no plano conta daqui
    since: date | None = None
    conversions: list[PensionConversion] = Field(default_factory=list)

    @property
    def locked_assets(self) -> list[LockedAssetDTO]:
        return [
            LockedAssetDTO(
                kind=LockedAssetKind.PENSION,
                value=self.balance or Decimal(0),
                since=self.since,
                exit_rule=LOCKED_EXITS[LockedAssetKind.PENSION].rule,
            )
        ]


class WelfareState(MechanicState):
    """O estado do Auxílio: o saldo do Pé-de-Meia, a conta das liberações, o caixa do início do mês e a matrícula no curso técnico."""

    balance: Decimal = Decimal(0)
    # Quantas datas de liberação já passaram, pagas ou adiadas
    releases_done: int = 0
    # Verdadeiro quando o caixa ficou negativo em algum dia desde a última liberação ou adiamento
    cash_was_negative: bool = False
    # O caixa somado à renda fixa e ao Tesouro no início do mês, antes da renda cair; nulo até a primeira virada
    month_start_wealth: Decimal | None = None
    # O dia da matrícula no curso técnico; nulo sem curso em andamento
    course_enrolled_on: date | None = None

    @property
    def in_course(self) -> bool:
        return self.course_enrolled_on is not None

    @property
    def income_factor(self) -> Decimal:
        return COURSE_INCOME_FACTOR if self.in_course else Decimal(1)

    @property
    def locked_assets(self) -> list[LockedAssetDTO]:
        return [
            LockedAssetDTO(
                kind=LockedAssetKind.WELFARE_SAVINGS,
                value=self.balance,
                exit_rule=LOCKED_EXITS[LockedAssetKind.WELFARE_SAVINGS].rule,
            )
        ]


class BrokerState(MechanicState):
    """O estado do Corretor: o volume da sala e os Corretores do mês que fechou, que dão a comissão, e o que o bot comprou de cada recomendação."""

    # O volume negociado na sala no mês civil anterior, lido na virada do mês
    volume: Decimal = Decimal(0)
    # Quantos Corretores dividem a comissão desse volume
    brokers: int = 0
    # A quantidade que a política do bot comprou de cada recomendação, pelo id dela; sai quando ele vende no prazo
    bought: dict[str, Decimal] = Field(default_factory=dict)


# O nome de cada lançamento do Locador no histórico da vida
PROPERTY_BOUGHT = ProfessionAction.PROPERTY_BOUGHT.value
PROPERTY_SOLD = ProfessionAction.PROPERTY_SOLD.value
PROPERTY_VACATED = ProfessionAction.PROPERTY_VACATED.value
PROPERTY_RENTED = ProfessionAction.PROPERTY_RENTED.value
PROPERTY_READJUSTED = ProfessionAction.PROPERTY_READJUSTED.value


class LandlordState(MechanicState):
    """O estado do Locador: se os imóveis iniciais já nasceram. Os imóveis moram na tabela deles; sem a marca, quem vendeu tudo ganharia os iniciais de novo."""

    seeded: bool = False


class AdministratorState(MechanicState):
    """O estado do Administrador: o setor onde trabalha, os meses de experiência em cada setor, a troca de setor e o estudo do concurso em andamento, e o volume da sala para a comissão quando o setor é o Corretor."""

    sector: Profession = Profession.CLT
    # Os meses trabalhados em cada setor; o setor que ficou para trás guarda os meses para a volta
    experience: dict[Profession, int] = Field(default_factory=dict)
    # O setor para onde ele vai e o dia em que pediu a troca; nulos sem troca em andamento
    switching_to: Profession | None = None
    switch_started_on: date | None = None
    # O dia da inscrição no concurso; nulo sem estudo em andamento
    exam_enrolled_on: date | None = None
    # A inscrição em andamento já tem a aprovação garantida; sai com o resultado
    exam_approved: bool = False
    # O volume e os Corretores do mês que fechou, como no estado do Corretor
    volume: Decimal = Decimal(0)
    brokers: int = 0

    @property
    def switching(self) -> bool:
        return self.switching_to is not None

    @property
    def studying(self) -> bool:
        return self.exam_enrolled_on is not None

    def months_in(self, sector: Profession) -> int:
        return self.experience.get(sector, 0)

    @property
    def experience_factor(self) -> Decimal:
        """O quanto da renda do setor atual ele leva pelos meses que tem nele."""
        return experience_factor(self.months_in(self.sector))

    @property
    def income_factor(self) -> Decimal:
        if self.switching:
            return SWITCH_INCOME_FACTOR
        return STUDY_INCOME_FACTOR if self.studying else Decimal(1)


class MechanicAction(BaseDTO):
    """Uma ação do jogador (ou da política do bot) sobre a mecânica; `kind` é o nome dela no histórico da vida."""

    kind: str = Field(min_length=1, max_length=40)


# O nome de cada lançamento da hora extra no histórico da vida
OVERTIME_ON = ProfessionAction.OVERTIME_ON.value
OVERTIME_OFF = ProfessionAction.OVERTIME_OFF.value
OVERTIME_ENDED = ProfessionAction.OVERTIME_ENDED.value
OVERTIME_AVAILABLE = ProfessionAction.OVERTIME_AVAILABLE.value


class SetOvertime(MechanicAction):
    """Liga (`overtime_on`) ou desliga (`overtime_off`) a hora extra do CLT."""

    kind: str = Field(pattern=r"^overtime_(on|off)$")

    @property
    def enabled(self) -> bool:
        return self.kind == OVERTIME_ON


# O nome de cada lançamento do Exportador no histórico da vida
EXCHANGE_LOCK = ProfessionAction.EXCHANGE_LOCK.value
EXPORT_MIX = ProfessionAction.EXPORT_MIX.value
EXCHANGE_LOCK_ENDED = ProfessionAction.EXCHANGE_LOCK_ENDED.value


class ExporterAction(MechanicAction):
    """Uma ação do Exportador; é o tipo que a mecânica aceita."""


class LockExchange(ExporterAction):
    """Contrata a trava de câmbio; o dólar travado é o da cotação do servidor no dia da ação."""

    kind: str = Field(default=EXCHANGE_LOCK, pattern=rf"^{EXCHANGE_LOCK}$")
    share: Decimal
    months: int
    locked_dollar: Decimal


class SetExportMix(ExporterAction):
    """Muda a fração exportada da receita."""

    kind: str = Field(default=EXPORT_MIX, pattern=rf"^{EXPORT_MIX}$")
    share: Decimal


# O nome do lançamento do Autônomo no histórico da vida
SET_PRICE = ProfessionAction.SET_PRICE.value


class FreelancerAction(MechanicAction):
    """Uma ação do Autônomo; é o tipo que a mecânica aceita."""


class SetPrice(FreelancerAction):
    """Salva o preço por atendimento; `reference` é a referência do mercado do servidor no dia da ação."""

    kind: str = Field(default=SET_PRICE, pattern=rf"^{SET_PRICE}$")
    price: Decimal
    reference: Decimal


# O nome dos lançamentos do Empreendedor no histórico da vida
SET_REINVEST_SHARE = ProfessionAction.SET_REINVEST_SHARE.value
SELL_CAPITAL = ProfessionAction.SELL_CAPITAL.value


class EntrepreneurAction(MechanicAction):
    """Uma ação do Empreendedor; é o tipo que a mecânica aceita."""


class SetReinvestShare(EntrepreneurAction):
    """Salva a fração do lucro que volta para a empresa, valendo a partir do próximo pagamento."""

    kind: str = Field(default=SET_REINVEST_SHARE, pattern=rf"^{SET_REINVEST_SHARE}$")
    share: Decimal


class SellCapital(EntrepreneurAction):
    """Vende uma fração do capital da empresa, com o desconto da venda."""

    kind: str = Field(default=SELL_CAPITAL, pattern=rf"^{SELL_CAPITAL}$")
    share: Decimal


# O nome dos lançamentos do Aposentado no histórico da vida
CONVERT_PENSION = ProfessionAction.CONVERT_PENSION.value
REDEEM_PENSION = ProfessionAction.REDEEM_PENSION.value


class RetireeAction(MechanicAction):
    """Uma ação do Aposentado; é o tipo que a mecânica aceita."""


class ConvertPension(RetireeAction):
    """Converte `amount` do saldo em renda vitalícia; `real_rate` é o juro real do servidor no dia da ação."""

    kind: str = Field(default=CONVERT_PENSION, pattern=rf"^{CONVERT_PENSION}$")
    amount: Decimal
    real_rate: Decimal


class RedeemPension(RetireeAction):
    """Resgata `amount` do saldo para o caixa, com o IR regressivo da faixa do tempo no plano."""

    kind: str = Field(default=REDEEM_PENSION, pattern=rf"^{REDEEM_PENSION}$")
    amount: Decimal


# O nome dos lançamentos do Auxílio no histórico da vida
ENROLL_COURSE = ProfessionAction.ENROLL_COURSE.value
SAVINGS_RELEASED = ProfessionAction.SAVINGS_RELEASED.value
SAVINGS_POSTPONED = ProfessionAction.SAVINGS_POSTPONED.value


class WelfareAction(MechanicAction):
    """Uma ação do Auxílio; é o tipo que a mecânica aceita."""


class EnrollCourse(WelfareAction):
    """Matricula o jogador no curso técnico, que começa hoje."""

    kind: str = Field(default=ENROLL_COURSE, pattern=rf"^{ENROLL_COURSE}$")


class CompletedStep(BaseDTO):
    """Um degrau da escada acadêmica concluído, com o dia da conclusão."""

    step: AcademicStep
    concluded_on: date


class StepEnrollment(BaseDTO):
    """A matrícula em andamento: o degrau, o dia dela e se o desemprego acima do neutro deu o desconto, fixo até o degrau acabar."""

    step: AcademicStep
    enrolled_on: date
    discounted: bool


class CurveSegment(BaseDTO):
    """Um trecho da curva de carreira: a reta de (`start`, `start_multiple`) a (`end`, `end_multiple`)."""

    start: date
    start_multiple: Decimal
    end: date
    end_multiple: Decimal

    def multiple_on(self, day: date) -> Decimal:
        return line_multiple(
            self.start, self.start_multiple, self.end, self.end_multiple, day
        )


class GraduateState(MechanicState):
    """O estado do Recém-formado: os degraus concluídos, a matrícula em andamento, os trechos da curva de carreira e o dia em que saiu da casa dos pais."""

    completed: list[CompletedStep] = Field(default_factory=list)
    current: StepEnrollment | None = None
    # Os trechos nascem a cada conclusão, do mais antigo ao mais novo; vazio é a curva inicial da profissão
    curve: list[CurveSegment] = Field(default_factory=list)
    left_home_on: date | None = None

    @property
    def completed_steps(self) -> list[AcademicStep]:
        return [done.step for done in self.completed]

    @property
    def next_step(self) -> AcademicStep | None:
        """O degrau que a matrícula seguinte abre; nulo no topo da escada."""
        return next_step(self.completed_steps)

    @property
    def stipend_step(self) -> AcademicStep | None:
        """O degrau em curso quando ele paga bolsa no lugar do salário; nulo fora dele."""
        if self.current is not None and has_stipend(self.current.step):
            return self.current.step
        return None

    def segment_on(self, day: date) -> CurveSegment | None:
        """O trecho da curva que vale em `day`; nulo antes do primeiro, quando vale a curva inicial."""
        valid = [segment for segment in self.curve if segment.start <= day]
        return valid[-1] if valid else None

    def stipend_on(self, base_income: Decimal) -> Decimal | None:
        """A bolsa do mês sobre a renda base; nula fora do mestrado e do doutorado."""
        if self.current is None or self.stipend_step is None:
            return None
        return stipend_of(base_income, self.current.step, self.current.discounted)

    def tuition_on(self, base_income: Decimal) -> Decimal:
        """A mensalidade do mês sobre a renda base: só a especialização em curso cobra."""
        if self.current is None or self.current.step is not AcademicStep.SPECIALIZATION:
            return Decimal(0)
        return tuition_of(base_income, self.current.discounted)

    def home_discount_on(self, career_start: date, day: date) -> Decimal:
        """O desconto da despesa paga em `day`: o da casa dos pais enquanto mora com eles."""
        if lives_with_parents(career_start, self.left_home_on, day):
            return HOME_DISCOUNT
        return Decimal(0)

    def final_multiple(self) -> Decimal | None:
        """O múltiplo final do trecho mais novo; nulo antes da primeira conclusão."""
        return self.curve[-1].end_multiple if self.curve else None


# O nome de cada lançamento do Recém-formado no histórico da vida
ENROLL_PREFIX = "enroll_"
CONCLUDE_PREFIX = "conclude_"
LEAVE_HOME = ProfessionAction.LEAVE_HOME.value


class GraduateAction(MechanicAction):
    """Uma ação do Recém-formado; é o tipo que a mecânica aceita."""


class EnrollStep(GraduateAction):
    """Matricula o jogador no degrau da escada acadêmica, que começa hoje."""

    kind: str = Field(pattern=r"^enroll_(specialization|masters|doctorate)$")

    @property
    def step(self) -> AcademicStep:
        return AcademicStep(self.kind.removeprefix(ENROLL_PREFIX).upper())


class LeaveHome(GraduateAction):
    """Sai da casa dos pais: a despesa volta ao normal e não há volta."""

    kind: str = Field(default=LEAVE_HOME, pattern=rf"^{LEAVE_HOME}$")


# O nome de cada lançamento do Administrador no histórico da vida: a troca guarda o setor novo na chave
SECTOR_PREFIX = "sector_"
EXAM_ENROLLED = ProfessionAction.EXAM_ENROLLED.value
EXAM_PASSED = ProfessionAction.EXAM_PASSED.value
EXAM_FAILED = ProfessionAction.EXAM_FAILED.value


class AdministratorAction(MechanicAction):
    """Uma ação do Administrador; é o tipo que a mecânica aceita."""


class SwitchSector(AdministratorAction):
    """Começa a troca para o setor, que leva 1 mês com a renda pela metade."""

    kind: str = Field(
        pattern=rf"^{SECTOR_PREFIX}({'|'.join(sector.value.lower() for sector in SECTORS)})$"
    )

    @property
    def sector(self) -> Profession:
        return Profession(self.kind.removeprefix(SECTOR_PREFIX).upper())


class EnrollExam(AdministratorAction):
    """Inscreve no concurso para Servidor, que começa os meses de estudo hoje."""

    kind: str = Field(default=EXAM_ENROLLED, pattern=rf"^{EXAM_ENROLLED}$")


class ProfessionPeriodDTO(BaseDTO):
    """A profissão que o jogador exerce a partir de `start`, até o início do período seguinte."""

    profession: Profession
    start: date


class ProfessionStateDTO(BaseDTO):
    """A profissão do jogador e o estado da mecânica dela."""

    profession: Profession
    state: SerializeAsAny[MechanicState]


# O tipo do estado de cada profissão com mecânica; as demais usam o tipo base
STATE_TYPES: dict[Profession, type[MechanicState]] = {
    Profession.ADMINISTRATOR: AdministratorState,
    Profession.BROKER: BrokerState,
    Profession.CLT: CltState,
    Profession.ENTREPRENEUR: EntrepreneurState,
    Profession.EXPORTER: ExporterState,
    Profession.FREELANCER: FreelancerState,
    Profession.LANDLORD: LandlordState,
    Profession.NEW_GRADUATE: GraduateState,
    Profession.RETIREE: RetireeState,
    Profession.WELFARE: WelfareState,
}


def state_type_of(profession: Profession) -> type[MechanicState]:
    return STATE_TYPES.get(profession, MechanicState)


def initial_state(profession: Profession) -> MechanicState:
    """O estado de quem começa na profissão: cada campo no valor inicial do tipo."""
    return state_type_of(profession)()


def state_from_json(profession: Profession, data: dict) -> MechanicState:
    return state_type_of(profession).model_validate(data)
