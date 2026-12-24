import { format, subMonths } from "date-fns";
import { ArrowRight } from "lucide-react";
import { PartyMark, PersonMark } from "@/shared/components/party-mark";
import { useAuth } from "@/shared/hooks/useAuth";
import { displayMonthNameYear, displayMonthYear, parseLocalDate } from "@/shared/lib/utils/display";
import type { GovernmentPanel, PartyCandidate } from "@/types";
import { monthsSpan } from "../../lib/approval";
import { pad, seatShare, SEAT_TOTAL, type HemicycleSeat } from "../../lib/house";
import { Hemicycle } from "../hemicycle";
import { EditionAgenda, type AgendaItem } from "./edition-agenda";
import { EditionLink, EditionSection } from "./edition-section";
import { VoteSheet } from "./vote-sheet";

type Impeachment = NonNullable<GovernmentPanel["last_impeachment"]>;

type ImpeachmentEditionProps = { impeachment: Impeachment; onClose: () => void };

/** O corpo da edição do impeachment: como a casa votou em cima, quem governa agora embaixo. */
export function ImpeachmentEdition({ impeachment, onClose }: ImpeachmentEditionProps) {
  const { date, yes, no, months, floor, votes_needed } = impeachment;
  // A votação cai no mês seguinte ao último fechamento abaixo do piso
  const lastClosing = format(subMonths(parseLocalDate(date), 1), "yyyy-MM-dd");
  const seats = (count: number, tone: HemicycleSeat["tone"]) =>
    Array.from({ length: count }, (): HemicycleSeat => ({ color: null, tone }));

  return (
    <>
      <div className="grid grid-cols-[minmax(0,1fr)_424px] gap-8 px-7 pb-3.5">
        <EditionSection title="Como a casa votou">
          <VoteSheet
            who="answer"
            mark={{ at: seatShare(votes_needed), label: `${votes_needed} votos derrubam` }}
            rows={[
              {
                key: "yes",
                who: <b className="font-semibold">Sim, sai do cargo</b>,
                share: seatShare(yes) / 100,
                barClassName: "bg-foreground",
                value: String(yes),
              },
              {
                key: "no",
                who: <b className="font-semibold">Não, fica</b>,
                share: seatShare(no) / 100,
                barClassName: "bg-faint-foreground",
                value: String(no),
              },
            ]}
          />
          <p className="mt-3 text-sm text-muted-foreground">
            A aprovação fechou {months} meses seguidos abaixo de {floor}%, de {monthsSpan(lastClosing, months)}. Eram
            precisos {votes_needed} votos das {SEAT_TOTAL} cadeiras.
          </p>
        </EditionSection>
        <div className="border-l border-paper-border pl-7">
          <EditionSection title={`Plenário, ${SEAT_TOTAL} cadeiras`}>
            <Hemicycle
              seats={pad([...seats(yes, "solid"), ...seats(no, "light")])}
              width={340}
              label={`Plenário: ${yes} cadeiras votaram Sim e ${no} votaram Não`}
            />
            <p className="mt-2 text-[13px] text-muted-foreground">Escuras, as {yes} cadeiras que votaram Sim.</p>
          </EditionSection>
        </div>
      </div>

      <div className="mx-7 grid grid-cols-[minmax(0,1fr)_424px] gap-8 border-t border-foreground pt-3 pb-3.5">
        <EditionSection title="Quem governa agora">
          <Succession impeachment={impeachment} onClose={onClose} />
        </EditionSection>
        <Handover impeachment={impeachment} />
      </div>
    </>
  );
}

/** O que muda para o governo e para as carteiras, na segunda pessoa para quem sai ou assume. */
function Succession({ impeachment, onClose }: ImpeachmentEditionProps) {
  const { user } = useAuth();
  const { president, successor, heir, party_abbr } = impeachment;
  const isMe = (person: PartyCandidate | null) => person?.nickname != null && person.nickname === user?.nickname;
  const presidentName = president?.name ?? "O presidente";
  const until = displayMonthNameYear(impeachment.term_end);
  // Só carteira de jogador congela e volta a operar
  const presidentWallet = president?.nickname != null;
  const items: AgendaItem[] = [];
  let wallets: React.ReactNode = null;

  if (isMe(president)) wallets = <b>Sua carteira volta a operar.</b>;
  else if (presidentWallet) wallets = `A carteira de ${presidentName} volta a operar.`;

  if (successor) {
    const me = isMe(successor);
    items.push({
      key: "Hoje",
      content: me ? (
        <>
          <b>Você governa</b> até {until}, porque era vice de {presidentName}.
        </>
      ) : (
        <>
          <b>
            {successor.name}
            {party_abbr && ` (${party_abbr})`} governa
          </b>{" "}
          até {until}, como vice que assumiu.
        </>
      ),
    });
    if (me) {
      wallets = (
        <>
          <b>Sua carteira congela</b> durante o governo.
          {presidentWallet && ` A carteira de ${presidentName} volta a operar.`}
        </>
      );
    } else if (successor.nickname !== null) {
      const frozen = `A carteira de ${successor.name} congela durante o governo.`;
      if (isMe(president)) {
        wallets = (
          <>
            <b>Sua carteira volta a operar.</b> {frozen}
          </>
        );
      } else {
        wallets = presidentWallet ? `${frozen} A de ${presidentName} volta a operar.` : frozen;
      }
    }
  } else if (heir) {
    items.push({
      key: "Hoje",
      content: (
        <>
          <b>O {heir.abbr} governa</b> até {until}: é o partido do computador com mais cadeiras ({heir.seats}).{" "}
          {isMe(president) ? "Você" : presidentName} não tinha vice.
        </>
      ),
    });
    items.push({
      key: "Medidas",
      content: `O ${heir.abbr} propõe pelos grupos de eleitores dele, e a casa vota como sempre.`,
    });
  } else {
    const election = displayMonthYear(impeachment.next_election);
    items.push({
      key: "Hoje",
      content: (
        <>
          <b>Um governo neutro do computador</b> assume, sem mudar impostos: não havia vice.
        </>
      ),
    });
    items.push({ key: election.charAt(0).toUpperCase() + election.slice(1), content: "Próxima eleição." });
  }

  if (wallets) items.push({ key: "Carteiras", content: wallets });
  if (isMe(successor)) {
    items.push({
      key: "Medidas",
      content: (
        <>
          Você já pode propor medidas.{" "}
          <EditionLink to="/government" onClose={onClose}>
            Abrir o Governo
          </EditionLink>
        </>
      ),
    });
  }

  return <EditionAgenda items={items} />;
}

/** A troca de governo: quem deixa e quem assume. */
function Handover({ impeachment }: { impeachment: Impeachment }) {
  const { user } = useAuth();
  const { president, successor, heir } = impeachment;
  const incoming = successor ?? heir?.candidate ?? { nickname: null, name: "Governo neutro", color: null };

  return (
    <div className="flex min-w-0 items-center gap-[22px] self-center pl-7">
      {president && (
        <>
          <Person person={president} note="deixa o governo" />
          <ArrowRight aria-label="passa o governo para" className="size-4 shrink-0" />
        </>
      )}
      <Person person={incoming} note="assume hoje">
        {incoming.nickname !== null && incoming.nickname === user?.nickname && (
          <span className="shrink-0 font-normal text-muted-foreground">(você)</span>
        )}
        {heir && !successor && <PartyMark abbr={heir.abbr} color={heir.color} size="sm" />}
      </Person>
    </div>
  );
}

function Person({ person, note, children }: { person: PartyCandidate; note: string; children?: React.ReactNode }) {
  return (
    <span className="flex min-w-0 items-center gap-2">
      <PersonMark person={person} size="default" />
      <span className="grid min-w-0">
        <span className="flex min-w-0 items-center gap-1.5 text-sm font-semibold">
          <span className="truncate" title={person.name}>
            {person.name}
          </span>
          {children}
        </span>
        <span className="text-[13px] text-muted-foreground">{note}</span>
      </span>
    </span>
  );
}
