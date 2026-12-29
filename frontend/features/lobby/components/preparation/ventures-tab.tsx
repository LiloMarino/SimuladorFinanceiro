import { useState } from "react";
import { Lock } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Separator } from "@/shared/components/ui/separator";
import { capitalOf, fundCapitalOf } from "@/shared/lib/venture-capital";
import { VENTURE_KIND_LIST } from "@/shared/lib/venture-kinds";
import type {
  BankIdentity,
  BotTicker,
  CompanyIdentity,
  FundIdentity,
  MyPreparation,
  Preparations,
  RoomPlayer,
  SimulationSettings,
  VentureKind,
} from "@/types";
import { useCapitalVenture } from "../../hooks/useCapitalVenture";
import { useFundVenture } from "../../hooks/useFundVenture";
import { hasExclusiveGroups } from "../../lib/fund-preparation";
import { foundingKinds, unavailability } from "../../lib/venture-preparation";
import { CapitalVentureFields } from "./capital-venture-fields";
import { FoundSwitch } from "./found-switch";
import { FundComanagerInvites } from "./fund-comanager-invites";
import { FundComanagersSection } from "./fund-comanagers-section";
import { FundVentureFields } from "./fund-venture-fields";
import { PreparationFooter } from "./preparation-footer";
import { VentureCards } from "./venture-cards";
import { VentureCashBar, type CashSlice } from "./venture-cash-bar";
import { VentureConflictsAlert } from "./venture-conflicts-alert";

type VenturesTabProps = {
  preparations: Preparations;
  /** O que da preparação só o jogador vê: os convites de co-gestão e o caixa do 1º dia */
  mine: MyPreparation;
  /** Os negócios salvos no perfil; nulo no tipo que o jogador ainda não salvou */
  saved: { fund: FundIdentity | null; bank: BankIdentity | null; company: CompanyIdentity | null };
  /** Humanos na sala: de onde saem os co-gestores */
  humans: RoomPlayer[];
  /** As ações da partida: as letras delas não servem de sigla */
  assets: BotTicker[];
  nickname: string;
  rules: SimulationSettings["simulation"];
  /** O nome da partida salva selecionada; nulo quando a sala prepara uma partida nova */
  savedSimulation: string | null;
  onClose: () => void;
};

/** Aba Meus negócios: a gestora, o banco e a empresa que o jogador funda no 1º dia. */
export function VenturesTab({
  preparations,
  mine,
  saved,
  humans,
  assets,
  nickname,
  rules,
  savedSimulation,
  onClose,
}: VenturesTabProps) {
  const founding = foundingKinds(preparations, nickname);
  // Abre no convite que espera resposta, no que já está ligado ou no primeiro que a sala deixa fundar
  const [picked, setPicked] = useState<VentureKind>(
    () =>
      (mine.fund_comanager_invites.some((invite) => !invite.accepted) ? "fund" : undefined) ??
      VENTURE_KIND_LIST.find((kind) => founding.includes(kind)) ??
      VENTURE_KIND_LIST.find((kind) => !unavailability(kind, rules)) ??
      "fund",
  );

  // Quanto cada negócio ligado tira do caixa nesta sala
  const capitals: CashSlice[] = VENTURE_KIND_LIST.flatMap((kind) => {
    const identity = saved[kind];
    if (!founding.includes(kind) || !identity) return [];
    const share = Number(identity.capital_share);
    const value =
      kind === "fund"
        ? fundCapitalOf(share, rules.starting_cash)
        : capitalOf(share, rules.starting_cash, mine.minimum_capital);
    return value > 0 ? [{ kind, value }] : [];
  });
  const otherCapital = (kind: VentureKind) =>
    capitals.filter((slice) => slice.kind !== kind).reduce((total, slice) => total + slice.value, 0);

  // Os três rascunhos moram aqui: trocar de card traz de volta o que foi digitado
  const shared = { preparations, mine, nickname, rules };
  const fund = useFundVenture({ ...shared, saved: saved.fund, otherCapital: otherCapital("fund") });
  const bank = useCapitalVenture({ ...shared, kind: "bank", saved: saved.bank, otherCapital: otherCapital("bank") });
  const company = useCapitalVenture({
    ...shared,
    kind: "company",
    saved: saved.company,
    otherCapital: otherCapital("company"),
  });
  const venture = { fund, bank, company }[picked];

  const locked = preparations.fund_locked_reason !== null;
  const takeover = rules.game_type === "FUND_TAKEOVER";
  const cash = Number(mine.first_day_cash);
  // Na aquisição hostil a carteira inteira vai para a gestora
  const slices: CashSlice[] = takeover && founding.includes("fund") ? [{ kind: "fund", value: cash }] : capitals;
  const showCash = !locked && VENTURE_KIND_LIST.some((kind) => !unavailability(kind, rules));
  const toggleError = venture.toggle.error?.message ?? null;

  return (
    <div className="grid min-h-0 grid-rows-[minmax(0,1fr)_auto]">
      <div className="grid min-h-0 content-start gap-4.5 overflow-y-auto px-6 py-5">
        {/* Travas da sala */}
        {savedSimulation ? (
          <Alert variant="muted">
            <Lock />
            <AlertTitle>Continuar · {savedSimulation}</AlertTitle>
            <AlertDescription>
              A partida salva já passou do 1º dia: os negócios dela continuam como estavam. O que você mudar aqui vale
              na próxima partida nova.
            </AlertDescription>
          </Alert>
        ) : (
          locked && (
            <Alert variant="muted">
              <Lock />
              <AlertDescription>{preparations.fund_locked_reason}</AlertDescription>
            </Alert>
          )
        )}

        <VentureCards
          cards={VENTURE_KIND_LIST.map((kind) => ({
            kind,
            savedName: saved[kind]?.name ?? null,
            founding: founding.includes(kind),
            unavailable: unavailability(kind, rules)?.label ?? null,
          }))}
          picked={picked}
          onPick={setPicked}
        />

        {/* Convites de co-gestão */}
        {picked === "fund" && !locked && (
          <FundComanagerInvites
            invites={mine.fund_comanager_invites}
            acceptLock={fund.locks.accept}
            exclusiveGroups={hasExclusiveGroups(rules)}
          />
        )}

        {/* Negócio escolhido */}
        <section className="grid min-w-0 gap-4.5 rounded-xl border p-5">
          <FoundSwitch {...venture.foundSwitch} />
          <Separator />
          <fieldset key={picked} disabled={locked} className="grid min-w-0 gap-4.5 disabled:opacity-55">
            {picked === "fund" ? (
              <FundVentureFields
                form={fund.form}
                preparations={preparations}
                assets={assets}
                nickname={nickname}
                rules={rules}
                capital={fund.capital}
              />
            ) : (
              <CapitalVentureFields
                kind={picked}
                form={picked === "bank" ? bank.form : company.form}
                preparations={preparations}
                assets={assets}
                nickname={nickname}
                capital={picked === "bank" ? bank.capital : company.capital}
              />
            )}
          </fieldset>
          {picked === "fund" && fund.on && (
            <FundComanagersSection comanagers={mine.fund_comanagers} humans={humans} nickname={nickname} />
          )}
        </section>

        {showCash && <VentureCashBar cash={cash} slices={slices} />}
        <VentureConflictsAlert conflicts={[...preparations.fund_conflicts, ...preparations.venture_conflicts]} />
      </div>

      <PreparationFooter
        note={
          savedSimulation
            ? "Travado com partida salva selecionada."
            : "Salvo no seu perfil. O “Fundar no 1º dia” vale nesta sala."
        }
        saving={venture.autosave.saving || venture.toggle.isPending}
        error={venture.autosave.error ?? toggleError}
        incomplete={venture.autosave.incomplete}
        onRetry={
          venture.autosave.error
            ? venture.autosave.retry
            : () => venture.toggle.mutate(venture.toggle.variables ?? false)
        }
        onClose={onClose}
      />
    </div>
  );
}
