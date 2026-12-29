import { useState } from "react";
import {
  Bot,
  CalendarRange,
  CircleCheck,
  Handshake,
  Landmark,
  TrendingUp,
  TriangleAlert,
  Users,
  Wallet,
} from "lucide-react";
import { CardState } from "@/shared/components/card-state";
import { MetricHint } from "@/shared/components/metric-hint";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/shared/components/ui/dialog";
import { Field, FieldContent, FieldLabel, FieldTitle } from "@/shared/components/ui/field";
import { RadioGroup, RadioGroupItem } from "@/shared/components/ui/radio-group";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Kpi } from "@/shared/components/kpi";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth, displayPercent } from "@/shared/lib/utils/display";
import { POLITICAL_CAPITAL } from "@/shared/lib/political-capital";
import type { CongressBase, DealPreview, Ministry } from "@/types";
import { useProposeDeal } from "../hooks/mutations/useProposeDeal";
import { useDealPreview } from "../hooks/queries/useDealPreview";
import {
  baseOutlook,
  baseSeats,
  blocStatus,
  campaignEquivalentSentence,
  groupsLabel,
  monthlyLabel,
  yearShare,
} from "../lib/base";
import { AMENDMENTS, CAMPAIGN_EQUIVALENT, SECTOR_BOOST } from "../lib/government-metrics";
import { boostLabel, computerAmendmentSentence } from "../lib/sector-address";
import { MINISTRY, ministryPointsLabel, ministryProposes, shareOfPoints } from "../lib/ministry";
import { Hemicycle } from "./hemicycle";
import { PartyMark } from "@/shared/components/party-mark";
import { partyColor } from "@/shared/lib/party-colors";

type NegotiateDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  base: CongressBase;
  /** A bancada já escolhida ao abrir, como na renovação de um acordo que acaba */
  initialKey?: number | null;
};

/** Negociar apoio: o presidente clica numa bancada do hemiciclo, vê o preço e o efeito, e propõe. */
export function NegotiateDialog({ open, onOpenChange, base, initialKey = null }: NegotiateDialogProps) {
  const [selectedKey, setSelectedKey] = useState<number | null>(initialKey);
  const [picked, setPicked] = useState<Ministry | null>(null);
  const { data: preview, isPlaceholderData, error, refetch } = useDealPreview(selectedKey);
  const propose = useProposeDeal();
  const selectable = base.blocs.filter((bloc) => !bloc.governing);
  // A proposta da bancada anterior fica à vista, esmaecida, até a nova chegar; só a da bancada clicada pode ser enviada
  const chosen = preview && preview.bloc_key === selectedKey ? preview : null;

  // A pasta só vai na proposta a partido de jogador e enquanto ela segue livre
  const ministry =
    chosen && !chosen.is_computer
      ? (base.ministries.find((entry) => entry.ministry === picked && entry.blocker === null)?.ministry ?? null)
      : null;

  const send = () =>
    selectedKey !== null &&
    propose.mutate({ bloc_key: selectedKey, ministry }, { onSuccess: () => onOpenChange(false) });

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-245">
        <DialogHeader variant="divided">
          <DialogTitle>Negociar apoio no Congresso</DialogTitle>
          <DialogDescription>
            Clique numa bancada para propor. O aliado orienta Sim em tudo o que o governo propuser, até o fim do
            mandato, em troca de uma emenda mensal.
          </DialogDescription>
        </DialogHeader>

        <DialogBody>
          <div className="grid gap-6 lg:grid-cols-[minmax(0,520px)_minmax(0,1fr)]">
            {/* Hemiciclo para escolher a bancada */}
            <div className="grid content-start justify-items-center gap-3">
              <Hemicycle
                seats={baseSeats(base.blocs, selectedKey)}
                width={520}
                label="Hemiciclo da base: clique numa bancada para propor"
                onSelect={(key) => selectable.some((bloc) => bloc.key === key) && setSelectedKey(key)}
              />
              <div className="flex flex-wrap justify-center gap-1.5">
                {selectable.map((bloc) => (
                  <button
                    key={bloc.key}
                    type="button"
                    aria-pressed={bloc.key === selectedKey}
                    data-guided-target={`deal-bloc:${bloc.abbr}`}
                    onClick={() => setSelectedKey(bloc.key)}
                    className={cn(
                      "inline-flex h-7 items-center gap-1.5 rounded-full border px-2.5 text-xs font-medium",
                      bloc.key === selectedKey ? "border-primary bg-info-soft text-info" : "bg-card hover:bg-subtle",
                    )}
                  >
                    <PartyMark abbr={bloc.abbr} color={partyColor(bloc)} size="sm" />
                    {bloc.seats}
                    {blocStatus(bloc) === "in_base" && " · na base"}
                    {blocStatus(bloc) === "pending" && " · esperando"}
                  </button>
                ))}
              </div>
              <div className="flex flex-wrap justify-center gap-x-3.5 gap-y-1 text-xs text-muted-foreground">
                <span>cheia: na base</span>
                <span>anel: entra com a proposta</span>
                <span>clara: fora da base</span>
              </div>
              {preview && !preview.is_computer && preview.blocker === null && (
                <MinistryChoice abbr={preview.abbr} base={base} value={ministry} onChange={setPicked} />
              )}
            </div>

            {/* A proposta à bancada escolhida */}
            <div className={cn("grid min-w-0 content-start gap-3.5", isPlaceholderData && "opacity-60")}>
              {preview ? (
                <ProposalDetail preview={preview} base={base} />
              ) : selectedKey !== null ? (
                <CardState
                  label="Carregando a proposta"
                  error={error}
                  onRetry={() => void refetch()}
                  errorTitle="Não deu para carregar a proposta."
                  errorDescription="Nada foi proposto. Tente de novo ou escolha outra bancada."
                >
                  <Skeleton className="h-6 w-2/5" />
                  <Skeleton className="h-32" />
                  <Skeleton className="h-24" />
                </CardState>
              ) : (
                <div className="grid justify-items-center gap-2 rounded-xl border border-dashed p-8 text-center">
                  <Handshake className="size-6 text-muted-foreground" />
                  <b>Escolha uma bancada</b>
                  <span className="text-[13px] text-muted-foreground">
                    O preço, o efeito na base e na dívida aparecem aqui antes de você propor.
                  </span>
                </div>
              )}
            </div>
          </div>
        </DialogBody>

        <DialogFooter variant="divided" className="sm:justify-between">
          <span className="text-xs text-muted-foreground">
            Cada cadeira custa 0,005% do PIB por ano; o centrão cobra 1,5 vez. Partido do computador responde no pregão
            seguinte; o de jogador tem {base.answer_days} dias.
          </span>
          <span className="flex gap-2">
            <Button variant="outline" onClick={() => onOpenChange(false)}>
              Cancelar
            </Button>
            <Button
              data-guided-target="deal-send"
              disabled={!chosen || chosen.blocker !== null || propose.isPending}
              onClick={send}
            >
              {chosen ? `Propor ao ${chosen.abbr} · ${monthlyLabel(chosen.monthly)} por mês` : "Propor"}
            </Button>
          </span>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function ProposalDetail({ preview, base }: { preview: DealPreview; base: CongressBase }) {
  const governing = base.governing_abbr ?? "governo";
  const who = preview.is_computer ? "computador" : "jogador";
  const description = [who, `${preview.seats} cadeiras`, preview.leader ? `líder ${preview.leader}` : null]
    .filter(Boolean)
    .join(" · ");
  const seatPrice = preview.centrao ? "× 0,0075% (1,5 vez)" : "× 0,005%";

  return (
    <>
      <div className="flex items-center gap-2.5">
        <PartyMark abbr={preview.abbr} color={partyColor(preview)} size="lg" />
        <span className="grid">
          <b>{preview.name}</b>
          <span className="text-xs text-muted-foreground">{description}</span>
        </span>
      </div>

      <Kpi
        label={
          <>
            {AMENDMENTS.label}
            <MetricHint metric={AMENDMENTS} />
          </>
        }
        value={
          <>
            {monthlyLabel(preview.monthly)} <span className="text-[13px] font-normal text-muted-foreground">/mês</span>
          </>
        }
        note={`${yearShare(preview.ratio)} do PIB por ano · ${preview.seats} cadeiras ${seatPrice}`}
      />

      {preview.blocker ? (
        <Alert variant="warning">
          <TriangleAlert />
          <AlertTitle>Ainda não dá para propor</AlertTitle>
          <AlertDescription>{preview.blocker}</AlertDescription>
        </Alert>
      ) : preview.is_computer ? (
        <Alert variant={preview.likely ? "success" : "warning"}>
          <Bot />
          <AlertTitle>{preview.likely ? "Deve aceitar" : "Deve recusar"}</AlertTitle>
          <AlertDescription>
            {preview.centrao
              ? "O centrão aceita qualquer governo que pague."
              : `${preview.shared_flags} dos 3 valores em comum com o governo${preview.likely ? "" : ": ela pede ao menos 2"}.`}
          </AlertDescription>
        </Alert>
      ) : (
        <Alert variant="info">
          <Users />
          <AlertTitle>Partido de jogador: {preview.leader ?? "o líder"} decide</AlertTitle>
          <AlertDescription>
            Ele tem {base.answer_days} dias para responder; sem resposta, conta como recusa.
          </AlertDescription>
        </Alert>
      )}

      <ul className="grid rounded-lg border px-3 py-1 text-[13px]">
        <Line icon={CalendarRange}>
          {displayDayMonth(preview.start)} a {displayDayMonth(preview.end)}; acaba antes, sem quebra, se um novo
          Congresso tomar posse.
        </Line>
        <Line icon={Wallet}>
          Gasto +{yearShare(preview.ratio)} do PIB por ano
          {preview.debt_before !== null && preview.debt_after !== null && preview.debt_end && (
            <>
              ; a dívida em {displayDayMonth(preview.debt_end)} vai de{" "}
              <b className="font-mono">{displayPercent(preview.debt_before, 1)}</b> para{" "}
              <b className="font-mono">{displayPercent(preview.debt_after, 1)}</b>.
            </>
          )}
        </Line>
        <Line icon={CircleCheck}>
          Base de <b className="font-mono">{preview.base_before}</b> para{" "}
          <b className="font-mono">{preview.base_after}</b> cadeiras:{" "}
          {baseOutlook(preview.base_after, base.majority, base.impeachment_votes)}.
        </Line>
        <Line icon={Landmark}>
          <span className="inline-flex flex-wrap items-center gap-1">
            {preview.sector
              ? `${preview.abbr} ${computerAmendmentSentence(preview.sector, preview.sector_boost)}, em 6 meses.`
              : `Ao aceitar, o líder pode apontar a emenda para um setor: as ações dele sobem até ${boostLabel(preview.sector_boost)}.`}
            <MetricHint metric={SECTOR_BOOST} />
          </span>
        </Line>
        <Line icon={TrendingUp}>
          <span className="inline-flex flex-wrap items-center gap-1">
            {groupsLabel(preview.ally_groups)} sobem o apoio ao {preview.abbr}, cerca de +1 ponto por mês,{" "}
            {campaignEquivalentSentence(preview.campaign_equivalent)}. Romper ou parar de pagar: esses grupos somam
            rejeição ao {governing}.
            <MetricHint metric={CAMPAIGN_EQUIVALENT} />
          </span>
        </Line>
      </ul>
    </>
  );
}

const NO_MINISTRY = "NONE";

type MinistryChoiceProps = {
  abbr: string;
  base: CongressBase;
  value: Ministry | null;
  onChange: (ministry: Ministry | null) => void;
};

/** A pasta que vai junto do acordo, com o que cada uma propõe, e o que ela muda para os dois partidos. */
function MinistryChoice({ abbr, base, value, onChange }: MinistryChoiceProps) {
  const options = [
    { value: NO_MINISTRY, title: "Sem ministério", note: "o acordo leva só a emenda", blocker: null },
    ...base.ministries.map((entry) => ({
      value: entry.ministry,
      title: MINISTRY[entry.ministry].name,
      note: `propõe ${ministryProposes(entry.ministry)}`,
      blocker: entry.blocker,
    })),
  ];

  return (
    <div className="grid gap-2 justify-self-stretch">
      <span id="deal-ministry" className="text-[13px] font-semibold">
        Ministério para o {abbr}
      </span>
      <RadioGroup
        dense
        className="sm:grid-cols-2"
        aria-labelledby="deal-ministry"
        value={value ?? NO_MINISTRY}
        onValueChange={(next) => onChange(next === NO_MINISTRY ? null : (next as Ministry))}
      >
        {options.map((option) => (
          <FieldLabel
            key={option.value}
            htmlFor={`deal-ministry-${option.value}`}
            className={cn(option.value === NO_MINISTRY && "sm:col-span-2")}
          >
            <Field orientation="horizontal" data-disabled={option.blocker !== null || undefined}>
              <RadioGroupItem
                id={`deal-ministry-${option.value}`}
                value={option.value}
                disabled={option.blocker !== null}
              />
              <FieldContent className="min-w-0">
                <FieldTitle className="flex-wrap">
                  {option.title}
                  <span className="text-xs font-normal text-muted-foreground">{option.note}</span>
                </FieldTitle>
                {option.blocker && <span className="text-xs font-medium text-warning">{option.blocker}</span>}
              </FieldContent>
            </Field>
          </FieldLabel>
        ))}
      </RadioGroup>
      <p className="text-xs leading-normal text-muted-foreground">
        {value
          ? `O líder do ${abbr} passa a propor ${ministryProposes(value)} no seu lugar, e o partido dele leva ${shareOfPoints(base.ministry_share)} dos pontos de capital político que a presidência soma no mês: ${ministryPointsLabel(base.ministry_points)} na aprovação de hoje.`
          : "Sem ministério, só você propõe medidas e os pontos da presidência ficam todos com o seu partido."}
        <MetricHint metric={POLITICAL_CAPITAL} />
      </p>
    </div>
  );
}

function Line({ icon: Icon, children }: { icon: typeof Wallet; children: React.ReactNode }) {
  return (
    <li className="flex items-start gap-2.5 py-2">
      <Icon className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
      <span>{children}</span>
    </li>
  );
}
