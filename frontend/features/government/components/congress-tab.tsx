import { useRef } from "react";
import type { GovernmentPanel } from "@/types";
import { HouseCard } from "./house-card";
import { BaseProposalNotice } from "./proposal-notice";
import { ImpeachmentRequestCard } from "./impeachment-request-card";
import { QueueCard } from "./queue/queue-card";
import { RequestImpeachmentCard } from "./request-impeachment-card";
import { VoteHistoryCard } from "./vote-history-card";

/** A aba Congresso: o pedido de impeachment, a fila de medidas, a casa e as votações feitas. */
export function CongressTab({ panel }: { panel: GovernmentPanel }) {
  const { congress } = panel;
  const history = useRef<HTMLDivElement>(null);

  return (
    <div className="grid gap-5 pt-3">
      <BaseProposalNotice />
      {congress.impeachment_request && (
        <ImpeachmentRequestCard request={congress.impeachment_request} seats={congress.house.seats} />
      )}
      {!congress.impeachment_request && (congress.can_request_impeachment || congress.impeachment_block) && (
        <RequestImpeachmentCard
          canRequest={congress.can_request_impeachment}
          block={congress.impeachment_block}
          house={congress.house}
        />
      )}
      <QueueCard
        panel={panel}
        onHistory={
          congress.history.length > 0
            ? () => history.current?.scrollIntoView({ behavior: "smooth", block: "start" })
            : undefined
        }
      />
      <HouseCard house={congress.house} />
      <div ref={history} className="scroll-mt-4">
        <VoteHistoryCard history={congress.history} />
      </div>
    </div>
  );
}
